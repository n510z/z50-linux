/* Headless cost bench for the Z50 Snes9x 2005 core (same sources and z50_pcm_enabled
 * patch as linux4/tools/retro1/snes/build.py). MODE: 0 = sound off (v32 without PCM),
 * 1 = v32 path: 32040 Hz stereo mix + volume (write27) + mono31 to 16 kHz,
 * 2 = Stage A: core mixes at AUDIO_SAMPLE_RATE 16020 + volume + patched mono31 (16020 -> 16000).
 * bench_mark() brackets the measured frames. */
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include "libretro.h"
#if MODE == 2
#include "resample31_16k.h" /* linux4 resample31.h after apply_stageA.py */
#else
#include "resample31.h"
#endif

#ifndef MODE
#define MODE 1
#endif
#ifndef WARM
#define WARM 50
#endif
#ifndef FRAMES
#define FRAMES 50
#endif

extern const unsigned char rom8[];
extern const unsigned rom8_len;
int z50_pcm_enabled(void) { return MODE != 0; }

volatile unsigned bench_sink, bench_samples, bench_out;
#if MODE == 2
static struct rate31 st31 = {16020, 0, 0};
#else
static struct rate31 st31 = {32040, 0, 0};
#endif
static int16_t mono[8192], scaled[4096];
volatile int bench_gain = 100; /* write27 scales by the saved volume (100 on the test camera) */
#ifdef _WIN32
static FILE *bench_dump; /* x86 only: 16 kHz mono output, to compare modes by ear and by numbers */
#endif

__attribute__((noinline)) void bench_mark(int phase) { bench_sink += (unsigned)phase; __asm__ volatile("" ::: "memory"); }

static size_t batch(const int16_t *d, size_t frames) {
    bench_samples += (unsigned)frames;
#if MODE != 0
    size_t left = frames;
    while (left) { /* same steps as pcm27.h write27() + deliver31() */
        unsigned n = left > 1024 ? 1024 : (unsigned)left;
        int gain = bench_gain;
        for (unsigned i = 0; i < 2 * n; i++) scaled[i] = (int16_t)((int)d[i] * gain / 100);
        unsigned m = mono31(&st31, scaled, n, mono);
        bench_out += m; bench_sink += (unsigned)mono[m ? m - 1 : 0];
#ifdef _WIN32
        if (bench_dump) fwrite(mono, 2, m, bench_dump);
#endif
        d += 2 * n; left -= n;
    }
#endif
    return frames;
}
static void sample1(int16_t l, int16_t r) { int16_t p[2] = {l, r}; batch(p, 1); }
static bool env(unsigned cmd, void *data) {
    if (cmd == RETRO_ENVIRONMENT_SET_PIXEL_FORMAT) return true;
    (void)data; return false;
}
static void video(const void *d, unsigned w, unsigned h, size_t p) { (void)d; (void)w; (void)h; (void)p; }
static void poll(void) {}
static int16_t input(unsigned a, unsigned b, unsigned c, unsigned d) { (void)a; (void)b; (void)c; (void)d; return 0; }

#ifdef _WIN32
#include <windows.h>
static double now(void) { LARGE_INTEGER c, f; QueryPerformanceCounter(&c); QueryPerformanceFrequency(&f); return (double)c.QuadPart / f.QuadPart; }
#else
static double now(void) { return 0; } /* ARM bench: Unicorn counts instructions instead */
#endif

int main(void) {
    retro_set_environment(env); retro_set_video_refresh(video);
    retro_set_audio_sample(sample1); retro_set_audio_sample_batch(batch);
    retro_set_input_poll(poll); retro_set_input_state(input); retro_init();
    struct retro_game_info info = {.path = "TONE8.SFC", .data = rom8, .size = rom8_len, .meta = 0};
    if (!retro_load_game(&info)) { puts("load failed"); return 5; }
    for (int i = 0; i < WARM; i++) retro_run();
    unsigned s0 = bench_samples;
    bench_mark(1);
    double t0 = now();
    for (int i = 0; i < FRAMES; i++) retro_run();
    double t1 = now();
    bench_mark(2);
    printf("MODE=%d rate=%d frames=%d samples=%u out=%u sec=%.6f us_per_frame=%.1f\n", MODE,
#ifdef AUDIO_SAMPLE_RATE
           AUDIO_SAMPLE_RATE,
#else
           32040,
#endif
           FRAMES, bench_samples - s0, bench_out, t1 - t0, (t1 - t0) * 1e6 / FRAMES);
#if defined(_WIN32) && MODE != 0
    { /* 6 s of output after the measured part: out-m<MODE>.s16 (16 kHz mono S16LE) */
        char name[32]; snprintf(name, sizeof name, "out-m%d.s16", MODE);
        bench_dump = fopen(name, "wb");
        for (int i = 0; i < 300 && bench_dump; i++) retro_run();
        if (bench_dump) fclose(bench_dump);
    }
#endif
    return 0;
}
