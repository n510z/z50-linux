/* SPDX-License-Identifier: GPL-2.0 */
/* Z50 PCM output by DMA: HDMAC1 ch0/ch1 ping-pong into AUDIO IF0, the scheme of the
 * Nikon BAudioService (linux3/runs/audio30/hdmac31-model.json): ch0 request 3 and ch1
 * request 4, demand mode, 32-bit words, fixed destination 0x2c080104 (IF0 AUODLR). IF0
 * in 2-channel DMA mode (AUDMA2CTL.DMO2CHEN) switches request line every AUDMOSAMPLE
 * words, so one channel plays while the other is re-armed.
 *
 * Shared by the kernel driver (z50_pcm_dma.c) and the host model (test_ring.c).
 * Register layout: milbeaut-hdmac.c (HDMAC) and MILB _audio_if.h (io_audioif).
 * The ring holds IF0 words: low half = left, high half = right (AUMD.OSTG16 packing,
 * as speaker31.c writes pair|(pair<<16)). */
#ifndef Z50_PCM_CORE_H
#define Z50_PCM_CORE_H

#define ZP_P 256u     /* words per slot: 16 ms at 16 kHz */
#define ZP_NSLOT 16u  /* 256 ms ring, 16 KiB */
#define ZP_RING (ZP_P * ZP_NSLOT)

/* HDMAC1 at 0x2c030000 */
#define ZP_DMACR 0x00u
#define ZP_DE (1u << 31)
#define ZP_CH(c) (0x10u + 0x10u * (u32)(c))
#define ZP_DMACA 0x0u
#define ZP_DMACB 0x4u
#define ZP_DMACSA 0x8u
#define ZP_DMACDA 0xcu
#define ZP_EB (1u << 31)
#define ZP_IS(n) ((u32)(n) << 24)
#define ZP_MS_DEMAND (2u << 28)
#define ZP_TW_WORD (2u << 26)
#define ZP_FD (1u << 24)
#define ZP_RELOAD (7u << 21) /* RC RS RD: Nikon writes 0x29f80000 */
#define ZP_EI (1u << 20)
#define ZP_CI (1u << 19)
#define ZP_SS (7u << 16)
#define ZP_REQ0 3u
#define ZP_REQ1 4u
#define ZP_IF0_FIFO 0x2c080104u /* destination, IF0 AUODLR */

/* AUDIO IF ch0 at 0x2c080100 */
#define ZP_AUCR 0x08u
#define ZP_AUST 0x10u
#define ZP_AUDMA2CTL 0x40u
#define ZP_AUDMOSAMPLE 0x48u
#define ZP_AUOEF (1u << 13)
#define ZP_EDMOE (1u << 29)
#define ZP_DMO2CHEN (1u << 8)
/* speaker31.c ready31(): IF0 configured, output enabled, no DMA yet */
#define ZP_AUCR_MASK 0xffffa003u
#define ZP_AUCR_PIO 0x45002000u

enum { ZP_HDMAC, ZP_IF0 };
struct zp_io {
	void *ctx;
	u32 (*rd)(void *ctx, int blk, u32 off);
	void (*wr)(void *ctx, int blk, u32 off, u32 v);
};

struct zp {
	struct zp_io io;
	u32 *ring;	/* CPU view, uncached (dma_alloc_coherent) */
	u32 bus;	/* DMA address of ring[0] */
	u32 done;	/* slots fully played */
	u32 wr;		/* words accepted from the writer (monotonic) */
	u32 limit;	/* max words ahead of the hardware position */
	u32 reload, irq, fault;
	u32 completions, underruns, dropped, idle_polls;
	int running;
};

static inline u32 zp_rd(struct zp *z, int b, u32 o) { return z->io.rd(z->io.ctx, b, o); }
static inline void zp_wr(struct zp *z, int b, u32 o, u32 v) { z->io.wr(z->io.ctx, b, o, v); }
static inline u32 zp_slot_bus(struct zp *z, u32 slot) { return z->bus + (slot % ZP_NSLOT) * ZP_P * 4u; }

