/* Minimal libc for the Unicorn ARM bench. No syscalls except exit via svc (r7=1).
 * Only what the Snes9x 2005 core and bench.c reference. Not for the camera. */
#include <stddef.h>
#include <stdint.h>
#include <stdarg.h>
#include <time.h>

static unsigned char heap[48 << 20] __attribute__((aligned(16)));
static size_t brk_at;
void *malloc(size_t n) {
    size_t *p;
    n = (n + 15) & ~(size_t)15;
    if (brk_at + n + 16 > sizeof heap) return 0;
    p = (size_t *)(heap + brk_at);
    *p = n;
    brk_at += n + 16;
    return (unsigned char *)p + 16;
}
void free(void *p) { (void)p; }
void *memset(void *d, int c, size_t n) { unsigned char *p = d; while (n--) *p++ = (unsigned char)c; return d; }
void *memcpy(void *d, const void *s, size_t n) { unsigned char *a = d; const unsigned char *b = s; while (n--) *a++ = *b++; return d; }
void *memmove(void *d, const void *s, size_t n) {
    unsigned char *a = d; const unsigned char *b = s;
    if (a < b) while (n--) *a++ = *b++;
    else { a += n; b += n; while (n--) *--a = *--b; }
    return d;
}
void *calloc(size_t a, size_t b) { void *p = malloc(a * b); if (p) memset(p, 0, a * b); return p; }
void *realloc(void *p, size_t n) {
    void *q = malloc(n);
    if (p && q) { size_t old = *(size_t *)((unsigned char *)p - 16); memcpy(q, p, old < n ? old : n); }
    return q;
}
int memcmp(const void *x, const void *y, size_t n) {
    const unsigned char *a = x, *b = y;
    for (; n; n--, a++, b++) if (*a != *b) return *a - *b;
    return 0;
}
size_t strlen(const char *s) { size_t n = 0; while (s[n]) n++; return n; }
int strcmp(const char *a, const char *b) { while (*a && *a == *b) a++, b++; return (unsigned char)*a - (unsigned char)*b; }
int strncmp(const char *a, const char *b, size_t n) {
    for (; n; n--, a++, b++) { if (*a != *b) return (unsigned char)*a - (unsigned char)*b; if (!*a) break; }
    return 0;
}
int strcasecmp(const char *a, const char *b) {
    for (;; a++, b++) {
        int x = *a | 32 * (*a >= 'A' && *a <= 'Z'), y = *b | 32 * (*b >= 'A' && *b <= 'Z');
        if (x != y || !x) return x - y;
    }
}
int strncasecmp(const char *a, const char *b, size_t n) {
    for (; n; n--, a++, b++) {
        int x = *a | 32 * (*a >= 'A' && *a <= 'Z'), y = *b | 32 * (*b >= 'A' && *b <= 'Z');
        if (x != y || !x) return x - y;
    }
    return 0;
}
char *strcpy(char *d, const char *s) { char *r = d; while ((*d++ = *s++)); return r; }
char *strncpy(char *d, const char *s, size_t n) { size_t i = 0; for (; i < n && s[i]; i++) d[i] = s[i]; for (; i < n; i++) d[i] = 0; return d; }
char *strcat(char *d, const char *s) { strcpy(d + strlen(d), s); return d; }
char *strncat(char *d, const char *s, size_t n) { char *e = d + strlen(d); while (n-- && *s) *e++ = *s++; *e = 0; return d; }
char *strchr(const char *s, int c) { for (;; s++) { if (*s == (char)c) return (char *)s; if (!*s) return 0; } }
char *strrchr(const char *s, int c) { const char *r = 0; for (;; s++) { if (*s == (char)c) r = s; if (!*s) return (char *)r; } }
char *strstr(const char *h, const char *n) { size_t k = strlen(n); for (; *h; h++) if (!strncmp(h, n, k)) return (char *)h; return k ? 0 : (char *)h; }
char *strdup(const char *s) { char *d = malloc(strlen(s) + 1); return d ? strcpy(d, s) : 0; }
int toupper(int c) { return c >= 'a' && c <= 'z' ? c - 32 : c; }
int tolower(int c) { return c >= 'A' && c <= 'Z' ? c + 32 : c; }
int isspace(int c) { return c == ' ' || (c >= 9 && c <= 13); }
int isdigit(int c) { return c >= '0' && c <= '9'; }
int isalpha(int c) { return (c | 32) >= 'a' && (c | 32) <= 'z'; }
int isalnum(int c) { return isalpha(c) || isdigit(c); }
int isprint(int c) { return c >= 32 && c < 127; }
int abs(int x) { return x < 0 ? -x : x; }
long labs(long x) { return x < 0 ? -x : x; }
long strtol(const char *s, char **e, int base) {
    long v = 0; int neg = 0;
    while (isspace(*s)) s++;
    if (*s == '-' || *s == '+') neg = *s++ == '-';
    if (!base) base = 10;
    for (;; s++) {
        int d = isdigit(*s) ? *s - '0' : isalpha(*s) ? (*s | 32) - 'a' + 10 : 99;
        if (d >= base) break;
        v = v * base + d;
    }
    if (e) *e = (char *)s;
    return neg ? -v : v;
}
unsigned long strtoul(const char *s, char **e, int base) { return (unsigned long)strtol(s, e, base); }
int atoi(const char *s) { return (int)strtol(s, 0, 10); }
int bcmp(const void *a, const void *b, size_t n) { return memcmp(a, b, n); }
int raise(int sig) { (void)sig; return 0; }
time_t time(time_t *t) { if (t) *t = 0; return 0; }
static unsigned rnd = 1;
int rand(void) { rnd = rnd * 1103515245u + 12345u; return (int)((rnd >> 16) & 0x7fff); }
void srand(unsigned s) { rnd = s; }
void qsort(void *base, size_t n, size_t w, int (*cmp)(const void *, const void *)) {
    unsigned char *b = base, tmp[256];
    if (w > sizeof tmp) return;
    for (size_t i = 1; i < n; i++)
        for (size_t j = i; j && cmp(b + (j - 1) * w, b + j * w) > 0; j--) {
            memcpy(tmp, b + j * w, w); memcpy(b + j * w, b + (j - 1) * w, w); memcpy(b + (j - 1) * w, tmp, w);
        }
}

