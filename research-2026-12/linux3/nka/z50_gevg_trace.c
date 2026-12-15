/* Nikon Z50 C2.60 PASSIVE GEVG scheduler observer v2 (GV02 format "GVR2").
 *
 * v1 of this file read GEVG MMIO and crashed the camera when the stock driver
 * gated the engine after movie playback. v2 follows linux/nka/gevg_trace.c:
 *   - NO GEVG MMIO at all. Only the stock scheduler state in RAM is read:
 *     pool 0xc1d36abc, last-dequeued slot 0xc1d36ab4, depth 0xc1d36ab8,
 *     job = pool + 0x74*slot + 12; FUN_10527660 hands job+0x24 to
 *       kind 1/8/10 -> FUN_10526c76 (lists: a0, words0, a1, words1)
 *       kind 3      -> FUN_10526d74 (PPF convert/copy parameters, 15 words)
 *       kind 4      -> FUN_10526cfe (engine init parameters, 10 words)
 *   - NO display MMIO either (v1 read GEVG + JDSDISP registers and the camera hung).
 *   - Every copy is re-read and compared; records are deduplicated.
 *
 * Files: A:\GVS00.BIN (written at start, proves the app ran),
 *        A:\GVR00.BIN (records) at the end (90 s, buffer full or exit).
 */
#include "z50.h"
#include "z50_text.h"

#define WORD(a) (*(volatile const uint32_t *)(uintptr_t)(a))
#define MAGIC_GVR2 0x32525647u /* "GVR2" */
#define DURATION_MS 90000u
#define MAX_WORDS 4096u        /* per channel */

#define REC_LISTS   1u  /* job, a0, w0, a1, w1, data0[w0], data1[w1] */
#define REC_PPF     3u  /* job, 15 parameter words */
#define REC_INIT    4u  /* job, 10 parameter words */
#define REC_DISPLAY 5u  /* LCH register snapshot */

struct gv_header {
    uint32_t magic, version, bytes_used, records, lists, ppf, init, display;
    uint32_t dup, rejected, video_tex, start_ms, end_ms, status, reserved[2];
};

static uint8_t *g_buf;
static uint32_t g_cap, g_used;
static struct gv_header *g_hdr;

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

static uint32_t *rec_alloc(uint32_t type, uint32_t words)
{
    uint32_t need = 12u + 4u * words;
    if (g_used + need > g_cap)
        return 0;
    uint32_t *r = (uint32_t *)(g_buf + g_used);
    r[0] = type;
    r[1] = z50_ms() - g_hdr->start_ms;
    r[2] = 4u * words;
    g_used += need;
    g_hdr->records++;
    g_hdr->bytes_used = g_used;
    return r + 3;
}

static void rec_drop(uint32_t words)
{
    g_used -= 12u + 4u * words;
    g_hdr->records--;
    g_hdr->bytes_used = g_used;
}

static uint32_t fnv(uint32_t h, const uint32_t *w, uint32_t n)
{
    for (uint32_t i = 0; i < n; ++i)
        h = (h ^ w[i]) * 16777619u;
    return h;
}

#define NSEEN 1024u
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

static uint32_t g_last_job_key;

