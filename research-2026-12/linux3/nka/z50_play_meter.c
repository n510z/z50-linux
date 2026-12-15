/* Nikon Z50 C2.60 stock movie playback meter ("PMT3"), passive like z50_gevg_trace.c v2.
 *
 * Measures how the stock firmware shows a 4K movie: frames per second on the LCD,
 * GEVG texture size (what the stock scaler hands to GEVG), the target size, the
 * picture scale, and how many distinct texture / target buffers it rotates through.
 *
 * NO MMIO is touched (v1 of the GEVG tracer hung the camera reading GEVG/JDSDISP while
 * the stock driver had gated them). Only the stock GEVG scheduler state in RAM is read:
 *   pool 0xc1d36abc, last-dequeued slot 0xc1d36ab4, job = pool + 0x74*slot + 12,
 *   parameters at job+0x24: list a0, words0, a1, words1 (kinds 1/8/10).
 * v2 (PMT2): the slot word does not advance per job, so every change of the queue state
 * (slot, depth, job word, list addresses) or of the movie texture address is one record.
 * Files: A:\PMSnn.BIN at start, A:\PMRnn.BIN every 10 s (status 0 = partial) and at the end.
 * Record (8 words): t_ms, slot, tex_wh (0x152, 0 if not a movie draw), tex_y (0x155),
 *                   depth (0xc1d36ab8), dst_y (0x1a4), job word, a1 (ch1 list address).
 * Header reserved[0..2]: target size 0x1a3, ch0 path scale x (f32), texture C 0x15a
 * of the first movie draw seen. slot_steps = movie draw events. */
#include "z50.h"
#include "z50_text.h"

#define WORD(a) (*(volatile const uint32_t *)(uintptr_t)(a))
#define MAGIC_PMT1 0x33544d50u /* "PMT3" */
#define DURATION_MS 60000u
#define MAX_WORDS 4096u
#define MAX_REC 16384u

struct pm_header {
    uint32_t magic, version, records, jobs, slot_steps, missed, rejected, start_ms;
    uint32_t end_ms, status, polls, max_gap_ms, reserved[4];
};

struct pm_rec {
    uint32_t t_ms, slot, tex_wh, tex_y, tex_c, dst_y, dst_wh, scale_x;
};

static struct pm_header *g_hdr;
static struct pm_rec *g_rec;

static int in_pool_ram(uint32_t addr, uint32_t bytes)
{
    return !(addr & 3) &&
        ((addr >= 0xc0000000u && addr <= 0xce9e0000u - bytes) ||
         (addr >= 0xe5600000u && addr <= 0xff8eb400u - bytes));
}

static int command_ram(uint32_t address, uint32_t n)
{
    return in_pool_ram(address, n * 4u) ||
        (address >= 0xcea00000u && address <= 0xd4dcb400u - n * 4u) ||
        (address >= 0xd4e00000u && address <= 0xe55e8000u - n * 4u) ||
        (address >= 0x8a600000u && address <= 0xbda62200u - n * 4u);
}

/* Last value written to register reg in a GV02 list (0 if absent). */
static uint32_t list_reg(uint32_t a, uint32_t n, uint32_t want, uint32_t *found)
{
    uint32_t v = 0;
    for (uint32_t i = 0; i < n;) {
        uint32_t h = WORD(a + 4u * i++);
        if (!h)
            continue;
        uint32_t op = h & 7u, cnt = ((h >> 3) & 255u) + 1u, reg = h >> 16;
        if (op == 2u) { i += cnt; continue; }
        if (op != 4u && op != 6u)
            break;
        for (uint32_t k = 0; k < cnt && i < n; ++k, ++i) {
            uint32_t r = op == 6u ? reg + k : reg;
            if (r == want) { v = WORD(a + 4u * i); if (found) *found = 1; }
        }
    }
    return v;
}

/* 0x41[0] of the last 0x41 block in ch0 (the picture draw's path scale x). */
static uint32_t last_scale_x(uint32_t a, uint32_t n)
{
    uint32_t v = 0;
    for (uint32_t i = 0; i < n;) {
        uint32_t h = WORD(a + 4u * i++);
        if (!h)
            continue;
        uint32_t op = h & 7u, cnt = ((h >> 3) & 255u) + 1u, reg = h >> 16;
        if (op == 2u) { i += cnt; continue; }
        if (op != 4u && op != 6u)
            break;
        if (reg == 0x41u && op == 6u && i < n)
            v = WORD(a + 4u * i);
        i += cnt;
    }
    return v;
}

/* Word index of the last value written to register want in list a (n words), or -1. */
static int32_t list_idx(uint32_t a, uint32_t n, uint32_t want)
{
    int32_t at = -1;
    for (uint32_t i = 0; i < n;) {
        uint32_t h = WORD(a + 4u * i++);
        if (!h)
            continue;
        uint32_t op = h & 7u, cnt = ((h >> 3) & 255u) + 1u, reg = h >> 16;
        if (op == 2u) { i += cnt; continue; }
        if (op != 4u && op != 6u)
            break;
        for (uint32_t k = 0; k < cnt && i < n; ++k, ++i)
            if ((op == 6u ? reg + k : reg) == want)
                at = (int32_t)i;
    }
    return at;
}

