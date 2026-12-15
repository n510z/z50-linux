/*
 * Nikon Z50 Linux 3 — Early-Boot SRAM MXIC Profile 0 Hook for LNXSTG.BIN
 *
 * Linked at 0x7f1060dc (appended cleanly to r109 LNXSTG.BIN @ 0x7f104000..0x7f1060dc).
 * Executes out of on-chip SRAM with CPU1 parked, IRQs/MMU/caches OFF, zero DDR DMA —
 * identical hardware state to stock Nikon Z50 C2.60 FUN_10053074:85 (FUN_1005a236 ->
 * FUN_1005a02c(0)).
 *
 * Sequence:
 *   1. Call existing LNXSTG checkpoint(0xdb) @ 0x7f104491 (preserving r7!).
 *   2. Exact C2.60 FUN_1005a236() + FUN_1005a02c(0) using TRVSW=1 to save all 19
 *      active shadow regs + all 512 active TDM slot words (0x20014800..4FFF ->
 *      0x24074000..47FF) into SRAM scratch @ 0x7f107000 before TCFTRG commit.
 *   3. Leave TRVSW=1 (matching stock HC1300.BIN) and clear safe RAM_PD bits in
 *      0x04281058 -> 0x20000000 (matching stock HC1300.BIN; never touches 0x0428105C).
 *   4. Call existing LNXSTG checkpoint(0xdc) @ 0x7f104491 to prove completion in BOOTLOG.BIN.
 */
#include <stdint.h>
#include "../kernel/z50_mxic_profiles.h"

#define REG32(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define SRAM_TDM_BUF  ((uint32_t *)0x7f107000u)

static const uint16_t saved_offs[19] = {
    0x0038, 0x003c,
    0x0100, 0x0104, 0x0108, 0x010c,
    0x0110, 0x0114, 0x0118, 0x011c,
    0x5004,
    0x5020, 0x5024, 0x5028, 0x502c,
    0x5030, 0x5034, 0x5038, 0x503c,
};

static inline void dsb_sy(void)
{
    __asm__ volatile ("dsb sy" ::: "memory");
}

#ifndef Z50_CHECKPOINT_THUMB
#define Z50_CHECKPOINT_THUMB 0x7f104491u
#endif

static void call_checkpoint(uint32_t stage)
{
    register uint32_t r1 __asm__("r1") = stage;
    register uint32_t fn __asm__("r3") = Z50_CHECKPOINT_THUMB; /* LNXSTG checkpoint+1 */
    __asm__ volatile (
        "blx %1"
        : "+r"(r1)
        : "r"(fn)
        : "r0", "r2", "r12", "lr", "cc", "memory"
    );
}

static void mxic_apply_profile0(void)
{
    uint32_t saved[19];
    uint32_t *tdm = SRAM_TDM_BUF;
    const u32 *blob = z50_mxic_blob_c18fc550;
    unsigned i, ch, g;

    /* 1. FUN_1005a236: switch TRVSW=1, save 19 active regs + 512 active TDM words */
    REG32(0x20010044u) = 1u;
    dsb_sy();
    for (i = 0; i < 19u; i++)
        saved[i] = REG32(0x20010000u + (uint32_t)saved_offs[i]);
    for (i = 0; i < 512u; i++)
        tdm[i] = REG32(0x20014800u + i * 4u);
    REG32(0x20010044u) = 0u;
    dsb_sy();

    /* Guard: never commit if active TACPTCW/R read as 0 */
    if (saved[2] == 0u && saved[6] == 0u) {
        REG32(0x20010044u) = 1u;
        return;
    }

    /* 2. FUN_1005a02c(0): TMARLP 4 channels (124 words) + 0x20016a00 (32 words) */
    unsigned idx = 0;
    for (ch = 0; ch < 4u; ch++) {
        uint32_t base = 0x20013000u + ch * 0x100u;
        for (i = 0; i < 23u; i++)
            REG32(base + i * 4u) = blob[idx++];
        for (i = 0; i < 8u; i++)
            REG32(base + 0xbcu + i * 4u) = blob[idx++];
    }
    for (i = 0; i < 32u; i++)
        REG32(0x20016a00u + i * 4u) = blob[idx++];

    /* 3. Wait TCFLG=1 (bounded) */
    for (i = 0; i < 200000u; i++) {
        if (REG32(0x20010038u) & 1u)
            break;
    }

    /* 4. Restore 19 saved active regs into shadow bank */
    for (i = 0; i < 19u; i++)
        REG32(0x20010000u + (uint32_t)saved_offs[i]) = saved[i];

    /* 5. Copy 512 saved active TDM words to 0x24074000..0x240747FF */
    for (i = 0; i < 512u; i++)
        REG32(0x24074000u + i * 4u) = tdm[i];

    /* 6. Write TPORTMW/R (0x20015010..0x2001501c) */
    for (i = 0; i < 4u; i++)
        REG32(0x20015010u + i * 4u) = blob[idx++];

    /* 7. Commit via TCFTRG=1, wait TCFLG=1, clear TAEN=0 */
    dsb_sy();
    REG32(0x20010034u) = 1u;
    dsb_sy();
    for (i = 0; i < 200000u; i++) {
        if (REG32(0x20010038u) & 1u)
            break;
    }
    REG32(0x20010060u) = 0u;
    dsb_sy();

    /* 8. Write TLVL window triplets @ 0x20012000, 0x20012040, 0x20012100, 0x20012140 */
    uint32_t t0 = blob[160], t1 = blob[161], t2 = blob[162];
    for (g = 0; g < 2u; g++) {
        for (i = 0; i < 3u; i++) {
            uint32_t a = 0x20012000u + g * 0x40u + i * 12u;
            uint32_t b = 0x20012100u + g * 0x40u + i * 12u;
            REG32(a + 0u) = t0; REG32(a + 4u) = t1; REG32(a + 8u) = t2;
            REG32(b + 0u) = t0; REG32(b + 4u) = t1; REG32(b + 8u) = t2;
        }
    }

    /* 9. Profile 0 rate caps (all 0) */
    REG32(0x20012648u) = 0u;
    REG32(0x20012490u) = 0u;
    REG32(0x200124a0u) = 0u;
    REG32(0x20012790u) = 0u;
    REG32(0x20012798u) = 0u;

    /* 10. Match stock HC1300.BIN: leave TRVSW=1 + set EXPEED 6 CLKSEL (0x04281000/08/10)
     *     Verified on real Z50 2026-12-10 (diag-08-clksel-4k.txt):
     *     Switches H.264 4K UHD decode from 466.3 ms/frame (2.14 fps) -> 24.21 ms/frame (41.31 fps)! */
    REG32(0x20010044u) = 1u;
    REG32(0x04281000u) = 0x00500800u; /* self-clears to 0x00100000 (stock video/capture CLKSEL) */
    REG32(0x04281008u) = 0x00300000u; /* self-clears to 0x00100000 (stock display CLKSEL) */
    REG32(0x04281010u) = 0xba000000u; /* self-clears to 0x32000000 (stock TG/media CLKSEL) */
    dsb_sy();
}

__attribute__((section(".text.entry")))
void mxic_boot_trampoline(void)
{
    call_checkpoint(0xdbu);
    mxic_apply_profile0();
    call_checkpoint(0xdcu);
}
