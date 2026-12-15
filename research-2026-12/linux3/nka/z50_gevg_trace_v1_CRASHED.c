/* Nikon Z50 C2.60 READ-ONLY GEVG (0x20180000) + display LCH observer (GV01).
 *
 * Purpose: capture exactly how the stock firmware drives the GEVG 2D engine
 * (menus, image playback, 4K movie playback) so Linux can replay the same
 * command lists instead of guessing register values.
 *
 * Safety:
 *   - NEVER writes any hardware register.
 *   - GEVG MMIO is read only while the stock driver itself holds the engine:
 *     stock state byte 0xc18010c5 bits0|1 set (clock + resource lines, set by
 *     FUN_10526fbe/FUN_10526f10), clock gate 0x04280084 bit28 clear and
 *     resource status 0x04281038 & 0xb00 == 0; checked with IRQs masked and
 *     re-checked after the read.
 *   - Display (0x20144000 JDSDISP inst 1) is always clocked while the LCD is on.
 *   - Command lists are copied from DDR (stock heap) only, bounds-checked.
 *
 * Output: A:\GV0000.BIN .. GV0099.BIN, records { type, ms, bytes, payload }.
 */
#include "z50.h"
#include "z50_text.h"

#define WORD(a) (*(volatile const uint32_t *)(uintptr_t)(a))
#define BYTE(a) (*(volatile const uint8_t *)(uintptr_t)(a))
#define MAGIC_GV01 0x31305647u /* "GV01" */

#define REC_GEVG_REGS 1u
#define REC_LISTS     2u
#define REC_DISPLAY   3u
#define MAX_LIST      0x4000u   /* bytes copied per channel */
#define MAX_RECORDS   4000u

struct gv_header {
    uint32_t magic, version, bytes_used, records, lists, dup_skipped, flags, start_ms, end_ms;
    uint32_t video_tex_draws; /* lists with a texture >= 1280 wide */
    uint32_t reserved[6];
};

/* GEVG control registers known readable (read in Linux lab without faults). */
static const uint16_t GEVG_OFFS[] = {
    0x000, 0x004, 0x008, 0x00c, 0x010, 0x014, 0x018, 0x01c, 0x020, 0x034, 0x050, 0x054,
    0x058, 0x05c, 0x060, 0x0e0, 0x0e4, 0x0e8, 0x0ec,
    0xc00, 0xc04, 0xc08, 0xc0c, 0xc10, 0xc14, 0xc18, 0xc1c, 0xc20, 0xc24, 0xc28, 0xc34, 0xc38,
    0x1000, 0x1004, 0x1010, 0x1020, 0x1024, 0x10d4, 0x10dc, 0x10e4, 0x10ec,
    0x1200, 0x1204, 0x1210, 0x1214, 0x1248, 0x1290, 0x1298,
};
#define NGEVG (sizeof(GEVG_OFFS) / sizeof(GEVG_OFFS[0]))

/* JDSDISP inst 1 ranges: LCH video layer, DCORE, GR layers. */
static const uint32_t DISP_RANGES[][2] = {
    {0x20144000u, 0x80u}, {0x20144200u, 0x80u}, {0x20144400u, 0x40u}, {0x20144500u, 0x40u},
    {0x20145000u, 0x40u}, {0x20145200u, 0x20u},
    {0x20146100u, 0x10u}, {0x20146200u, 0x20u}, {0x20146400u, 0x20u}, {0x20146480u, 0x20u},
    {0x201464c0u, 0x10u}, {0x20146500u, 0x10u}, {0x20146540u, 0x10u}, {0x20146880u, 0x10u},
};
#define NDISP (sizeof(DISP_RANGES) / sizeof(DISP_RANGES[0]))

static uint8_t *g_buf;
static uint32_t g_cap, g_used;
static struct gv_header *g_hdr;

static uint32_t irq_save(void)
{
    uint32_t cpsr;
    __asm__ volatile("mrs %0, cpsr\n\tcpsid i" : "=r"(cpsr) :: "memory");
    return cpsr;
}

static void irq_restore(uint32_t cpsr)
{
    if (!(cpsr & 0x80u))
        __asm__ volatile("cpsie i" ::: "memory");
}

static int gevg_held(void)
{
    return (BYTE(0xc18010c5u) & 3u) == 3u &&
           !(WORD(0x04280084u) & (1u << 28)) &&
           !(WORD(0x04281038u) & 0xb00u);
}

