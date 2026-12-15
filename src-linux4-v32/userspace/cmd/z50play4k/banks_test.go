package main

import (
	"bytes"
	"crypto/sha256"
	"os"
	"testing"
)

func TestBankSamples(t *testing.T) {
	data := make([]byte, 4129)
	for i := range data {
		data[i] = byte(i*7 + 3)
	}
	want := sha256.Sum256(append(append([]byte{}, data[:128]...), data[4096:4128]...))
	for _, stride := range []int{1, 3, 127, 4096, 5000} {
		reports := 0
		o := bankObserver{total: int64(35)*inputBankSize - 3, report: func(n int64, sum [32]byte) {
			if n != 35 || sum != want {
				t.Fatalf("stride=%d n=%d hash=%x", stride, n, sum)
			}
			reports++
		}}
		b := append([]byte{1, 2, 3}, data...)
		for len(b) > 0 {
			n := min(stride, len(b))
			o.Write(b[:n])
			b = b[n:]
		}
		if reports != 1 {
			t.Fatal(reports)
		}
	}
}

func TestContinuousAnnexB(t *testing.T) {
	f, err := os.CreateTemp(t.TempDir(), "fixture")
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	b := []byte{0, 0, 0, 2, 9, 16, 0, 0, 0, 2, 0x65, 42, 0, 0, 0, 2, 0x65, 43}
	if _, err = f.Write(b); err != nil {
		t.Fatal(err)
	}
	m := movie{f: f, params: []byte{0, 0, 0, 1, 7, 1, 0, 0, 0, 1, 8, 2}, frames: []sample{{0, 12, true}, {12, 6, true}}}
	var got bytes.Buffer
	if err = m.writeContinuous(&got); err != nil {
		t.Fatal(err)
	}
	want := []byte{0, 0, 0, 1, 9, 16, 0, 0, 0, 1, 7, 1, 0, 0, 0, 1, 8, 2, 0, 0, 0, 1, 0x65, 42, 0, 0, 0, 1, 0x65, 43}
	if !bytes.Equal(got.Bytes(), want) {
		t.Fatalf("unexpected stream %x", got.Bytes())
	}
	m.frames[1].n--
	if err = m.writeContinuous(&got); err != formatErr {
		t.Fatal("bad NAL accepted", err)
	}
}
