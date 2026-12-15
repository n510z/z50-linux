// SPDX-License-Identifier: GPL-2.0
/*
 * Nikon Z50 Linux 3 — GEVG (SMAPH-F, 0x20180000) Platform & Blitter Driver
 *
 * Preserves full r104 sysfs verification (dma_probe, test_draw) while adding:
 *   - Reusable GEVG power/clock/resource lifecycle (no single-shot lockout)
 *   - Kernel-exported z50_gevg_blit_nv12_to_lcd() for zero-CPU 4K->720x405 LCD output
 *   - /dev/z50-gevg miscdevice ioctl (Z50_GEVG_IOC_BLIT) for userspace 2D acceleration
 */
#include <linux/dma-mapping.h>
#include <linux/fs.h>
#include <linux/iopoll.h>
#include <linux/ktime.h>
#include <linux/miscdevice.h>
#include <linux/module.h>
#include <linux/mutex.h>
#include <linux/of_reserved_mem.h>
#include <linux/platform_device.h>
#include <linux/sizes.h>
#include <linux/uaccess.h>

#include "z50_gevg_fill.h"
#include "z50_gevg_submit.h"
#include "z50_gevg_blit.h"
#include "z50_media_uapi.h"

#define TARGET_OFFSET (SZ_64K + 64)
#define CMD_OFFSET    SZ_1M
#define MASK_OFFSET   SZ_2M
#define SCRATCH_OFFSET SZ_4M
#define SURFACE_WORDS (720 * 480)
#define GUARD_WORDS   16
#define BENCH_COUNT   16

struct z50_gevg {
	struct device *dev;
	void __iomem *engine;
	void __iomem *resources;
	void __iomem *clkstop;
	void *arena;
	dma_addr_t dma;
	struct mutex lock;
	bool wedged;
	unsigned int submitted;
	int draw_result;
	struct miscdevice misc;
};

static struct z50_gevg *z50_gevg_global;

static int gevg_acquire(struct z50_gevg *g)
{
	u32 bits;
	int ret;

	if (g->wedged)
		return -EIO;
	if (!(readl(g->clkstop) & BIT(28)) || (readl(g->resources + 0x38) & 0xb00) != 0xb00)
		return -EBUSY;

	z50_gevg_set_resources(g->clkstop, g->resources, 1);
	ret = readl_poll_timeout(g->resources + 0x38, bits, !(bits & 0xb00), 50, 50000);
	if (ret || (readl(g->clkstop) & BIT(28))) {
		g->wedged = true;
		return -EIO;
	}
	if (readl(g->engine + 0x58) & BIT(26)) {
		z50_gevg_set_resources(g->clkstop, g->resources, 0);
		return -EBUSY;
	}
	return 0;
}

static int gevg_release(struct z50_gevg *g)
{
	u32 bits;
	int ret;

	z50_gevg_set_resources(g->clkstop, g->resources, 0);
	ret = readl_poll_timeout(g->resources + 0x38, bits, (bits & 0xb00) == 0xb00, 50, 50000);
	if (ret || !(readl(g->clkstop) & BIT(28))) {
		g->wedged = true;
		return -EIO;
	}
	return 0;
}

static int gevg_run_blit_locked(struct z50_gevg *g, const struct z50_gevg_blit_req *req,
				u32 *out_us)
{
	struct z50_gevg_blit_cmd *cmd = g->arena + CMD_OFFSET;
	struct z50_gevg_list list[2];
	struct z50_gevg_blit_req local = *req;
	ktime_t start;
	u32 bits;
	int ret, rel_ret;

	if (!local.scratch_dma)
		local.scratch_dma = g->dma + SCRATCH_OFFSET;

	ret = z50_gevg_build_blit(cmd, &local);
	if (ret)
		return ret;

	list[0].dma_base = g->dma + CMD_OFFSET + offsetof(struct z50_gevg_blit_cmd, path);
	list[0].bytes = cmd->path_bytes;
	list[1].dma_base = g->dma + CMD_OFFSET + offsetof(struct z50_gevg_blit_cmd, draw);
	list[1].bytes = cmd->draw_bytes;

	ret = gevg_acquire(g);
	if (ret)
		return ret;

	start = ktime_get();
	ret = z50_gevg_submit(g->engine, list, 1);
	if (ret) {
		dev_err(g->dev, "GEVG submit rejected (%d)\n", ret);
		gevg_release(g);
		return ret;
	}
	ret = readl_poll_timeout(g->engine + 0x58, bits, !(bits & BIT(26)), 10, 200000);
	writel(0, g->engine + Z50_GEVG_REG_GP_IRQ_CLR);
	if (out_us)
		*out_us = (u32)ktime_us_delta(ktime_get(), start);

	if (ret) {
		g->wedged = true;
		dev_err(g->dev, "GEVG blit timeout (%d), busy=%#x\n", ret, readl(g->engine + 0x58));
		return ret;
	}
	g->submitted++;
	rel_ret = gevg_release(g);
	return rel_ret ? rel_ret : 0;
}

