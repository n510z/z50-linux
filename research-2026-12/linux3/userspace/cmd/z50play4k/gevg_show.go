package main

// GEVG video path proven with tools/gevg_lab.py (2026-12-10):
//   decoder NV12 bank -> 3 GEVG passes -> NV16 720x480 buffer -> JDSDISP LCH video layer.
// The stock C2.60 movie draw (GVR00 rec 105, gevg_video_ch*.bin) is replayed word for word;
// only addresses, texture size, path scale and the texture matrix are patched.
//   pass Y0 / Y1 : luma in two 1080-row bands (GEVG texture must stay < 4 MiB per plane)
//   pass C       : chroma plane read as an NV16 texture w x h/2 (fixes 4:2:0 -> 4:2:2)
// GEVG converts texture YUV -> RGB -> target YUV and clips in RGB, so the plane a pass
// does not need must be neutral grey (0x80): luma passes take CbCr from the grey plane,
// the chroma pass takes Y from it. Feeding the real C plane there (as before) clipped
// saturated colours: vertical stripes (Cb/Cr bytes used as Y) and luma bands from
// mismatched chroma rows (texture row r read chroma of picture row 2r).
// GEVG space is y-up (OpenVG): 0x41 is column-major [0]=sx [4]=sy [6]=tx [7]=ty.

import (
	_ "embed"
	"encoding/binary"
	"fmt"
	"math"
	"os"
	"sync/atomic"
	"syscall"
	"time"
	"unsafe"
)

//go:embed gevg_video_ch0.bin
var stockCh0Bytes []byte

//go:embed gevg_video_ch1.bin
var stockCh1Bytes []byte

const (
	gvArena     = 0xCD000000
	gvArenaSize = 0x800000
	gvScratch   = gvArena + 0x000000
	gvScratch2  = gvArena + 0x240000
	gvDummy     = gvArena + 0x740000 // 720x480 NV16 sink (PRIV in the lab ends at +0x738c00)
	gvLists     = gvArena + 0x7f0000 // pass k: ch0 at +k*0x2000, ch1 at +k*0x2000+0x1000
	gvEngine    = 0x20180000
	gvClkStop   = 0x04280084
	gvRes       = 0x04281000

	lchRegs  = 0x20144000 // LCH: LTRG +0x100, LIDT0 +0x200, LISIZE +0x204, LYSA0 +0x210, LCSA0 +0x220
	gr0Regs  = 0x20146000 // GR0 (desktop OSD0): GRALP +0x880
	lchBufs  = 0xdfe00000 // inside reserved region@dfc00000 (4 MiB, no-map)
	lcdW     = 720
	lcdH     = 480
	tex4MiB  = 4 << 20
	pathTy   = 0x43dd7fff // stock 0x41[7] (~443.0)
	stockTex = 0x053002b0 // stock texture size 1328x688
	// grey plane for the unused half of every pass: 3840x1080 bytes of 0x80, put at the
	// end of decoder input window 0 (pool base + 60 MiB; streams are limited to 60 MiB)
	greyOff   = 60 << 20
	greyBytes = 3840 * 1080
)

type physWin struct {
	mem []byte
	off uintptr
}

func mapPhys(fd int, phys, size uintptr) (*physWin, error) {
	base := phys &^ 0xfff
	off := phys - base
	n := (size + off + 0xfff) &^ 0xfff
	m, err := syscall.Mmap(fd, int64(base), int(n), syscall.PROT_READ|syscall.PROT_WRITE, syscall.MAP_SHARED)
	if err != nil {
		return nil, fmt.Errorf("mmap %#x+%#x: %w", phys, size, err)
	}
	return &physWin{mem: m, off: off}, nil
}

func (w *physWin) p(o uintptr) *uint32 { return (*uint32)(unsafe.Pointer(&w.mem[w.off+o])) }
func (w *physWin) rd(o uintptr) uint32 { return atomic.LoadUint32(w.p(o)) }
func (w *physWin) wr(o uintptr, v uint32) {
	atomic.StoreUint32(w.p(o), v)
}

// fill/copy with aligned 32-bit stores only (device/uncached mapping: no memmove).
func (w *physWin) fill(o uintptr, words int, v uint32) {
	for i := 0; i < words; i++ {
		*w.p(o + uintptr(i)*4) = v
	}
	atomic.StoreUint32(w.p(o), v)
}

func (w *physWin) put(o uintptr, words []uint32) {
	for i, v := range words {
		*w.p(o + uintptr(i)*4) = v
	}
	atomic.LoadUint32(w.p(o)) // barrier
}

func f32(x float64) uint32 { return math.Float32bits(float32(x)) }

