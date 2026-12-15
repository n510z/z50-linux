/* SPDX-License-Identifier: GPL-2.0 */
#ifndef Z50_BANKS_H
#define Z50_BANKS_H
/* C2.60 decoder callback 104d5842 -> 104ed6fa -> 10518800.
 * These are raw c28 masks, before the stock bit reversal. */
#define Z50_IN0 ((1U << 9) | (1U << 4))
#define Z50_IN1 ((1U << 10) | (1U << 5))
#define Z50_INPUT_EVENTS (Z50_IN0 | Z50_IN1)
#define Z50_BANK_BYTES (64U << 20)
#define Z50_FEED_MAX (1U << 20)

/* Only the ioctl thread changes these fields, under test_lock. The IRQ
 * handler owns latched_irq and never takes a sleeping lock. */
struct z50_banks {
	unsigned int enabled, failed, eof;
	unsigned int part, offset, released;
};

static inline int z50_bank_event(struct z50_banks *b, unsigned int raw)
{
	unsigned int expected = (b->released & 1) ? Z50_IN1 : Z50_IN0;

	raw &= Z50_INPUT_EVENTS;
	if (!raw)
		return 0;
	/* One callback at a time. Never infer the owner from elapsed time. */
	if (b->failed || !(raw & expected) || (raw & ~expected) ||
	    b->released >= b->part) {
		b->failed = 1;
		return -EPROTO;
	}
	b->released++;
	return 0;
}

static inline int z50_bank_check(const struct z50_banks *b, unsigned int part,
				 unsigned int off, unsigned int len, unsigned int last)
{
	if (!b->enabled || b->failed || b->eof || part != b->part ||
	    off != b->offset || last > 1 || !len || len > Z50_FEED_MAX ||
	    off >= Z50_BANK_BYTES || len > Z50_BANK_BYTES - off ||
	    part >= (1U << 24))
		return -EINVAL;
	if (part >= 2 && b->released <= part - 2)
		return -EAGAIN;
	return 0;
}

static inline void z50_bank_commit(struct z50_banks *b, unsigned int len, unsigned int last)
{
	b->offset += len;
	if (b->offset == Z50_BANK_BYTES || last) {
		b->part++;
		b->offset = 0;
	}
	b->eof = last;
}
#endif
