package main
import("image";"image/color";"encoding/binary";"time";"os")
const uiHeight=480
const cursorHeight=22
var accent=color.RGBA{1,2,3,255}
type display29 struct{conn *int;visible bool}
func (d *display29)show(s *screen,f *xFrame)bool{panic("unexpected LCH")}
type screen struct{w,h int; row,camera []byte; lch29 display29}
func(f *xFrame)send(s string,x,y int){panic("unexpected cursor")}
type xFrame struct {
	direct                       *snesPacket
	directCount, directGap       int
	directLast                   time.Time
	wait29, draw29               int64
	lchCount29                   int
	snesColors                   []uint32
	zoomSNES, zoomBar, zoomFirst bool
	zoomFrames, zoomScans        int
	zoomStart                    time.Time
	hideCursor, cursorChanged    bool
	mapped, pixels, previous     []byte
	stride                       int
	rgba                         *image.RGBA
	point                        image.Point
	first                        bool
	lastDamage                   time.Time
	damage                       *os.File
	damageRing                   bool // the damage file carries rectangles, not just a counter
	damageBuf                    []byte
	generation                   uint32
	lastSweep                    time.Time
	nextRow                      int
	scanBudget                   time.Duration
	dragging                     bool
	snapshot                     []byte
	pending                      [uiHeight]image.Rectangle
	scanBands                    []image.Rectangle // pair-aligned regions to compare when scanLimited
	scanLimited                  bool
	input                        *os.File
	lastSentPoint                image.Point
	lastSentAt                   time.Time
}
func syncXCursor(im *image.RGBA, p image.Point, src []byte, stride int) {
	r := cursorBounds(p, im.Bounds())
	left, right := r.Min.X*4, r.Max.X*4
	for y := r.Min.Y; y < r.Max.Y; y++ {
		dest := im.Pix[y*im.Stride+left : y*im.Stride+right]
		row := src[y*stride:]
		for i := 0; i+3 < len(dest); i += 4 {
			dest[i], dest[i+1], dest[i+2], dest[i+3] = row[left+i+2], row[left+i+1], row[left+i], 255
		}
	}
}
func cursorBounds(p image.Point, bounds image.Rectangle) image.Rectangle {
	return image.Rect(p.X&^1, p.Y, (p.X+11+1)&^1, p.Y+cursorHeight).Intersect(bounds)
}
func copyLCDRect(dst, base []byte, width int, r image.Rectangle) {
	for y := r.Min.Y; y < r.Max.Y; y++ {
		i := (y*width + r.Min.X) * 2
		copy(dst[i:i+r.Dx()*2], base[i:i+r.Dx()*2])
	}
}
func encodeMenuRect(dst []byte, im *image.RGBA, r image.Rectangle, cursor *image.Point) {
	width := im.Rect.Dx()
	for y := r.Min.Y; y < r.Max.Y; y++ {
		offset := im.PixOffset(r.Min.X, y)
		i := (y*width + r.Min.X) * 2
		var lastPair uint64
		var lastOutput uint32
		for x := r.Min.X; x < r.Max.X; x += 2 {
			p := im.Pix[offset : offset+8]
			pair := binary.LittleEndian.Uint64(p)
			if cursor == nil && x != r.Min.X && pair == lastPair {
				binary.LittleEndian.PutUint32(dst[i:i+4], lastOutput)
				offset += 8
				i += 4
				continue
			}
			r0, g0, b0 := p[0], p[1], p[2]
			r1, g1, b1 := p[4], p[5], p[6]
			if cursor != nil {
				end := cursor.X + (y-cursor.Y)/2
				if x >= cursor.X && x <= end {
					r0, g0, b0 = accent.R, accent.G, accent.B
				}
				if x+1 >= cursor.X && x+1 <= end {
					r1, g1, b1 = accent.R, accent.G, accent.B
				}
			}
			y0, y1, cb, cr := lcdYCbCrPair(int(r0), int(g0), int(b0), int(r1), int(g1), int(b1))
			dst[i], dst[i+1], dst[i+2], dst[i+3] = y0, y1, cb, cr
			lastPair, lastOutput = pair, binary.LittleEndian.Uint32(dst[i:i+4])
			offset += 8
			i += 4
		}
	}
}
func (s *screen) drawCameraCursor(im *image.RGBA, p image.Point) {
	// Compose in normal RAM first. Only short, contiguous rows touch scanout memory.
	r := cursorBounds(p, im.Bounds())
	for y := r.Min.Y; y < r.Max.Y; y++ {
		var row [24]byte
		n := r.Dx() * 2
		start := (y*s.w + r.Min.X) * 2
		// Keep the background cache pristine while temporarily overlaying this row.
		copy(row[:n], s.row[start:start+n])
		one := image.Rect(r.Min.X, y, r.Max.X, y+1)
		encodeMenuRect(s.row, im, one, &p)
		copy(s.camera[start:start+n], s.row[start:start+n])
		copy(s.row[start:start+n], row[:n])
	}
}
func lcdYCbCr(r, g, b int) (byte, byte, byte) {
	return color.RGBToYCbCr(byte(r), byte(g), byte(b))
}