func f24(x float64) uint32 {
	if x == 0 {
		return 0
	}
	var s uint32
	if x < 0 {
		s, x = 1<<23, -x
	}
	e := 63
	for x >= 2.0 {
		x /= 2
		e++
	}
	for x < 1.0 {
		x *= 2
		e--
	}
	return s | uint32(e)<<16 | uint32(math.Round((x-1.0)*65536))&0xffff
}

func words(b []byte) []uint32 {
	out := make([]uint32, len(b)/4)
	for i := range out {
		out[i] = binary.LittleEndian.Uint32(b[i*4:])
	}
	return out
}

// walk calls fn(reg, index, count) for each register value; reg = -1 marks an inline DATA block.
func walk(l []uint32, fn func(reg, i, n int)) {
	for i := 0; i < len(l); {
		h := l[i]
		i++
		if h == 0 {
			continue
		}
		op, cnt, reg := int(h&7), int((h>>3)&255)+1, int(h>>16)
		if op == 2 {
			fn(-1, i, cnt)
			i += cnt
			continue
		}
		for k := 0; k < cnt && i+k < len(l); k++ {
			if op == 6 {
				fn(reg+k, i+k, 1)
			} else {
				fn(reg, i+k, 1)
			}
		}
		i += cnt
	}
}

type gvPass struct {
	texY, texC uint32 // texture planes (Y, interleaved CbCr)
	w, h       int    // texture size
	dstY, dstC uint32 // NV16 target planes
	r0, n, ext float64
	band       bool
	chroma     bool // pass C: identity colour matrices, CbCr pass through untouched
	lumaOnly   bool // luma pass reading CbCr from the Y plane itself: YUV->RGB uses Y only
	rgba       bool // pass C as a 32bpp premultiplied texture (see rgbaChromaLists)
	ow, oh     int  // picture size in the target (0 = stock 720x405)
	crw, crh   int  // rgba pass: chroma rectangle in 32bpp target pixels (0 = 180x405, NV16)
}

// LCH output scaling (2026-12-11, tools/lch_probe.py rsz proven): LCH reads NV12 (IFMT=4) and
// scales by M/N (LRSZ +0x400..0x408, bilinear, 1/2..8) on its own. With lcdOutW = S the GEVG
// passes draw an S x T picture (T = 405*S/720) into the same 720-stride buffers, chroma as NV12
// (T/2 rows), and LCH stretches it to 720x405: fewer GEVG output pixels. Picture rows stay
// anchored at y-up row 38 (memory rows 442-T..441), so only the LCH start addresses move.
var lcdOutW int

type lcdOut struct{ s, t, tc, m, n int }

func lcdOutGeom() (lcdOut, error) {
	s := lcdOutW
	if s%4 != 0 || s < 360 || s > 720 {
		return lcdOut{}, fmt.Errorf("-lcdw %d: must be a multiple of 4 in 360..720", s)
	}
	g, a, b := 720, s, 0
	for b = a; b != 0; {
		g, b = b, g%b
	}
	m, n := 720/g, s/g
	if m > 31 || n > 31 {
		return lcdOut{}, fmt.Errorf("-lcdw %d: LCH ratio %d/%d needs M,N <= 31", s, m, n)
	}
	t := (405*n + m/2) / m
	return lcdOut{s: s, t: t, tc: (t + 1) / 2, m: m, n: n}, nil
}

// Fast paths (2026-12-11, -fastluma / -rgbac, measured with tools/gevg_lab.py rgba):
// fastLuma: luma bands take their CbCr plane from the Y band itself (same addresses, so the
// texture fetches hit the same lines) and the YUV->RGB matrix drops the Cb/Cr terms, so
// R = G = B = Y and Y' = Y exactly; no grey plane traffic.
// rgbaChroma: the NV12 C plane (3840x1080 bytes) is read as a 960x1080 32bpp texture and
// drawn into the NV16 UV plane seen as a 180x480 32bpp target: 4x fewer output pixels.
// Texture 0x156 = 0x1b0120 (0x20 = premultiplied, byte55 = 1 byte order) and 0x184
// lane 4 = 0x10000 (premultiplied target) give an exact 4-byte copy except that bytes 0
// and 2 trade places: Cb of two neighbouring CbCr pairs swap, a 1-sample chroma jitter.
var fastLuma, rgbaChroma bool

var lumaMatrix = map[uint32]uint32{
	0x007a8000: 0, // Cb->G
	0x001671c6: 0, // Cr->R | Cb->B
	0x00000749: 0, // Cr->G
}

// Colour matrices of the stock list (GVR00 rec 105). 0x171 (4 words) = YUV->RGB, two
// 12-bit fields per word, 11-bit two's complement, 1.0 = 256: Cb->G -88, Cr->R 359,
// Cb->B 454, Cr->G -183, Y 256. 0x1c1 (9 words) = the same 4 words + RGB->YCbCr with
// 1.0 = 1024 (Y 306/601/117, Cb -173/-339/512, Cr 512/-429/-83, +128 implied).
// For the chroma pass (Y texture = grey 128) they become R = Cr, G = 128, B = Cb and
// Cb' = 128 + (1023 B - 1024 G)/1024, Cr' = 128 + (1023 R - 1024 G)/1024, so CbCr
// survive with no RGB clipping. Luma passes keep the stock matrices (CbCr = 128 there).
// noIdentity keeps the stock matrices in the chroma pass too (-stockcm, for comparison).
var noIdentity bool