int z50_gevg_blit_nv12_to_lcd(u32 y_dma, u32 uv_dma, u32 src_w, u32 src_h,
			      u32 lcd_dst_dma, u32 *out_us)
{
	struct z50_gevg *g = READ_ONCE(z50_gevg_global);
	struct z50_gevg_blit_req req = {
		.src_dma_y  = y_dma,
		.src_dma_uv = uv_dma,
		.src_w      = src_w,
		.src_h      = src_h,
		.src_fmt    = Z50_GEVG_FMT_NV12,
		.dst_dma    = lcd_dst_dma,
		.dst_w      = 720,
		.dst_h      = 480,
		.dst_fmt    = Z50_GEVG_FMT_Y0Y1UV,
		.rect_x     = 0,
		.rect_y     = 37,
		.rect_w     = 720,
		.rect_h     = 405,
	};
	int ret;

	if (!g)
		return -ENODEV;
	mutex_lock(&g->lock);
	ret = gevg_run_blit_locked(g, &req, out_us);
	mutex_unlock(&g->lock);
	return ret;
}
EXPORT_SYMBOL_GPL(z50_gevg_blit_nv12_to_lcd);

/* --- /dev/z50-gevg ioctl --- */
static long z50_gevg_ioctl(struct file *filp, unsigned int cmd, unsigned long arg)
{
	struct z50_gevg *g = container_of(filp->private_data, struct z50_gevg, misc);
	struct z50_gevg_uapi_blit u;
	struct z50_gevg_blit_req req;
	int ret;

	if (cmd != Z50_GEVG_IOC_BLIT)
		return -ENOTTY;
	if (copy_from_user(&u, (void __user *)arg, sizeof(u)))
		return -EFAULT;

	req = (struct z50_gevg_blit_req){
		.src_dma_y   = u.src_dma_y,
		.src_dma_uv  = u.src_dma_uv,
		.src_w       = u.src_w,
		.src_h       = u.src_h,
		.src_fmt     = u.src_fmt,
		.dst_dma     = u.dst_dma,
		.dst_w       = u.dst_w,
		.dst_h       = u.dst_h,
		.dst_fmt     = u.dst_fmt,
		.rect_x      = u.rect_x,
		.rect_y      = u.rect_y,
		.rect_w      = u.rect_w,
		.rect_h      = u.rect_h,
		.scratch_dma = g->dma + SCRATCH_OFFSET,
	};

	mutex_lock(&g->lock);
	ret = gevg_run_blit_locked(g, &req, &u.elapsed_us);
	mutex_unlock(&g->lock);
	if (ret)
		return ret;
	if (copy_to_user((void __user *)arg, &u, sizeof(u)))
		return -EFAULT;
	return 0;
}

static const struct file_operations z50_gevg_fops = {
	.owner          = THIS_MODULE,
	.unlocked_ioctl = z50_gevg_ioctl,
};

/* --- Preserved r104 sysfs self-tests --- */
static ssize_t dma_probe_show(struct device *dev, struct device_attribute *attr, char *buf)
{
	struct z50_gevg *g = dev_get_drvdata(dev);
	dma_addr_t target = g->dma + TARGET_OFFSET;
	dma_addr_t scratch = g->dma + SCRATCH_OFFSET;

	return sysfs_emit(buf, "arena=%pad bytes=%u target=%pad scratch=%pad cpu_readback=ok submitted=%u\n",
			  &g->dma, (unsigned int)SZ_8M, &target, &scratch, READ_ONCE(g->submitted));
}
static DEVICE_ATTR_RO(dma_probe);

static int verify_surface(u32 *pixels)
{
	int i;

	dma_rmb();
	for (i = -GUARD_WORDS; i < SURFACE_WORDS + GUARD_WORDS; i++) {
		bool white = i >= 272 * 720 && i / 720 < 308 &&
			     i % 720 >= 626 && i % 720 < 698;
		if (READ_ONCE(pixels[i]) != (white ? U32_MAX : 0x56565656))
			return -EIO;
	}
	return 0;
}

