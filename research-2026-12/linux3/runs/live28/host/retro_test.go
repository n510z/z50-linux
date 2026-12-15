package main

import (
	"os"
	"testing"
)

func TestRetroCameraKeys(t *testing.T) {
	f, err := os.CreateTemp(t.TempDir(), "events")
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	frame := &xFrame{input: f}
	var h desktopHID
	r := retroState{1, 38, 52, 53, 23, 36, 24, 39, 36, 0x49}
	for _, code := range []uint16{106, 28, 30, 46, 23, 19, 256 + 0x49} {
		if !r.handle(frame, &h, event{code: code, value: 1}) {
			t.Fatal(code)
		}
	}
	r.handle(frame, &h, event{code: 106, value: 2})
	r.handle(frame, &h, event{code: 19, value: 0})
	r.handle(frame, &h, event{code: 256 + 0x49, value: 0})
	r.handle(frame, &h, event{code: 15, value: 1})
	b, _ := os.ReadFile(f.Name())
	if string(b) != "key 114 1\nkey 38 1\nkey 52 1\nkey 53 1\nkey 23 1\nkey 36 1\nkey 36 0\nkey 95 1\nkey 95 0\n" {
		t.Fatal(string(b))
	}
	releaseRetro(frame, &h)
	if len(h.down) != 0 {
		t.Fatal("game keys stuck")
	}
	r[0] = 2
	if r.handle(frame, &h, event{code: 28, value: 1}) || r.handle(frame, &h, event{code: 106, value: 1}) {
		t.Fatal("pointer stolen")
	}
}
func TestTrashIsClose(t *testing.T) {
	f, err := os.CreateTemp(t.TempDir(), "events")
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	frame := &xFrame{input: f}
	var h desktopHID
	var r retroState
	for _, v := range []int{1, 2, 0} {
		if !r.handle(frame, &h, event{code: 111, value: v}) {
			t.Fatal(v)
		}
	}
	b, _ := os.ReadFile(f.Name())
	if string(b) != "key 64 1\nkey 70 1\nkey 70 0\nkey 64 0\n" || len(h.down) != 0 {
		t.Fatal(string(b))
	}
}