// lutMode replaces the stock 0x186 = 0x10f in every pass. 0x10f runs the texture through
// the sRGB LUTs of 0x188 (degamma -> linear blend -> gamma): luma came out 1 low and the
// CbCr carried in R/B by the chroma pass were bent. 0x108 (as in the stock GUI blits)
// skips them: 8-bar test exact for Y, Cb and Cr (2026-12-11). -lut 0x10f = stock.
var lutMode uint32 = 0x108

var chromaMatrix = map[uint32]uint32{
	0x007a8000: 0x000000, // Cb->G 0 | 0
	0x001671c6: 0x100100, // Cr->R 1.0 | Cb->B 1.0
	0x00000749: 0x000000, // 0 | Cr->G 0
	0x00000100: 0x000100, // 0 | Y 1.0
	0x006ad259: 0x400259, // Cb<-G -1.0 | Y<-G
	0x00075653: 0x075400, // Y<-B | Cr<-G -1.0
	0x007ad200: 0x0003ff, // Cr<-B 0 | Cb<-B (or Cr<-R) 1023/1024
	0x00753132: 0x000132, // Cb<-R 0 | Y<-R
	0x00000200: 0x0003ff, // 0 | Cr<-R (or Cb<-B) 1023/1024
}

func scratchFor(v uint32) (uint32, bool) {
	switch v {
	case 0xce6c3f70:
		return gvScratch, true
	case 0xce4a7f50:
		return gvScratch2, true
	}
	return 0, false
}

// buildPass patches a fresh copy of the stock lists. It refuses (error) if any patch point is missing,
// so a changed list can never reach the GPU half-patched (malformed lists wedge GEVG until reboot).
func buildPass(p gvPass, filt uint32) ([]uint32, []uint32, error) {
	a, b := words(stockCh0Bytes), words(stockCh1Bytes)
	var m41 []int
	hits := map[string]int{}
	walk(a, func(reg, i, n int) {
		switch {
		case reg == 0x80:
			if s, ok := scratchFor(a[i]); ok {
				a[i] = s
				hits["scr0"]++
			}
		case reg == 0x41:
			m41 = append(m41, i)
		case reg == -1 && n == 5 && a[i] == 0 && a[i+1] == 0 && a[i+2] == 0x530:
			a[i+2], a[i+3], a[i+4] = uint32(p.w), uint32(p.h), uint32(-int32(p.w))
			hits["data"]++
		}
	})
	if len(m41) == 0 || hits["data"] != 1 || hits["scr0"] == 0 {
		return nil, nil, fmt.Errorf("stock ch0 patch points missing (m41=%d data=%d scr=%d)", len(m41), hits["data"], hits["scr0"])
	}
	base := m41[len(m41)-1]
	if a[base+7] != pathTy {
		return nil, nil, fmt.Errorf("stock 0x41[7]=%#x, want %#x", a[base+7], pathTy)
	}
	ow, oh := 720.0, 405.0
	if p.ow != 0 {
		ow, oh = float64(p.ow), float64(p.oh)
	}
	a[base+0] = f32(ow / float64(p.w))
	a[base+4] = f32(-oh / float64(p.h))
	r0, n := 38.0, oh
	if p.band {
		r0, n = p.r0, p.n
		a[base+4] = f32(-(n + p.ext) / float64(p.h))
		a[base+7] = f32(r0 + n + p.ext)
	}
	walk(b, func(reg, i, _ int) {
		v := b[i]
		switch {
		case reg == 0x80 || reg == 0xa0:
			if s, ok := scratchFor(v); ok {
				b[i] = s
				hits["scr1"]++
			}
		case reg == 0x1a4:
			b[i] = p.dstY
			hits["dy"]++
		case reg == 0x1b5:
			b[i] = p.dstC
			hits["dc"]++
		case reg == 0x155:
			b[i] = p.texY
			hits["ty"]++
		case reg == 0x15a:
			b[i] = p.texC
			hits["tc"]++
		case (reg == 0x158 || reg == 0x152) && v == stockTex:
			b[i] = uint32(p.w)<<16 | uint32(p.h)
			hits["tsz"]++
		case (reg == 0x153 || reg == 0x143) && v == 7:
			b[i] = filt
		case reg == 0x10c && v == 0x00356c14: // 1/720: target x -> texture u
			b[i] = f24(1.0 / ow)
			hits["m0"]++
		case reg == 0x10c+4 && v == 0x00b643a6:
			b[i] = f24(1.0 / n)
			hits["m4"]++
		case reg == 0x10c+5 && v == 0x003f1806:
			b[i] = f24(-r0 / n)
			hits["m5"]++
		case lutMode != 0x10f && reg == 0x186 && v == 0x10f:
			b[i] = lutMode
			hits["c186"]++
		case p.chroma && (reg >= 0x1c1 && reg <= 0x1c9 || reg >= 0x171 && reg <= 0x174):
			if nv, ok := chromaMatrix[v]; ok {
				b[i] = nv
				hits["cm"]++
			}
		case p.lumaOnly && (reg >= 0x1c1 && reg <= 0x1c3 || reg >= 0x171 && reg <= 0x173):
			if nv, ok := lumaMatrix[v]; ok {
				b[i] = nv
				hits["lm"]++
			}
		}
	})
	for _, k := range []string{"scr1", "dy", "dc", "ty", "tc", "tsz", "m0", "m4", "m5"} {
		if hits[k] == 0 {
			return nil, nil, fmt.Errorf("stock ch1 patch point %s missing", k)
		}
	}
	if p.chroma && hits["cm"] != 13 {
		return nil, nil, fmt.Errorf("stock ch1 colour matrices: %d of 13 words found", hits["cm"])
	}
	if p.lumaOnly && hits["lm"] != 6 {
		return nil, nil, fmt.Errorf("stock ch1 luma matrices: %d of 6 words found", hits["lm"])
	}
	return a, b, nil
}

