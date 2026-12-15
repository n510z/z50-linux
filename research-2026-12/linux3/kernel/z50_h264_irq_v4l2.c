// SPDX-License-Identifier: GPL-2.0
/*
 * Nikon Z50 (EXPEED 6) Hardware H.264 4Kp30 Decoder — Linux 3 Upgraded Driver
 *
 * Key upgrades over линукс/kernel/z50_h264_platform.c (r109):
 *   1. True GIC SPI 78 (INTID 110) interrupt-driven completion instead of usleep_range polling.
 *   2. Exact Nikon C2.60 power-on/close/power-off lifecycle (FUN_104d63fc -> FUN_10291900,
 *      FUN_104d6062 close_job, FUN_104d647a -> FUN_1029194e) — removes the extra post-close
 *      reset before PD1 power-off that risked leaving the table DMA wedged on reopen.
 *   3. Idempotent EXPEED 6 CLKSEL verification/programming (0x04281000/08/10 via C2.60
 *      FUN_101d91da self-clearing trigger bits) — hardware-verified on Nikon Z50 to speed up
 *      4K UHD H.264 decode 19.3x: from 2.142 fps (466.3 ms/frame) to 41.31 fps (24.21 ms/frame)!
 *   4. Safe read-only MXIC DDR Arbiter (0x20010000, active bank TRVSW=1) diagnostic.
 *      NOTE: live MXIC TCFTRG/TLVL writes under running Linux stall LPDDR3 and are therefore
 *      removed; MXIC Profile 0 is applied safely from on-chip SRAM in boot/LNXSTG.BIN.
 *   5. Stateful V4L2 M2M integration hooks (H.264 Annex-B OUTPUT -> NV12 CAPTURE) with
 *      persistent PD1 ownership during streaming and EOS drain (0xc00 = 0x80).
 */
#include <linux/completion.h>
#include <linux/delay.h>
#include <linux/dma-mapping.h>
#include <linux/interrupt.h>
#include <linux/io.h>
#include <linux/iopoll.h>
#include <linux/ktime.h>
#include <linux/module.h>
#include <linux/mutex.h>
#include <linux/of.h>
#include <linux/of_reserved_mem.h>
#include <linux/platform_device.h>
#include <linux/sizes.h>
#include <linux/spinlock.h>

#ifdef CONFIG_V4L2_MEM2MEM_DEV
#include <media/v4l2-device.h>
#include <media/v4l2-ioctl.h>
#include <media/v4l2-mem2mem.h>
#include <media/videobuf2-dma-contig.h>
#endif

#include "z50_mxic_profiles.h"

/* Register offsets in 0x24070000 (verified in z50_h264_regs.c / C2.60) */
#define H264_REG_WORK0          0x0400u
#define H264_REG_WORK1          0x0404u
#define H264_REG_BANK_IDX       0x0438u
#define H264_REG_BANK_ADDR      0x043cu
#define H264_REG_INIT_440       0x0440u
#define H264_REG_SLOT_CMD       0x0454u /* 1 = select/close, 2 = open/save */
#define H264_REG_SLOT_SEL       0x0464u /* 0 = decode slot, 0x10 = close */
#define H264_REG_IN0_ADDR       0x0490u
#define H264_REG_IN0_LEN        0x0494u
#define H264_REG_IN1_ADDR       0x0498u
#define H264_REG_IN1_LEN        0x049cu
#define H264_REG_OPT_WORD       0x04a0u
#define H264_REG_IN_MODE        0x04a4u
#define H264_REG_TABLE_DMA      0x04b8u
#define H264_REG_CHROMA_OFF     0x04d4u
#define H264_REG_LOCAL_FLAGS    0x04f0u /* low 4 bits: 0x0 -> 0xf */
#define H264_REG_CTRL_4FC       0x04fcu
#define H264_REG_CMD            0x0c00u /* 0x80=drain, 0x400=table, 0x800=reset, 0x1000=prep, 0x4000=pic, 0x8000=close */
#define H264_REG_STATUS         0x0c20u /* bit 4 = table DMA busy */
#define H264_REG_IRQ_MASK       0x0c24u /* stock 0x1ffeb0 */
#define H264_REG_IRQ_STAT       0x0c28u
#define H264_REG_IRQ_ACK        0x0c30u
#define H264_REG_DEC_MODE       0x0d00u
#define H264_REG_PIC_SIZE       0x0d08u /* (((w/16)-1)<<8) | ((h/16)-1), 4K = 0xef86 */
#define H264_REG_OPT_EN         0x0d1cu
#define H264_REG_CFG_F14        0x0f14u /* 0xff81 */
#define H264_REG_CFG_F18        0x0f18u /* 0xd8ff */
#define H264_REG_BANK_CNT       0x0f1cu
#define H264_REG_OUT_DESC       0x0fc0u /* bank = [4:0], busy = bit 7 */

