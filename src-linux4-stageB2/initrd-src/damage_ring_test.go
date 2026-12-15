package main

import (
	"encoding/binary"
	"image"
	"testing"
)

// Literal screen bounds: this pair of files compiles standalone.
var ringBounds = image.Rect(0, 0, 720, 480)

func newRingFile() []byte {
	return make([]byte, damageRingSize)
}

func putRecord(data []byte, seq uint32, x, y, w, h uint16) {
	slot := 4 + 16*int((seq-1)%damageRingSlots)
	binary.LittleEndian.PutUint32(data[slot:], seq)
	binary.LittleEndian.PutUint16(data[slot+4:], x)
	binary.LittleEndian.PutUint16(data[slot+6:], y)
	binary.LittleEndian.PutUint16(data[slot+8:], w)
	binary.LittleEndian.PutUint16(data[slot+10:], h)
}

func wantRect(t *testing.T, union image.Rectangle, any, full bool, x0, y0, x1, y1 int) {
	t.Helper()
	if full {
		t.Fatalf("unexpected full scan request, union=%v", union)
	}
	if !any {
		t.Fatalf("expected a rectangle")
	}
	if want := (image.Rect(x0, y0, x1, y1)); union != want {
		t.Fatalf("union %v, want %v", union, want)
	}
}

func TestLegacyDamageFile(t *testing.T) {
	if !legacyDamageFile(4) || legacyDamageFile(5) || !legacyDamageFile(0) {
		t.Fatal("wrong legacy detection by size")
	}
	// A 4-byte file parsed as a ring must ask for a full scan, never lie.
	data := []byte{7, 0, 0, 0}
	if _, _, full := damageRects(data, 0, 7, ringBounds); !full {
		t.Fatal("truncated file must request a full scan")
	}
	if _, any, full := damageRects(data, 7, 7, ringBounds); any || full {
		t.Fatal("unchanged head must request nothing")
	}
}

func TestDamageRingEmpty(t *testing.T) {
	data := newRingFile()
	if union, any, full := damageRects(data, 0, 0, ringBounds); any || full || union != (image.Rectangle{}) {
		t.Fatal("empty ring must request nothing")
	}
}

func TestDamageRingOneRecord(t *testing.T) {
	data := newRingFile()
	putRecord(data, 1, 10, 20, 30, 40)
	binary.LittleEndian.PutUint32(data[0:], 1)
	union, any, full := damageRects(data, 0, 1, ringBounds)
	wantRect(t, union, any, full, 10, 20, 40, 60)
}

func TestDamageRingWrapAround(t *testing.T) {
	// A writer that has been through the ring twice: slots hold seq 46..300.
	data := newRingFile()
	for seq := uint32(1); seq <= 300; seq++ {
		putRecord(data, seq, uint16(seq%720), uint16(seq%480), 5, 5)
	}
	binary.LittleEndian.PutUint32(data[0:], 300)
	// 255 records are exactly reconstructable. Their slots wrapped, and the
	// union spans the bounding box of the stored corners.
	union, any, full := damageRects(data, 45, 300, ringBounds)
	if full || !any || union != (image.Rect(46, 46, 305, 305)) {
		t.Fatalf("wrap-around union %v any=%t full=%t", union, any, full)
	}
	// One record more than the ring holds must fall back to a full scan.
	if _, _, full := damageRects(data, 44, 300, ringBounds); !full {
		t.Fatal("lost records must request a full scan")
	}
}

func TestDamageRingRestartAndCorruption(t *testing.T) {
	data := newRingFile()
	putRecord(data, 1, 0, 0, 5, 5)
	putRecord(data, 2, 50, 50, 5, 5)
	binary.LittleEndian.PutUint32(data[0:], 2)
	if _, _, full := damageRects(data, 5, 2, ringBounds); !full {
		t.Fatal("restarted writer (head went backwards) must request a full scan")
	}
	binary.LittleEndian.PutUint32(data[4+16*1:], 9) // slot 1 holds a foreign seq
	if _, _, full := damageRects(data, 0, 2, ringBounds); !full {
		t.Fatal("torn slot must request a full scan")
	}
}

