/* Nikon Z50 C2.60: find the IIP register base and clock ("PIF1"), passive.
 *
 * The stock 4K movie view resizes frames with an IIP graph (see docs/06-IIP-STOCK-PLAYBACK).
 * The graph goes: FUN_1046437a -> queue "IMGIP" -> FUN_101f009e -> slot table 0xc1d87720
 * (10 x 0x30) -> pipe objects (pointers at 0xc1d86e10[0..9]) whose tasks write the hardware.
 * The register base lives in those runtime objects, so this app dumps RAM only, plus the clock
 * generator (CRG 0x04280000 / 0x04281000, accessed by the stock all the time) and LCH.
 *
 * Phases: A = at start (menu), B = while a movie plays (job output address 0xc1f67ad0 changed
 * 10+ times), C = 3 s after playback stopped. File A:\PIFnn.BIN = header + tagged blocks:
 *   {u32 tag, u32 addr, u32 bytes, u32 t_ms, data}
 * tag = phase char << 24 | kind << 16 | index. Kinds: 'C' CRG, 'L' LCH, 'R' RAM region,
 * 'P' pipe object i, 'S' RAM scan of (addr, value) pairs with value 0x2xxxx000. */
#include "z50.h"
#include "z50_text.h"

#define WORD(a) (*(volatile const uint32_t *)(uintptr_t)(a))
#define MAGIC_PIF1 0x31464950u /* "PIF1" */
#define BUF_BYTES (320u * 1024u)
#define TOTAL_MS 90000u
#define SCAN_LO 0xc1800000u
#define SCAN_HI 0xc28c0000u
#define SCAN_MAX 3000u

struct pif_header {
    uint32_t magic, version, bytes, blocks, start_ms, end_ms, status, phases;
    uint32_t polls, changes, scan_hits, reserved[5];
};

static uint8_t *g_buf;
static uint32_t g_used;
static struct pif_header *g_h;

static int in_ram(uint32_t a, uint32_t n)
{
    return !(a & 3u) && a >= 0xc0000000u && a <= 0xce9e0000u - n;
}

static uint32_t *blk_begin(uint32_t tag, uint32_t addr, uint32_t bytes)
{
    if (g_used + 16u + bytes > BUF_BYTES)
        return 0;
    uint32_t *w = (uint32_t *)(g_buf + g_used);
    w[0] = tag;
    w[1] = addr;
    w[2] = bytes;
    w[3] = z50_ms() - g_h->start_ms;
    g_used += 16u + bytes;
    g_h->blocks++;
    return w + 4;
}

static void blk_copy(uint32_t tag, uint32_t addr, uint32_t bytes)
{
    uint32_t *d = blk_begin(tag, addr, bytes);
    if (!d)
        return;
    for (uint32_t o = 0; o < bytes; o += 4u)
        *d++ = WORD(addr + o);
}

#define TAG(ph, kind, i) (((uint32_t)(ph) << 24) | ((uint32_t)(kind) << 16) | (uint32_t)(i))

static void snap(char ph)
{
    blk_copy(TAG(ph, 'C', 0), 0x04280000u, 0x100u);
    blk_copy(TAG(ph, 'C', 1), 0x04281000u, 0x300u);
    blk_copy(TAG(ph, 'L', 0), 0x20144200u, 0x60u);
    blk_copy(TAG(ph, 'R', 0), 0xc1d86d00u, 0xd00u);  /* pipe table 0xc1d86e10, slots 0xc1d87720.. */
    blk_copy(TAG(ph, 'R', 1), 0xc180ae00u, 0x200u);  /* DAT_c180aef4 handle, c180af10 flag */
    blk_copy(TAG(ph, 'R', 2), 0xc1f67ac0u, 0x40u);   /* job */
    blk_copy(TAG(ph, 'R', 3), 0xc1d85a40u, 0x100u);  /* IMGIP queue */
    for (uint32_t i = 0; i < 10u; ++i) {
        uint32_t p = WORD(0xc1d86e10u + 4u * i);
        if (in_ram(p, 0x200u))
            blk_copy(TAG(ph, 'P', i), p, 0x200u);
    }
    g_h->phases++;
}

