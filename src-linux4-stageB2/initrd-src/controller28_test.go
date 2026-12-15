package main

import (
	"os"
	"strings"
	"testing"
	"time"
)

func TestController28Pro2(t *testing.T) {
	var k [96]byte
	k[38], k[39] = 255, 255
	p := padReport{layout: padLayout(k[:], 0x2dc8, 0x6006)}
	if p.layout != padPro2 {
		t.Fatal("missing 6006")
	}
	for _, a := range []struct {
		kind, code uint16
		v          int
		want       uint16
	}{
		{3, 17, -1, padUp}, {3, 16, 1, padRight}, {3, 17, 1, padDown}, {3, 16, -1, padLeft},
		{1, 304, 1, padA}, {1, 305, 1, padB}, {1, 307, 1, padX}, {1, 308, 1, padY},
		{1, 310, 1, padL}, {1, 311, 1, padR}, {1, 312, 1, padL}, {1, 313, 1, padR},
		{1, 314, 1, padSelect}, {1, 315, 1, padStart}, {1, 309, 1, padSelect}, {1, 306, 1, padStart},
		{3, 5, -1, padUp}, {3, 2, 1, padRight}, {3, 9, 1, padR}, {3, 10, 1, padL},
	} {
		p.update(a.kind, a.code, a.v)
		if p.mask() != a.want {
			t.Fatal(a, p.mask())
		}
		p.update(a.kind, a.code, 0)
		if p.mask() != 0 {
			t.Fatal("release", a)
		}
	}
	p.update(1, 312, 1)
	p.update(3, 10, 1)
	p.update(1, 312, 0)
	if p.mask() != padL {
		t.Fatal("trigger alias")
	}
	p.update(3, 10, 0)
	p.update(3, 0, 1)
	p.update(3, 16, -1)
	if p.mask() != padLeft {
		t.Fatal("hat priority")
	}
	if normalize28(127, [2]int{0, 255}, false) != 0 || normalize28(-30000, [2]int{-32768, 32767}, false) != -1 {
		t.Fatal("dead zone")
	}
}
func TestController28Generic(t *testing.T) {
	var k [96]byte
	k[3] = 1
	k[34] = 3
	if padLayout(k[:], 0, 0) != 0 {
		t.Fatal("keyboard/mouse")
	}
	k[36] = 255
	p := padReport{layout: padLayout(k[:], 0, 0)}
	p.update(1, 288, 1)
	p.update(1, 547, 1)
	if p.mask() != padRight|padA || padProfile(p.mask(), 2) != padRight|padB {
		t.Fatal(p)
	}
	p.update(1, 288, 0)
	p.update(1, 547, 0)
	if p.mask() != 0 {
		t.Fatal("release")
	}
}
func TestController28Route(t *testing.T) {
	file, e := os.CreateTemp(t.TempDir(), "keys")
	if e != nil {
		t.Fatal(e)
	}
	frame := &xFrame{input: file}
	var h desktopHID
	var p, q padRoute
	now := time.Now()
	p.apply(frame, &h, "one", padLeft|padA, now)
	q.apply(frame, &h, "two", padA, now)
	h.release(frame, "one")
	q.apply(frame, &h, "two", 0, now)
	q.apply(frame, &h, "two", padStart|padSelect, now)
	q.tick(frame, &h, "two", now.Add(500*time.Millisecond))
	q.tick(frame, &h, "two", now.Add(601*time.Millisecond))
	q.tick(frame, &h, "two", now.Add(time.Second))
	file.Close()
	b, _ := os.ReadFile(file.Name())
	if string(b) != "key 53 1\nkey 113 1\nkey 113 0\nkey 53 0\nkey 9 1\nkey 9 0\n" || len(h.down) != 0 {
		t.Fatal(strings.TrimSpace(string(b)))
	}
}
func TestRetro28Span(t *testing.T) {
	var a, b [512]byte
	for i := range a {
		a[i] = 1
		lo, hi := nativeSpan(a[:], b[:])
		if lo != i/64*64 || hi != lo+64 {
			t.Fatal(i, lo, hi)
		}
		a[i] = 0
	}
	if x, y := nativeSpan(a[:], b[:]); x != y {
		t.Fatal("no change")
	}
}