func TestDamageRingClipAndEmpty(t *testing.T) {
	data := newRingFile()
	// Rectangles partly and fully outside the screen, plus an empty one.
	putRecord(data, 1, uint16(720-10), 5, 100, 10)
	putRecord(data, 2, 0, 0, 0, 8)
	putRecord(data, 3, uint16(720), uint16(480), 5, 5)
	binary.LittleEndian.PutUint32(data[0:], 3)
	union, any, full := damageRects(data, 0, 3, ringBounds)
	wantRect(t, union, any, full, 720-10, 5, 720, 15)
	// Only an out-of-screen record: nothing to compare.
	putRecord(data, 1, uint16(720), uint16(480), 5, 5)
	binary.LittleEndian.PutUint32(data[0:], 1)
	if union, any, full := damageRects(data, 0, 1, ringBounds); any || full || union != (image.Rectangle{}) {
		t.Fatal("out-of-screen damage must request nothing")
	}
}

func TestDamageBands(t *testing.T) {
	// A title bar at the top and the tray at the bottom stay two bands; a
	// record touching the title bar merges into it; an off-screen one vanishes.
	data := newRingFile()
	putRecord(data, 1, 100, 426, 200, 54)
	putRecord(data, 2, 44, 0, 642, 40)
	putRecord(data, 3, 44, 38, 642, 4)
	putRecord(data, 4, 900, 900, 5, 5)
	binary.LittleEndian.PutUint32(data[0:], 4)
	bands, full := damageBands(data, 0, 4, ringBounds)
	if full || len(bands) != 2 || bands[0] != image.Rect(44, 0, 686, 42) || bands[1] != image.Rect(100, 426, 300, 480) {
		t.Fatalf("bands %v full=%t", bands, full)
	}
	// The clock on the camera starts at odd X. Cover both chroma pairs,
	// including the rightmost screen pixel, without reading the full row.
	putRecord(data, 1, 665, 427, 54, 52)
	if bands, full := damageBands(data, 0, 1, ringBounds); full || len(bands) != 1 || bands[0] != image.Rect(664, 427, 720, 479) {
		t.Fatalf("clock damage %v full=%t", bands, full)
	}
	putRecord(data, 2, 11, 445, 1, 1)
	if bands, full := damageBands(data, 0, 2, ringBounds); full || len(bands) != 1 || bands[0] != image.Rect(10, 427, 720, 479) {
		t.Fatalf("overlapping rows %v full=%t", bands, full)
	}
	// Only off-screen records, or an unchanged head: no rows to compare.
	putRecord(data, 1, 900, 900, 5, 5)
	binary.LittleEndian.PutUint32(data[0:], 1)
	if bands, full := damageBands(data, 0, 1, ringBounds); full || len(bands) != 0 {
		t.Fatalf("off-screen records gave bands %v full=%t", bands, full)
	}
	if bands, full := damageBands(data, 1, 1, ringBounds); full || len(bands) != 0 {
		t.Fatalf("unchanged head gave bands %v full=%t", bands, full)
	}
	// Lost records and a restarted writer ask for the whole screen.
	for seq := uint32(1); seq <= 300; seq++ {
		putRecord(data, seq, 1, uint16(seq%480), 5, 5)
	}
	binary.LittleEndian.PutUint32(data[0:], 300)
	if _, full := damageBands(data, 44, 300, ringBounds); !full {
		t.Fatal("lost records must request a full scan")
	}
	if _, full := damageBands(data, 301, 300, ringBounds); !full {
		t.Fatal("restarted writer must request a full scan")
	}
}

func TestSnapshotBands(t *testing.T) {
	for _, stride := range []int{720 * 4, 720*4 + 16} {
		src := make([]byte, stride*480)
		for i := range src {
			src[i] = byte(i%253 + 1)
		}
		for _, bands := range [][]image.Rectangle{
			nil, {ringBounds}, {image.Rect(0, 3, 720, 12), image.Rect(718, 479, 720, 480)},
			{image.Rect(18, 8, 334, 34), image.Rect(150, 91, 310, 122)},
		} {
			got, want := make([]byte, len(src)), make([]byte, len(src))
			snapshotBands(got, src, stride, bands)
			for _, r := range bands {
				for y := r.Min.Y; y < r.Max.Y; y++ {
					for x := r.Min.X * 4; x < r.Max.X * 4; x++ {
						want[y*stride+x] = src[y*stride+x]
					}
				}
			}
			for j := range want {
				if got[j] != want[j] {
					t.Fatalf("stride %d bands %v byte %d", stride, bands, j)
				}
			}
		}
	}
}