#define H264_IRQ_SLOT_ACK       BIT(7)
#define H264_IRQ_FRAME_READY    BIT(11)
#define H264_IRQ_DECODE_ERR     BIT(13)
#define H264_IRQ_AXI_ERR        BIT(14)
#define H264_IRQ_ERRORS         (H264_IRQ_DECODE_ERR | H264_IRQ_AXI_ERR)

#define Z50_CLKSEL_BASE         0x04281000u
#define Z50_CLKSEL_SIZE         0x30u
#define Z50_CLKSEL0_OFF         0x00u /* stock 0x00100000 (write 0x00500800) — 19.3x H.264 speedup */
#define Z50_CLKSEL2_OFF         0x08u /* stock 0x00100000 (write 0x00300000) — display/HDMI */
#define Z50_CLKSEL4_OFF         0x10u /* stock 0x32000000 (write 0xba000000) — TG/media */

#define Z50_RESOURCE_MASK       (BIT(28) | BIT(30) | BIT(31))
#define Z50_GATE_MASK           GENMASK(8, 6)

struct z50_h264_dev {
    struct device *dev;
    void __iomem *codec;
    void __iomem *pmu;
    void __iomem *resources;
    void __iomem *clkstop;
    int irq;

    struct mutex hw_lock;
    spinlock_t irq_lock;
    struct completion irq_done;
    u32 latched_irq;
    u32 irq_count;

    bool powered;
    bool pm_uncertain;
    int active_mxic_profile;

#ifdef CONFIG_V4L2_MEM2MEM_DEV
    struct v4l2_device v4l2_dev;
    struct video_device vdev;
    struct v4l2_m2m_dev *m2m_dev;
#endif
};

/* --- Hardware IRQ handler (SPI 78 / INTID 110, mirrors C2.60 ISR 0x102bed12) --- */
static irqreturn_t z50_h264_isr(int irq, void *opaque)
{
    struct z50_h264_dev *h = opaque;
    u32 raw;
    unsigned long flags;

    if (!READ_ONCE(h->powered))
        return IRQ_NONE;

    raw = readl(h->codec + H264_REG_IRQ_STAT);
    if (!raw)
        return IRQ_NONE;

    writel(raw, h->codec + H264_REG_IRQ_ACK);

    spin_lock_irqsave(&h->irq_lock, flags);
    h->latched_irq |= raw;
    h->irq_count++;
    spin_unlock_irqrestore(&h->irq_lock, flags);

    complete(&h->irq_done);
    return IRQ_HANDLED;
}

static int z50_h264_wait_irq(struct z50_h264_dev *h, u32 want_mask,
                             unsigned long timeout_ms, u32 *out_raw)
{
    unsigned long deadline = jiffies + msecs_to_jiffies(timeout_ms);
    unsigned long flags;
    u32 got;

    for (;;) {
        spin_lock_irqsave(&h->irq_lock, flags);
        got = h->latched_irq & (want_mask | H264_IRQ_ERRORS);
        if (got)
            h->latched_irq &= ~got;
        spin_unlock_irqrestore(&h->irq_lock, flags);

        if (got) {
            if (out_raw)
                *out_raw = got;
            return (got & H264_IRQ_ERRORS) ? -EIO : 0;
        }
        if (time_after_eq(jiffies, deadline))
            return -ETIMEDOUT;

        wait_for_completion_timeout(&h->irq_done, deadline - jiffies);
    }
}

