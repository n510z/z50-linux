package main

import (
	"bytes"
	"encoding/binary"
	
	
	"time"
)

// The menu and window remain in X11. Only focused fullscreen RGB565 game
// pixels take this path. Fixed packets, one pending frame, no client mmap.
const snesBytes = 256 * 240 * 2

type snesPacket struct {
	pixels   [snesBytes + 1]byte
	received time.Time
}

var snesPending = make(chan *snesPacket, 1)
var snesFree = make(chan *snesPacket, 4)

func queueSNES(pkt *snesPacket) {
	select {
	case snesPending <- pkt:
		return
	default:
	}
	select {
	case old := <-snesPending:
		snesFree <- old
	default:
	}
	snesPending <- pkt
}

func (f *xFrame) nativeRow(dst, src []byte) {
	for i, j := 0, 0; i < len(src); i, j = i+8, j+20 {
		p, q := src[i:i+8], dst[j:j+20]
		binary.LittleEndian.PutUint32(q[0:4], f.snesColors[binary.LittleEndian.Uint16(p)])
		binary.LittleEndian.PutUint32(q[4:8], f.snesColors[binary.LittleEndian.Uint16(p[2:])])
		binary.LittleEndian.PutUint32(q[12:16], f.snesColors[binary.LittleEndian.Uint16(p[4:])])
		binary.LittleEndian.PutUint32(q[16:20], f.snesColors[binary.LittleEndian.Uint16(p[6:])])
		a, b := binary.LittleEndian.Uint32(q[4:8]), binary.LittleEndian.Uint32(q[12:16])
		// Rounded average of packed chroma bytes, without cross-byte carry.
		uv := (a | b) - (((a ^ b) & 0xfefefefe) >> 1)
		binary.LittleEndian.PutUint32(q[8:12], (a&255)|((b&255)<<8)|(uv&0xffff0000))
	}
}

// Trim in cache-line blocks aligned to the LCD chroma groups. A scrolling
// background normally fails both comparisons on the first block.
func nativeSpan(a, b []byte) (int, int) {
	lo, hi := 0, len(a)
	for lo < hi && bytes.Equal(a[lo:lo+64], b[lo:lo+64]) {
		lo += 64
	}
	for hi > lo && bytes.Equal(a[hi-64:hi], b[hi-64:hi]) {
		hi -= 64
	}
	return lo, hi
}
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
