// SPDX-License-Identifier: GPL-2.0
/*
 * Z50 PCM output by DMA (built-in, CONFIG_MODULES is off on the Z50 kernel).
 *
 * /dev/z50pcm, root only. The speaker helper keeps doing the WM8962 and IF0 clock
 * setup by PIO exactly as speaker31 does, then calls Z50PCM_START and write()s IF0
 * words (L | R << 16). The driver owns HDMAC1 channels 0 and 1 only while started and
 * stops them on Z50PCM_STOP or when the file is closed (also if the helper dies).
 *
 * No request_mem_region(): the helper still maps the IF0 page through /dev/mem for its
 * setup, as the h264 driver does with devm_ioremap(). HDMAC channels 2..7 and other
 * DMACR bits are never written.
 *
 * First hardware trial: leave the unverified IRQ lines alone. A 4ms hrtimer
 * services the ring only while active. Two silent transfers must complete
 * before START succeeds. A stalled or failed channel wakes the blocked writer.
 */
#include <linux/fs.h>
#include <linux/hrtimer.h>
#include <linux/mutex.h>
#include <linux/io.h>
#include <linux/miscdevice.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/platform_device.h>
#include <linux/poll.h>
#include <linux/dma-mapping.h>
#include <linux/slab.h>
#include <linux/uaccess.h>
#include <linux/wait.h>

#include "z50_pcm_core.h"

#define Z50PCM_START _IO('z', 0x50)
#define Z50PCM_STOP _IO('z', 0x51)
struct z50pcm_status { __u32 hw, wr, done, completions, underruns, dropped, fault, polls, running; };
#define Z50PCM_STATUS _IOR('z', 0x52, struct z50pcm_status)

struct z50pcm {
	struct device *dev;
	void __iomem *hdmac, *if0;
	struct zp z;
	spinlock_t lock;
	wait_queue_head_t wq;
	struct hrtimer timer;
	struct miscdevice misc;
	atomic_t open;
	struct mutex control, writer;
	u32 stalled;
	u32 bounce[512];
};

static u32 z50pcm_rd(void *ctx, int blk, u32 off)
{
	struct z50pcm *p = ctx;

	return readl((blk == ZP_HDMAC ? p->hdmac : p->if0) + off);
}

static void z50pcm_wr(void *ctx, int blk, u32 off, u32 v)
{
	struct z50pcm *p = ctx;

	writel(v, (blk == ZP_HDMAC ? p->hdmac : p->if0) + off);
}

static enum hrtimer_restart z50pcm_tick(struct hrtimer *t)
{
	struct z50pcm *p = container_of(t, struct z50pcm, timer);
	unsigned long flags;
	u32 n = 0, fault = 0;
	bool active;

	spin_lock_irqsave(&p->lock, flags);
	if (p->z.running) {
		n = zp_service(&p->z);
		if (n)
			p->stalled = 0;
		else if (++p->stalled >= 24 && !p->z.fault)
			p->z.fault = 0x20;
		if (p->z.fault) {
			zp_stop(&p->z);
			fault = p->z.fault;
		}
	}
	active = p->z.running;
	spin_unlock_irqrestore(&p->lock, flags);
	if (fault)
		dev_warn_ratelimited(p->dev, "DMA halted, reason=%#x\n", fault);
	if (n || !active)
		wake_up_interruptible(&p->wq);
	if (!active)
		return HRTIMER_NORESTART;
	hrtimer_forward_now(t, ms_to_ktime(4));
	return HRTIMER_RESTART;
}

static int z50pcm_open(struct inode *inode, struct file *f)
{
	struct z50pcm *p = container_of(f->private_data, struct z50pcm, misc);

	if (atomic_cmpxchg(&p->open, 0, 1))
		return -EBUSY;
	f->private_data = p;
	return 0;
}

static void z50pcm_halt(struct z50pcm *p)
{
	unsigned long flags;

	spin_lock_irqsave(&p->lock, flags);
	zp_stop(&p->z);
	spin_unlock_irqrestore(&p->lock, flags);
	hrtimer_cancel(&p->timer);
	wake_up_interruptible(&p->wq);
}

