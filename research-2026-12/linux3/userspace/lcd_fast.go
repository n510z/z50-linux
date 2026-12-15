package z50linux3

import "fmt"

// Nikon Z50 JDSDISP (LCD / HDMI display controller) physical register map
// verified from M10V SDK (__jdsdisp_grch.h, __jdsdisp_lch.h, im_disp.c)
// and Nikon Z50 C2.60 / r103-r109 camera runs.
const (
	LCDWidth  = 720
	LCDHeight = 480

	// Cortex-A7 L1 data cache line size (32 bytes, verified on Z50 r0p5).
	ArmL1CacheLineBytes = 32

	// JDSDISP MMIO bases
	JDSDISPBase     = 0x20140000
	JDSDISPLCHBase  = 0x20144000 // Main/Video layer (LCH) — supports NV12 (0x4204)
	JDSDISPGR0Base  = 0x20146000 // OSD / Graphics layer 0 (GRCH0)

	// GRCH0 register offsets relative to JDSDISPGR0Base (0x20146000)
	GR0OffTRG    = 0x0100 // Trigger / update shadow registers
	GR0OffIDT0   = 0x0200 // Input data format (0x00030000 = RGBA8888, 0x00034000 = Y0Y1UV)
	GR0OffISIZE  = 0x0400 // Input size: (height << 16) | width
	GR0OffSA     = 0x0480 // Start address bank 0
	GR0OffHGA    = 0x0580 // Horizontal global area (stride in bytes)
	GR0OffIPO    = 0x0640 // Input pixel byte order (0x03000102 for X11 BGRA -> RGBA8888)
	GR0OffY2R0   = 0x0840 // YCbCr->RGB matrix row 0 (MUST be neutralized for RGBA8888!)
	GR0OffY2R1   = 0x0844 // YCbCr->RGB matrix row 1
	GR0OffY2R2   = 0x0848 // YCbCr->RGB matrix row 2

	// GRCH0 direct RGBA8888 values (eliminates CPU BGRA->Y0Y1UV CSC loop)
	GR0IDTRGBA8888   = 0x00030000
	GR0IDTY0Y1UV     = 0x00034000
	GR0IPOBGRAtoRGBA = 0x03000102
	GR0StrideRGBA    = LCDWidth * 4 // 2880 bytes/row
	GR0StrideY0Y1UV  = LCDWidth * 2 // 1440 bytes/row

	// LCH register offsets relative to JDSDISPLCHBase (0x20144000)
	LCHOffTRG   = 0x0100 // Trigger / shadow commit
	LCHOffIDT0  = 0x0200 // Input data type (0x00034204 = YCbCr 4:2:0 semi-planar NV12)
	LCHOffISIZE = 0x0210 // Input size: (height << 16) | width
	LCHOffLYSA0 = 0x0240 // Luma start address bank 0 (+4 per bank 0..3)
	LCHOffLCSA0 = 0x0280 // Chroma start address bank 0 (+4 per bank 0..3)
	LCHOffLYHGA = 0x02c0 // Luma stride in bytes
	LCHOffLCHGA = 0x02c4 // Chroma stride in bytes
	LCHOffIBCTL = 0x02d0 // Input bank control (active bank index 0..3)
	LCHOffLRSZ0 = 0x0300 // Resize control enable
	LCHOffLRSZ1 = 0x0304 // Horizontal resize ratio: (N << 16) | M (scale = M/N)
	LCHOffLRSZ2 = 0x0308 // Vertical resize ratio:   (N << 16) | M (scale = M/N)
	LCHOffLDSTA = 0x0320 // Display start position: (Y << 16) | X

	LCHIDTNV12 = 0x00034204
)

// DirtyRowSpan represents a 32-byte cacheline-aligned byte range [Start, End)
// covering rows [MinRow, MaxRow] inclusive in a linear framebuffer.
type DirtyRowSpan struct {
	Start uint32
	End   uint32
}

// ComputeDirtyRowSpan maps a dirty row range [minRow, maxRow] in a framebuffer
// with strideBytes per row to a 32-byte cacheline-aligned byte span suitable for
// ARM __ARM_NR_cacheflush (0x0f0002).
func ComputeDirtyRowSpan(minRow, maxRow, height, strideBytes uint32) DirtyRowSpan {
	if height == 0 || strideBytes == 0 || minRow >= height || minRow > maxRow {
		return DirtyRowSpan{}
	}
	if maxRow >= height {
		maxRow = height - 1
	}
	rawStart := minRow * strideBytes
	rawEnd := (maxRow + 1) * strideBytes

	alignedStart := rawStart &^ (ArmL1CacheLineBytes - 1)
	alignedEnd := (rawEnd + ArmL1CacheLineBytes - 1) &^ (ArmL1CacheLineBytes - 1)
	return DirtyRowSpan{Start: alignedStart, End: alignedEnd}
}