static int ram_ok(uint32_t p, uint32_t n)
{
    return !(p & 3u) && n && n <= 0x10000u && p >= 0x40000000u && p <= 0xff000000u - n;
}

static uint32_t *rec_alloc(uint32_t type, uint32_t payload_bytes)
{
    uint32_t need = 12u + ((payload_bytes + 3u) & ~3u);
    if (g_used + need > g_cap || g_hdr->records >= MAX_RECORDS)
        return 0;
    uint32_t *r = (uint32_t *)(g_buf + g_used);
    r[0] = type;
    r[1] = z50_ms();
    r[2] = payload_bytes;
    g_used += need;
    g_hdr->records++;
    g_hdr->bytes_used = g_used;
    return r + 3;
}

static uint32_t fnv(const uint32_t *w, uint32_t n, uint32_t h)
{
    for (uint32_t i = 0; i < n; ++i)
        h = (h ^ w[i]) * 16777619u;
    return h;
}

#define NSEEN 2048u
static uint32_t g_seen[NSEEN];
static uint32_t g_nseen;

static int seen(uint32_t h)
{
    for (uint32_t i = 0; i < g_nseen; ++i)
        if (g_seen[i] == h)
            return 1;
    if (g_nseen < NSEEN)
        g_seen[g_nseen++] = h;
    return 0;
}

static void notice(const app_api_t *api, const char *l1, const char *l2, uint32_t ms)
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
    text_line(&saved.s, 1, 4, l1, 30, fg, bg);
    text_line(&saved.s, 1, 8, l2, 30, fg, bg);
    z50_osd_flush(api, &saved.s);
    api->tk_dly_tsk(ms);
    z50_osd_restore(api, &saved);
}

/* Scan a draw list for texture size register 0x152 (op4/op6 headers). */
static uint32_t max_tex_width(const uint32_t *w, uint32_t n)
{
    uint32_t best = 0;
    for (uint32_t i = 0; i < n;) {
        uint32_t h = w[i++];
        if (!h)
            continue;
        uint32_t op = h & 7u, cnt = ((h >> 3) & 255u) + 1u, reg = h >> 16;
        if (op == 2u) { i += cnt; continue; }
        if (op != 4u && op != 6u)
            break;
        for (uint32_t k = 0; k < cnt && i < n; ++k, ++i) {
            uint32_t r = op == 6u ? reg + k : reg;
            if (r == 0x152u && (w[i] >> 16) > best)
                best = w[i] >> 16;
        }
    }
    return best;
}

static uint32_t g_last_regs_hash, g_last_disp_hash, g_last_list_key;

static void sample_gevg(void)
{
    uint32_t regs[NGEVG];
    uint32_t a0, l0, a1, l1;
    uint32_t s = irq_save();
    if (!gevg_held()) {
        irq_restore(s);
        return;
    }
    for (uint32_t i = 0; i < NGEVG; ++i)
        regs[i] = WORD(0x20180000u + GEVG_OFFS[i]);
    int still = gevg_held();
    irq_restore(s);
    if (!still)
        return;
    g_hdr->flags |= 1u;

    /* indices of 0x10d4 / 0x10dc / 0x10e4 / 0x10ec in GEVG_OFFS */
    a0 = regs[37]; l0 = regs[38] * 8u; a1 = regs[39]; l1 = regs[40] * 8u;

    uint32_t h = fnv(regs, NGEVG, 2166136261u);
    if (h != g_last_regs_hash) {
        uint32_t *p = rec_alloc(REC_GEVG_REGS, 4u * NGEVG);
        if (p) {
            for (uint32_t i = 0; i < NGEVG; ++i)
                p[i] = regs[i];
            g_last_regs_hash = h;
        }
    }

    uint32_t key = a0 ^ (l0 << 1) ^ (a1 * 31u) ^ (l1 << 3);
    if (key == g_last_list_key)
        return;
    g_last_list_key = key;
    uint32_t c0 = ram_ok(a0, l0) ? (l0 < MAX_LIST ? l0 : MAX_LIST) : 0;
    uint32_t c1 = ram_ok(a1, l1) ? (l1 < MAX_LIST ? l1 : MAX_LIST) : 0;
    if (!c0 && !c1)
        return;
    uint32_t hh = fnv((const uint32_t *)(uintptr_t)a1, c1 / 4u,
                      fnv((const uint32_t *)(uintptr_t)a0, c0 / 4u, 2166136261u));
    if (seen(hh)) {
        g_hdr->dup_skipped++;
        return;
    }
    uint32_t *p = rec_alloc(REC_LISTS, 16u + c0 + c1);
    if (!p)
        return;
    p[0] = a0; p[1] = l0; p[2] = a1; p[3] = l1;
    for (uint32_t i = 0; i < c0 / 4u; ++i)
        p[4 + i] = WORD(a0 + 4u * i);
    for (uint32_t i = 0; i < c1 / 4u; ++i)
        p[4 + c0 / 4u + i] = WORD(a1 + 4u * i);
    g_hdr->lists++;
    if (max_tex_width(p + 4 + c0 / 4u, c1 / 4u) >= 1280u)
        g_hdr->video_tex_draws++;
}