static void scan(char ph)
{
    uint32_t *d = blk_begin(TAG(ph, 'S', 0), SCAN_LO, SCAN_MAX * 8u);
    if (!d)
        return;
    uint32_t n = 0;
    for (uint32_t a = SCAN_LO; a < SCAN_HI && n < SCAN_MAX; a += 4u) {
        uint32_t v = WORD(a);
        if ((v >> 28) == 2u && !(v & 0xfffu) && v != 0x20000000u) {
            d[2u * n] = a;
            d[2u * n + 1u] = v;
            ++n;
        }
    }
    g_h->scan_hits = n;
    /* shrink the block to the hits found */
    uint32_t *head = d - 4;
    uint32_t unused = (SCAN_MAX - n) * 8u;
    head[2] = n * 8u;
    g_used -= unused;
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

int32_t iip_find_main(const app_api_t *api, uint32_t argc, const char *arg)
{
    (void)argc; (void)arg;
    if (!api || api->version < NKA_API_VERSION)
        return -1;
    if (WORD(0x10526f10u) != 0x4ca2b570u || WORD(0x10526c78u) != 0x4604460du ||
        WORD(0x101d9654u) != 0xc1806d14u)
        return -2;

    char path[] = "A:\\PIF00.BIN";
    unsigned id;
    for (id = 0; id < 100; ++id) {
        path[6] = (char)('0' + id / 10);
        path[7] = (char)('0' + id % 10);
        if (!exists(api, path))
            break;
    }
    if (id == 100)
        return -3;

    g_buf = api->malloc(BUF_BYTES, 0);
    if (!g_buf) {
        notice(api, "IIP FIND NO MEMORY", "", 8000);
        return -4;
    }
    api->bzero(g_buf, BUF_BYTES);
    g_h = (struct pif_header *)g_buf;
    g_used = sizeof(struct pif_header);
    g_h->magic = MAGIC_PIF1;
    g_h->version = 1;
    g_h->start_ms = z50_ms();
    if (!z50_save(api, path, g_h, sizeof(*g_h))) {
        api->free(g_buf);
        notice(api, "IIP FIND SD WRITE FAILED", path, 8000);
        return -5;
    }

    snap('A');
    g_h->bytes = g_used;
    z50_save(api, path, g_buf, g_used);
    notice(api, "IIP FIND: PLAY 4K MOVIE", "15S THEN STOP PLAYBACK", 6000);

    uint32_t begin = z50_ms(), prev = WORD(0xc1f67ad0u), last_change = 0;
    int phase = 0; /* 0 wait play, 1 playing (B done), 2 done */
    while (!*api->stop_request && phase < 2) {
        uint32_t now = z50_ms();
        g_h->polls++;
        uint32_t out = WORD(0xc1f67ad0u);
        if (out != prev) {
            prev = out;
            g_h->changes++;
            last_change = now;
        }
        if (phase == 0 && g_h->changes >= 10u) {
            api->tk_dly_tsk(300);
            snap('B');
            scan('B');
            api->tk_dly_tsk(200);
            snap('b');
            g_h->bytes = g_used;
            z50_save(api, path, g_buf, g_used);
            notice(api, "IIP FIND: PLAYING CAUGHT", "NOW STOP PLAYBACK", 5000);
            phase = 1;
            last_change = z50_ms();
        } else if (phase == 1 && now - last_change >= 3000u) {
            snap('C');
            phase = 2;
        }
        if (now - begin >= TOTAL_MS)
            break;
        api->tk_dly_tsk(2);
    }
    g_h->end_ms = z50_ms() - g_h->start_ms;
    g_h->status = (uint32_t)phase;
    g_h->bytes = g_used;
    int ok = z50_save(api, path, g_buf, g_used);
    api->free(g_buf);
    if (!*api->stop_request)
        notice(api, ok ? (phase == 2 ? "IIP FIND SAVED ALL - OK" :
                          phase == 1 ? "SAVED PART: NO STOP SEEN" : "SAVED PART: NO MOVIE SEEN")
                       : "IIP FIND SAVE FAIL", path, 10000);
    return ok ? 0 : -5;
}