func hdrW(reg, n, lanes int) uint32 {
	op := 4
	if n > 1 {
		op = 6
	}
	return uint32(reg<<16 | lanes<<12 | (n-1)<<3 | op)
}

// rgbaChromaLists builds the 32bpp chroma pass from the lab's stock-derived GV02 builders
// (gevg_lab.py path_rect/draw_tex, proven by "rgba mode=exact"): texture = C plane as
// (w/4)x(h) 32bpp, target = UV plane as 180x480 32bpp, picture rows 38..442.
func rgbaChromaLists(p gvPass, filt uint32) ([]uint32, []uint32) {
	const dw, dh, x0, y0 = 180, 480, 0, 38
	const key = 0x00010085
	rw, rh := uint32(180), uint32(405)
	if p.crw != 0 {
		rw, rh = uint32(p.crw), uint32(p.crh)
	}
	dims := uint32((dh*4)<<16 | dw*4)
	tw, th := p.w/4, p.h
	ch0 := []uint32{hdrW(0x41, 9, 0xf), f32(1), 0, 0, 0, f32(1), 0, f32(x0), f32(y0), f32(1),
		hdrW(0x65, 1, 0x3), 0x2100, hdrW(3, 1, 0xf), 5, hdrW(5, 1, 0xf), 0x80000005, hdrW(0x63, 1, 0xf), 5,
		hdrW(0x5e, 1, 0xf), f32(1), hdrW(0x5f, 1, 0xf), 0, hdrW(0x40, 1, 0xf), dims,
		hdrW(0x80, 5, 0xf), gvScratch, 0, 0x10, dims, 0,
		hdrW(6, 1, 0xf), 1, 0x0000000a, 0x07090702, 0,
		0x00010022, 0, 0, rw, rh, 0xffffffff - rw + 1,
		hdrW(0x85, 1, 0xf), key, 0}
	frw, frh := float64(rw), float64(rh)
	mat := []uint32{f24(1.0 / frw), 0, f24(-float64(x0) / frw), 0, f24(1.0 / frh), f24(-float64(y0) / frh), 0, 0, 0x003f0000}
	ch1 := []uint32{hdrW(0x1a3, 1, 0xf), dh<<16 | dw, hdrW(0xc0, 2, 0xf), (dw - 1) << 16, (dh - 1) << 16,
		hdrW(0x10c, 9, 0x7)}
	ch1 = append(ch1, mat...)
	ch1 = append(ch1,
		hdrW(0x158, 1, 0xf), uint32(tw<<16|th), hdrW(0x156, 1, 0x7), 0x001b0120, hdrW(0x152, 1, 0xf), uint32(tw<<16|th),
		hdrW(0x140, 1, 1), 2, hdrW(0x14d, 1, 0xf), 0, hdrW(0x14d, 1, 0xf), 0, hdrW(0x140, 1, 4), 0x00210000,
		hdrW(0x155, 1, 0xf), p.texC,
		hdrW(0x1a0, 1, 4), 0x00010000, hdrW(0x184, 1, 1), 8,
		hdrW(0x140, 1, 1), 2, hdrW(0x14d, 1, 0xf), 0, hdrW(0x14d, 1, 0xf), 0, hdrW(0x140, 1, 2), 0,
		hdrW(0x14d, 1, 0xf), 0, hdrW(0x14d, 1, 0xf), 0, hdrW(0x115, 1, 0xc), 0x01000000,
		hdrW(0x185, 1, 0xf), 0xffffffff, hdrW(0x1aa, 1, 1), 0, hdrW(0x184, 1, 1), 0xe,
		hdrW(0x186, 1, 3), 0x108, hdrW(0x184, 1, 2), 0, hdrW(0x1a0, 1, 2), 0,
		hdrW(0x1a2, 1, 0x9), 0, hdrW(0x1a4, 1, 0xf), p.dstC, hdrW(0x1a5, 1, 1), 1,
		// 0x1a7 bit 8 = target not premultiplied (unpremultiply on write); the stock lists leave 0x101
		hdrW(0x1a7, 1, 0xf), 0,
		hdrW(0x1a0, 1, 8), 0, hdrW(0x184, 1, 4), 0x10000,
		// colour matrices as left by the identity chroma pass (the state of the exact lab runs):
		// GEVG keeps registers between jobs and the luma-only matrices bend the 32bpp copy
		hdrW(0x1c1, 9, 0xf), 0, 0x100100, 0, 0x100, 0x400259, 0x075400, 0x3ff, 0x132, 0x3ff,
		hdrW(0x171, 4, 0xf), 0, 0x100100, 0, 0x100,
		hdrW(0x115, 1, 8), 0x01000000, hdrW(0x153, 1, 1), filt, hdrW(0x143, 1, 1), filt,
		hdrW(0xa0, 6, 0xf), gvScratch, 0, 0x10, dims, 0, 2,
		hdrW(0xa6, 1, 0xf), key, hdrW(0x1a6, 1, 1), 1, hdrW(0x08, 1, 1), 1)
	if len(ch0)&1 != 0 {
		ch0 = append(ch0, 0)
	}
	if len(ch1)&1 != 0 {
		ch1 = append(ch1, 0)
	}
	return ch0, ch1
}