static void sample_queue(void)
{
    uint32_t pool = WORD(0xc1d36abcu), slot = WORD(0xc1d36ab4u);
    if (!in_pool_ram(pool, 0x74u) || slot >= 256u)
        return;
    uint32_t jobp = pool + 0x74u * slot + 12u;
    if (!in_pool_ram(jobp, 0x64u))
        return;
    uint32_t job = WORD(jobp);
    uint32_t p[15];
    for (uint32_t i = 0; i < 15; ++i)
        p[i] = WORD(jobp + 0x24u + 4u * i);
    if (WORD(0xc1d36ab4u) != slot || WORD(0xc1d36abcu) != pool || WORD(jobp) != job)
        return;
    uint32_t key = fnv(fnv(2166136261u, &job, 1), p, 4);
    if (key == g_last_job_key)
        return;
    g_last_job_key = key;
    if (job & 2u)
        return;
    uint32_t kind = (job >> 8) & 255u;

    if (kind == 3u || kind == 4u) {
        uint32_t n = kind == 3u ? 15u : 10u;
        uint32_t h = fnv(fnv(kind, p, n), &job, 1);
        if (seen(h)) { g_hdr->dup++; return; }
        uint32_t *r = rec_alloc(kind == 3u ? REC_PPF : REC_INIT, 1u + n);
        if (!r) return;
        r[0] = job;
        for (uint32_t i = 0; i < n; ++i)
            r[1 + i] = p[i];
        if (kind == 3u) g_hdr->ppf++; else g_hdr->init++;
        return;
    }
    if (kind != 1u && kind != 8u && kind != 10u)
        return;

    uint32_t a0 = p[0], w0 = p[1], a1 = p[2], w1 = p[3];
    if (w0 > MAX_WORDS || w1 > MAX_WORDS || (w0 && !command_ram(a0, w0)) ||
        (w1 && !command_ram(a1, w1)) || (!w0 && !w1)) {
        g_hdr->rejected++;
        return;
    }
    uint32_t *r = rec_alloc(REC_LISTS, 5u + w0 + w1);
    if (!r)
        return;
    r[0] = job; r[1] = a0; r[2] = w0; r[3] = a1; r[4] = w1;
    uint32_t *d0 = r + 5, *d1 = r + 5 + w0;
    for (uint32_t i = 0; i < w0; ++i) d0[i] = WORD(a0 + 4u * i);
    for (uint32_t i = 0; i < w1; ++i) d1[i] = WORD(a1 + 4u * i);
    int stable = WORD(0xc1d36ab4u) == slot && WORD(0xc1d36abcu) == pool && WORD(jobp) == job;
    for (uint32_t i = 0; stable && i < w0; ++i) stable = d0[i] == WORD(a0 + 4u * i);
    for (uint32_t i = 0; stable && i < w1; ++i) stable = d1[i] == WORD(a1 + 4u * i);
    uint32_t h = fnv(fnv(2166136261u, d0, w0), d1, w1);
    if (!stable || seen(h)) {
        rec_drop(5u + w0 + w1);
        if (stable) g_hdr->dup++; else g_hdr->rejected++;
        return;
    }
    g_hdr->lists++;
    if (max_tex_width(d1, w1) >= 1280u)
        g_hdr->video_tex++;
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

int32_t gevg_trace_main(const app_api_t *api, uint32_t argc, const char *arg)
{
    (void)argc; (void)arg;
    if (!api || api->version < NKA_API_VERSION)
        return -1;
    /* same C2.60 fingerprint as the proven passive observer */
    if (WORD(0x10526f10u) != 0x4ca2b570u || WORD(0x10526c78u) != 0x4604460du ||
        WORD(0x101d9654u) != 0xc1806d14u)
        return -2;

    char spath[] = "A:\\GVS00.BIN", rpath[] = "A:\\GVR00.BIN";
    unsigned id;
    for (id = 0; id < 100; ++id) {
        spath[6] = rpath[6] = (char)('0' + id / 10);
        spath[7] = rpath[7] = (char)('0' + id % 10);
        if (!exists(api, spath) && !exists(api, rpath))
            break;
    }
    if (id == 100)
        return -3;

    static const uint32_t sizes[] = {0xc0000u, 0x80000u, 0x40000u};
    for (unsigned i = 0; i < 3 && !g_buf; ++i) {
        g_buf = api->malloc(sizes[i], 0);
        g_cap = sizes[i];
    }
    if (!g_buf) {
        notice(api, "GEVG NO MEMORY", "", 1500);
        return -4;
    }
    api->bzero(g_buf, sizeof(struct gv_header));
    g_hdr = (struct gv_header *)g_buf;
    g_used = sizeof(struct gv_header);
    g_hdr->magic = MAGIC_GVR2;
    g_hdr->version = 2;
    g_hdr->bytes_used = g_used;
    g_hdr->start_ms = z50_ms();
    if (!z50_save(api, spath, g_hdr, sizeof(*g_hdr))) {
        api->free(g_buf);
        notice(api, "GEVG SD WRITE FAILED", spath, 2000);
        return -5;
    }
    notice(api, "GEVG V2 90S: MENU 10S", "THEN PLAY 4K MOVIE 15S", 2000);

    uint32_t begin = z50_ms();
    int video_notice = 0;
    while (!*api->stop_request) {
        uint32_t now = z50_ms();
        sample_queue();
        if (!video_notice && g_hdr->video_tex) {
            video_notice = 1;
            notice(api, "VIDEO DRAW CAPTURED", "KEEP PLAYING 5S", 800);
        }
        if (now - begin >= DURATION_MS || g_used + 4u * (2u * MAX_WORDS + 64u) > g_cap)
            break;
        api->tk_dly_tsk(5);
    }
    g_hdr->end_ms = z50_ms();
    g_hdr->status = *api->stop_request ? 2u : (z50_ms() - begin >= DURATION_MS ? 1u : 3u);
    int ok = z50_save(api, rpath, g_buf, g_used);
    char l1[] = "GV SAVED L000 P000 V000";
    put3(l1 + 10, g_hdr->lists); put3(l1 + 15, g_hdr->ppf); put3(l1 + 20, g_hdr->video_tex);
    api->free(g_buf);
    g_buf = 0;
    if (!*api->stop_request)
        notice(api, ok ? l1 : "GV SAVE FAIL", rpath, 3000);
    return ok ? 0 : -5;
}