/* v2: the slot word does not advance per job (PMR01: 1 job in 62 s), so every change of the
 * queue state is logged: (slot, depth, job word, a0, w0, a1, w1) and, while the current list
 * is a movie draw, its texture address word (0x155), re-read every poll. */
static uint32_t g_key = 1, g_a1, g_w1, g_texy;
static int32_t g_texidx = -1;

static void sample(void)
{
    uint32_t pool = WORD(0xc1d36abcu), slot = WORD(0xc1d36ab4u), depth = WORD(0xc1d36ab8u);
    if (!in_pool_ram(pool, 0x74u * 256u) || slot >= 256u)
        return;
    uint32_t jobp = pool + 0x74u * slot + 12u;
    uint32_t job = WORD(jobp);
    uint32_t a0 = WORD(jobp + 0x24u), w0 = WORD(jobp + 0x28u);
    uint32_t a1 = WORD(jobp + 0x2cu), w1 = WORD(jobp + 0x30u);
    uint32_t key = ((((slot * 31u + depth) * 31u + job) * 31u + a0) * 31u + w0) * 31u + a1;
    key = key * 31u + w1;
    int changed = key != g_key;
    if (!changed && g_texidx >= 0 && a1 == g_a1 && w1 == g_w1) {
        uint32_t ty = WORD(a1 + 4u * (uint32_t)g_texidx);
        if (ty == g_texy)
            return;
        changed = 1;
    } else if (!changed) {
        return;
    }
    g_key = key;
    g_hdr->jobs++;
    uint32_t kind = (job >> 8) & 255u, tex_wh = 0, tex_y = 0, dst_y = 0;
    g_texidx = -1;
    if ((kind == 1u || kind == 8u || kind == 10u) && w1 && w1 <= MAX_WORDS && command_ram(a1, w1)) {
        int32_t i152 = list_idx(a1, w1, 0x152u);
        if (i152 >= 0 && (WORD(a1 + 4u * (uint32_t)i152) >> 16) >= 1280u) {
            tex_wh = WORD(a1 + 4u * (uint32_t)i152);
            g_texidx = list_idx(a1, w1, 0x155u);
            tex_y = g_texidx >= 0 ? WORD(a1 + 4u * (uint32_t)g_texidx) : 0;
            int32_t id = list_idx(a1, w1, 0x1a4u);
            dst_y = id >= 0 ? WORD(a1 + 4u * (uint32_t)id) : 0;
            if (!g_hdr->reserved[0]) {
                int32_t is = list_idx(a1, w1, 0x1a3u), ic = list_idx(a1, w1, 0x15au);
                g_hdr->reserved[0] = is >= 0 ? WORD(a1 + 4u * (uint32_t)is) : 0;
                g_hdr->reserved[1] = (w0 && w0 <= MAX_WORDS && command_ram(a0, w0)) ? last_scale_x(a0, w0) : 0;
                g_hdr->reserved[2] = ic >= 0 ? WORD(a1 + 4u * (uint32_t)ic) : 0;
            }
            g_hdr->slot_steps++; /* movie draw events */
        }
    } else if (kind == 1u || kind == 8u || kind == 10u) {
        g_hdr->rejected++;
    }
    g_a1 = a1;
    g_w1 = w1;
    g_texy = tex_y;
    if (g_hdr->records >= MAX_REC)
        return;
    struct pm_rec *r = &g_rec[g_hdr->records++];
    r->t_ms = z50_ms() - g_hdr->start_ms;
    r->slot = slot;
    r->tex_wh = tex_wh;
    r->tex_y = tex_y;
    r->tex_c = depth;
    r->dst_y = dst_y;
    r->dst_wh = job;
    r->scale_x = a1;
}
/* v3: LCH (JDSDISP video layer) registers. The GEVG queue shows the stock movie is NOT drawn
 * by GEVG per frame (PMR02: 5 movie draws in 62 s, all at play start/stop), so the frame rate
 * is taken from the LCH frame address. Only LCH is read (the display is always clocked while
 * the LCD shows the movie; v1 hung reading GEVG, whose clock the stock gates).
 * LCH record: slot = 0xffff, tex_wh = LISIZE +0x204, tex_y = LYSA0 +0x210,
 * depth = LCSA0 +0x220, dst_y = LIDT0 +0x200, job = LRSZ1 +0x404 | LRSZ2 +0x408 << 16,
 * a1 = LYHGA +0x240 (low 16) | LDSTA.DSV +0x600 (bits 16..29) | LRSZ0 +0x400 bit 0 << 31. */
#define LCH(o) WORD(0x20144000u + (o))
static uint32_t g_lch_y = 1, g_lch_cfg = 1;