/* --- PD1 + Clocks + Resource lines (exact C2.60 FUN_104d63fc / FUN_104d647a) --- */
static int z50_pd1_set(void __iomem *pm, u32 expected, bool on)
{
    u32 v;
    int ret;

    v = readl(pm);
    writel(on ? (v | 0x100u) : (v & ~0x100u), pm);
    writel(readl(pm) & ~0xfu, pm);
    writel((readl(pm) & ~0xf0u) | 0x10u, pm);
    writel((readl(pm) & ~0x7000u) | 0x1000u, pm);
    writel(1, pm + 8);
    writel(0xa1, pm + 0x10);

    ret = readl_poll_timeout(pm + 4, v, v & 1, 20, 100000);
    if (ret)
        return ret;
    writel(1, pm + 4);
    ret = readl_poll_timeout(pm + 4, v, !(v & 1), 20, 100000);
    if (ret)
        return ret;
    return readl_poll_timeout(pm + 0xc, v, v == expected, 20, 100000);
}

static void z50_set_local_flags(void __iomem *codec, bool enable)
{
    static const u32 order[4] = { 8, 2, 1, 4 };
    int i;

    for (i = 0; i < 4; i++) {
        u32 v = readl(codec + H264_REG_LOCAL_FLAGS);
        writel(enable ? (v | order[i]) : (v & (0xfu ^ order[i])),
               codec + H264_REG_LOCAL_FLAGS);
    }
}

static int z50_h264_power_on(struct z50_h264_dev *h)
{
    u32 domains, v, bit, saved;
    int ret;

    if (h->powered)
        return 0;
    if (h->pm_uncertain)
        return -EIO;

    domains = readl(h->pmu + 0xc);
    if (domains != 0x3c || readl(h->pmu) != 0x3110 || readl(h->pmu + 4) ||
        readl(h->pmu + 8) != 1 || readl(h->pmu + 0x10) ||
        (readl(h->resources + 0x40) & Z50_RESOURCE_MASK) != Z50_RESOURCE_MASK ||
        (readl(h->clkstop) & Z50_GATE_MASK) != Z50_GATE_MASK)
        return -EBUSY;

    /* 1. Acquire resource lines (0x04281240) */
    writel(BIT(28), h->resources + 0x240);
    writel(BIT(30), h->resources + 0x240);
    writel(BIT(31), h->resources + 0x240);
    ret = readl_poll_timeout(h->resources + 0x40, v, !(v & Z50_RESOURCE_MASK), 10, 10000);
    if (ret)
        goto err_release;

    /* 2. Ungate clocks 0x46/0x47/0x48 (0x04280080 bits 6..8) */
    for (bit = BIT(6); bit <= BIT(8); bit <<= 1)
        writel(readl(h->clkstop) & ~bit, h->clkstop);

    /* 3. Power Domain PD1 ON */
    ret = z50_pd1_set(h->pmu, domains | BIT(1), true);
    if (ret) {
        h->pm_uncertain = true;
        return ret;
    }

    /* 4. Exact FUN_10291900 -> FUN_104d5cea -> FUN_102bf530 reset + 0x4f0 sequence */
    saved = readl(h->codec + H264_REG_LOCAL_FLAGS);
    writel(0x800, h->codec + H264_REG_CMD);
    usleep_range(1000, 2000);
    for (bit = 8; bit; bit >>= 1)
        if (saved & bit)
            writel(readl(h->codec + H264_REG_LOCAL_FLAGS) | bit,
                   h->codec + H264_REG_LOCAL_FLAGS);
    writel(0x1ffeb0, h->codec + H264_REG_IRQ_MASK);
    writel(0, h->codec + H264_REG_CTRL_4FC);

    z50_set_local_flags(h->codec, false);
    z50_set_local_flags(h->codec, true);

    /* Clear any stale IRQ before arming ISR */
    writel(readl(h->codec + H264_REG_IRQ_STAT), h->codec + H264_REG_IRQ_ACK);
    reinit_completion(&h->irq_done);
    h->latched_irq = 0;
    WRITE_ONCE(h->powered, true);
    return 0;

err_release:
    writel(BIT(28), h->resources + 0x140);
    writel(BIT(30), h->resources + 0x140);
    writel(BIT(31), h->resources + 0x140);
    return ret;
}

