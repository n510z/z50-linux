package main

import (
	"bytes"
	"encoding/binary"
	"unsafe"
)

// While the overlay is hidden we can compare two immutable packets directly.
// Old is retained until scanout copies finish. One hot line replaces a full
// framebuffer-sized staging pass. The HUD keeps its own original backing.
func (f *xFrame) gameLines29(camera []byte, cur, old *snesPacket) bool {
	if cur == old {
		return false
	}
	var words [320]uint32
	line := unsafe.Slice((*byte)(unsafe.Pointer(&words[0])), 1280)
	lastY := -2
	lastLo, lastHi := 0, 0
	changed := false
	for y := 0; y < 240; y++ {
		off := y * 512
		row := cur.pixels[off : off+512]
		lo, hi := 0, 512
		if old != nil {
			ref := old.pixels[off : off+512]
			if bytes.Equal(row, ref) {
				continue
			}
			lo, hi = nativeSpan(row, ref)
		}
		n := (hi - lo) / 8 * 20
		dst := y*2880 + 80 + lo/8*20
		if lastY != y-1 || lo != lastLo || hi != lastHi || !bytes.Equal(row[lo:hi], cur.pixels[off-512+lo:off-512+hi]) {
			f.nativeRow(line[:n], row[lo:hi])
		}
		lastY, lastLo, lastHi = y, lo, hi
		copy(camera[dst:dst+n], line[:n])
		copy(camera[dst+1440:dst+1440+n], line[:n])
		changed = true
	}
	return changed
}

// The experimental LCH route uses only the last MiB in the reserved LCD
// range, outside both original Y and UV planes. No decoder can run with it.
const (
	lch29Start = 0x300000
	lch29Slot  = 0x50000
	lch29UV    = 0x30000
	lch29Pitch = 720
)

func lch29Offset(slot int) int { return lch29Start + slot*lch29Slot }

// 16 black pixels at either side of the 256x240 image. The display scaler
// expands 288x240 to 720x480. Each chroma sample covers a 2x2 pixel square.
func (f *xFrame) gameNV29(mem []byte, slot int, cur *snesPacket) bool {
	if slot < 0 || slot >= 3 || len(mem) < 0x400000 || len(f.snesColors) != 65536 || cur == nil {
		return false
	}
	base := lch29Offset(slot)
	lut := (*[65536]uint32)(f.snesColors)
	var top, bot, uv [288]byte
	for x := range uv {
		uv[x] = 128
	}
	for y := 0; y < 240; y += 2 {
		a, b := cur.pixels[y*512:y*512+512], cur.pixels[y*512+512:y*512+1024]
		for x := 0; x < 256; x += 2 {
			i := 2 * x
			p, q := lut[binary.LittleEndian.Uint16(a[i:])], lut[binary.LittleEndian.Uint16(a[i+2:])]
			r, s := lut[binary.LittleEndian.Uint16(b[i:])], lut[binary.LittleEndian.Uint16(b[i+2:])]
			top[16+x], top[17+x] = byte(p), byte(q)
			bot[16+x], bot[17+x] = byte(r), byte(s)
			// Separate 16-bit lanes so a carry from Cb cannot change Cr.
			c := (p&0xff000000)>>8 + (p >> 16 & 255)
			c += (q&0xff000000)>>8 + (q >> 16 & 255)
			c += (r&0xff000000)>>8 + (r >> 16 & 255)
			c += (s&0xff000000)>>8 + (s >> 16 & 255)
			c += 0x20002
			uv[16+x], uv[17+x] = byte(c>>2), byte(c>>18)
		}
		i := base + y*lch29Pitch
		copy(mem[i:], top[:])
		copy(mem[i+lch29Pitch:], bot[:])
		copy(mem[base+lch29UV+y/2*lch29Pitch:], uv[:])
	}
	return true
}

// Suppress the frame select arm while input is already pending. The producer
// can still replace an obsolete packet with the newest available one.
func frameQueue29(waiting int) <-chan *snesPacket {
	if waiting != 0 {
		return nil
	}
	return snesPending
}