type gevgShow struct {
	queue                    *pendingLCD
	lastFlip                 time.Time
	longest                  time.Duration
	flips, stalls            int
	panels                   *moviePanels
	fd                       int
	arena, eng, clk, res     *physWin
	lch, gr, bufs            *physWin
	lists                    map[gvPass][2][]uint32
	filt                     uint32
	grey                     uint32
	greyWin                  *physWin
	savedAlp, savedY, savedC uint32
	cur                      int
	shown                    bool
	passUS                   [3]uint32
	clearWaitUS, clearUS     uint32             // last frame: CPU clear of the UV rows (-rgbac) and the wait for it
	lout                     *lcdOut            // -lcdw: NV12 S x T picture scaled by LCH
	savedLCH                 map[uintptr]uint32 // LCH format/size/stride/resize regs before -lcdw
}

// LCH registers changed for -lcdw (restored on exit)
var lchOutRegs = []uintptr{0x200, 0x204, 0x240, 0x250, 0x400, 0x404, 0x408, 0x600}

// lchAddr returns the LCH start addresses of the picture inside the buffer pair (dy, dc).
func (g *gevgShow) lchAddr(dy, dc uint32) (uint32, uint32) {
	if g.lout == nil {
		return dy, dc
	}
	return dy + uint32((442-g.lout.t)*lcdW), dc + uint32((442-g.lout.tc)*lcdW)
}

// lcdOutY is LDSTA.DSV (+0x600 bits 16..29): where the scaled picture starts on the panel.
var lcdOutY = 37

// memory rows of the UV plane written by the 32bpp chroma pass (measured: 37..441)
const rgbaRow0, rgbaRows = 37, 405

func openGevgShow(filt uint32) (*gevgShow, error) {
	fd, err := syscall.Open("/dev/mem", syscall.O_RDWR|syscall.O_SYNC, 0)
	if err != nil {
		return nil, fmt.Errorf("open /dev/mem: %w", err)
	}
	g := &gevgShow{fd: fd, filt: filt}
	if lcdOutW != 0 {
		lo, err := lcdOutGeom()
		if err != nil {
			syscall.Close(fd)
			return nil, err
		}
		g.lout = &lo
	}
	maps := []struct {
		dst        **physWin
		phys, size uintptr
	}{
		{&g.arena, gvArena, gvArenaSize}, {&g.eng, gvEngine, 0x1300}, {&g.clk, gvClkStop, 4},
		{&g.res, gvRes, 0x300}, {&g.lch, lchRegs, 0x1000}, {&g.gr, gr0Regs, 0x1000},
		{&g.bufs, lchBufs, 0x200000},
	}
	for _, m := range maps {
		if *m.dst, err = mapPhys(fd, m.phys, m.size); err != nil {
			syscall.Close(fd)
			return nil, err
		}
	}
	// sanity: LCH must be the running YCC422 semi-planar 720x480 layer set up by /init
	if t, f, s := g.lch.rd(0x100), g.lch.rd(0x200)&0x1f, g.lch.rd(0x204); t&1 == 0 || f != 0 || s != 0x01e002d0 {
		syscall.Close(fd)
		return nil, fmt.Errorf("LCH layer not in expected state (LTRG=%#x IFMT=%#x LISIZE=%#x)", t, f, s)
	}
	if _, _, err := buildPass(gvPass{w: 3840, h: 1080, band: true, r0: 38, n: 202.5}, filt); err != nil {
		syscall.Close(fd)
		return nil, err
	}
	g.savedAlp, g.savedY, g.savedC = g.gr.rd(0x880), g.lch.rd(0x210), g.lch.rd(0x220)
	return g, nil
}

