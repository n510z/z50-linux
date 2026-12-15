/* Nikon Z50 C2.60 stock movie playback: IIP job snapshot ("PIS1"), passive.
 *
 * The stock 4K movie view resizes every decoded frame (NV12 3840x2160) into one of 7 display
 * buffers (720x400 NV12) with an IIP unit graph built by FUN_1046437a (services/ui):
 *   job parameters 0xc1f67ac0 (0x38 bytes: in w,h,Y,C / out0 Y,C,w,h / out1 ...),
 *   graph + unit packets 0xc1f591e0..0xc1f59a90 (nodes 0xc1f592d8.., resize tables 0xc1f59a08..),
 *   type-0x11 unit table 0xc18168c0.., movie size 0xc1f6a89c, pool 10/11 lists 0xc1f76880..,
 *   graph message queue 0xc1d85a58.
 * This app copies these RAM regions (NO IIP / GEVG MMIO; only LCH registers, as in PMT3 v3,
 * which were read safely) whenever the job output address changes (a new frame), so the exact
 * packets the stock feeds the IIP can be replayed from Linux.
 * File: A:\PISnn.BIN = header + snapshots; saved every 10 s (status 0) and at the end. */
#include "z50.h"
#include "z50_text.h"

#define WORD(a) (*(volatile const uint32_t *)(uintptr_t)(a))
#define MAGIC_PIS1 0x31534950u /* "PIS1" */
#define DURATION_MS 60000u
#define MAX_SNAP 40u
#define BURST 8u
#define SPACING_MS 500u

struct region { uint32_t addr, bytes; };
static const struct region k_regions[] = {
    {0xc1f591e0u, 0x8b0u}, /* graph descriptor, links, unit packets, resize tables, T_MSG, evf */
    {0xc1f67ac0u, 0x040u}, /* job parameters */
    {0xc18168c0u, 0x140u}, /* callback + type-0x11 unit table */
    {0xc1f6a890u, 0x020u}, /* movie width/height */
    {0xc1f76880u, 0x0a0u}, /* pool 10 / pool 11 buffer lists */
    {0xc1d85a40u, 0x100u}, /* graph message queue */
};
#define NREG (sizeof(k_regions) / sizeof(k_regions[0]))

struct pis_header {
    uint32_t magic, version, snaps, nregions, snap_bytes, start_ms, end_ms, status;
    uint32_t polls, changes, max_gap_ms, reserved;
    struct region regions[NREG];
};

/* snapshot: t_ms, job out addr, LCH LYSA0, LCH LISIZE, LCH LIDT0, LCH LCSA0, LRSZ1|LRSZ2<<16, 0,
 * then the regions back to back. */
#define SNAP_HEAD 32u

#define LCH(o) WORD(0x20144000u + (o))

static uint32_t region_bytes(void)
{
    uint32_t n = 0;
    for (uint32_t i = 0; i < NREG; ++i)
        n += k_regions[i].bytes;
    return n;
}

static void take(uint8_t *dst, uint32_t t, uint32_t out)
{
    uint32_t *w = (uint32_t *)dst;
    w[0] = t;
    w[1] = out;
    w[2] = LCH(0x210u);
    w[3] = LCH(0x204u);
    w[4] = LCH(0x200u);
    w[5] = LCH(0x220u);
    w[6] = (LCH(0x404u) & 0xffffu) | (LCH(0x408u) << 16);
    w[7] = 0;
    w += SNAP_HEAD / 4u;
    for (uint32_t i = 0; i < NREG; ++i)
        for (uint32_t o = 0; o < k_regions[i].bytes; o += 4u)
            *w++ = WORD(k_regions[i].addr + o);
}

static void notice(const app_api_t *api, const char *l1, const char *l2, uint32_t ms)
{
    z50_osd_save_t saved = {0};
    if (!z50_osd(api, &saved.s) || saved.s.w != 720 || saved.s.h != 480)
        return;
    z50_osd_save(api, &saved);
    if (!saved.copy)
        return;
    for (unsigned line = 4; line <= 5; ++line) {
        for (unsigned y = line * TEXT_CELL_H; y < (line + 1) * TEXT_CELL_H; ++y)
            for (unsigned x = TEXT_CELL_W; x < saved.s.w; ++x)
                saved.s.alpha[y * saved.s.alpha_stride + x] = 255;
        text_line(&saved.s, 1, line, line == 4 ? l1 : l2, 29,
                  z50_yuv_pair(245, 245, 245), z50_yuv_pair(24, 34, 48));
    }
    z50_osd_flush(api, &saved.s);
    api->tk_dly_tsk(ms);
    z50_osd_restore(api, &saved);
}

