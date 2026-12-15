/* Host model of z50_pcm_core.h against a simulated HDMAC1 + IF0 (16-word FIFO, 2-channel
 * DMA request alternation every AUDMOSAMPLE words). One tick = one IF0 word at 16 kHz.
 * The writer models the speaker helper: one packet per game frame (20 ms), blocking write.
 * Checks: order (no repeat, no stale sound), no FIFO underflow in steady state, bounded
 * latency, recovery after a stall, and the wakeup/IRQ rates.  gcc -O2 test_ring.c */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint32_t u32;
#include "z50_pcm_core.h"

#define TICK_US 62.5
#define MAXT (16000 * 40)

static u32 hd[0x30 / 4], ifr[0x50 / 4], left[2], ringmem[ZP_RING];
static u32 fifo[16], nf, served, irq_pending[2], irq_on, irq_lat, irq_due[2];
static u32 *wtick; /* tick at which each sequence value was written */

static u32 rd(void *c, int b, u32 o) { (void)c; return b == ZP_HDMAC ? hd[o / 4] : ifr[o / 4]; }
static void wr(void *c, int b, u32 o, u32 v)
{
	(void)c;
	if (b == ZP_IF0) { ifr[o / 4] = v; return; }
	if (o >= 0x10 && (o & 0xf) == ZP_DMACA && (v & ZP_EB) && !(hd[o / 4] & ZP_EB))
		left[(o - 0x10) / 0x10] = (v & 0xffff) + 1; /* channel enabled: load count */
	hd[o / 4] = v;
}

struct run {
	const char *name;
	int irq, latency, stall_at, stall_ms, rate_ppm, seconds;
	/* results */
	u32 out_words, underflow_steady, underflow_total, zeros_steady, order_errors, max_lat_ticks;
	u32 completions, writer_wakes, timer_calls, underruns, dropped;
};

static void dma_fill(void)
{
	while (nf < 16 && (ifr[ZP_AUST / 4] & ZP_EDMOE)) {
		u32 req = ((served / ifr[ZP_AUDMOSAMPLE / 4]) & 1) ? ZP_REQ1 : ZP_REQ0, ch;
		for (ch = 0; ch < 2; ch++)
			if (((hd[(ZP_CH(ch) + ZP_DMACA) / 4] >> 24) & 31) == req)
				break;
		if (ch == 2)
			return;
		u32 *a = &hd[(ZP_CH(ch) + ZP_DMACA) / 4], *b = &hd[(ZP_CH(ch) + ZP_DMACB) / 4];
		u32 *sa = &hd[(ZP_CH(ch) + ZP_DMACSA) / 4];
		if (!(*a & ZP_EB) || (*b & ZP_SS) || hd[(ZP_CH(ch) + ZP_DMACDA) / 4] != ZP_IF0_FIFO)
			return; /* request line not served: the FIFO drains */
		fifo[nf++] = ringmem[(*sa - 0x80000000u) / 4];
		*sa += 4;
		served++;
		if (!--left[ch]) {
			*a &= ~ZP_EB;
			*b |= 5u << 16;
			if (*b & ZP_CI)
				irq_pending[ch] = 1;
		}
	}
}

