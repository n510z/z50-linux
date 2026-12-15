package main

import (
	"bytes"
	"encoding/binary"
	"testing"
)

func frameFixture29() *xFrame {
	f := &xFrame{snesColors: make([]uint32, 65536)}
	for i := range f.snesColors {
		f.snesColors[i] = uint32(i) * 0x9070501
	}
	return f
}
func TestRetro29Diff(t *testing.T) {
	f := frameFixture29()
	a, b := new(snesPacket), new(snesPacket)
	m := bytes.Repeat([]byte{0xa5}, 720*480*2+16)
	ref := bytes.Clone(m)
	for i := range a.pixels {
		a.pixels[i] = byte(i*13 + i/257)
	}
	var old *snesPacket
	for step := 0; step < 5; step++ {
		if step != 0 {
			b.pixels = a.pixels
			for i := step - 1; i < snesBytes; i += step * 991 {
				b.pixels[i] ^= 0x6b
			}
			old = a
			a, b = b, a
		}
		if !f.gameLines29(m, a, old) {
			t.Fatal("unchanged", step)
		}
		for y := 0; y < 240; y++ {
			dst := y*2880 + 80
			f.nativeRow(ref[dst:dst+1280], a.pixels[y*512:(y+1)*512])
			copy(ref[dst+1440:], ref[dst:dst+1280])
		}
		if !bytes.Equal(m, ref) {
			t.Fatal("diff", step)
		}
		if f.gameLines29(m, a, a) {
			t.Fatal("duplicate")
		}
	}
	b.pixels = a.pixels
	if f.gameLines29(m, a, b) {
		t.Fatal("identical packet")
	}
}
func TestRetro29LCH(t *testing.T) {
	f := frameFixture29()
	cur := new(snesPacket)
	for i := 0; i < snesBytes/2; i++ {
		binary.LittleEndian.PutUint16(cur.pixels[2*i:], uint16(i*353+7))
	}
	m := bytes.Repeat([]byte{0xa5}, 0x400000+16)
	if f.gameNV29(m, -1, cur) || f.gameNV29(m, 3, cur) || f.gameNV29(m[:0x3fffff], 0, cur) {
		t.Fatal("bounds")
	}
	ref := bytes.Clone(m)
	for slot := 0; slot < 3; slot++ {
		if !f.gameNV29(m, slot, cur) {
			t.Fatal(slot)
		}
		base := 0x300000 + slot*0x50000
		for y := 0; y < 240; y += 2 {
			for x := 0; x < 288; x += 2 {
				u, v := 2, 2
				for k := 0; k < 4; k++ {
					i, j := x+k%2, y+k/2
					p := uint32(0x80800000)
					if i >= 16 && i < 272 {
						p = f.snesColors[uint16((j*256+i-16)*353+7)]
					}
					ref[base+j*720+i] = byte(p)
					u += int(byte(p >> 16))
					v += int(byte(p >> 24))
				}
				pos := base + 0x30000 + y/2*720 + x
				ref[pos], ref[pos+1] = byte(u/4), byte(v/4)
			}
		}
		if !bytes.Equal(ref, m) {
			t.Fatal("plane/guard", slot)
		}
	}
}
func TestRetro29Input(t *testing.T) {
	p := new(snesPacket)
	queueSNES(p)
	if frameQueue29(1) != nil || len(snesPending) != 1 {
		t.Fatal("input lost frame")
	}
	if <-frameQueue29(0) != p {
		t.Fatal("resume")
	}
}
