package main

import (
	"bytes"
	"image"
	"os"
	"testing"
	"time"
)

func TestTouchSequence(t *testing.T) {
	f, err := os.CreateTemp(t.TempDir(), "fifo")
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	frame := &xFrame{input: f}
	var h desktopHID
	var p image.Point
	for _, v := range []touchPoint{{x: 44, y: 23, press: true}, {x: 45, y: 24}, {x: 195, y: 142}, {release: true}, {x: 88, y: 52, press: true}} {
		p = h.touchEvent(frame, "panel", v, p)
	}
	h.release(frame, "panel")
	b, _ := os.ReadFile(f.Name())
	if len(h.down) != 0 || string(b) != "move 44 23\ntouch 1 1\nmove 195 142\nmove 195 142\nbutton 1 0\nmove 88 52\ntouch 1 1\nbutton 1 0\n" {
		t.Fatal(string(b))
	}
}
func TestShield(t *testing.T) {
	a := loadArt("/etc/z50-desktop/wallpaper.jpg")
	if a == nil {
		t.Fatal("wallpaper")
	}
	im := splashCanvas()
	a.rotate(im, 0)
	buf := append([]byte(nil), im.Pix...)
	a.rotate(im, 45)
	if bytes.Equal(buf, im.Pix) {
		t.Fatal("stationary")
	}
	a.rotate(im, 360)
	if !bytes.Equal(buf, im.Pix) {
		t.Fatal("phase drift")
	}
	now := time.Now()
	slow := spinClock{last: now, sample: now, load: 100}
	fast := spinClock{last: now, sample: now}
	if slow.advance(now.Add(time.Second/5)) >= fast.advance(now.Add(time.Second/5)) {
		t.Fatal("speed")
	}
}
func TestDragSnapshot(t *testing.T) {
	b := image.Rect(0, 0, 720, 480)
	f := &xFrame{pixels: make([]byte, 720*480*4), previous: make([]byte, 720*480*4), stride: 720 * 4, rgba: image.NewRGBA(b), dragging: true, scanBudget: 1}
	s := &screen{w: 720, h: 480, camera: make([]byte, 0x400000), row: make([]byte, 720*480*4)}
	for i := range f.pixels {
		f.pixels[i] = 255
	}
	if err := f.render(s, image.Point{}, true); err != nil || f.nextRow == 0 || s.camera[720] != 0 {
		t.Fatal("partial frame", err)
	}
	clear(f.pixels)
	f.scanBudget = 0
	if err := f.render(s, image.Point{}, false); err != nil || s.camera[720] != 255 || s.camera[720*479*2] != 255 {
		t.Fatal("split frame", err)
	}
}
