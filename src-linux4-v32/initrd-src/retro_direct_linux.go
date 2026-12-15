package main

import (
	"bytes"
	"encoding/binary"
	"net"
	"os"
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

func snesServer() error {
	const path = xRoot + "/run/z50-control/snes27"
	c, err := net.ListenUnixgram("unixgram", &net.UnixAddr{Name: path, Net: "unixgram"})
	if err != nil {
		return err
	}
	defer c.Close()
	defer os.Remove(path)
	if err = os.Chown(path, 0, 1000); err != nil {
		return err
	}
	if err = os.Chmod(path, 0660); err != nil {
		return err
	}
	for i := 0; i < cap(snesFree); i++ {
		snesFree <- new(snesPacket)
	}
	for {
		p := <-snesFree
		n, e := c.Read(p.pixels[:])
		if e != nil {
			return e
		}
		if n != snesBytes {
			snesFree <- p
			continue
		}
		p.received = time.Now()
		queueSNES(p)
	}
}

// 4 native pixels to 10 LCD pixels. Keep the shared center chroma pair.
func (f *xFrame) nativeRow(dst, src []byte) {
	lut := (*[65536]uint32)(f.snesColors)
	for i, j := 0, 0; i < len(src); i, j = i+8, j+20 {
		p, q := src[i:i+8], dst[j:j+20]
		a, b := lut[binary.LittleEndian.Uint16(p[2:])], lut[binary.LittleEndian.Uint16(p[4:])]
		binary.LittleEndian.PutUint32(q[0:4], lut[binary.LittleEndian.Uint16(p)])
		binary.LittleEndian.PutUint32(q[4:8], a)
		binary.LittleEndian.PutUint32(q[12:16], b)
		binary.LittleEndian.PutUint32(q[16:20], lut[binary.LittleEndian.Uint16(p[6:])])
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
