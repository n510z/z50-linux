// SPDX-License-Identifier: GPL-2.0
/*
 * Nikon Z50 GEVG (SMAPH-F, 0x20180000) hardware 2D blitter & 4K->LCD downscaler.
 *
 * Command stream encoding (verified against EG C2.60 FUN_10526c76 & nikon-z50-gpu.h):
 *   REG(first, count) : burst-write `count` consecutive 32-bit regs from `first`
 *   DATA(count)       : inline path segment/coordinate stream (opcode 2)
 */
#include "z50_gevg_blit.h"

#ifdef __KERNEL__
#include <linux/errno.h>
#include <linux/math64.h>
#include <linux/string.h>
#define GEVG_DIV64(a, b) ((u32)div_u64((a), (b)))
#else
#include <errno.h>
#include <string.h>
#define GEVG_DIV64(a, b) ((u32)((a) / (b)))
#endif

#define GEVG_REG(first, count)  (((u32)(first) << 16) | 0xf006u | ((((u32)(count)) - 1u) << 3))
#define GEVG_REG1(reg)          (((u32)(reg) << 16) | 0xf004u)
#define GEVG_DATA(count)        (2u | ((((u32)(count)) - 1u) << 3))
#define GEVG_ONE_F32            0x3f800000u
#define GEVG_PATH_KEY           0x00010085u

/*
 * SMAPH-F texture projective matrix uses 24-bit signed floating/fixed representation
 * observed in stock GV02 (e.g. 0x003f0000 = 1.0 in 1.7.16 / f24 format:
 * exp bias 63 in bits [22:16], mantissa in bits [15:0], sign in bit 23).
 *
 * Verified against z50_gevg_fill.c:60-62:
 *   0x003f0000 = +1.0  (sign=0, exp=0x3f=63, mant=0)
 *   0x0038999a = +0.009375.. scale factor
 *   0x0041eccd = +5.xxx translation
 */
u32 z50_gevg_f24_from_q16(s32 q16)
{
    u32 sign = 0;
    u32 mag;
    int exp = 63; /* bias for 1.0 = 0x3f0000 */

    if (q16 == 0)
        return 0;
    if (q16 < 0) {
        sign = 1u << 23;
        mag = (u32)(-q16);
    } else {
        mag = (u32)q16;
    }

    /* Normalize so implicit 1 sits at bit 16 (q16 == 0x10000 => exp=63, mant=0) */
    while (mag >= (1u << 17)) {
        mag >>= 1;
        exp++;
    }
    while (mag < (1u << 16)) {
        mag <<= 1;
        exp--;
    }
    if (exp <= 0)
        return 0;
    if (exp > 127)
        exp = 127;

    return sign | ((u32)exp << 16) | (mag & 0xffffu);
}

static int push(u32 *buf, u32 max_words, u32 *idx, u32 val)
{
    if (*idx >= max_words)
        return -ENOSPC;
    buf[(*idx)++] = val;
    return 0;
}

