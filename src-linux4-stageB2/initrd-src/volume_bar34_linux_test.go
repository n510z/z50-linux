package main

import (
	"bytes"
	"testing"
	"time"
)

func TestVolumeBar34(t *testing.T) {
	now := time.Now()
	a := bytes.Repeat([]byte{103}, 720*480*2)
	s := screen{w: 720, h: 480, cameraMode: "yyuv", row: a, camera: append([]byte{}, a...)}
	var m volumeBar34
	y, u, v := lcdYCbCr(245, 38, 50)
	for n := 0; n <= 30; n++ {
		m.makeTile(n, now)
		m.paint(&s)
		for k := 0; k < 30; k++ {
			pos := ((370-8*k)*720 + 700) * 2
			if bytes.Equal(s.camera[pos:pos+4], []byte{y, y, u, v}) != (k < n) {
				t.Fatal(k, n)
			}
		}
		for j := 0; j < 480; j++ {
			if !bytes.Equal(s.camera[j*1440:j*1440+1360], a[j*1440:j*1440+1360]) {
				t.Fatal("game was covered")
			}
		}
	}
	m.expire(now.Add(time.Second), &s, nil)
	if bytes.Equal(a, s.camera) {
		t.Fatal("early hide")
	}
	m.expire(now.Add(2*time.Second), &s, nil)
	if !bytes.Equal(a, s.camera) {
		t.Fatal("meter left pixels")
	}
}