static int exists(const app_api_t *api, const char *path)
{
    z50_file_t f;
    if (!z50_open_read(api, &f, path))
        return 0;
    api->file_close(&f);
    return 1;
}

int32_t iip_snap_main(const app_api_t *api, uint32_t argc, const char *arg)
{
    (void)argc; (void)arg;
    if (!api || api->version < NKA_API_VERSION)
        return -1;
    /* same C2.60 fingerprint as the proven passive observer */
    if (WORD(0x10526f10u) != 0x4ca2b570u || WORD(0x10526c78u) != 0x4604460du ||
        WORD(0x101d9654u) != 0xc1806d14u)
        return -2;

    char path[] = "A:\\PIS00.BIN";
    unsigned id;
    for (id = 0; id < 100; ++id) {
        path[6] = (char)('0' + id / 10);
        path[7] = (char)('0' + id % 10);
        if (!exists(api, path))
            break;
    }
    if (id == 100)
        return -3;

    uint32_t snap_bytes = SNAP_HEAD + region_bytes();
    uint32_t bytes = sizeof(struct pis_header) + MAX_SNAP * snap_bytes;
    uint8_t *buf = api->malloc(bytes, 0);
    if (!buf) {
        notice(api, "IIP SNAP NO MEMORY", "", 8000);
        return -4;
    }
    api->bzero(buf, bytes);
    struct pis_header *h = (struct pis_header *)buf;
    uint8_t *snaps = buf + sizeof(struct pis_header);
    h->magic = MAGIC_PIS1;
    h->version = 1;
    h->nregions = NREG;
    h->snap_bytes = snap_bytes;
    for (uint32_t i = 0; i < NREG; ++i)
        h->regions[i] = k_regions[i];
    h->start_ms = z50_ms();
    if (!z50_save(api, path, h, sizeof(*h))) {
        api->free(buf);
        notice(api, "IIP SNAP SD WRITE FAILED", path, 8000);
        return -5;
    }
    notice(api, "IIP SNAP 60S: EXIT", "PLAY A 4K MOVIE NOW", 6000);

    /* snapshot 0: state before playback (idle graph) */
    take(snaps, 0, WORD(0xc1f67ad0u));
    h->snaps = 1;

    uint32_t begin = z50_ms(), last = begin, saved_at = begin, saved_n = 1, last_snap = 0;
    uint32_t prev_out = WORD(0xc1f67ad0u);
    int told = 0;
    while (!*api->stop_request) {
        uint32_t now = z50_ms();
        if (now - last > h->max_gap_ms)
            h->max_gap_ms = now - last;
        last = now;
        h->polls++;
        uint32_t out = WORD(0xc1f67ad0u);
        if (out != prev_out) {
            prev_out = out;
            h->changes++;
            if (out && h->snaps < MAX_SNAP &&
                (h->snaps <= BURST || now - last_snap >= SPACING_MS)) {
                take(snaps + h->snaps * snap_bytes, now - h->start_ms, out);
                h->snaps++;
                last_snap = now;
            }
        }
        if (!told && h->snaps >= BURST + 1u) {
            told = 1;
            notice(api, "IIP FRAMES CAUGHT", "KEEP PLAYING", 3000);
        }
        if (now - begin >= DURATION_MS || h->snaps >= MAX_SNAP)
            break;
        if (now - saved_at >= 10000u && h->snaps != saved_n) {
            saved_at = now;
            saved_n = h->snaps;
            h->end_ms = now - h->start_ms;
            z50_save(api, path, buf, sizeof(*h) + saved_n * snap_bytes);
        }
        api->tk_dly_tsk(1);
    }
    h->end_ms = z50_ms() - h->start_ms;
    h->status = *api->stop_request ? 2u : (h->snaps >= MAX_SNAP ? 1u : 3u);
    int ok = z50_save(api, path, buf, sizeof(*h) + h->snaps * snap_bytes);
    char l1[] = "IIP SAVED 00 SNAPS";
    l1[10] = (char)('0' + (h->snaps / 10) % 10);
    l1[11] = (char)('0' + h->snaps % 10);
    api->free(buf);
    if (!*api->stop_request)
        notice(api, ok ? l1 : "IIP SAVE FAIL", path, 10000);
    return ok ? 0 : -5;
}

