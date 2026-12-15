package main
import("encoding/binary";"testing")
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