// lcdYCbCrPair converts a horizontal pixel pair into one YYUV word. The
// arithmetic is bit-identical to two color.RGBToYCbCr calls plus the chroma
// averaging used by encodeMenuRect (checked against the reference by
// TestLCDYCbCrPairMatchesStdlib); it exists so one function call and no
// bounds checks cover both pixels of a pair.
func lcdYCbCrPair(r0, g0, b0, r1, g1, b1 int) (byte, byte, byte, byte) {
	// Same fixed-point constants and clamps as image/color.RGBToYCbCr.
	// 19595+38470+7471 == 65536 keeps y in [0,255]; -11056-21712+32768 == 0
	// and 32768-27440-5328 == 0 bound cb/cr, so uint8() handles the clamps.
	y0 := (19595*r0 + 38470*g0 + 7471*b0 + 1<<15) >> 16
	y1 := (19595*r1 + 38470*g1 + 7471*b1 + 1<<15) >> 16
	cb := -11056*r0 - 21712*g0 + 32768*b0 + 257<<15
	if uint32(cb)&0xff000000 == 0 {
		cb >>= 16
	} else {
		cb = ^(cb >> 31)
	}
	cb1 := -11056*r1 - 21712*g1 + 32768*b1 + 257<<15
	if uint32(cb1)&0xff000000 == 0 {
		cb1 >>= 16
	} else {
		cb1 = ^(cb1 >> 31)
	}
	cr := 32768*r0 - 27440*g0 - 5328*b0 + 257<<15
	if uint32(cr)&0xff000000 == 0 {
		cr >>= 16
	} else {
		cr = ^(cr >> 31)
	}
	cr1 := 32768*r1 - 27440*g1 - 5328*b1 + 257<<15
	if uint32(cr1)&0xff000000 == 0 {
		cr1 >>= 16
	} else {
		cr1 = ^(cr1 >> 31)
	}
	u0, u1 := int(uint8(cb)), int(uint8(cb1))
	v0, v1 := int(uint8(cr)), int(uint8(cr1))
	return uint8(y0), uint8(y1), byte((u0 + u1 + 1) / 2), byte((v0 + v1 + 1) / 2)
}

// encodeXRows converts n bytes of an Xvfb BGRA row (little-endian 32bpp
// ZPixmap: B,G,R,reserved) into YYUV starting at dstOff in the staged
// output row. n must be a multiple of 8: chroma is shared by pixel pairs.
// Repeated input pairs reuse the previous output word, which keeps flat
// background rows at two operations per 8 pixels.
func encodeXRows(dst []byte, dstOff int, src []byte, n int) {
	var lastPair uint64
	var lastOut uint32
	for i := 0; i < n; i += 8 {
		pair := binary.LittleEndian.Uint64(src[i:])
		if i != 0 && pair == lastPair {
			binary.LittleEndian.PutUint32(dst[dstOff:], lastOut)
			dstOff += 4
			continue
		}
		b0, g0, r0 := src[i], src[i+1], src[i+2]
		b1, g1, r1 := src[i+4], src[i+5], src[i+6]
		y0, y1, cb, cr := lcdYCbCrPair(int(r0), int(g0), int(b0), int(r1), int(g1), int(b1))
		word := uint32(y0) | uint32(y1)<<8 | uint32(cb)<<16 | uint32(cr)<<24
		binary.LittleEndian.PutUint32(dst[dstOff:], word)
		lastPair, lastOut = pair, word
		dstOff += 4
	}
}