static void paint_mask_rectangle(u32 *pixels, int byte)
{
	int y;

	for (y = 272; y < 308; y++)
		memset(pixels + y * 720 + 626, byte, 72 * sizeof(*pixels));
}

static int draw_mask(struct device *dev, struct z50_gevg *g,
		     struct z50_gevg_list *list, u32 *pixels, bool benchmark)
{
	unsigned int n, count = benchmark ? BENCH_COUNT : 1;
	u32 *last = pixels + 307 * 720 + 697;
	s64 cpu_ns = 0, gevg_ns = 0;
	ktime_t start;
	u32 bits;
	int ret;

	for (n = 0; n < count; n++) {
		if (benchmark) {
			start = ktime_get();
			paint_mask_rectangle(pixels, 0xff);
			mb();
			if (READ_ONCE(*last) != U32_MAX)
				return -EIO;
			cpu_ns += ktime_to_ns(ktime_sub(ktime_get(), start));
			if (verify_surface(pixels))
				return -EIO;
			paint_mask_rectangle(pixels, 0x56);
			mb();
			if (READ_ONCE(*last) != 0x56565656)
				return -EIO;
		}
		start = ktime_get();
		ret = z50_gevg_submit(g->engine, list, 1);
		if (ret)
			return ret;
		WRITE_ONCE(g->submitted, g->submitted + 1);
		ret = read_poll_timeout(READ_ONCE, bits, bits == U32_MAX, 10, 1000000, false, *last);
		if (!ret)
			ret = readl_poll_timeout(g->engine + 0x58, bits, !(bits & BIT(26)), 10, 100000);
		if (ret)
			return ret;
		gevg_ns += ktime_to_ns(ktime_sub(ktime_get(), start));
		if (verify_surface(pixels))
			return -EIO;
		if (n + 1 < count) {
			paint_mask_rectangle(pixels, 0x56);
			mb();
			if (READ_ONCE(*last) != 0x56565656)
				return -EIO;
		}
	}
	if (benchmark)
		dev_info(dev, "mask benchmark count=%u cpu_total_ns=%lld gevg_total_ns=%lld\n",
			 count, cpu_ns, gevg_ns);
	return 0;
}

static ssize_t test_draw_show(struct device *dev, struct device_attribute *attr, char *buf)
{
	struct z50_gevg *g = dev_get_drvdata(dev);

	return sysfs_emit(buf, "submitted=%u result=%d\n", READ_ONCE(g->submitted),
			  READ_ONCE(g->draw_result));
}

static ssize_t test_draw_store(struct device *dev, struct device_attribute *attr,
			       const char *buf, size_t count)
{
	struct z50_gevg *g = dev_get_drvdata(dev);
	struct z50_gevg_stock *job = g->arena;
	struct z50_gevg_list list[] = {
		{ g->dma, sizeof(job->path) },
		{ g->dma + offsetof(struct z50_gevg_stock, draw), sizeof(job->draw) }
	};
	u32 *pixels = g->arena + TARGET_OFFSET;
	bool benchmark = sysfs_streq(buf, "stock-mask-benchmark-after-lcd");
	int ret;

	if (!benchmark && !sysfs_streq(buf, "stock-mask-after-lcd"))
		return -EINVAL;
	if (!mutex_trylock(&g->lock))
		return -EBUSY;

	memset(g->arena, 0, SZ_8M);
	memset(pixels - GUARD_WORDS, 0x56, (SURFACE_WORDS + 2 * GUARD_WORDS) * 4);
	memset(g->arena + MASK_OFFSET, 255, 80 * 40);
	z50_gevg_stock_job(job, g->dma + SCRATCH_OFFSET, g->dma + MASK_OFFSET,
			   g->dma + TARGET_OFFSET);

	ret = gevg_acquire(g);
	if (ret)
		goto unlock;
	ret = draw_mask(dev, g, list, pixels, benchmark);
	if (ret) {
		g->wedged = true;
		dev_err(dev, "GEVG test result %d, resources held\n", ret);
		goto unlock;
	}
	ret = gevg_release(g);
unlock:
	WRITE_ONCE(g->draw_result, ret);
	mutex_unlock(&g->lock);
	return ret ? ret : (ssize_t)count;
}
static DEVICE_ATTR_RW(test_draw);

static struct attribute *z50_gevg_attrs[] = {
	&dev_attr_dma_probe.attr, &dev_attr_test_draw.attr, NULL,
};
ATTRIBUTE_GROUPS(z50_gevg);

