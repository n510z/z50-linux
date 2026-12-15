package z50linux3

import "math"

// VideoDisplayRoute selects which Nikon Z50 EXPEED 6 display/2D hardware block
// should present a decoded NV12 video frame to the 720x480 LCD.
type VideoDisplayRoute int

const (
	// RouteLCH uses JDSDISP LCH (0x20144000) directly on the NV12 buffer (zero-copy).
	// Valid ONLY when both horizontal and vertical scale ratios satisfy 0.5 <= dst/src <= 8.0
	// per Socionext M10V im_disp.c:1104 (e.g. 720p 1280x720 -> 720x405 = 0.5625x).
	RouteLCH VideoDisplayRoute = iota

	// RouteGEVG uses GEVG / SMAPH-F (0x20180000) NV12 (0x105) -> Y0Y1UV (0x106)
	// hardware downscaler before scanout. Required for 1080p (0.375x) and 4K UHD (0.1875x)
	// where LCH hardware downscale cannot go below 0.5x.
	RouteGEVG
)

func (r VideoDisplayRoute) String() string {
	switch r {
	case RouteLCH:
		return "LCH_ZEROCOPY"
	case RouteGEVG:
		return "GEVG_DOWNSCALE"
	default:
		return "UNKNOWN"
	}
}

// LetterboxRect describes an even-aligned destination rectangle inside the LCD canvas.
type LetterboxRect struct {
	X, Y, W, H uint32
}

// GEVGBlitPlan holds precomputed SMAPH-F f24 inverse texture matrix terms and
// destination geometry for hardware 2D scaling (0x20180000).
type GEVGBlitPlan struct {
	Route  VideoDisplayRoute
	SrcW   uint32
	SrcH   uint32
	DstW   uint32
	DstH   uint32
	Rect   LetterboxRect
	ScaleX float64 // src_w / rect.W (inverse texel step)
	ScaleY float64 // src_h / rect.H (inverse texel step)
	F24SX  uint32  // SMAPH-F f24(ScaleX)
	F24SY  uint32  // SMAPH-F f24(ScaleY)
	F24TX  uint32  // SMAPH-F f24(-rect.X * ScaleX)
	F24TY  uint32  // SMAPH-F f24(-rect.Y * ScaleY)
}

// FloatToSMAPHF24 encodes a float64 into the 24-bit floating-point format
// used by the SMAPH-F / GEVG (0x20180000) 3x3 texture matrix registers
// (verified against EG C2.60 FUN_1031cc04 and r104 GEVG hardware probe):
//
//	bit 23    : sign
//	bits 22:16: 7-bit biased exponent (bias = 63, so 1.0 -> exp 63 = 0x3f -> 0x003f0000)
//	bits 15:0 : 16-bit fractional significand (implicit leading 1)
func FloatToSMAPHF24(v float64) uint32 {
	if v == 0 || math.IsNaN(v) {
		return 0
	}
	var sign uint32
	if v < 0 {
		sign = 1 << 23
		v = -v
	}
	if math.IsInf(v, 1) {
		return sign | 0x007fffff
	}
	frac, exp := math.Frexp(v) // v = frac * 2^exp, frac in [0.5, 1.0)
	// Normalize to [1.0, 2.0): m = frac * 2, e = exp - 1
	m := frac * 2.0
	biased := (exp - 1) + 63
	if biased <= 0 {
		return 0
	}
	if biased >= 127 {
		return sign | 0x007fffff
	}
	mant := uint32(math.Round((m - 1.0) * 65536.0))
	if mant >= 0x10000 {
		mant = 0
		biased++
		if biased >= 127 {
			return sign | 0x007fffff
		}
	}
	return sign | (uint32(biased) << 16) | (mant & 0xffff)
}

// ComputeLetterbox calculates an even-aligned aspect-preserving rectangle inside
// dstW x dstH. Even alignment is required for 4:2:2 Y0Y1UV (X, W) and 4:2:0 NV12 (Y, H).
func ComputeLetterbox(srcW, srcH, dstW, dstH uint32) LetterboxRect {
	if srcW == 0 || srcH == 0 || dstW == 0 || dstH == 0 {
		return LetterboxRect{}
	}
	// Compare srcW/srcH vs dstW/dstH via integer cross-multiplication.
	var w, h uint32
	if uint64(srcW)*uint64(dstH) >= uint64(dstW)*uint64(srcH) {
		// Source is wider than destination -> fit width, letterbox top/bottom.
		w = dstW &^ 1
		h = uint32((uint64(w) * uint64(srcH)) / uint64(srcW))
	} else {
		// Source is taller -> fit height, pillarbox left/right.
		h = dstH &^ 1
		w = uint32((uint64(h) * uint64(srcW)) / uint64(srcH))
	}
	// Align X, Y, W to even pixel boundaries for Y0Y1UV 4:2:2 macro-pixels.
	w &^= 1
	if w == 0 {
		w = 2
	}
	if h == 0 {
		h = 1
	}
	x := ((dstW - w) / 2) &^ 1
	y := ((dstH - h) / 2) &^ 1
	return LetterboxRect{X: x, Y: y, W: w, H: h}
}

// PlanVideoDisplay selects between JDSDISP LCH zero-copy and GEVG hardware
// downscaling and computes the SMAPH-F f24 inverse texture matrix parameters.
func PlanVideoDisplay(srcW, srcH, dstW, dstH uint32) GEVGBlitPlan {
	rect := ComputeLetterbox(srcW, srcH, dstW, dstH)
	plan := GEVGBlitPlan{
		SrcW: srcW,
		SrcH: srcH,
		DstW: dstW,
		DstH: dstH,
		Rect: rect,
	}
	if rect.W == 0 || rect.H == 0 {
		plan.Route = RouteGEVG
		return plan
	}

	// JDSDISP LCH hardware scaler limit (im_disp.c:1104): 0.5 <= M/N <= 8.0.
	// Use exact integer check: dst >= src/2 (i.e. 2*dst >= src) and dst <= 8*src.
	canLCH := (2*rect.W >= srcW && rect.W <= 8*srcW) &&
		(2*rect.H >= srcH && rect.H <= 8*srcH)
	if canLCH {
		plan.Route = RouteLCH
	} else {
		plan.Route = RouteGEVG
	}

	plan.ScaleX = float64(srcW) / float64(rect.W)
	plan.ScaleY = float64(srcH) / float64(rect.H)
	plan.F24SX = FloatToSMAPHF24(plan.ScaleX)
	plan.F24SY = FloatToSMAPHF24(plan.ScaleY)
	plan.F24TX = FloatToSMAPHF24(-float64(rect.X) * plan.ScaleX)
	plan.F24TY = FloatToSMAPHF24(-float64(rect.Y) * plan.ScaleY)
	return plan
}
