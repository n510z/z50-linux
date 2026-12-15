/* SPDX-License-Identifier: GPL-2.0 */
/*
 * Nikon Z50 Linux 3 — Userspace & Inter-Driver Media UAPI
 *   - /dev/z50-h264 : continuous hardware 4K H.264 decoder (41 fps @ 3840x2160)
 *   - /dev/z50-gevg : hardware 2D vector engine / NV12 -> Y0Y1UV scaler
 */
#ifndef Z50_MEDIA_UAPI_H
#define Z50_MEDIA_UAPI_H

#ifdef __KERNEL__
#include <linux/ioctl.h>
#include <linux/types.h>
#else
#include <stdint.h>
#include <sys/ioctl.h>
typedef uint32_t __u32;
typedef uint64_t __u64;
#endif

#define Z50_MEDIA_MAGIC 'Z'

/* --- /dev/z50-gevg --- */
struct z50_gevg_uapi_blit {
	__u32 src_dma_y;
	__u32 src_dma_uv;
	__u32 src_w;
	__u32 src_h;
	__u32 src_fmt;      /* 0x000=RGBA8888, 0x105=NV12, 0x106=Y0Y1UV */
	__u32 dst_dma;
	__u32 dst_w;
	__u32 dst_h;
	__u32 dst_fmt;
	__u32 rect_x;
	__u32 rect_y;
	__u32 rect_w;
	__u32 rect_h;
	__u32 elapsed_us;   /* out */
};

#define Z50_GEVG_IOC_BLIT _IOWR(Z50_MEDIA_MAGIC, 0x20, struct z50_gevg_uapi_blit)

/* --- /dev/z50-h264 --- */
#define Z50_H264_F_BLIT_LCD (1u << 0) /* Hardware GEVG NV12 -> 720x405 Y0Y1UV on LCD */

/* Opt in only after BANK_CAPS succeeds. STEP returns the cumulative count
 * of retired banks in input_offset and does not accept inline data. */
#define Z50_H264_CONTINUOUS (1u << 0)
struct z50_h264_feed {
	__u64 user_ptr;
	__u32 part;
	__u32 offset;
	__u32 len;
	__u32 last;
};
#define Z50_H264_IOC_BANK_CAPS _IOR(Z50_MEDIA_MAGIC, 0x14, __u32)
#define Z50_H264_IOC_FEED _IOW(Z50_MEDIA_MAGIC, 0x15, struct z50_h264_feed)

struct z50_h264_uapi_start {
	__u32 width;        /* coded width, e.g. 3840, 1920, 1280 (multiple of 16) */
	__u32 height;       /* coded height, e.g. 2160, 1088, 720 (multiple of 16) */
	__u32 lcd_dst_dma;  /* optional physical LCD buffer (e.g. 0xdfc00000) for F_BLIT_LCD */
	__u32 flags;
	__u32 input_cap;    /* out: max bytes per input bank (64 MiB) */
	__u32 pool_base;    /* out: physical base of h264_pool */
};

/*
 * Feed Annex-B stream chunk into input bank 0 (at offset `input_offset`) or step
 * next picture when `data_len == 0` (continuing from already-uploaded stream).
 */
struct z50_h264_uapi_step {
	__u64 user_ptr;     /* optional user buffer to copy into input bank before first frame */
	__u32 data_len;     /* bytes to copy (0 = continue decoding already-loaded bitstream) */
	__u32 input_offset; /* byte offset inside input bank 0 */
	__u32 flags;        /* Z50_H264_F_BLIT_LCD */
	/* Outputs */
	__u32 got_frame;    /* 1 if a decoded frame was produced */
	__u32 bank;
	__u32 y_dma;
	__u32 c_dma;
	__u32 coded_width;
	__u32 coded_height;
	__u32 decode_us;
	__u32 blit_us;
};

#define Z50_H264_IOC_START  _IOWR(Z50_MEDIA_MAGIC, 0x10, struct z50_h264_uapi_start)
#define Z50_H264_IOC_STEP   _IOWR(Z50_MEDIA_MAGIC, 0x11, struct z50_h264_uapi_step)
#define Z50_H264_IOC_DRAIN  _IOWR(Z50_MEDIA_MAGIC, 0x12, struct z50_h264_uapi_step)
#define Z50_H264_IOC_STOP   _IO(Z50_MEDIA_MAGIC,   0x13)

#ifdef __KERNEL__
int z50_gevg_blit_nv12_to_lcd(u32 y_dma, u32 uv_dma, u32 src_w, u32 src_h,
			      u32 lcd_dst_dma, u32 *out_us);
#endif

#endif /* Z50_MEDIA_UAPI_H */
