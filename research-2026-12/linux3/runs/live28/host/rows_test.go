package main
import("encoding/binary";"testing";"time";"os")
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
