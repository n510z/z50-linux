package main

import (
	"bytes"
	"encoding/binary"
	"fmt"
	"image"
	"os"
	"time"
)

// Modes 4/5 are the focused fullscreen SNES child with a centered 1x
// picture. Always restore the desktop from X on focus loss or resizing.
func (f *xFrame) setRetroView(mode byte) {
	zoom := mode == 4 || mode == 5
	if f.zoomSNES != zoom || f.zoomBar != (mode == 5) {
		if f.zoomSNES && !zoom {
			f.first = true
			f.snesColors = nil
			if f.direct != nil {
				snesFree <- f.direct
				f.direct = nil
			}
			f.directLast = time.Time{}
			f.directGap, f.directCount = 0, 0
			f.wait29, f.draw29, f.lchCount29 = 0, 0, 0
		}
		if zoom && f.snesColors == nil {
			f.snesColors = make([]uint32, 65536)
			for i := range f.snesColors {
				y, u, v := lcdYCbCr((i>>11)*255/31, ((i>>5)&63)*255/63, (i&31)*255/31)
				f.snesColors[i] = uint32(y)*257 | uint32(u)<<16 | uint32(v)<<24
			}
		}
		f.zoomFirst = true
		f.nextRow = 0
		f.scanLimited = false
		f.pending = [uiHeight]image.Rectangle{}
		if !f.zoomSNES && zoom {
			f.zoomStart = time.Now()
			f.zoomScans, f.zoomFrames = 0, 0
		}
	}
	f.zoomSNES, f.zoomBar = zoom, mode == 5
}

// Each group of four game pixels becomes five YYUV pairs. Only the
// middle pair shares chroma across different colors. Repeat rows on LCD.
func (f *xFrame) snesRow(dst, src []byte) {
	for i, j := 0, 0; i < 256*4; i, j = i+16, j+20 {
		a, b := src[i:i+16], dst[j:j+20]
		for k := 0; k < 4; k++ {
			n := 4 * k
			rgb := binary.LittleEndian.Uint32(a[n:])
			index := ((rgb >> 8) & 0xf800) | ((rgb >> 5) & 0x07e0) | ((rgb >> 3) & 31)
			if k >= 2 {
				n += 4
			}
			binary.LittleEndian.PutUint32(b[n:], f.snesColors[index])
		}
		b[8], b[9] = b[4], b[12]
		b[10] = byte((int(b[6]) + int(b[14]) + 1) >> 1)
		b[11] = byte((int(b[7]) + int(b[15]) + 1) >> 1)
	}
}
func (f *xFrame) renderSNES(s *screen, p image.Point) {
	f.renderPacket29(s, p, f.direct)
}
func (f *xFrame) renderPacket29(s *screen, p image.Point, previous *snesPacket) {
	start29 := time.Now()
	const pitch = 720 * 2
	changed := false
	if p != f.lastSentPoint {
		f.send("move", p.X, p.Y)
		f.lastSentPoint, f.lastSentAt = p, time.Now()
	}
	if f.zoomFirst {
		previous = nil
	}
	full := f.direct != nil && !f.zoomBar
	hw := false
	if full && s.lch29.conn != nil && (previous != f.direct || f.zoomFirst) {
		changed = previous == nil || !bytes.Equal(f.direct.pixels[:snesBytes], previous.pixels[:snesBytes])
		hw = (s.lch29.visible && !changed) || s.lch29.show(s, f)
		if hw {
			f.lchCount29++
		} else {
			f.zoomFirst = true
			previous = nil
		}
	} else if full && s.lch29.visible {
		hw = true
	}
	if f.zoomFirst && !hw {
		for i := 0; i < 480*pitch; i += 4 {
			binary.LittleEndian.PutUint32(s.row[i:], 0x80800000)
		}
		copy(s.camera[:480*pitch], s.row[:480*pitch])
	}
	if f.zoomBar {
		copyLCDRect(s.camera, s.row, 720, cursorBounds(f.point, f.rgba.Bounds()))
	}
	if full {
		if !hw {
			changed = f.gameLines29(s.camera, f.direct, previous)
		}
	} else {
		for y := 0; y < 240; y++ {
			if f.zoomBar && y < 34 {
				continue
			}
			i := (120+y)*f.stride + (720-256)*2
			src, prev := f.pixels[i:i+1024], f.previous[i:i+1024]
			if f.direct != nil {
				src = f.direct.pixels[y*512 : y*512+512]
				prev = prev[:512]
			}
			j := y*2*pitch + 80
			width := 1280
			if !f.zoomFirst {
				if bytes.Equal(src, prev) {
					continue
				}
				if f.direct != nil {
					lo, hi := nativeSpan(src, prev)
					j += lo / 8 * 20
					width = (hi - lo) / 8 * 20
					src, prev = src[lo:hi], prev[lo:hi]
				}
			}
			copy(prev, src)
			line := s.row[j : j+width]
			if f.direct != nil {
				f.nativeRow(line, prev)
			} else {
				f.snesRow(line, prev)
			}
			if f.zoomBar {
				copy(s.row[j+pitch:j+pitch+width], line)
			}
			copy(s.camera[j:j+width], line)
			copy(s.camera[j+pitch:j+pitch+width], line)
			changed = true
		}
	}
	if f.zoomBar {
		// Keep the HUD and the pointer at actual screen coordinates.
		for y := 0; y < 68; y++ {
			i := y * f.stride
			row, prev := f.pixels[i:i+2880], f.previous[i:i+2880]
			if !f.zoomFirst && bytes.Equal(row, prev) {
				continue
			}
			copy(prev, row)
			encodeXRows(s.row, y*pitch, prev, 2880)
			copy(s.camera[y*pitch:(y+1)*pitch], s.row[y*pitch:(y+1)*pitch])
		}
		syncXCursor(f.rgba, p, f.pixels, f.stride)
		s.drawCameraCursor(f.rgba, p)
	}
	now := time.Now()
	f.draw29 = max(f.draw29, now.Sub(start29).Microseconds())
	f.zoomScans++
	if changed {
		f.zoomFrames++
		f.lastDamage = now
	}
	if dt := now.Sub(f.zoomStart); dt >= 5*time.Second {
		// The boot journal calls fsync on every line. Keep live game stats in RAM.
		stats := fmt.Sprintf("stage=retro.lcd elapsed_ms=%d scans=%d changed=%d direct=%d max_gap_ms=%d wait_us=%d draw_us=%d lch29=%d\n", dt.Milliseconds(), f.zoomScans, f.zoomFrames, f.directCount, f.directGap, f.wait29, f.draw29, f.lchCount29)
		f.wait29, f.draw29, f.lchCount29 = 0, 0, 0
		_ = os.WriteFile("/run/retro27.stats", []byte(stats), 0644)
		f.directCount, f.directGap = 0, 0
		f.zoomStart = now
		f.zoomScans, f.zoomFrames = 0, 0
	}
	f.point, f.cursorChanged, f.zoomFirst = p, false, false
}