/* Arm channel ch (0 or 1) with ring slot `slot`, in the order of the Nikon trace
 * (PCs 10069ad8 .. 10069ba6): A without EB, B without EI/CI, SA, DA, B, A|EB. */
static void zp_arm(struct zp *z, u32 ch, u32 slot)
{
	u32 c = ZP_CH(ch);
	u32 a = ZP_IS(ch ? ZP_REQ1 : ZP_REQ0) | (ZP_P - 1u);
	u32 b = ZP_MS_DEMAND | ZP_TW_WORD | ZP_FD | (z->reload ? ZP_RELOAD : 0u);

	zp_wr(z, ZP_HDMAC, c + ZP_DMACA, a);
	zp_wr(z, ZP_HDMAC, c + ZP_DMACB, b);
	zp_wr(z, ZP_HDMAC, c + ZP_DMACSA, zp_slot_bus(z, slot));
	zp_wr(z, ZP_HDMAC, c + ZP_DMACDA, ZP_IF0_FIFO);
	zp_wr(z, ZP_HDMAC, c + ZP_DMACB, b | (z->irq ? ZP_EI | ZP_CI : 0u));
#ifdef __KERNEL__
	dma_wmb();
#endif
	zp_wr(z, ZP_HDMAC, c + ZP_DMACA, a | ZP_EB);
}

static int zp_busy(struct zp *z, u32 ch)
{
	u32 c = ZP_CH(ch);
	return (zp_rd(z, ZP_HDMAC, c + ZP_DMACA) & ZP_EB) && !(zp_rd(z, ZP_HDMAC, c + ZP_DMACB) & ZP_SS);
}

/* 0 = started. Refuses (and touches nothing) unless the helper left IF0 in its
 * checked PIO state and both channels are free. */
static int zp_start(struct zp *z)
{
	u32 i;

	if (z->running)
		return -1;
	if ((zp_rd(z, ZP_IF0, ZP_AUCR) & ZP_AUCR_MASK) != ZP_AUCR_PIO)
		return -2;
	if ((zp_rd(z, ZP_IF0, ZP_AUST) & 0xe0000000u) != 0xc0000000u ||
	    zp_rd(z, ZP_IF0, ZP_AUDMA2CTL) || zp_rd(z, ZP_IF0, ZP_AUDMOSAMPLE))
		return -3;
	for (i = 0; i < 2; i++)
		if (zp_rd(z, ZP_HDMAC, ZP_CH(i) + ZP_DMACA) & ZP_EB)
			return -4;
	for (i = 0; i < ZP_RING; i++)
		z->ring[i] = 0;
	z->done = z->fault = 0;
	z->wr = 2u * ZP_P; /* slots 0 and 1 start as silence */
	z->completions = z->underruns = z->dropped = z->idle_polls = 0;
	if (!(zp_rd(z, ZP_HDMAC, ZP_DMACR) & ZP_DE))
		zp_wr(z, ZP_HDMAC, ZP_DMACR, zp_rd(z, ZP_HDMAC, ZP_DMACR) | ZP_DE);
	zp_wr(z, ZP_IF0, ZP_AUDMOSAMPLE, ZP_P);
	zp_wr(z, ZP_IF0, ZP_AUDMA2CTL, ZP_DMO2CHEN);
	zp_arm(z, 0, 0);
	zp_arm(z, 1, 1);
	zp_wr(z, ZP_IF0, ZP_AUST, zp_rd(z, ZP_IF0, ZP_AUST) | ZP_EDMOE);
	z->running = 1;
	return 0;
}

