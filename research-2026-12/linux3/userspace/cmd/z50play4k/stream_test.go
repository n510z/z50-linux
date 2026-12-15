package main

import (
	"fmt"
	"os"
	"testing"
	"time"
	"unsafe"
)

func TestFeedABI(t *testing.T) {
	if unsafe.Sizeof(feedRequest{}) != 24 || unsafe.Offsetof(feedRequest{}.last) != 20 {
		t.Fatal("feed ABI")
	}
	s := bankStream{written: 2 * inputBankSize}
	if s.permitted() {
		t.Fatal("wrote without event")
	}
	s.consumed = inputBankSize
	if s.permitted() {
		t.Fatal("inferred free bank from frame count")
	}
	s.released = 1
	s.consumed--
	if s.permitted() {
		t.Fatal("early IRQ reused bank")
	}
	s.consumed++
	if !s.permitted() {
		t.Fatal("not released")
	}
	s.written += inputBankSize
	if s.permitted() {
		t.Fatal("next bank reused")
	}
}

func TestFeedCancel(t *testing.T) {
	s := &bankStream{stop: make(chan struct{}), cancel: make(chan struct{}), done: make(chan struct{}), free: make(chan []byte)}
	go func() { defer close(s.done); s.Write([]byte{1}) }()
	close(s.cancel)
	select {
	case <-s.done:
	case <-time.After(time.Second):
		t.Fatal("blocked producer")
	}
}

// Exercise real camera MOV files with a software sink. Generate an event
// only after an entire part was consumed. Never open a device in this test.
func TestCameraFeed(t *testing.T) {
	path := os.Getenv("Z50_FEED_FIXTURE")
	if path == "" {
		t.Skip("no MOV fixture")
	}
	f, e := os.Open(path)
	if e != nil {
		t.Fatal(e)
	}
	defer f.Close()
	m, e := openMovie(f)
	if e != nil {
		t.Fatal(e)
	}
	var cases = [][2]int{{0, len(m.frames)}}
	if len(m.frames) == 501 {
		cases = append(cases, [2]int{0, 115}, [2]int{150, 300})
	}
	for _, v := range cases {
		start := time.Now()
		s := streamMovie(m, v[0], v[1], make(chan struct{}))
		defer s.close()
		var off int64
		hashes := 0
		obs := bankObserver{report: func(n int64, h [32]byte) {
			hashes++
			if v[0] == 0 && v[1] == 501 {
				fmt.Printf("stock %d %x\n", n, h)
			}
		}}
		s.send = func(part, offset uint32, data []byte, last bool) error {
			if int64(part)*inputBankSize+int64(offset) != off || len(data) > feedSize ||
				(len(data) != feedSize && !last) || part >= s.released+2 {
				t.Fatalf("invalid write %d %d %d", part, offset, len(data))
			}
			obs.Write(data)
			off += int64(len(data))
			return nil
		}
		if err := s.prime(); err != nil {
			t.Fatal(err)
		}
		pre := time.Since(start)
		for i := range s.ends {
			if err := s.before(i); err != nil {
				t.Fatalf("frame %d: %v", i, err)
			}
			if err := s.after(i, uint32(s.ends[i]/inputBankSize)); err != nil {
				t.Fatal(err)
			}
		}
		if !s.eof || s.consumed+256 != off || off != obs.total {
			t.Fatalf("incomplete %d / %d", off, s.consumed)
		}
		fmt.Printf("SIM %d..%d bytes=%d samples=%d preload=%v total=%v\n", v[0], v[1], s.consumed, hashes, pre, time.Since(start))
	}
}

// Reproduce the camera trace at frame 244, including a slow SD reader.
func TestFinishPendingBankBeforeStep(t *testing.T) {
	for _, last := range []bool{false, true} {
		s := bankStream{written: 182 * feedSize, consumed: 134751780, released: 2,
			free: make(chan []byte, 12), ready: make(chan feedChunk, 12),
			ends: []int64{135000000, 135200000}}
		buf := make([]byte, feedSize)
		for i := 0; i < 10; i++ {
			if i == 3 && last {
				s.ready <- feedChunk{buf[:47], true}
				break
			}
			s.ready <- feedChunk{buf, false}
		}
		// A slow reader stays open until it has sent the EOF chunk.
		if last {
			close(s.ready)
		}
		s.send = func(part, off uint32, data []byte, eof bool) error {
			if part != 2 || int64(off) != s.written-2*inputBankSize {
				t.Fatal("wrong bank or offset")
			}
			return nil
		}
		if err := s.before(0); err != nil || s.eof != last || !last && s.written != 3*inputBankSize {
			t.Fatalf("incomplete bank %d eof=%v err=%v", s.written, s.eof, err)
		}
	}
}

func TestReadRun(t *testing.T) {
	samples := []sample{{off: 1 << 33, n: 100000}, {off: (1 << 33) + 100800, n: 120000}, {off: 1 << 34, n: 100}}
	if span := videoRun(samples); span != 220800 {
		t.Fatal(span)
	}
	samples[1].off = samples[0].off
	if span := videoRun(samples); span != 100000 {
		t.Fatal(span)
	}
}
func TestSeekSegment(t *testing.T) {
	f, err := os.CreateTemp(t.TempDir(), "seek")
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	m := movie{f: f, width: 1920}
	data := make([]byte, 256<<10)
	be.PutUint32(data, uint32(len(data)-4))
	data[4] = 5
	for i := 0; i < 300; i++ {
		m.frames = append(m.frames, sample{int64(i * len(data)), len(data), i%30 == 0})
		if _, e := f.Write(data); e != nil {
			t.Fatal(e)
		}
	}
	m.quickSeek = true
	_, end, err := m.segment(30, len(m.frames))
	if err != nil || end != 120 {
		t.Fatal(end, err)
	}
}