static int simulate(struct run *r)
{
	struct zp z = { .io = { 0, rd, wr }, .ring = ringmem, .bus = 0x80000000u, .limit = 6 * ZP_P };
	z.irq = r->irq;
	u32 T = (u32)r->seconds * 16000, seq = 1, pending = 0, last = 0;
	double frame_ticks = 320.0 * (1.0 - r->rate_ppm / 1e6), next_frame = 0;
	u32 stall_from = (u32)(r->stall_at * 16000), stall_to = stall_from + (u32)(r->stall_ms * 16);
	u32 steady_from = 3200; /* 200 ms warm-up */

	memset(hd, 0, sizeof hd); memset(ifr, 0, sizeof ifr); memset(irq_pending, 0, sizeof irq_pending);
	nf = served = 0;
	ifr[ZP_AUCR / 4] = ZP_AUCR_PIO; /* helper left IF0 in its checked PIO state */
	ifr[ZP_AUST / 4] = 0xc2000000u;
	if (zp_start(&z)) { puts("start refused"); return 1; }
	irq_on = r->irq; irq_lat = (u32)r->latency;
	for (u32 t = 0; t < T; t++) {
		/* IF0 shifts one word out per tick */
		u32 w = 0;
		if (nf) { w = fifo[0]; memmove(fifo, fifo + 1, --nf * 4); }
		else { r->underflow_total++; if (t >= steady_from && (t < stall_from || t > stall_to + 16000)) r->underflow_steady++; }
		if (w) {
			if (w <= last) r->order_errors++;
			last = w;
			if (t - wtick[w] > r->max_lat_ticks) r->max_lat_ticks = t - wtick[w];
		} else if (t >= steady_from && (t < stall_from || t > stall_to + 16000)) r->zeros_steady++;
		r->out_words++;
		dma_fill();
		/* completion IRQs after a latency, and the 4 ms timer */
		for (int c = 0; c < 2; c++)
			if (irq_pending[c] && irq_on) {
				if (!irq_due[c]) irq_due[c] = t + 1 + (irq_lat ? (u32)rand() % irq_lat : 0);
				if (t >= irq_due[c]) { irq_pending[c] = irq_due[c] = 0; zp_service(&z); }
			}
		if (t % 64 == 0) { r->timer_calls++; zp_service(&z); }
		dma_fill();
		/* writer: one 20 ms packet per frame; blocked remainder retried on any wakeup */
		if (t >= next_frame) {
			next_frame += frame_ticks;
			if (t < stall_from || t >= stall_to) pending += 320;
			r->writer_wakes++;
		}
		while (pending) {
			u32 buf[64], n = pending < 64 ? pending : 64;
			for (u32 i = 0; i < n; i++) buf[i] = seq + i;
			u32 got = zp_put(&z, buf, n);
			for (u32 i = 0; i < got; i++) wtick[seq + i] = t;
			seq += got; pending -= got;
			if (got < n) break; /* ring full: the helper sleeps in write() */
		}
	}
	r->completions = z.completions; r->underruns = z.underruns; r->dropped = z.dropped;
	zp_stop(&z);
	if (hd[(ZP_CH(0) + ZP_DMACA) / 4] & ZP_EB || hd[(ZP_CH(1) + ZP_DMACA) / 4] & ZP_EB || ifr[ZP_AUST / 4] & ZP_EDMOE)
		return 1;
	return 0;
}

int main(void)
{
	struct run runs[] = {
		{ "irq, 1 ms latency", 1, 16, 0, 0, 0, 20 },
		{ "irq, 3 ms latency jitter", 1, 48, 0, 0, 0, 20 },
		{ "timer only (wrong IRQ)", 0, 0, 0, 0, 0, 20 },
		{ "game stall 300 ms", 1, 16, 8, 300, 0, 20 },
		{ "producer 1% fast", 1, 16, 0, 0, 10000, 20 },
		{ "producer 1% slow", 1, 16, 0, 0, -10000, 20 },
	};
	int fail = 0;
	{
		struct zp z = { .io = { 0, rd, wr }, .ring = ringmem, .bus = 0x80000000u, .limit = 6 * ZP_P };
		ifr[ZP_AUCR/4] = ZP_AUCR_PIO;
		ifr[ZP_AUST/4] = 0xc2000000u;
		hd[ZP_CH(0)/4] = ZP_EB;
		if (zp_start(&z) != -4 || ifr[ZP_AUDMA2CTL/4]) return 11;
		hd[ZP_CH(0)/4] = 0;
		for (unsigned ss=1; ss<=4; ss++) {
			if (zp_start(&z)) return 12;
			hd[(ZP_CH(0)+ZP_DMACB)/4] |= ss << 16;
			if (zp_service(&z) || z.fault != (16u | ss) || z.done) return 13;
			zp_stop(&z);
			if (ifr[ZP_AUST/4] != 0xc2000000u || (hd[ZP_CH(1)/4]&ZP_EB)) return 14;
		}
		puts("DMA busy + 4 error statuses + restart PASS");
	}

	wtick = calloc(MAXT * 2, sizeof(u32));
	for (unsigned i = 0; i < sizeof runs / sizeof runs[0]; i++) {
		struct run *r = &runs[i];
		int bad = simulate(r);
		double s = r->seconds;
		/* expectations: steady state clean, order kept, latency within limit + 2 slots */
		int ok = !bad && !r->order_errors && r->max_lat_ticks <= 8 * ZP_P;
		if (r->rate_ppm >= 0 && !r->stall_ms) ok = ok && !r->underflow_steady && !r->zeros_steady;
		if (r->stall_ms) ok = ok && !r->underflow_steady;
		fail |= !ok;
		printf("%-26s %s  completions/s=%.1f writer_wakes/s=%.1f timer/s=%.1f underflow=%u(steady %u) "
		       "zeros_steady=%u slot_underruns=%u dropped=%u max_latency=%.1f ms order_err=%u\n",
		       r->name, ok ? "PASS" : "FAIL", r->completions / s, r->writer_wakes / s, r->timer_calls / s,
		       r->underflow_total, r->underflow_steady, r->zeros_steady, r->underruns, r->dropped,
		       r->max_lat_ticks * TICK_US / 1000, r->order_errors);
	}
	puts(fail ? "Z50-PCM-RING-FAIL" : "Z50-PCM-RING-PASS");
	return fail;
}