static void detach_pool(void *dev)
{
	of_reserved_mem_device_release(dev);
}

static void __iomem *z50_map_named(struct platform_device *pdev, const char *name)
{
	struct resource *res = platform_get_resource_byname(pdev, IORESOURCE_MEM, name);

	if (!res)
		return ERR_PTR(-ENODEV);
	return devm_ioremap(&pdev->dev, res->start, resource_size(res));
}

static int z50_gevg_probe(struct platform_device *pdev)
{
	struct device *dev = &pdev->dev;
	struct device_node *node;
	struct reserved_mem *pool;
	struct z50_gevg_fill *lists;
	struct z50_gevg *g;
	u32 *pixels, *scratch, *end;
	int ret;

	node = of_parse_phandle(dev->of_node, "memory-region", 0);
	if (!node)
		return -ENODEV;
	pool = of_reserved_mem_lookup(node);
	of_node_put(node);
	if (!pool || pool->size != SZ_8M)
		return -EINVAL;
	ret = dma_set_mask_and_coherent(dev, DMA_BIT_MASK(32));
	if (ret)
		return ret;
	ret = of_reserved_mem_device_init(dev);
	if (ret)
		return ret;
	ret = devm_add_action_or_reset(dev, detach_pool, dev);
	if (ret)
		return ret;
	g = devm_kzalloc(dev, sizeof(*g), GFP_KERNEL);
	if (!g)
		return -ENOMEM;
	g->dev = dev;
	mutex_init(&g->lock);
	g->draw_result = -ENODATA;

	g->engine    = z50_map_named(pdev, "engine");
	g->resources = z50_map_named(pdev, "resources");
	g->clkstop   = z50_map_named(pdev, "clock-stop");
	if (IS_ERR_OR_NULL(g->engine) || IS_ERR_OR_NULL(g->resources) || IS_ERR_OR_NULL(g->clkstop))
		return -ENOMEM;

	g->arena = dmam_alloc_coherent(dev, SZ_8M, &g->dma, GFP_KERNEL);
	if (!g->arena)
		return -ENOMEM;
	if (g->dma != pool->base || g->dma > U32_MAX - (SZ_8M - 1))
		return -ERANGE;

	lists = g->arena;
	ret = z50_gevg_build_fill(lists, g->dma + TARGET_OFFSET, Z50_GEVG_FILL_BYTES);
	if (ret)
		return ret;
	pixels = g->arena + TARGET_OFFSET;
	scratch = g->arena + SCRATCH_OFFSET;
	end = g->arena + SZ_8M - sizeof(*end);
	memset(pixels - 16, 0x56, Z50_GEVG_FILL_BYTES + 128);
	WRITE_ONCE(*scratch, 0x47455647);
	WRITE_ONCE(*end, 0x74657374);
	mb();
	if (READ_ONCE(lists->draw[3]) != g->dma + TARGET_OFFSET ||
	    READ_ONCE(pixels[-16]) != 0x56565656 ||
	    READ_ONCE(pixels[Z50_GEVG_FILL_BYTES / 4 + 15]) != 0x56565656 ||
	    READ_ONCE(*scratch) != 0x47455647 || READ_ONCE(*end) != 0x74657374)
		return -EIO;

	g->misc.minor = MISC_DYNAMIC_MINOR;
	g->misc.name = "z50-gevg";
	g->misc.fops = &z50_gevg_fops;
	ret = misc_register(&g->misc);
	if (ret)
		return ret;

	platform_set_drvdata(pdev, g);
	WRITE_ONCE(z50_gevg_global, g);
	dev_info(dev, "z50-gevg linux3 ready: /dev/z50-gevg + NV12->LCD blitter\n");
	return 0;
}

static int z50_gevg_remove(struct platform_device *pdev)
{
	struct z50_gevg *g = platform_get_drvdata(pdev);

	WRITE_ONCE(z50_gevg_global, NULL);
	misc_deregister(&g->misc);
	return 0;
}

static const struct of_device_id z50_gevg_match[] = {
	{ .compatible = "nikon,z50-gevg" }, {}
};
MODULE_DEVICE_TABLE(of, z50_gevg_match);

static struct platform_driver z50_gevg_driver = {
	.probe  = z50_gevg_probe,
	.remove = z50_gevg_remove,
	.driver = {
		.name               = "z50-gevg",
		.of_match_table     = z50_gevg_match,
		.dev_groups         = z50_gevg_groups,
		.suppress_bind_attrs = true,
	},
};
module_platform_driver(z50_gevg_driver);
MODULE_LICENSE("GPL");