/* Hardware position in words, from the live source address of the playing slot. */
static u32 zp_hw(struct zp *z)
{
	u32 base = zp_slot_bus(z, z->done);
	u32 sa = zp_rd(z, ZP_HDMAC, ZP_CH(z->done & 1u) + ZP_DMACSA);
	u32 off = (sa >= base && sa <= base + ZP_P * 4u) ? (sa - base) / 4u : 0u;
	return z->done * ZP_P + (off < ZP_P ? off : ZP_P);
}

/* IRQ, timer or both. Returns the number of slots retired. Slot `done` always
 * plays on channel done&1; the next slot is armed on the other one. */
static u32 zp_service(struct zp *z)
{
	u32 n = 0;

	while (z->running && n < 2) {
		u32 ch = z->done & 1u, c = ZP_CH(ch), b, i, *p;

		if (zp_busy(z, ch))
			break;
		b = zp_rd(z, ZP_HDMAC, c + ZP_DMACB);
		/* dd_hdmac1.h: only SS=5 is normal. Do not replay a failed DMA. */
		if ((b & ZP_SS) != (5u << 16)) {
			z->fault = 0x10u | ((b & ZP_SS) >> 16);
			break;
		}
		zp_wr(z, ZP_HDMAC, c + ZP_DMACB, b & ~ZP_SS);		/* ack */
		zp_wr(z, ZP_HDMAC, c + ZP_DMACB, b & ~(ZP_SS | ZP_EI | ZP_CI));
		p = z->ring + (z->done % ZP_NSLOT) * ZP_P;		/* played: silence it */
		for (i = 0; i < ZP_P; i++)
			p[i] = 0;
		z->done++;
		z->completions++;
		zp_arm(z, ch, z->done + 1u);
		/* Slots done and done+1 now belong to the DMA. A late writer skips ahead
		 * instead of queueing stale sound behind the game. */
		if (z->wr < (z->done + 2u) * ZP_P) {
			z->underruns++;
			z->dropped += (z->done + 2u) * ZP_P - z->wr;
			z->wr = (z->done + 2u) * ZP_P;
		}
		n++;
	}
	if (!n)
		z->idle_polls++;
	return n;
}

/* Words the writer may add now. */
static u32 zp_space(struct zp *z)
{
	u32 hw = zp_hw(z), end = (z->done + ZP_NSLOT) * ZP_P, ahead = z->wr - hw;
	u32 room = end - z->wr, lim = ahead < z->limit ? z->limit - ahead : 0u;

	return room < lim ? room : lim;
}

/* Copy up to n words from a kernel buffer. Caller holds the lock. */
static u32 zp_put(struct zp *z, const u32 *src, u32 n)
{
	u32 i, k = zp_space(z);

	if (n > k)
		n = k;
	for (i = 0; i < n; i++)
		z->ring[(z->wr + i) % ZP_RING] = src[i];
	z->wr += n;
#ifdef __KERNEL__
	dma_wmb();
#endif
	return n;
}

static void zp_stop(struct zp *z)
{
	u32 i, j;

	if (!z->running)
		return;
	zp_wr(z, ZP_IF0, ZP_AUST, zp_rd(z, ZP_IF0, ZP_AUST) & ~ZP_EDMOE);
	for (i = 0; i < 2; i++) {
		u32 c = ZP_CH(i);
		zp_wr(z, ZP_HDMAC, c + ZP_DMACA, zp_rd(z, ZP_HDMAC, c + ZP_DMACA) & ~ZP_EB);
		for (j = 0; j < 1000 && (zp_rd(z, ZP_HDMAC, c + ZP_DMACA) & ZP_EB); j++)
			;
		if (j == 1000)
			z->fault = 0x80u;
		else
			zp_wr(z, ZP_HDMAC, c + ZP_DMACB, 0);
	}
	zp_wr(z, ZP_IF0, ZP_AUDMA2CTL, 0);
	zp_wr(z, ZP_IF0, ZP_AUDMOSAMPLE, 0);
	z->running = 0;
}
#endif