// setGrey fills the neutral plane at phys (inside the decoder pool, see greyOff).
func (g *gevgShow) setGrey(phys uint32) error {
	// START allocates fresh coherent DMA slabs even at the same address.
	// The mmap can be reused, but its previous contents cannot.
	if g.grey == phys && g.greyWin != nil {
		g.greyWin.fill(0, greyBytes/4, 0x80808080)
		return nil
	}
	w, err := mapPhys(g.fd, uintptr(phys), greyBytes)
	if err != nil {
		return fmt.Errorf("map grey plane %#x: %w", phys, err)
	}
	w.fill(0, greyBytes/4, 0x80808080)
	g.greyWin, g.grey = w, phys
	return nil
}

// bufLayout: number of LCH buffers, distance between them and offset of the C plane.
// -lcdw uses three buffers: the flip (LYSA/LCSA write) only takes effect at the next LCH frame,
// so with two buffers the CPU UV clear and the GEVG passes of the next frame hit the buffer
// still being scanned out (green sweeps, 2026-12-11). With three, the buffer being drawn left
// the screen one whole draw earlier. Picture rows end at 441, so 0x50000 per plane is enough
// (the stock letterbox bars spill Y rows 442..479 into C rows 0..26, which LCH never reads).
func (g *gevgShow) bufLayout() (n int, stride, coff uintptr) {
	if g.lout != nil {
		return 3, 0xa0000, 0x50000
	}
	// Native NV16 also needs a third buffer. GEVG overwrites the bottom
	// controls before stampPanels restores them. Keep the previous scan
	// intact. Each 720x480 plane rounds up to 85 pages, six fit in 2 MiB.
	return 3, 0xaa000, 0x55000
}

func (g *gevgShow) bufAddr(i int) (uint32, uint32) {
	_, stride, coff := g.bufLayout()
	y := uint32(lchBufs) + uint32(uintptr(i)*stride)
	return y, y + uint32(coff)
}

// show blanks the LCH buffers, points LCH at buffer 0 and makes the desktop layer transparent.
func (g *gevgShow) show() {
	n, stride, coff := g.bufLayout()
	words := lcdW * lcdH / 4
	if g.lout != nil {
		words = int(coff / 4)
	}
	for i := 0; i < n; i++ {
		o := uintptr(i) * stride
		g.bufs.fill(o, words, 0x00000000)
		g.bufs.fill(o+coff, words, 0x80808080)
	}
	y, c := g.lchAddr(g.bufAddr(0))
	if g.lout != nil {
		o := g.lout
		g.savedLCH = map[uintptr]uint32{}
		for _, r := range lchOutRegs {
			g.savedLCH[r] = g.lch.rd(r)
		}
		g.lch.wr(0x240, lcdW)
		g.lch.wr(0x250, lcdW)
		g.lch.wr(0x204, uint32(o.t)<<16|uint32(o.s))
		g.lch.wr(0x400, 1) // bilinear
		g.lch.wr(0x404, uint32(o.n)<<8|uint32(o.m))
		g.lch.wr(0x408, uint32(o.n)<<8|uint32(o.m))
		g.lch.wr(0x600, uint32(lcdOutY)<<16)
		g.lch.wr(0x210, y)
		g.lch.wr(0x220, c)
		g.lch.wr(0x200, g.savedLCH[0x200]&^0x1f|4) // IFMT 4 = YCC420 semi-planar (NV12)
	} else {
		g.lch.wr(0x210, y)
		g.lch.wr(0x220, c)
	}
	g.cur = 0
	g.gr.wr(0x880, 0)
	g.shown = true
}

func (g *gevgShow) restore() {
	if g == nil || !g.shown {
		return
	}
	for _, r := range lchOutRegs {
		if v, ok := g.savedLCH[r]; ok {
			g.lch.wr(r, v)
		}
	}
	g.lch.wr(0x210, g.savedY)
	g.lch.wr(0x220, g.savedC)
	g.gr.wr(0x880, g.savedAlp)
	g.shown = false
}

func (g *gevgShow) close() {
	g.restore()
	syscall.Close(g.fd)
}

