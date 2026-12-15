/* SPDX-License-Identifier: GPL-2.0 */
/*
 * Nikon Z50 GEVG (SMAPH-F, 0x20180000) hardware 2D blitter & video downscaler.
 *
 * Verified on real Z50 hardware in r104 (submitted=16, result=0, GIC SPI 97):
 *   - Clock gate: 0x04280084 bit 28 (0 = running)
 *   - Resource lines: 0x04281000 +0x238 (acquire) / +0x138 (release) bits 8, 9, 11 (0xb00)
 *   - Command doorbells: ch0 (path) = 0x10d0, ch1 (draw) = 0x10e0
 *   - Busy bit: 0x20180058 bit 26; IRQ SPI 97 (GEVG_GP) cleared via 0x1020 = 0
 *
 * Solves two core bottlenecks:
 *   1. Full-frame desktop BGRA8888 -> Y0Y1UV (0x106) offload (eliminates CPU CSC).
 *   2. 4K (3840x2160) & 1080p (1920x1080) NV12 (0x105) -> 720x405 letterboxed LCD
 *      hardware downscale (JDSDISP LCH LRSZ1/LRSZ2 is hardware-limited to >= 0.5x!).
 */
#ifndef Z50_GEVG_BLIT_H
#define Z50_GEVG_BLIT_H

#ifdef __KERNEL__
#include <linux/types.h>
#else
#include <stdint.h>
typedef uint32_t u32;
typedef int32_t  s32;
typedef uint64_t u64;
#endif

/* SMAPH-F target / texture pixel formats verified from EG C2.60 & nikon-z50-gpu.h */
#define Z50_GEVG_FMT_RGBA8888       0x000u
#define Z50_GEVG_FMT_A8             0x018u
#define Z50_GEVG_FMT_NV12           0x105u /* Semi-planar Y + interleaved CbCr 4:2:0 */
#define Z50_GEVG_FMT_Y0Y1UV         0x106u /* Packed Y0,Y1,Cb,Cr 4:2:2 (LCD GR0 format) */
#define Z50_GEVG_FMT_Y0Y1UV_A8      0x107u /* Packed Y0,Y1,Cb,Cr + separate A8 at 0x1b5 */

/* Draw modes (reg 0x184) */
#define Z50_GEVG_MODE_TEX_BLIT      2u
#define Z50_GEVG_MODE_SOLID_FILL    8u
#define Z50_GEVG_MODE_MOD_BLIT      14u

/* GEVG register offsets for IRQ / busy / doorbells */
#define Z50_GEVG_REG_BUSY           0x0058u /* bit 26 = busy */
#define Z50_GEVG_BUSY_BIT           (1u << 26)
#define Z50_GEVG_REG_PSC_IRQ_CLR    0x001cu
#define Z50_GEVG_REG_PPF_IRQ_CLR    0x0c18u
#define Z50_GEVG_REG_GP_IRQ_CLR     0x1020u
#define Z50_GEVG_REG_CH0_TRIG       0x10d0u
#define Z50_GEVG_REG_CH1_TRIG       0x10e0u

struct z50_gevg_blit_req {
    /* Source texture */
    u32 src_dma_y;      /* Primary surface or NV12 Y plane (8-byte aligned) */
    u32 src_dma_uv;     /* NV12 UV plane (used only when src_fmt == Z50_GEVG_FMT_NV12) */
    u32 src_w;
    u32 src_h;
    u32 src_fmt;

    /* Destination surface */
    u32 dst_dma;        /* Target surface (8-byte aligned) */
    u32 dst_w;
    u32 dst_h;
    u32 dst_fmt;

    /* Destination rectangle inside dst surface (e.g. letterboxed 720x405 at y=37) */
    u32 rect_x;
    u32 rect_y;
    u32 rect_w;
    u32 rect_h;

    /* Path tessellation workspace (4 MiB aligned scratch inside gevg_pool) */
    u32 scratch_dma;
};

/*
 * Command list buffers (8-byte aligned lengths, <= 64 KiB each).
 * Both arrays are padded to even word counts so bytes % 8 == 0.
 */
struct z50_gevg_blit_cmd {
    u32 path[48];    /* offset 0   (192 B, 64-byte aligned) */
    u32 draw[80];    /* offset 192 (320 B, 64-byte aligned) */
    u32 path_bytes;
    u32 draw_bytes;
};

/* Convert fixed-point 16.16 signed ratio to SMAPH-F f24 (1.23.8) encoding */
u32 z50_gevg_f24_from_q16(s32 q16);

/* Build ch0 (path) + ch1 (draw) command lists for scaled textured blit + CSC */
int z50_gevg_build_blit(struct z50_gevg_blit_cmd *cmd,
                        const struct z50_gevg_blit_req *req);

/* Convenience helper: compute 16:9 letterboxed 4K/1080p NV12 -> 720x480 Y0Y1UV blit */
int z50_gevg_build_video_to_lcd(struct z50_gevg_blit_cmd *cmd,
                                u32 src_y_dma, u32 src_uv_dma,
                                u32 src_w, u32 src_h,
                                u32 lcd_dst_dma, u32 scratch_dma);

#endif /* Z50_GEVG_BLIT_H */
