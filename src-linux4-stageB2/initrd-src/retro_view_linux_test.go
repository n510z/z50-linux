package main

import (
	"bytes"
	"encoding/binary"
	"image"
	"os"
	"testing"
)

func TestRetroPadOK(t *testing.T) {
	for _, code := range []uint16{304, 305, 288, 289} {
		f, err := os.CreateTemp(t.TempDir(), "events")
		if err != nil {
			t.Fatal(err)
		}
		frame := &xFrame{input: f}
		var h desktopHID
		for _, val := range []int{1, 2, 0} {
			if !h.forward(frame, event{path: "pad", kind: 1, code: code, value: val}, 460, 75) {
				t.Fatal(code)
			}
		}
		f.Close()
		got, err := os.ReadFile(f.Name())
		if err != nil || string(got) != "move 460 75\nbutton 1 1\nmove 460 75\nbutton 1 0\n" || len(h.down) > 0 {
			t.Fatal(code, err, string(got))
		}
	}
}

func TestRetro25LCD(t *testing.T) {
	f := xFrame{stride: 2880, pixels: make([]byte, 480*2880), previous: make([]byte, 480*2880), rgba: image.NewRGBA(image.Rect(0, 0, 720, 480))}
	s := screen{w: 720, h: 480, camera: make([]byte, 720*480*2+16), row: make([]byte, 720*480*2)}
	f.setRetroView(4)
	for y := 120; y < 360; y++ {
		for x := 232; x < 488; x++ {
			f.pixels[y*2880+4*x+2] = 255
		}
	}
	f.renderSNES(&s, image.Point{})
	y, u, v := lcdYCbCr(255, 0, 0)
	for _, row := range []int{0, 1, 239, 478, 479} {
		data := s.camera[row*1440:][:1440]
		if !bytes.Equal(data[80:84], []byte{y, y, u, v}) || !bytes.Equal(data[1356:1360], data[80:84]) || data[76] != 0 || data[1360] != 0 {
			t.Fatal(row, data[80:84])
		}
	}
	if !bytes.Equal(s.camera[720*480*2:], make([]byte, 16)) {
		t.Fatal("overflow")
	}
	f.setRetroView(5)
	if !f.zoomBar || !f.zoomFirst {
		t.Fatal("HUD")
	}
	f.setRetroView(0)
	if f.zoomSNES || !f.first || f.snesColors != nil {
		t.Fatal("desktop restore")
	}
}

func TestBootTile25(t *testing.T) {
	buf := make([]byte, 720*480*2)
	seedEarlyArt(buf)
	if len(earlyArt) != 4526 {
		t.Fatal("early art")
	}
	for y := 0; y < 388; y++ {
		for x := 0; x < 92; x++ {
			i := int(earlyArt[64+y/4*46+x/2] >> (4 * (x & 1)) & 15)
			off := (64+y)*1440 + x*8
			if !bytes.Equal(buf[off:off+4], earlyArt[4*i:4*i+4]) || !bytes.Equal(buf[off:off+4], buf[off+4:off+8]) {
				t.Fatal(x, y)
			}
		}
	}
}

func TestRetro27Pixels(t *testing.T) {
	f := xFrame{snesColors: make([]uint32, 65536)}
	for i := range f.snesColors {
		f.snesColors[i] = uint32(i) * 0x10101
	}
	var in [512]byte
	var x [1024]byte
	var direct, legacy [1281]byte
	for first := 0; first < 65536; first += 256 {
		for i := 0; i < 256; i++ {
			v := uint32(i + first)
			binary.LittleEndian.PutUint16(in[i*2:], uint16(v))
			binary.LittleEndian.PutUint32(x[i*4:], (v&0xf800)<<8|(v&0x7e0)<<5|(v&31)<<3)
		}
		f.nativeRow(direct[:], in[:])
		f.snesRow(legacy[:], x[:])
		if direct != legacy || direct[1280] != 0 {
			t.Fatal(first)
		}
	}
}

func TestRetro27Queue(t *testing.T) {
	a, b := new(snesPacket), new(snesPacket)
	queueSNES(a)
	queueSNES(b)
	if len(snesPending) != 1 || len(snesFree) != 1 || <-snesPending != b || <-snesFree != a {
		t.Fatal("stale packet")
	}
}