static int z50pcm_release(struct inode *inode, struct file *f)
{
	struct z50pcm *p = f->private_data;

	z50pcm_halt(p);
	atomic_set(&p->open, 0);
	return 0;
}

static u32 z50pcm_space(struct z50pcm *p)
{
	unsigned long flags;
	u32 n;

	spin_lock_irqsave(&p->lock, flags);
	n = p->z.running ? zp_space(&p->z) : 0;
	spin_unlock_irqrestore(&p->lock, flags);
	return n;
}

static ssize_t z50pcm_transfer(struct file *f, const char __user *buf, size_t len, loff_t *ppos)
{
	struct z50pcm *p = f->private_data;
	size_t done = 0;

	if (!len) return 0;
	if (len & 3)
		return -EINVAL;
	while (done < len) {
		u32 want = min_t(size_t, (len - done) / 4, ARRAY_SIZE(p->bounce)), got;
		unsigned long flags;

		if (!READ_ONCE(p->z.running))
			return done ? done : -EIO;
		if (!z50pcm_space(p)) {
			long rc;

			if (done || (f->f_flags & O_NONBLOCK))
				break;
			rc = wait_event_interruptible_timeout(p->wq,
				!READ_ONCE(p->z.running) || z50pcm_space(p), msecs_to_jiffies(150));
			if (rc <= 0)
				return rc ? rc : -ETIMEDOUT;
			continue;
		}
		if (copy_from_user(p->bounce, buf + done, want * 4))
			return done ? done : -EFAULT;
		spin_lock_irqsave(&p->lock, flags);
		got = p->z.running ? zp_put(&p->z, p->bounce, want) : 0;
		spin_unlock_irqrestore(&p->lock, flags);
		done += got * 4;
		if (got < want)
			break;
	}
	return done ? done : -EAGAIN;
}

static ssize_t z50pcm_write(struct file *f, const char __user *buf, size_t len, loff_t *pos)
{
	struct z50pcm *p = f->private_data;
	ssize_t rc;

	if (mutex_lock_interruptible(&p->writer))
		return -ERESTARTSYS;
	rc = z50pcm_transfer(f, buf, len, pos);
	mutex_unlock(&p->writer);
	return rc;
}

static __poll_t z50pcm_poll(struct file *f, poll_table *wait)
{
	struct z50pcm *p = f->private_data;

	poll_wait(f, &p->wq, wait);
	if (!READ_ONCE(p->z.running))
		return EPOLLERR;
	return z50pcm_space(p) ? EPOLLOUT | EPOLLWRNORM : 0;
}

static long z50pcm_cmd(struct file *f, unsigned int cmd, unsigned long arg)
{
	struct z50pcm *p = f->private_data;
	struct z50pcm_status st;
	unsigned long flags;
	int ret = 0;

	switch (cmd) {
	case Z50PCM_START:
		spin_lock_irqsave(&p->lock, flags);
		ret = p->z.fault == 0x80 ? -EUCLEAN : zp_start(&p->z);
		spin_unlock_irqrestore(&p->lock, flags);
		if (ret)
			return ret == -EUCLEAN ? ret : -EIO;
		p->stalled = 0;
		hrtimer_start(&p->timer, ms_to_ktime(4), HRTIMER_MODE_REL);
		ret = wait_event_interruptible_timeout(p->wq,
			!READ_ONCE(p->z.running) || READ_ONCE(p->z.completions) >= 2,
			msecs_to_jiffies(150));
		if (ret <= 0 || !READ_ONCE(p->z.running)) {
			z50pcm_halt(p);
			return p->z.fault == 0x80 ? -EUCLEAN : -EIO;
		}
		dev_info(p->dev, "stage=pcm33b.dma verified both channels\n");
		return 0;
	case Z50PCM_STOP:
		z50pcm_halt(p);
		return p->z.fault == 0x80 ? -EUCLEAN : 0;
	case Z50PCM_STATUS:
		spin_lock_irqsave(&p->lock, flags);
		st = (struct z50pcm_status){ p->z.running ? zp_hw(&p->z) : 0, p->z.wr, p->z.done,
			p->z.completions, p->z.underruns, p->z.dropped, p->z.fault, p->z.idle_polls, p->z.running };
		spin_unlock_irqrestore(&p->lock, flags);
		return copy_to_user((void __user *)arg, &st, sizeof(st)) ? -EFAULT : 0;
	}
	return -ENOTTY;
}