// GR0RGBAConfig holds the exact GRCH0 register set for direct 32-bpp BGRA->RGBA
// scanout without CPU color-space conversion.
type GR0RGBAConfig struct {
	GRIDT0 uint32
	GRISIZ uint32
	GRHGA  uint32
	GRIPO  uint32
	GRSA   uint32
	// Identity Y2R coefficients (0x0100 = 1.0 in S2.8 fixed point per M10V JDSDISP)
	// so GRCH0 passes R/G/B unmodified if Y2R block remains in path.
	Y2R0 uint32
	Y2R1 uint32
	Y2R2 uint32
}

// BuildGR0RGBAConfig prepares GRCH0 registers for direct cached RGBA8888 scanout.
func BuildGR0RGBAConfig(fbPhysAddr, width, height uint32) (GR0RGBAConfig, error) {
	if width == 0 || height == 0 {
		return GR0RGBAConfig{}, fmt.Errorf("invalid GR0 dimensions %dx%d", width, height)
	}
	if fbPhysAddr&7 != 0 {
		return GR0RGBAConfig{}, fmt.Errorf("GR0 fbPhysAddr 0x%x must be 8-byte aligned", fbPhysAddr)
	}
	return GR0RGBAConfig{
		GRIDT0: GR0IDTRGBA8888,
		GRISIZ: (height << 16) | width,
		GRHGA:  width * 4,
		GRIPO:  GR0IPOBGRAtoRGBA,
		GRSA:   fbPhysAddr,
		// Identity diagonal (1.0 = 0x0100 in 16-bit halfwords)
		Y2R0: 0x00000100,
		Y2R1: 0x01000000,
		Y2R2: 0x00000100,
	}, nil
}

// LCHNV12Config holds validated JDSDISP LCH register values for zero-copy NV12
// video presentation (valid strictly for 0.5 <= scale <= 8.0, e.g. 720p -> 720x405).
type LCHNV12Config struct {
	LIDT0  uint32
	LISIZE uint32
	LYHGA  uint32
	LCHGA  uint32
	LRSZ0  uint32
	LRSZ1  uint32 // (srcW << 16) | dstW  -> scale = dstW / srcW
	LRSZ2  uint32 // (srcH << 16) | dstH  -> scale = dstH / srcH
	LDSTA  uint32 // (posY << 16) | posX
}

func gcdU32(a, b uint32) uint32 {
	for b != 0 {
		a, b = b, a%b
	}
	return a
}

// BuildLCHNV12Config validates the M10V JDSDISP LCH hardware scaler bounds
// (im_disp.c:1104: 0.5 <= M/N <= 8.0) and computes reduced rational LRSZ1/LRSZ2 registers.
// Returns an error for 1080p/4K -> 720x405 so callers cleanly route to GEVG instead.
func BuildLCHNV12Config(srcW, srcH, lumaStride, chromaStride uint32, dst LetterboxRect) (LCHNV12Config, error) {
	if srcW == 0 || srcH == 0 || dst.W == 0 || dst.H == 0 {
		return LCHNV12Config{}, fmt.Errorf("invalid LCH geometry src=%dx%d dst=%dx%d", srcW, srcH, dst.W, dst.H)
	}
	if srcW&1 != 0 || srcH&1 != 0 {
		return LCHNV12Config{}, fmt.Errorf("NV12 source %dx%d must have even dimensions", srcW, srcH)
	}
	if lumaStride < srcW || chromaStride < srcW {
		return LCHNV12Config{}, fmt.Errorf("NV12 strides (%d,%d) smaller than width %d", lumaStride, chromaStride, srcW)
	}
	// Strictly enforce JDSDISP LCH hardware limits: 0.5 <= dst/src <= 8.0
	if 2*dst.W < srcW || dst.W > 8*srcW {
		return LCHNV12Config{}, fmt.Errorf("LCH horizontal scale %d/%d (%.4fx) out of hardware [0.5, 8.0] range; use GEVG",
			dst.W, srcW, float64(dst.W)/float64(srcW))
	}
	if 2*dst.H < srcH || dst.H > 8*srcH {
		return LCHNV12Config{}, fmt.Errorf("LCH vertical scale %d/%d (%.4fx) out of hardware [0.5, 8.0] range; use GEVG",
			dst.H, srcH, float64(dst.H)/float64(srcH))
	}

	// Reduce M/N fractions so M and N fit comfortably in 16-bit LRSZ fields.
	gh := gcdU32(dst.W, srcW)
	gv := gcdU32(dst.H, srcH)
	hm, hn := dst.W/gh, srcW/gh
	vm, vn := dst.H/gv, srcH/gv

	// Enable resize block when scale != 1:1.
	var lrsz0 uint32
	if hm != hn || vm != vn {
		lrsz0 = 1
	}

	return LCHNV12Config{
		LIDT0:  LCHIDTNV12,
		LISIZE: (srcH << 16) | srcW,
		LYHGA:  lumaStride,
		LCHGA:  chromaStride,
		LRSZ0:  lrsz0,
		LRSZ1:  (hn << 16) | hm,
		LRSZ2:  (vn << 16) | vm,
		LDSTA:  (dst.Y << 16) | dst.X,
	}, nil
}