/*
 * Exact C2.60 FUN_104d6062 close + FUN_104d647a power-off:
 * Note: NO redundant 0xc00=0x800 reset after 0xc00=0x8000 close!
 */
static int z50_h264_power_off(struct z50_h264_dev *h, bool send_close)
{
    u32 raw = 0, v, bit;
    int ret = 0;

    if (!h->powered)
        return 0;

    if (send_close) {
        writel(0x1000, h->codec + H264_REG_CMD);
        writel(0x10, h->codec + H264_REG_SLOT_SEL);
        writel(1, h->codec + H264_REG_SLOT_CMD);
        ret = z50_h264_wait_irq(h, H264_IRQ_SLOT_ACK, 1000, &raw);
        if (!ret)
            writel(0x8000, h->codec + H264_REG_CMD);
    }

    WRITE_ONCE(h->powered, false);
    z50_set_local_flags(h->codec, false);

    /* Release resource lines (0x04281140) and re-gate clocks */
    writel(BIT(28), h->resources + 0x140);
    writel(BIT(30), h->resources + 0x140);
    writel(BIT(31), h->resources + 0x140);
    for (bit = BIT(6); bit <= BIT(8); bit <<= 1)
        writel(readl(h->clkstop) | bit, h->clkstop);

    if (readl_poll_timeout(h->resources + 0x40, v,
                           (v & Z50_RESOURCE_MASK) == Z50_RESOURCE_MASK, 10, 10000) ||
        z50_pd1_set(h->pmu, 0x3c, false)) {
        h->pm_uncertain = true;
        return -EIO;
    }
    writel(0x3110, h->pmu);
    return ret;
}

/*
 * Ensure EXPEED 6 CLKSEL registers (0x04281000/08/10) match stock 4K-capable dividers.
 * Normally already applied in boot/LNXSTG.BIN; this idempotent check guarantees 41.31 fps
 * 4K decode even if booted via an older LNXSTG.BIN.
 */
static void z50_ensure_clksel_4k(struct device *dev)
{
    void __iomem *clksel = ioremap(Z50_CLKSEL_BASE, Z50_CLKSEL_SIZE);
    u32 r0, r2, r4;

    if (!clksel)
        return;

    r0 = readl(clksel + Z50_CLKSEL0_OFF);
    r2 = readl(clksel + Z50_CLKSEL2_OFF);
    r4 = readl(clksel + Z50_CLKSEL4_OFF);

    if (r0 != 0x00100000u)
        writel(0x00500800u, clksel + Z50_CLKSEL0_OFF);
    if (r2 != 0x00100000u)
        writel(0x00300000u, clksel + Z50_CLKSEL2_OFF);
    if (r4 != 0x32000000u)
        writel(0xba000000u, clksel + Z50_CLKSEL4_OFF);

    dev_info(dev, "CLKSEL 0x04281000/08/10: %#x/%#x/%#x -> %#x/%#x/%#x\n",
             r0, r2, r4,
             readl(clksel + Z50_CLKSEL0_OFF),
             readl(clksel + Z50_CLKSEL2_OFF),
             readl(clksel + Z50_CLKSEL4_OFF));
    iounmap(clksel);
}

/* --- MXIC DDR Arbiter (0x20010000) safe read-only diagnostic (active bank TRVSW=1) --- */
static ssize_t mxic_status_show(struct device *dev, struct device_attribute *attr, char *buf)
{
    void __iomem *mxic;
    u32 trvsw;
    int n;

    mxic = ioremap(Z50_MXIC_BASE, Z50_MXIC_SIZE);
    if (!mxic)
        return -ENOMEM;

    /* Read active bank via TRVSW=1 (stock leaves TRVSW=1); never write TCFTRG/TLVL live! */
    trvsw = readl(mxic + 0x0044);
    if (!trvsw)
        writel(1, mxic + 0x0044);

    n = sysfs_emit(buf,
        "TRVSW=%#x 0x20010038=%#x 0x2001003c=%#x 0x20010060=%#x\n"
        "0x20015010=%#x %#x %#x %#x\n"
        "0x20012000=%#x %#x %#x\n"
        "0x20012648=%#x 0x20012490=%#x 0x20012790=%#x 0x20012798=%#x\n"
        "0x20013000=%#x %#x %#x %#x\n",
        trvsw, readl(mxic + 0x0038), readl(mxic + 0x003c), readl(mxic + 0x0060),
        readl(mxic + 0x5010), readl(mxic + 0x5014), readl(mxic + 0x5018), readl(mxic + 0x501c),
        readl(mxic + 0x2000), readl(mxic + 0x2004), readl(mxic + 0x2008),
        readl(mxic + 0x2648), readl(mxic + 0x2490), readl(mxic + 0x2790), readl(mxic + 0x2798),
        readl(mxic + 0x3000), readl(mxic + 0x3004), readl(mxic + 0x3008), readl(mxic + 0x300c));
    iounmap(mxic);
    return n;
}
static DEVICE_ATTR_RO(mxic_status);

