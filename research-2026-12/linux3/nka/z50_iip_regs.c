/* Nikon Z50 C2.60: read the IIP registers while the stock plays a 4K movie ("PIR1").
 *
 * The IIP is at 0x20100000 (EXPEED 6 map of abaeyens/qemu-expeed; the Z50 ROM unit table at
 * 0x1062a428 has the same unit ids). Its registers are read ONLY while a movie plays: then the stock
 * uses the IIP for every frame (docs/06-IIP-STOCK-PLAYBACK), so its clock is on. Before playback
 * and after it nothing of the IIP is touched (reading a gated block hangs the bus, as GEVG did).
 * Blocks read: 0x20100000+0x000..0x0c00 (control, status, 16 DMA windows, unit blocks),
 * 0x20102000..0x20102700 (channels), plus the job (RAM) and CRG for reference.
 * v2 adds 0x20102700..0x20102a00 (tables committed by 0x20102800, FUN_1011a15e) and 0x20100c00..0x20101000.
 * File A:\PIRnn.BIN: header + tagged blocks {u32 tag, u32 addr, u32 bytes, u32 t_ms, data}. */
#include "z50.h"
#include "z50_text.h"

#define WORD(a) (*(volatile const uint32_t *)(uintptr_t)(a))
#define MAGIC_PIR1 0x31524950u /* "PIR1" */
#define BUF_BYTES (96u * 1024u)
#define TOTAL_MS 90000u
#define SNAPS 8u

struct pir_header {
    uint32_t magic, version, bytes, blocks, start_ms, end_ms, status, snaps;
    uint32_t polls, changes, reserved[6];
};

static uint8_t *g_buf;
static uint32_t g_used;
static struct pir_header *g_h;

static void blk_copy(uint32_t tag, uint32_t addr, uint32_t bytes)
{
    if (g_used + 16u + bytes > BUF_BYTES)
        return;
    uint32_t *w = (uint32_t *)(g_buf + g_used);
    w[0] = tag;
    w[1] = addr;
    w[2] = bytes;
    w[3] = z50_ms() - g_h->start_ms;
    for (uint32_t o = 0; o < bytes; o += 4u)
        w[4 + o / 4u] = WORD(addr + o);
    g_used += 16u + bytes;
    g_h->blocks++;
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

int32_t iip_regs_main(const app_api_t *api, uint32_t argc, const char *arg)
{
    (void)argc; (void)arg;
    if (!api || api->version < NKA_API_VERSION)
        return -1;
    if (WORD(0x10526f10u) != 0x4ca2b570u || WORD(0x10526c78u) != 0x4604460du ||
        WORD(0x101d9654u) != 0xc1806d14u)
        return -2;

    char path[] = "A:\\PIR00.BIN";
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
        notice(api, "IIP REGS NO MEMORY", "", 8000);
        return -4;
    }
    api->bzero(g_buf, BUF_BYTES);
    g_h = (struct pir_header *)g_buf;
    g_used = sizeof(struct pir_header);
    g_h->magic = MAGIC_PIR1;
    g_h->version = 2;
    g_h->start_ms = z50_ms();
    if (!z50_save(api, path, g_h, sizeof(*g_h))) {
        api->free(g_buf);
        notice(api, "IIP REGS SD WRITE FAILED", path, 8000);
        return -5;
    }
    notice(api, "IIP REGS: PLAY 4K MOVIE", "KEEP IT PLAYING 15S", 6000);

    uint32_t begin = z50_ms(), prev = WORD(0xc1f67ad0u), last_change = 0;
    while (!*api->stop_request && g_h->snaps < SNAPS) {
        uint32_t now = z50_ms();
        g_h->polls++;
        uint32_t out = WORD(0xc1f67ad0u);
        if (out != prev) {
            prev = out;
            g_h->changes++;
            last_change = now;
        }
        /* read the IIP only while frames are being produced right now (changed within 100 ms) */
        if (g_h->changes >= 15u && out && now - last_change < 100u &&
            (g_h->snaps == 0 || now - g_h->reserved[0] >= 150u)) {
            uint32_t tag = 0x53000000u | g_h->snaps; /* 'S' n */
            blk_copy(tag | 0x00010000u, 0xc1f67ac0u, 0x40u);  /* job (which buffers) */
            blk_copy(tag | 0x00020000u, 0x20100000u, 0xc00u); /* control, windows, unit blocks */
            blk_copy(tag | 0x00030000u, 0x20102000u, 0x700u); /* channels */
            blk_copy(tag | 0x00040000u, 0x04280000u, 0x100u); /* CRG */
            blk_copy(tag | 0x00050000u, 0x20102700u, 0x300u); /* v2: 0x2800 commit, 0x2820/0x2880/0x2900 tables */
            blk_copy(tag | 0x00060000u, 0x20100c00u, 0x400u); /* v2: unit blocks 0xc00..0xfff */
            g_h->snaps++;
            g_h->reserved[0] = now;
            g_h->bytes = g_used;
        }
        if (now - begin >= TOTAL_MS)
            break;
        api->tk_dly_tsk(1);
    }
    g_h->end_ms = z50_ms() - g_h->start_ms;
    g_h->status = g_h->snaps >= SNAPS ? 1u : (*api->stop_request ? 2u : 3u);
    g_h->bytes = g_used;
    int ok = z50_save(api, path, g_buf, g_used);
    uint32_t n = g_h->snaps;
    api->free(g_buf);
    char l1[] = "IIP REGS SAVED 0 OF 8";
    l1[15] = (char)('0' + n % 10);
    if (!*api->stop_request)
        notice(api, ok ? (n >= SNAPS ? "IIP REGS SAVED ALL - OK" : (n ? l1 : "SAVED NOTHING: NO MOVIE"))
                       : "IIP REGS SAVE FAIL", "YOU CAN STOP THE MOVIE", 10000);
    return ok ? 0 : -5;
}
