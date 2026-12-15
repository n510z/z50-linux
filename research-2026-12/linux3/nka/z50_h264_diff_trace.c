/* Nikon Z50 C2.60 100% READ-ONLY 4K Playback Codec + MXIC + Clock Diff Observer (HC13 v2).
 *
 * Strictly read-only on all MMIO:
 *   - NEVER writes any hardware register.
 *   - capture_sys() already verified safe on stock Z50 (ran before start notice!).
 *   - capture_codec() reads ONLY exact C2.60-verified register offsets inside 0x24070000
 *     (zero unmapped holes, zero FIFO/IRQ-ACK reads).
 *   - Shows "4K OK - EXIT PLAY" right after capturing the active 4K snapshot, and saves
 *     A:\HC1300.BIN either 2s after exiting playback (PD1 off) OR after 45s timeout.
 */
#include "z50.h"
#include "z50_text.h"

#define WORD(a) (*(volatile const uint32_t *)(uintptr_t)(a))
#define TABLE       0xc1d44788u
#define ACTIVE_KEY  0x119e1d60u
#define MAX_FRAMES  32u
#define MAGIC_HC13  0x33314348u /* "HC13" */
#define NUM_CODEC_REGS 61u

struct sys_snap {
    uint32_t valid;
    uint32_t ms;
    uint32_t clk_04280000[36]; /* 0x04280000..0x0428008c */
    uint32_t res_04281000[28]; /* 0x04281000..0x0428106c */
    uint32_t pll_04264000[24]; /* 0x04264000..0x0426405c */
    uint32_t status_0426a000;  /* 0x0426a000 */
    uint32_t pmu_04287000[12]; /* 0x04287000..0x0428702c */
    uint32_t mxic_0000[26];    /* 0x20010000..0x20010064 */
    uint32_t mxic_0100[8];     /* 0x20010100..0x2001011c */
    uint32_t mxic_2000[10];    /* 0x20012000..0x20012024 */
    uint32_t mxic_2490[6];     /* 0x20012490..0x200124a4 */
    uint32_t mxic_2648[2];     /* 0x20012648..0x2001264c */
    uint32_t mxic_2790[4];     /* 0x20012790..0x2001279c */
    uint32_t mxic_3000[24];    /* 0x20013000..0x2001305c */
    uint32_t mxic_30bc[8];     /* 0x200130bc..0x200130dc */
    uint32_t mxic_5000[16];    /* 0x20015000..0x2001503c */
    uint32_t mxic_6a00[8];     /* 0x20016a00..0x20016a1c */
};

/* Exact C2.60-verified H.264 offsets (from 102bf530, 102bf7d0, 104d5ffc, 104ed604) */
static const uint16_t CODEC_OFFS[NUM_CODEC_REGS] = {
    0x400, 0x404, 0x438, 0x43c, 0x440, 0x454, 0x464,
    0x490, 0x494, 0x498, 0x49c, 0x4a0, 0x4a4, 0x4b8,
    0x4d4, 0x4f0, 0x4fc,
    0xa40, 0xa44, 0xa48, 0xa4c, 0xa50, 0xa54, 0xa58, 0xa5c,
    0xa60, 0xa64, 0xa68, 0xa6c, 0xa70, 0xa74, 0xa78, 0xa7c,
    0xc00, 0xc20, 0xc24,
    0xc40, 0xc44, 0xc48, 0xc4c, 0xc50, 0xc54, 0xc58, 0xc5c,
    0xc60, 0xc64, 0xc68, 0xc6c, 0xc70, 0xc74, 0xc78, 0xc7c,
    0xce0,
    0xd00, 0xd08, 0xd1c, 0xddc,
    0xf14, 0xf18, 0xf1c, 0x000
};

struct codec_snap {
    uint32_t valid;
    uint32_t ms;
    uint32_t count;
    uint32_t vals[NUM_CODEC_REGS];
};

struct frame_mark {
    uint32_t ms;
    uint32_t sz;
    uint32_t y_addr;
    uint32_t c_addr;
    uint32_t pix0;
    uint32_t domain_status;
    uint32_t clk80;
};