/* Output: keep the last formatted line in a buffer the runner reads by symbol. */
char bench_out_text[512];
int vsnprintf(char *d, size_t n, const char *f, va_list ap) {
    size_t o = 0;
    char tmp[24];
#define PUT(c) do { if (o + 1 < n) d[o] = (c); o++; } while (0)
    for (; *f; f++) {
        if (*f != '%') { PUT(*f); continue; }
        f++;
        while (*f == '-' || *f == '0' || (*f >= '1' && *f <= '9') || *f == '.' || *f == 'l' || *f == 'z' || *f == 'h') f++;
        if (*f == 's') { const char *s = va_arg(ap, const char *); while (s && *s) PUT(*s++); }
        else if (*f == 'd' || *f == 'u' || *f == 'x' || *f == 'X' || *f == 'c') {
            unsigned long v; int neg = 0, b = (*f == 'x' || *f == 'X') ? 16 : 10, k = 0;
            if (*f == 'c') { PUT((char)va_arg(ap, int)); continue; }
            if (*f == 'd') { long s = va_arg(ap, int); neg = s < 0; v = neg ? -s : s; } else v = va_arg(ap, unsigned);
            do { tmp[k++] = "0123456789abcdef"[v % b]; v /= b; } while (v);
            if (neg) PUT('-');
            while (k) PUT(tmp[--k]);
        } else if (*f == 'f') {
            double x = va_arg(ap, double); long ip = (long)x; long fr = (long)((x - ip) * 1000000); int k = 0;
            if (x < 0) { PUT('-'); ip = -ip; fr = -fr; }
            do { tmp[k++] = '0' + ip % 10; ip /= 10; } while (ip);
            while (k) PUT(tmp[--k]);
            PUT('.');
            for (long m = 100000; m; m /= 10) PUT('0' + (fr / m) % 10);
        } else PUT(*f);
    }
    if (n) d[o < n ? o : n - 1] = 0;
    return (int)o;
#undef PUT
}
int snprintf(char *d, size_t n, const char *f, ...) { va_list ap; va_start(ap, f); int r = vsnprintf(d, n, f, ap); va_end(ap); return r; }
int sprintf(char *d, const char *f, ...) { va_list ap; va_start(ap, f); int r = vsnprintf(d, 4096, f, ap); va_end(ap); return r; }
int printf(const char *f, ...) { va_list ap; va_start(ap, f); int r = vsnprintf(bench_out_text, sizeof bench_out_text, f, ap); va_end(ap); return r; }
int puts(const char *s) { strncpy(bench_out_text, s, sizeof bench_out_text - 1); return 0; }
int timespec_get(struct timespec *t, int b) { t->tv_sec = 0; t->tv_nsec = 0; return b; }
void abort(void) { for (;;) __asm__ volatile("udf #0"); }
void exit(int c) { register int r0 __asm__("r0") = c; register int r7 __asm__("r7") = 1; __asm__ volatile("svc #0" :: "r"(r0), "r"(r7)); for (;;) {} }

extern int main(void);
static unsigned char stack[1 << 20] __attribute__((aligned(16)));
__attribute__((naked, noreturn)) void _start(void) {
    __asm__ volatile("ldr sp, =%c0\n bl main\n bl exit\n" :: "i"(stack + sizeof stack));
}