static long z50pcm_ioctl(struct file *f, unsigned int cmd, unsigned long arg)
{
	struct z50pcm *p = f->private_data;
	long rc;

	mutex_lock(&p->control);
	rc = z50pcm_cmd(f, cmd, arg);
	mutex_unlock(&p->control);
	return rc;
}

static const struct file_operations z50pcm_fops = {
	.owner = THIS_MODULE,
	.open = z50pcm_open,
	.release = z50pcm_release,
	.write = z50pcm_write,
	.poll = z50pcm_poll,
	.unlocked_ioctl = z50pcm_ioctl,
	.llseek = no_llseek,
};

static void __iomem *z50pcm_map(struct platform_device *pdev, const char *name)
{
	struct resource *res = platform_get_resource_byname(pdev, IORESOURCE_MEM, name);

	if (!res)
		return IOMEM_ERR_PTR(-ENODEV);
	return devm_ioremap(&pdev->dev, res->start, resource_size(res)) ?: IOMEM_ERR_PTR(-ENOMEM);
}

static int z50pcm_probe(struct platform_device *pdev)
{
	struct device *dev = &pdev->dev;
	struct z50pcm *p;
	dma_addr_t bus;
	int ret;

	p = devm_kzalloc(dev, sizeof(*p), GFP_KERNEL);
	if (!p)
		return -ENOMEM;
	p->dev = dev;
	p->hdmac = z50pcm_map(pdev, "hdmac");
	p->if0 = z50pcm_map(pdev, "if0");
	if (IS_ERR(p->hdmac) || IS_ERR(p->if0))
		return -ENODEV;
	ret = dma_set_mask_and_coherent(dev, DMA_BIT_MASK(32));
	if (ret)
		return ret;
	p->z.ring = dmam_alloc_coherent(dev, ZP_RING * 4, &bus, GFP_KERNEL);
	if (!p->z.ring)
		return -ENOMEM;
	if (bus < 0x80000000ULL || bus > 0xffffffffULL - ZP_RING * 4)
		return -ERANGE;
	p->z.bus = (u32)bus;
	p->z.limit = 6 * ZP_P; /* 96 ms ahead at most */
	mutex_init(&p->control);
	mutex_init(&p->writer);
	p->z.io = (struct zp_io){ p, z50pcm_rd, z50pcm_wr };
	spin_lock_init(&p->lock);
	init_waitqueue_head(&p->wq);
	hrtimer_init(&p->timer, CLOCK_MONOTONIC, HRTIMER_MODE_REL);
	p->timer.function = z50pcm_tick;
	p->misc = (struct miscdevice){ .minor = MISC_DYNAMIC_MINOR, .name = "z50pcm",
				       .fops = &z50pcm_fops, .mode = 0600 };
	ret = misc_register(&p->misc);
	if (ret)
		return ret;
	platform_set_drvdata(pdev, p);
	dev_info(dev, "ring %u words at %pad, timer 4 ms\n", ZP_RING, &bus);
	return 0;
}

static int z50pcm_remove(struct platform_device *pdev)
{
	struct z50pcm *p = platform_get_drvdata(pdev);

	z50pcm_halt(p);
	misc_deregister(&p->misc);
	return 0;
}

static const struct of_device_id z50pcm_match[] = {
	{ .compatible = "nikon,z50-pcm-dma" },
	{ }
};
MODULE_DEVICE_TABLE(of, z50pcm_match);

static struct platform_driver z50pcm_driver = {
	.probe = z50pcm_probe,
	.remove = z50pcm_remove,
	.driver = { .name = "z50-pcm-dma", .of_match_table = z50pcm_match, .suppress_bind_attrs = true },
};
module_platform_driver(z50pcm_driver);
MODULE_LICENSE("GPL");