static void sample_display(void)
{
    uint32_t total = 0;
    for (uint32_t r = 0; r < NDISP; ++r)
        total += DISP_RANGES[r][1];
    uint32_t tmp[512];
    uint32_t n = 0;
    for (uint32_t r = 0; r < NDISP; ++r)
        for (uint32_t o = 0; o < DISP_RANGES[r][1]; o += 4u)
            tmp[n++] = WORD(DISP_RANGES[r][0] + o);
    uint32_t h = fnv(tmp, n, 2166136261u);
    if (h == g_last_disp_hash)
        return;
    uint32_t *p = rec_alloc(REC_DISPLAY, total);
    if (!p)
        return;
    for (uint32_t i = 0; i < n; ++i)
        p[i] = tmp[i];
    g_last_disp_hash = h;
}

int32_t gevg_trace_main(const app_api_t *api, uint32_t argc, const char *arg)
{
    (void)argc; (void)arg;
    if (!api || api->version < NKA_API_VERSION)
        return -1;
    if (WORD(0x102bedb8u) != 0x46024b16u) /* C2.60 only */
        return -2;

    static const uint32_t sizes[] = {0x300000u, 0x180000u, 0x80000u};
    for (unsigned i = 0; i < 3 && !g_buf; ++i) {
        g_buf = api->malloc(sizes[i], 0);
        g_cap = sizes[i];
    }
    if (!g_buf) {
        notice(api, "NO TRACE MEMORY", "", 1500);
        return -4;
    }
    api->bzero(g_buf, sizeof(struct gv_header));
    g_hdr = (struct gv_header *)g_buf;
    g_used = sizeof(struct gv_header);
    g_hdr->magic = MAGIC_GV01;
    g_hdr->version = 1;
    g_hdr->bytes_used = g_used;
    g_hdr->start_ms = z50_ms();

    notice(api, "GEVG TRACE 90S: MENU,", "THEN PLAY 4K MOVIE 10S", 2000);

    uint32_t start = z50_ms(), last_disp = 0;
    int video_notice = 0;
    while (!*api->stop_request) {
        uint32_t now = z50_ms();
        sample_gevg();
        if (now - last_disp >= 100u) {
            sample_display();
            last_disp = now;
        }
        if (!video_notice && g_hdr->video_tex_draws) {
            video_notice = 1;
            notice(api, "VIDEO DRAW CAPTURED", "KEEP PLAYING 5S", 800);
        }
        if (now - start >= 90000u || g_used + 2u * MAX_LIST + 64u > g_cap)
            break;
        api->tk_dly_tsk(1);
    }
    g_hdr->end_ms = z50_ms();

    if (*api->stop_request) {
        api->free(g_buf);
        return 0;
    }

    char path[] = "A:\\GV0000.BIN";
    unsigned i;
    for (i = 0; i < 100; ++i) {
        z50_file_t f;
        path[7] = (char)('0' + i / 10);
        path[8] = (char)('0' + i % 10);
        if (!z50_open_read(api, &f, path))
            break;
        api->file_close(&f);
    }
    int ok = i < 100 && z50_save(api, path, g_buf, g_used);
    uint32_t lists = g_hdr->lists, video = g_hdr->video_tex_draws;
    api->free(g_buf);
    char l1[] = "GV SAVED L=000 V=000";
    l1[11] = (char)('0' + (lists / 100) % 10); l1[12] = (char)('0' + (lists / 10) % 10); l1[13] = (char)('0' + lists % 10);
    l1[17] = (char)('0' + (video / 100) % 10); l1[18] = (char)('0' + (video / 10) % 10); l1[19] = (char)('0' + video % 10);
    notice(api, ok ? l1 : "GV SAVE FAIL", path, 2500);
    return ok ? 0 : -5;
}