struct hc13_report {
    uint32_t magic;
    uint32_t version;
    uint32_t total_bytes;
    uint32_t frame_count;
    uint32_t done;
    uint32_t diag_flags; /* bit0=seen_pd1, bit1=seen_slot, bit2=seen_frame, bit3=captured_codec */
    struct sys_snap idle;
    struct sys_snap active;
    struct codec_snap codec;
    struct frame_mark frames[MAX_FRAMES];
};

static uint32_t lookup(uint32_t key)
{
    for (unsigned i = 0; i < 16; ++i)
        if (WORD(TABLE + 8u * i) == key)
            return WORD(TABLE + 8u * i + 4u);
    return 0;
}

static int stock_ram(uint32_t p, unsigned n)
{
    return !(p & 3u) && p >= 0xc0000000u && p <= 0xc2800000u - n;
}

static void read_block(uint32_t *dst, uint32_t addr, unsigned count)
{
    for (unsigned i = 0; i < count; ++i)
        dst[i] = WORD(addr + 4u * i);
}

static void capture_sys(struct sys_snap *s)
{
    s->ms = z50_ms();
    read_block(s->clk_04280000, 0x04280000u, 36);
    read_block(s->res_04281000, 0x04281000u, 28);
    read_block(s->pll_04264000, 0x04264000u, 24);
    s->status_0426a000 = WORD(0x0426a000u);
    read_block(s->pmu_04287000, 0x04287000u, 12);

    read_block(s->mxic_0000, 0x20010000u, 26);
    read_block(s->mxic_0100, 0x20010100u, 8);
    read_block(s->mxic_2000, 0x20012000u, 10);
    read_block(s->mxic_2490, 0x20012490u, 6);
    read_block(s->mxic_2648, 0x20012648u, 2);
    read_block(s->mxic_2790, 0x20012790u, 4);
    read_block(s->mxic_3000, 0x20013000u, 24);
    read_block(s->mxic_30bc, 0x200130bcu, 8);
    read_block(s->mxic_5000, 0x20015000u, 16);
    read_block(s->mxic_6a00, 0x20016a00u, 8);
    s->valid = 1;
}

static int capture_codec(struct codec_snap *c, uint32_t ctx, unsigned slot_idx, uint32_t client)
{
    uint32_t link = ctx + 12u + 8u * slot_idx;
    if (lookup(ACTIVE_KEY) != ctx || WORD(link) != client ||
        (WORD(ctx + 8u + 8u * slot_idx) & 255u) != 1u ||
        !(WORD(0x0428700cu) & 2u))
        return 0;

    c->ms = z50_ms();
    c->count = NUM_CODEC_REGS - 1u; /* skip trailing 0x000 sentinel */
    for (unsigned j = 0; j < c->count; ++j)
        c->vals[j] = WORD(0x24070000u + (uint32_t)CODEC_OFFS[j]);

    if (lookup(ACTIVE_KEY) == ctx && WORD(link) == client &&
        (WORD(ctx + 8u + 8u * slot_idx) & 255u) == 1u &&
        (WORD(0x0428700cu) & 2u)) {
        c->valid = 1;
        return 1;
    }
    return 0;
}

static void notice(const app_api_t *api, const char *message, const char *path, uint32_t ms)
{
    z50_osd_save_t saved = {0};
    if (!z50_osd(api, &saved.s) || saved.s.w != 720 || saved.s.h != 480)
        return;
    z50_osd_save(api, &saved);
    if (!saved.copy)
        return;
    uint32_t bg = z50_yuv_pair(22, 30, 41), fg = z50_yuv_pair(240, 242, 244);
    for (unsigned y = 4 * TEXT_CELL_H; y < 9 * TEXT_CELL_H; ++y) {
        if (y / TEXT_CELL_H != 4 && y / TEXT_CELL_H != 8)
            continue;
        uint8_t *alpha = saved.s.alpha + y * saved.s.alpha_stride;
        for (unsigned x = TEXT_CELL_W; x < saved.s.w; ++x)
            alpha[x] = 255;
    }
    text_line(&saved.s, 1, 4, message, 30, fg, bg);
    text_line(&saved.s, 1, 8, path, 30, fg, bg);
    z50_osd_flush(api, &saved.s);
    api->tk_dly_tsk(ms);
    z50_osd_restore(api, &saved);
}