func (g *gevgShow) acquire() error {
	c, r := g.clk.rd(0), g.res.rd(0x38)
	if c&(1<<28) == 0 || r&0xb00 != 0xb00 {
		return fmt.Errorf("GEVG not parked (clk=%#x res38=%#x): another user holds it", c, r)
	}
	g.clk.wr(0, c&^(1<<28))
	for _, bit := range []uint32{0x100, 0x200, 0x800} {
		g.res.wr(0x238, bit)
	}
	for t := time.Now(); g.res.rd(0x38)&0xb00 != 0; {
		if time.Since(t) > 50*time.Millisecond {
			return fmt.Errorf("GEVG acquire timeout res38=%#x", g.res.rd(0x38))
		}
	}
	return nil
}

func (g *gevgShow) release() {
	for _, bit := range []uint32{0x100, 0x200, 0x800} {
		g.res.wr(0x138, bit)
	}
	g.clk.wr(0, g.clk.rd(0)|1<<28)
	for t := time.Now(); g.res.rd(0x38)&0xb00 != 0xb00; {
		if time.Since(t) > 50*time.Millisecond {
			return
		}
	}
}

// runPass submits one ch0/ch1 pair and waits for completion (0x1020 bit 0), like gevg_lab.run().
func (g *gevgShow) runPass(slot int, ch0, ch1 []uint32) (uint32, error) {
	l0 := uintptr(0x7f0000 + slot*0x2000)
	l1 := l0 + 0x1000
	g.arena.put(l0, ch0)
	g.arena.put(l1, ch1)
	if err := g.acquire(); err != nil {
		return 0, err
	}
	defer g.release()
	if s := g.eng.rd(0x58); s&(1<<26|1<<20) != 0 {
		return 0, fmt.Errorf("GEVG not idle before submit (0x58=%#x): hung, reboot needed", s)
	}
	g.eng.wr(0x1020, 0)
	g.eng.wr(0x1214, 0x0100ffff)
	g.eng.wr(0x1298, 0)
	t0 := time.Now()
	for i, l := range []struct {
		addr uintptr
		n    int
	}{{l0, len(ch0) * 4}, {l1, len(ch1) * 4}} {
		port := uintptr(0x10d0 + 16*i)
		g.eng.wr(port+4, uint32(gvArena+l.addr))
		g.eng.wr(port+12, uint32(l.n/8))
		g.eng.wr(port, 1)
	}
	for g.eng.rd(0x1020)&1 == 0 {
		if time.Since(t0) > 500*time.Millisecond {
			return 0, fmt.Errorf("GEVG pass timeout (0x58=%#x)", g.eng.rd(0x58))
		}
		if time.Since(t0) > 2*time.Millisecond {
			time.Sleep(500 * time.Microsecond)
		}
	}
	us := uint32(time.Since(t0).Microseconds())
	st := g.eng.rd(0x58)
	g.eng.wr(0x1020, 0)
	if st&(1<<20) != 0 {
		return us, fmt.Errorf("GEVG fault after pass (0x58=%#x)", st)
	}
	return us, nil
}

// framePasses lists the GEVG passes for one NV12 frame into the NV16 target (dy, dc).
func framePasses(y, c uint32, w, h int, dy, dc, grey uint32, o *lcdOut) ([]gvPass, error) {
	sink := uint32(gvDummy + lcdW*lcdH)
	ow, oh, crw, crh := 0, 0, 0, 0
	nb, rA := 202.5, 240.5 // luma band height and upper band start (y-up rows, picture 38..443)
	if o != nil {
		if !(fastLuma && rgbaChroma) || w*h < tex4MiB {
			return nil, fmt.Errorf("-lcdw needs -fastluma -rgbac and a 4K picture")
		}
		ow, oh, crw, crh = o.s, o.t, o.s/4, o.tc
		nb = float64(o.t) / 2
		rA = 38 + nb
	}
	if grey == 0 && !(fastLuma && rgbaChroma) {
		return nil, fmt.Errorf("grey plane not set")
	}
	if w*h/2 >= tex4MiB || w*h/2 > greyBytes {
		return nil, fmt.Errorf("chroma plane %dx%d exceeds the 4 MiB GEVG texture limit", w, h/2)
	}
	var passes []gvPass
	if w*h < tex4MiB {
		// a single luma pass reads an h-row NV16 chroma plane: grey must cover w*h bytes
		if w*h > greyBytes {
			return nil, fmt.Errorf("luma texture %dx%d larger than the grey plane", w, h)
		}
		passes = append(passes, gvPass{texY: y, texC: grey, w: w, h: h, dstY: dy, dstC: sink})
	} else {
		hh := h / 2
		c0, c1 := grey, grey
		if fastLuma {
			c0, c1 = y, y+uint32(hh*w)
		}
		passes = append(passes,
			gvPass{texY: y, texC: c0, w: w, h: hh, dstY: dy, dstC: sink, band: true, r0: rA, n: nb, lumaOnly: fastLuma, ow: ow, oh: oh},
			gvPass{texY: y + uint32(hh*w), texC: c1, w: w, h: hh, dstY: dy, dstC: sink, band: true, r0: 38, n: nb, ext: 1, lumaOnly: fastLuma, ow: ow, oh: oh})
	}
	if rgbaChroma {
		if w != 3840 {
			return nil, fmt.Errorf("-rgbac is built for 3840-wide pictures, got %d", w)
		}
		return append(passes, gvPass{texC: c, w: w, h: h / 2, dstC: dc, rgba: true, crw: crw, crh: crh}), nil
	}
	return append(passes, gvPass{texY: grey, texC: c, w: w, h: h / 2, dstY: gvDummy, dstC: dc, chroma: !noIdentity}), nil
}

