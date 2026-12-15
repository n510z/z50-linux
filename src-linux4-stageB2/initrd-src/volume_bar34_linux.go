package main

import (
	"image"
	"time"
)

// This strip stays within the 40-pixel pillarbox in the direct SNES path.
// Composite on the LCD only. The desktop backing and game packets stay clean.
var meterRect = image.Rect(682, 100, 718, 380)

type volumeBar34 struct {
	until time.Time
	tile  [36 * 280 * 2]byte
}

func (m *volumeBar34) box(x, y, w, h, r, g, b int) {
	l, u, v := lcdYCbCr(r, g, b)
	for j := y; j < y+h; j++ {
		for i := (j*36 + x) * 2; i < (j*36+x+w)*2; i += 4 {
			m.tile[i], m.tile[i+1], m.tile[i+2], m.tile[i+3] = l, l, u, v
		}
	}
}
func (m *volumeBar34) digit(x, n int) {
	glyph := [10]uint16{0x7b6f, 0x2492, 0x73e7, 0x73cf, 0x5bc9, 0x79cf, 0x79ef, 0x7249, 0x7bef, 0x7bcf}
	for row := 0; row < 5; row++ {
		for col := 0; col < 3; col++ {
			if glyph[n]&(1<<(14-row*3-col)) != 0 {
				m.box(x+4*col, 8+4*row, 4, 4, 255, 255, 255)
			}
		}
	}
}
func (m *volumeBar34) makeTile(level int, now time.Time) {
	level = max(0, min(level, 30))
	m.until = now.Add(1800 * time.Millisecond)
	m.box(0, 0, 36, 280, 22, 23, 29)
	m.box(8, 34, 20, 240, 73, 74, 81)
	if level != 0 {
		m.box(8, 274-level*8, 20, level*8, 245, 38, 50)
	}
	for i := 1; i <= 29; i++ {
		w := 4
		if i%5 == 0 {
			w = 20
		}
		m.box(8, 34+i*8, w, 1, 22, 23, 29)
	}
	if level >= 10 {
		m.digit(4, level/10)
		m.digit(20, level%10)
	} else {
		m.digit(12, level)
	}
}
func (m *volumeBar34) paint(s *screen) {
	if m.until.IsZero() || s == nil || s.w != 720 || s.h != 480 || s.cameraMode != "yyuv" || len(s.camera) < 720*480*2 || s.lch29.visible {
		return
	}
	for y := 0; y < 280; y++ {
		k := ((y+100)*720 + 682) * 2
		copy(s.camera[k:k+72], m.tile[y*72:y*72+72])
	}
}
func (m *volumeBar34) expire(now time.Time, s *screen, frame *xFrame) {
	if m.until.IsZero() || now.Before(m.until) {
		return
	}
	m.until = time.Time{}
	if s == nil || s.w != 720 || s.h != 480 || len(s.camera) < 720*480*2 || len(s.row) < 720*480*2 || s.lch29.visible || powerScreen.Load() != 0 {
		return
	}
	copyLCDRect(s.camera, s.row, 720, meterRect)
	if frame != nil {
		frame.cursorChanged = true
	}
}