int32_t h264_diff_main(const app_api_t *api, uint32_t argc, const char *arg)
{
    (void)argc; (void)arg;
    if (!api || api->version < NKA_API_VERSION)
        return -1;
    if (WORD(0x102bedb8u) != 0x46024b16u || WORD(0x1062b234u) != ACTIVE_KEY)
        return -2;

    struct hc13_report *rep = api->malloc(sizeof(*rep), 0);
    if (!rep) {
        notice(api, "NO TRACE MEMORY", "", 1500);
        return -4;
    }
    api->bzero(rep, sizeof(*rep));
    rep->magic = MAGIC_HC13;
    rep->version = 14;
    rep->total_bytes = sizeof(*rep);

    capture_sys(&rep->idle);
    notice(api, "PLAY 4K MOVIE (HC14)", "THEN EXIT PLAYBACK", 1500);

    uint32_t start = z50_ms(), last_busy = start;
    int captured_notice = 0;

    while (!*api->stop_request) {
        uint32_t now = z50_ms();
        uint32_t dom = WORD(0x0428700cu);
        uint32_t clk80 = WORD(0x04280080u);
        uint32_t ctx = lookup(ACTIVE_KEY);
        int busy = (dom & 2u) != 0 || (clk80 & 0x1c0u) != 0x1c0u;
        if (dom & 2u)
            rep->diag_flags |= 1u;

        if (stock_ram(ctx, 0x9cu)) {
            for (unsigned i = 0; i < 2; ++i) {
                uint32_t slot = WORD(ctx + 8u + 8u * i);
                if ((slot & 255u) != 1u)
                    continue;
                busy = 1;
                rep->diag_flags |= 2u;
                uint32_t client = WORD(ctx + 12u + 8u * i);
                uint32_t base = ctx + 0x64u + 12u * i;
                uint32_t sz = WORD(base);
                uint32_t y  = WORD(base + 4u);
                uint32_t c  = WORD(base + 8u);
                if (sz >= 2000000u && y >= 0x8a600000u && y <= 0xbda62200u - sz && !(y & 3u)) {
                    rep->diag_flags |= 4u;
                    if (rep->frame_count < MAX_FRAMES) {
                        struct frame_mark *fm = &rep->frames[rep->frame_count++];
                        fm->ms = now;
                        fm->sz = sz;
                        fm->y_addr = y;
                        fm->c_addr = c;
                        fm->pix0 = WORD(y + 4096u);
                        fm->domain_status = dom;
                        fm->clk80 = clk80;
                    }
                    if (!rep->codec.valid && rep->frame_count >= 2u) {
                        if (capture_codec(&rep->codec, ctx, i, client)) {
                            capture_sys(&rep->active);
                            rep->diag_flags |= 8u;
                            if (!captured_notice) {
                                captured_notice = 1;
                                notice(api, "4K CAPTURED!", "EXIT PLAYBACK NOW", 1000);
                            }
                        }
                    }
                }
            }
        }

        if (busy)
            last_busy = now;

        if (rep->codec.valid && !busy && now - last_busy >= 2000u)
            break;
        if (now - start >= 60000u)
            break;
        api->tk_dly_tsk(200);
    }

    if (*api->stop_request) {
        api->free(rep);
        return 0;
    }

    /* Wait up to 5s for PD1 idle if we timed out, then save whatever was captured */
    for (unsigned w = 0; w < 25 && ((WORD(0x0428700cu) & 2u) != 0); ++w)
        api->tk_dly_tsk(200);

    char path[] = "A:\\HC1300.BIN";
    unsigned i;
    for (i = 0; i < 100; ++i) {
        z50_file_t f;
        path[7] = (char)('0' + i / 10);
        path[8] = (char)('0' + i % 10);
        if (!z50_open_read(api, &f, path))
            break;
        api->file_close(&f);
    }
    rep->done = rep->codec.valid ? 1u : 2u;
    int ok = i < 100 && z50_save(api, path, rep, sizeof(*rep));
    api->free(rep);
    notice(api, ok ? (rep->done == 1u ? "HC14 SAVED OK!" : "HC14 PARTIAL SAVED") : "HC14 SAVE FAIL", path, 1800);
    return ok ? 0 : -5;
}