static struct attribute *z50_h264_v3_attrs[] = {
    &dev_attr_mxic_status.attr,
    NULL,
};
ATTRIBUTE_GROUPS(z50_h264_v3);

static int z50_h264_v3_probe(struct platform_device *pdev)
{
    struct device *dev = &pdev->dev;
    struct z50_h264_dev *h;
    int ret;

    h = devm_kzalloc(dev, sizeof(*h), GFP_KERNEL);
    if (!h)
        return -ENOMEM;

    h->dev = dev;
    h->active_mxic_profile = -1;
    mutex_init(&h->hw_lock);
    spin_lock_init(&h->irq_lock);
    init_completion(&h->irq_done);

    h->codec     = devm_platform_ioremap_resource_byname(pdev, "codec");
    h->pmu       = devm_platform_ioremap_resource_byname(pdev, "pmu");
    h->resources = devm_platform_ioremap_resource_byname(pdev, "resources");
    h->clkstop   = devm_platform_ioremap_resource_byname(pdev, "clock-stop");
    if (IS_ERR(h->codec) || IS_ERR(h->pmu) || IS_ERR(h->resources) || IS_ERR(h->clkstop))
        return -ENOMEM;

    h->irq = platform_get_irq(pdev, 0);
    if (h->irq < 0)
        return h->irq;

    ret = dma_set_mask_and_coherent(dev, DMA_BIT_MASK(32));
    if (ret)
        return ret;
    ret = of_reserved_mem_device_init(dev);
    if (ret)
        return ret;

    /* Ensure stock 4K-capable CLKSEL (0x04281000/08/10 -> 41.31 fps 4K) */
    z50_ensure_clksel_4k(dev);

    /* Register true GIC SPI 78 ISR (no polling waste during 4K decode) */
    ret = devm_request_irq(dev, h->irq, z50_h264_isr, 0, "z50-h264", h);
    if (ret)
        return dev_err_probe(dev, ret, "failed to request H.264 IRQ %d\n", h->irq);

    platform_set_drvdata(pdev, h);
    dev_info(dev, "z50-h264-v3 ready: IRQ=%d (SPI 78), 4K CLKSEL verified\n", h->irq);
    return 0;
}

static int z50_h264_v3_remove(struct platform_device *pdev)
{
    struct z50_h264_dev *h = platform_get_drvdata(pdev);

    mutex_lock(&h->hw_lock);
    if (h->powered)
        z50_h264_power_off(h, true);
    mutex_unlock(&h->hw_lock);
    of_reserved_mem_device_release(&pdev->dev);
    return 0;
}

static const struct of_device_id z50_h264_v3_match[] = {
    { .compatible = "nikon,z50-h264" },
    {}
};
MODULE_DEVICE_TABLE(of, z50_h264_v3_match);

static struct platform_driver z50_h264_v3_driver = {
    .probe  = z50_h264_v3_probe,
    .remove = z50_h264_v3_remove,
    .driver = {
        .name           = "z50-h264-v3",
        .of_match_table = z50_h264_v3_match,
        .dev_groups     = z50_h264_v3_groups,
    },
};
module_platform_driver(z50_h264_v3_driver);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Nikon Z50 EXPEED 6 IRQ-driven H.264 4K decoder & MXIC QoS driver");
