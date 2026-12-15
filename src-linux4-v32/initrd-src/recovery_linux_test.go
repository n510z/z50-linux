package main

import (
	"crypto/pbkdf2"
	"crypto/sha1"
	"encoding/binary"
	"encoding/hex"
	"image"
	"os"
	"path/filepath"
	"testing"
	"time"
)

func TestV4TimingAndSpeed(t *testing.T) {
	now := time.Now()
	for _, c := range []struct {
		busy, quiet bool
		timer, want time.Duration
	}{
		{false, true, 50 * time.Millisecond, 10 * time.Millisecond}, {true, true, time.Second, pollActiveDelay},
		{false, true, 2 * time.Millisecond, 2 * time.Millisecond}, {false, false, time.Second, pollIdleDelay},
		{false, true, -time.Second, pollActiveDelay},
	} {
		if got := mcuPause(c.busy, c.quiet, now.Add(c.timer), now); got != c.want {
			t.Fatal(c, got)
		}
	}
	path := filepath.Join(t.TempDir(), "speed")
	for k, v := range map[string]int{"0": 60, "1": 100, "2": 135, "9": 100, "20": 100} {
		if err := os.WriteFile(path, []byte(k), 0600); err != nil || pointerScale(path) != v {
			t.Fatal(k, err)
		}
	}
	h := map[string][2]int{"button": {1, 0}}
	var prev int
	for _, s := range []int{60, 100, 135} {
		m := pointerMotion{scale: s}
		x, _ := m.step(h, 50*time.Millisecond)
		if x <= prev {
			t.Fatal(s, x)
		}
		prev = x
	}
}

func TestHomeErrorFlag(t *testing.T) {
	path := filepath.Join(t.TempDir(), "HOME95.IMG")
	if err := checkHomeImage(path); err != nil {
		t.Fatal(err)
	}
	b := make([]byte, 2048)
	binary.LittleEndian.PutUint16(b[1080:], 0xef53)
	for _, state := range []byte{0, 1, 2, 3} {
		b[1082] = state
		if err := os.WriteFile(path, b, 0600); err != nil {
			t.Fatal(err)
		}
		if (checkHomeImage(path) != nil) != (state&2 != 0) {
			t.Fatal(state)
		}
	}
	if err := os.WriteFile(path, b[:200], 0600); err != nil {
		t.Fatal(err)
	}
	if checkHomeImage(path) == nil {
		t.Fatal("accepted truncated home")
	}
}

func TestCameraDragFlushAndDisconnect(t *testing.T) {
	f, err := os.CreateTemp(t.TempDir(), "fifo")
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	frame := &xFrame{input: f}
	var h desktopHID
	h.cameraOK(frame, 1, 5, 7)
	h.cameraOK(frame, 2, 9, 7)
	h.cameraOK(frame, 0, 99, 30)
	h.cameraOK(frame, 1, 103, 45)
	h.release(frame, "exmcu")
	got, err := os.ReadFile(f.Name())
	if err != nil {
		t.Fatal(err)
	}
	if string(got) != "move 5 7\nbutton 1 1\nmove 99 30\nbutton 1 0\nmove 103 45\nbutton 1 1\nbutton 1 0\n" || frame.lastSentPoint != image.Pt(103, 45) {
		t.Fatal(string(got))
	}
}

func TestSplashOnCameraBuffer(t *testing.T) {
	if _, err := os.Stat("/etc/z50-desktop/wallpaper.jpg"); err != nil {
		t.Skip(err)
	}
	s := &screen{w: 720, h: 480, cameraMode: "yyuv", camera: make([]byte, 0x400000), row: make([]byte, 720*480*4)}
	art := loadArt("/etc/z50-desktop/wallpaper.jpg")
	if art == nil {
		t.Fatal("missing art")
	}
	im, err := showStartupPhoto(s, art)
	if im.RGBAAt(shieldX, shieldY) != art.wheel.RGBAAt(144, 144) {
		t.Fatal("shield missing from first frame")
	}
	if err != nil || !s.alphaOpaque || im.Bounds().Dx() != 720 {
		t.Fatal("splash", err)
	}
}

func TestHoldAt60Hz(t *testing.T) {
	var d cameraDirection
	var m pointerMotion
	now := time.Unix(100, 0)
	d.update(1, now)
	moves, sum := 0, 0
	for i := 1; i <= 60; i++ {
		if i%12 == 0 {
			d.update(2, now.Add(time.Duration(i)*time.Second/60))
		}
		if d.moving(now.Add(time.Duration(i) * time.Second / 60)) {
			x, _ := m.step(map[string][2]int{"exmcu": {1, 0}}, time.Second/60)
			if x <= 0 || x > 10 {
				t.Fatal(i, x)
			}
			moves++
			sum += x
		}
	}
	t.Logf("hold: 60 ticks, %d continuous steps, %d px + initial 6", moves, sum)
	if moves != 54 || sum < 460 || sum > 500 {
		t.Fatal(sum)
	}
}

// RFC 6070, test 1. A stripped development SDK silently returned zeroes.
func TestPBKDF2KnownAnswer(t *testing.T) {
	key, err := pbkdf2.Key(sha1.New, "password", []byte("salt"), 1, 20)
	if err != nil || hex.EncodeToString(key) != "0c60c80f961f0e71f3a9b524af6012062fe037a6" {
		t.Fatal("PBKDF2 implementation unavailable", err)
	}
}