static void sample_lch(void)
{
    uint32_t y = LCH(0x210u), sz = LCH(0x204u), c = LCH(0x220u), f = LCH(0x200u);
    uint32_t rs = (LCH(0x404u) & 0xffffu) | (LCH(0x408u) << 16);
    uint32_t st = (LCH(0x240u) & 0xffffu) | (((LCH(0x600u) >> 16) & 0x3fffu) << 16) | ((LCH(0x400u) & 1u) << 31);
    uint32_t cfg = ((sz * 31u + f) * 31u + rs) * 31u + st;
    if (y == g_lch_y && cfg == g_lch_cfg)
        return;
    g_lch_y = y;
    g_lch_cfg = cfg;
    g_hdr->missed++; /* LCH change records */
    if (g_hdr->records >= MAX_REC)
        return;
    struct pm_rec *r = &g_rec[g_hdr->records++];
    r->t_ms = z50_ms() - g_hdr->start_ms;
    r->slot = 0xffffu;
    r->tex_wh = sz;
    r->tex_y = y;
    r->tex_c = c;
    r->dst_y = f;
    r->dst_wh = rs;
    r->scale_x = st;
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

static void put3(char *s, uint32_t v)
{
    s[0] = (char)('0' + (v / 100) % 10); s[1] = (char)('0' + (v / 10) % 10); s[2] = (char)('0' + v % 10);
}

int32_t play_meter_main(const app_api_t *api, uint32_t argc, const char *arg)
{
    (void)argc; (void)arg;
    if (!api || api->version < NKA_API_VERSION)
        return -1;
    /* same C2.60 fingerprint as the proven passive observer */
    if (WORD(0x10526f10u) != 0x4ca2b570u || WORD(0x10526c78u) != 0x4604460du ||
        WORD(0x101d9654u) != 0xc1806d14u)
        return -2;

    char spath[] = "A:\\PMS00.BIN", rpath[] = "A:\\PMR00.BIN";
    unsigned id;
    for (id = 0; id < 100; ++id) {
        spath[6] = rpath[6] = (char)('0' + id / 10);
        spath[7] = rpath[7] = (char)('0' + id % 10);
        if (!exists(api, spath) && !exists(api, rpath))
            break;
    }
    if (id == 100)
        return -3;

    uint32_t bytes = sizeof(struct pm_header) + MAX_REC * sizeof(struct pm_rec);
    uint8_t *buf = api->malloc(bytes, 0);
    if (!buf) {
        notice(api, "PLAY METER NO MEMORY", "", 1500);
        return -4;
    }
    api->bzero(buf, bytes);
    g_hdr = (struct pm_header *)buf;
    g_rec = (struct pm_rec *)(buf + sizeof(struct pm_header));
    g_hdr->magic = MAGIC_PMT1;
    g_hdr->version = 3;
    g_hdr->start_ms = z50_ms();
    if (!z50_save(api, spath, g_hdr, sizeof(*g_hdr))) {
        api->free(buf);
        notice(api, "PLAY METER SD WRITE FAILED", spath, 2000);
        return -5;
    }
    notice(api, "PLAY METER V3 60S: EXIT", "PLAY A 4K MOVIE 30S+", 2000);

    uint32_t begin = z50_ms(), last = begin, saved_at = begin, saved_n = 0;
    int video_notice = 0;
    while (!*api->stop_request) {
        uint32_t now = z50_ms();
        if (now - last > g_hdr->max_gap_ms)
            g_hdr->max_gap_ms = now - last;
        last = now;
        g_hdr->polls++;
        sample();
        sample_lch();
        if (!video_notice && g_hdr->slot_steps >= 60u) {
            video_notice = 1;
            notice(api, "MOVIE FRAMES COUNTED", "KEEP PLAYING", 600);
        }
        if (now - begin >= DURATION_MS || g_hdr->records >= MAX_REC)
            break;
        /* partial save every 10 s, so a camera switched off early still leaves data */
        if (now - saved_at >= 10000u && g_hdr->records != saved_n) {
            saved_at = now;
            saved_n = g_hdr->records;
            g_hdr->end_ms = now - g_hdr->start_ms;
            z50_save(api, rpath, buf, sizeof(struct pm_header) + saved_n * sizeof(struct pm_rec));
        }
        api->tk_dly_tsk(1);
    }
    g_hdr->end_ms = z50_ms() - g_hdr->start_ms;
    g_hdr->status = *api->stop_request ? 2u : (z50_ms() - begin >= DURATION_MS ? 1u : 3u);
    uint32_t used = sizeof(struct pm_header) + g_hdr->records * sizeof(struct pm_rec);
    int ok = z50_save(api, rpath, buf, used);
    char l1[] = "PM SAVED F0000";
    uint32_t n = g_hdr->records;
    l1[10] = (char)('0' + (n / 1000) % 10);
    put3(l1 + 11, n % 1000);
    api->free(buf);
    if (!*api->stop_request)
        notice(api, ok ? l1 : "PM SAVE FAIL", rpath, 3000);
    return ok ? 0 : -5;
}