int z50_gevg_build_blit(struct z50_gevg_blit_cmd *cmd,
                        const struct z50_gevg_blit_req *req)
{
    u32 p = 0, d = 0;
    s32 sx_q16, sy_q16, tx_q16, ty_q16;
    u32 sx_f24, sy_f24, tx_f24, ty_f24;
    u32 x0, y0, x1, y1;

    if (!cmd || !req)
        return -EINVAL;
    if (!req->src_dma_y || !req->dst_dma || !req->scratch_dma)
        return -EINVAL;
    if ((req->src_dma_y | req->dst_dma | req->scratch_dma) & 7u)
        return -EINVAL;
    if (req->src_fmt == Z50_GEVG_FMT_NV12 && (!req->src_dma_uv || (req->src_dma_uv & 7u)))
        return -EINVAL;
    if (!req->src_w || !req->src_h || !req->dst_w || !req->dst_h ||
        !req->rect_w || !req->rect_h)
        return -EINVAL;
    if (req->rect_x + req->rect_w > req->dst_w ||
        req->rect_y + req->rect_h > req->dst_h)
        return -EINVAL;

    memset(cmd, 0, sizeof(*cmd));

    x0 = req->rect_x;
    y0 = req->rect_y;
    x1 = req->rect_x + req->rect_w;
    y1 = req->rect_y + req->rect_h;

    /* --- Channel 0: rectangular path covering [x0..x1, y0..y1] --- */
    push(cmd->path, 48, &p, GEVG_REG(0x41, 9));
    push(cmd->path, 48, &p, GEVG_ONE_F32); push(cmd->path, 48, &p, 0); push(cmd->path, 48, &p, 0);
    push(cmd->path, 48, &p, 0); push(cmd->path, 48, &p, GEVG_ONE_F32); push(cmd->path, 48, &p, 0);
    push(cmd->path, 48, &p, 0); push(cmd->path, 48, &p, 0); push(cmd->path, 48, &p, GEVG_ONE_F32);

    push(cmd->path, 48, &p, GEVG_REG1(0x03)); push(cmd->path, 48, &p, 5); /* 5 segments */
    push(cmd->path, 48, &p, GEVG_REG1(0x05)); push(cmd->path, 48, &p, 8); /* 8 int coords */
    push(cmd->path, 48, &p, GEVG_REG(0x5e, 2));
    push(cmd->path, 48, &p, GEVG_ONE_F32);
    push(cmd->path, 48, &p, 0);
    push(cmd->path, 48, &p, GEVG_REG1(0x65)); push(cmd->path, 48, &p, 0x00000100u);
    /* Path tessellation scratch workspace (matches stock GV02 reg 0x80..0x84) */
    push(cmd->path, 48, &p, GEVG_REG(0x80, 5));
    push(cmd->path, 48, &p, req->scratch_dma);
    push(cmd->path, 48, &p, 0);
    push(cmd->path, 48, &p, 0x10u);
    push(cmd->path, 48, &p, ((req->dst_h << 2) << 16) | (req->dst_w << 2));
    push(cmd->path, 48, &p, 0);

    /* Inline path segments: MOVE_TO, LINE_TO, LINE_TO, LINE_TO, CLOSE */
    push(cmd->path, 48, &p, GEVG_REG1(0x06)); push(cmd->path, 48, &p, 1);
    push(cmd->path, 48, &p, GEVG_DATA(2));
    push(cmd->path, 48, &p, 0x04040402u);
    push(cmd->path, 48, &p, 0);
    push(cmd->path, 48, &p, 0x10000u | GEVG_DATA(8));
    push(cmd->path, 48, &p, x0); push(cmd->path, 48, &p, y0);
    push(cmd->path, 48, &p, x1); push(cmd->path, 48, &p, y0);
    push(cmd->path, 48, &p, x1); push(cmd->path, 48, &p, y1);
    push(cmd->path, 48, &p, x0); push(cmd->path, 48, &p, y1);
    push(cmd->path, 48, &p, GEVG_REG1(0x85)); push(cmd->path, 48, &p, GEVG_PATH_KEY);
    if (p & 1u)
        push(cmd->path, 48, &p, 0); /* pad to 8-byte boundary */
    cmd->path_bytes = p * 4u;

    /*
     * --- Channel 1: normalized [0.0..1.0] texture inverse-mapping matrix (dst -> UV) ---
     * Verified against stock C2.60 GV02 in z50_gevg_fill.c:61-62:
     *   0x0038999a = +1/80 = +0.0125, 0x00c1f4cd = -626/80 = -7.825
     *   u = (dst_x - rect_x) / rect_w = (1/rect_w)*dst_x + (-rect_x/rect_w)
     *   v = (dst_y - rect_y) / rect_h = (1/rect_h)*dst_y + (-rect_y/rect_h)
     */
    sx_q16 = (s32)GEVG_DIV64(1ULL << 16, req->rect_w);
    sy_q16 = (s32)GEVG_DIV64(1ULL << 16, req->rect_h);
    tx_q16 = -(s32)GEVG_DIV64((u64)req->rect_x << 16, req->rect_w);
    ty_q16 = -(s32)GEVG_DIV64((u64)req->rect_y << 16, req->rect_h);

    sx_f24 = z50_gevg_f24_from_q16(sx_q16);
    sy_f24 = z50_gevg_f24_from_q16(sy_q16);
    tx_f24 = z50_gevg_f24_from_q16(tx_q16);
    ty_f24 = z50_gevg_f24_from_q16(ty_q16);

    /* Target geometry & clip */
    push(cmd->draw, 80, &d, GEVG_REG(0x1a2, 3));
    push(cmd->draw, 80, &d, req->dst_fmt);
    push(cmd->draw, 80, &d, (req->dst_h << 16) | req->dst_w);
    push(cmd->draw, 80, &d, req->dst_dma);
    push(cmd->draw, 80, &d, GEVG_REG1(0x1a5)); push(cmd->draw, 80, &d, 1);

    push(cmd->draw, 80, &d, GEVG_REG(0xc0, 2));
    push(cmd->draw, 80, &d, (req->dst_w - 1u) << 16);
    push(cmd->draw, 80, &d, (req->dst_h - 1u) << 16);

    /* 3x3 texture coordinate matrix at 0x10c..0x114 + matrix enable 0x115 */
    push(cmd->draw, 80, &d, GEVG_REG(0x10c, 9));
    push(cmd->draw, 80, &d, sx_f24); push(cmd->draw, 80, &d, 0);      push(cmd->draw, 80, &d, tx_f24);
    push(cmd->draw, 80, &d, 0);      push(cmd->draw, 80, &d, sy_f24); push(cmd->draw, 80, &d, ty_f24);
    push(cmd->draw, 80, &d, 0);      push(cmd->draw, 80, &d, 0);      push(cmd->draw, 80, &d, 0x003f0000u);
    push(cmd->draw, 80, &d, GEVG_REG1(0x115)); push(cmd->draw, 80, &d, 0x01000000u);

    /* Texture descriptor (stride/size 0x158, size 0x152, format 0x156, base DMA 0x155, NV12 UV 0x15a) */
    push(cmd->draw, 80, &d, GEVG_REG1(0x158)); push(cmd->draw, 80, &d, (req->src_w << 16) | req->src_h);
    push(cmd->draw, 80, &d, GEVG_REG1(0x152)); push(cmd->draw, 80, &d, (req->src_w << 16) | req->src_h);
    push(cmd->draw, 80, &d, GEVG_REG1(0x156)); push(cmd->draw, 80, &d, req->src_fmt);
    push(cmd->draw, 80, &d, GEVG_REG1(0x140)); push(cmd->draw, 80, &d, 0x00210002u);
    push(cmd->draw, 80, &d, GEVG_REG1(0x155)); push(cmd->draw, 80, &d, req->src_dma_y);
    if (req->src_fmt == Z50_GEVG_FMT_NV12) {
        push(cmd->draw, 80, &d, GEVG_REG1(0x15a));
        push(cmd->draw, 80, &d, req->src_dma_uv);
    }
    push(cmd->draw, 80, &d, GEVG_REG1(0x153)); push(cmd->draw, 80, &d, 1);
    push(cmd->draw, 80, &d, GEVG_REG1(0x143)); push(cmd->draw, 80, &d, 1);

    /* Textured blit mode, opaque blend, bind path scratch & trigger DRAW */
    push(cmd->draw, 80, &d, GEVG_REG1(0x184)); push(cmd->draw, 80, &d, Z50_GEVG_MODE_TEX_BLIT);
    push(cmd->draw, 80, &d, GEVG_REG1(0x1a0)); push(cmd->draw, 80, &d, 0);
    push(cmd->draw, 80, &d, GEVG_REG(0xa0, 6));
    push(cmd->draw, 80, &d, req->scratch_dma);
    push(cmd->draw, 80, &d, 0);
    push(cmd->draw, 80, &d, 0x10u);
    push(cmd->draw, 80, &d, ((req->dst_h << 2) << 16) | (req->dst_w << 2));
    push(cmd->draw, 80, &d, 0);
    push(cmd->draw, 80, &d, 2);

    push(cmd->draw, 80, &d, GEVG_REG1(0xa6));  push(cmd->draw, 80, &d, GEVG_PATH_KEY);
    push(cmd->draw, 80, &d, GEVG_REG1(0x1a6)); push(cmd->draw, 80, &d, 1); /* DRAW */
    push(cmd->draw, 80, &d, GEVG_REG1(0x08));  push(cmd->draw, 80, &d, 1); /* FLUSH/IRQ */
    if (d & 1u)
        push(cmd->draw, 80, &d, 0);
    cmd->draw_bytes = d * 4u;
    return 0;
}

int z50_gevg_build_video_to_lcd(struct z50_gevg_blit_cmd *cmd,
                                u32 src_y_dma, u32 src_uv_dma,
                                u32 src_w, u32 src_h,
                                u32 lcd_dst_dma, u32 scratch_dma)
{
    struct z50_gevg_blit_req req = {
        .src_dma_y   = src_y_dma,
        .src_dma_uv  = src_uv_dma,
        .src_w       = src_w,
        .src_h       = src_h,
        .src_fmt     = Z50_GEVG_FMT_NV12,
        .dst_dma     = lcd_dst_dma,
        .dst_w       = 720,
        .dst_h       = 480,
        .dst_fmt     = Z50_GEVG_FMT_Y0Y1UV,
        /* 16:9 letterbox inside 720x480 3:2 LCD: 720x405 centered at y=37 */
        .rect_x      = 0,
        .rect_y      = 37,
        .rect_w      = 720,
        .rect_h      = 405,
        .scratch_dma = scratch_dma,
    };
    return z50_gevg_build_blit(cmd, &req);
}
