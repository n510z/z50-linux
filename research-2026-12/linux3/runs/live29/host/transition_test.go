package main

import (
	"bytes"
	"image"
	"testing"
)

func TestRetro29Panel(t *testing.T) {
	f := xFrame{stride: 2880, pixels: make([]byte, 480*2880), previous: make([]byte, 480*2880), rgba: image.NewRGBA(image.Rect(0, 0, 720, 480))}
	s := screen{w: 720, h: 480, camera: make([]byte, 720*480*2+16), row: make([]byte, 720*480*4)}
	f.setRetroView(4)
	pkt := new(snesPacket)
	for i := 0; i < snesBytes; i++ {
		pkt.pixels[i] = byte(i*131 + i/173)
	}
	f.direct = pkt
	f.renderPacket29(&s, image.Point{}, nil)
	ref := bytes.Clone(s.camera)
	if f.zoomFrames != 1 {
		t.Fatal("first")
	}
	f.renderSNES(&s, image.Point{})
	if f.zoomFrames != 1 || !bytes.Equal(s.camera, ref) {
		t.Fatal("repeat")
	}
	f.setRetroView(5)
	f.renderSNES(&s, image.Point{})
	if bytes.Equal(ref[:68*1440], s.camera[:68*1440]) {
		t.Fatal("panel missing")
	}
	f.setRetroView(4)
	f.renderSNES(&s, image.Point{})
	if !bytes.Equal(s.camera, ref) {
		t.Fatal("panel residue")
	}
	// Simulate the stream timeout without touching the live free list.
	f.direct = nil
	f.zoomFirst = true
	f.renderSNES(&s, image.Point{})
	if bytes.Equal(s.camera, ref) {
		t.Fatal("X fallback")
	}
	if !bytes.Equal(s.camera[720*480*2:], make([]byte, 16)) {
		t.Fatal("guard")
	}
}