// drawFrame renders a decoder NV12 bank into the back LCH buffer and flips LCH to it.
func (g *gevgShow) drawFrame(y, c uint32, w, h int) (uint32, error) {
	if g.queue != nil {
		g.queue.mu.Lock()
		defer g.queue.mu.Unlock()
	}
	nbuf, stride, coff := g.bufLayout()
	back := (g.cur + 1) % nbuf
	dy, dc := g.bufAddr(back)
	if y < g.grey+greyBytes && g.grey < c+uint32(w*h/2) {
		return 0, fmt.Errorf("frame %#x overlaps the grey plane %#x", y, g.grey)
	}
	passes, err := framePasses(y, c, w, h, dy, dc, g.grey, g.lout)
	if err != nil {
		return 0, err
	}
	row0, rows := rgbaRow0, rgbaRows
	if g.lout != nil {
		row0, rows = 442-g.lout.tc, g.lout.tc
	}
	// The 32bpp chroma pass blends (premultiplied src-over): its UV rows must be zero first.
	// The CPU clears them while GEVG draws the luma bands (different plane, no overlap).
	var cleared chan struct{}
	if rgbaChroma {
		cleared = make(chan struct{})
		go func() {
			t := time.Now()
			o := uintptr(back)*stride + coff + uintptr(row0*lcdW)
			g.bufs.fill(o, rows*lcdW/4, 0)
			g.clearUS = uint32(time.Since(t).Microseconds())
			close(cleared)
		}()
	}
	var total uint32
	for k, p := range passes {
		if g.lists == nil {
			g.lists = make(map[gvPass][2][]uint32)
		}
		l, ok := g.lists[p]
		if !ok {
			if p.rgba {
				l[0], l[1] = rgbaChromaLists(p, g.filt)
			} else if l[0], l[1], err = buildPass(p, g.filt); err != nil {
				if cleared != nil {
					<-cleared
				}
				return total, err
			}
			// Per display session. Keys include source bank, destination,
			// planes, sizes and transform. Never reuse across movies.
			if len(g.lists) < 128 {
				g.lists[p] = l
			}
		}
		if p.rgba {
			t := time.Now()
			<-cleared
			g.clearWaitUS = uint32(time.Since(t).Microseconds())
		}
		us, err := g.runPass(k, l[0], l[1])
		total += us
		if k < len(g.passUS) {
			g.passUS[k] = us
		}
		if err != nil {
			return total, err
		}
	}
	if q := g.queue; q != nil {
		if !moviePaused.Load() {
			select {
			case pic := <-q.free:
				g.transferPreview(back, pic, false)
				q.ready <- pic
			default:
			}
		}
	} else {
		g.flip(back)
	}
	return total, nil
}

// dumpLists writes the patched lists of every pass (no hardware access), for comparison with gevg_lab.py.
func dumpLists(dir string, y, c uint32, w, h int, dy, dc, grey, filt uint32) error {
	var o *lcdOut
	if lcdOutW != 0 {
		lo, err := lcdOutGeom()
		if err != nil {
			return err
		}
		o = &lo
	}
	passes, err := framePasses(y, c, w, h, dy, dc, grey, o)
	if err != nil {
		return err
	}
	for k, p := range passes {
		var ch0, ch1 []uint32
		if p.rgba {
			ch0, ch1 = rgbaChromaLists(p, filt)
		} else if ch0, ch1, err = buildPass(p, filt); err != nil {
			return err
		}
		for j, l := range [][]uint32{ch0, ch1} {
			b := make([]byte, 4*len(l))
			for i, v := range l {
				binary.LittleEndian.PutUint32(b[4*i:], v)
			}
			name := fmt.Sprintf("%s/go_pass%d_ch%d.bin", dir, k, j)
			if err := os.WriteFile(name, b, 0o644); err != nil {
				return err
			}
			fmt.Println("wrote", name)
		}
	}
	return nil
}
