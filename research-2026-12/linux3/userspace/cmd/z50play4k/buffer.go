package main

import (
	"crypto/sha256"
	"fmt"
	"io"
	"os"
	"sync"
	"sync/atomic"
	"time"
)

// A local, optional preview is indexed by the full original SHA-256. Never
// substitute it for software decoding or use a filename alone as identity.
func previewFile(f *os.File, m *movie) *os.File {
	if _, err := os.Stat("/run/z50-log/Z50CACHE"); err != nil {
		return nil
	}
	st, err := f.Stat()
	if err != nil || st.Size() > 128<<20 {
		return nil
	}
	h := sha256.New()
	if _, err = io.Copy(h, io.NewSectionReader(f, 0, st.Size())); err != nil {
		return nil
	}
	a, err := os.Open(fmt.Sprintf("/run/z50-log/Z50CACHE/%x.mp4", h.Sum(nil)))
	if err != nil {
		return nil
	}
	t, err := openMovie(a)
	if err != nil || t.width != m.width || t.height != m.height || len(t.frames) == 0 ||
		time.Duration(len(t.frames))*t.period-time.Duration(len(m.frames))*m.period > time.Millisecond ||
		time.Duration(len(m.frames))*m.period-time.Duration(len(t.frames))*t.period > time.Millisecond {
		a.Close()
		return nil
	}
	return a
}

// A multi-session UHD movie loses all decoder banks on each STOP. Retain
// scaled NV12 pictures only. No DMA pointer survives the session. One LCD
// owner, and no edits to the picture currently scanned or the previous one.
type pendingLCD struct {
	ending      atomic.Bool
	mu          sync.Mutex
	free, ready chan []uint32
	done        chan struct{}
}

func (g *gevgShow) enableQueue(stop <-chan struct{}, period time.Duration) {
	q := &pendingLCD{free: make(chan []uint32, 20), ready: make(chan []uint32, 20), done: make(chan struct{})}
	for i := 0; i < cap(q.free); i++ {
		q.free <- make([]uint32, 480*405/4)
	}
	g.queue = q
	go func() {
		defer close(q.done)
		var next time.Time
		var last []uint32
		defer func() {
			if last != nil {
				q.free <- last
			}
		}()
		for {
			select {
			case <-stop:
				return
			default:
			}
			if dur := time.Until(next); dur > 0 {
				time.Sleep(dur)
			}
			var pic []uint32
			if moviePaused.Load() && last != nil && !q.ending.Load() {
				pic = last
			} else {
				select {
				case <-stop:
					return
				case pic = <-q.ready:
					if pic == nil {
						return
					}
				}
				if last != nil {
					q.free <- last
				}
				last = pic
			}
			q.mu.Lock()
			b := (g.cur + 1) % 3
			g.transferPreview(b, pic, true)
			g.flip(b)
			q.mu.Unlock()
			interval := period
			if len(q.ready) < 12 {
				interval += 10 * time.Millisecond
			}
			if len(q.ready) < 5 {
				interval += 12 * time.Millisecond
			}
			if moviePaused.Load() {
				interval = 90 * time.Millisecond
			}
			next = next.Add(interval)
			if time.Since(next) > interval {
				next = time.Now().Add(interval)
			}
		}
	}()
}
func (g *gevgShow) transferPreview(b int, p []uint32, write bool) {
	y, c := g.lchAddr(g.bufAddr(b))
	base := uintptr(y - lchBufs)
	for row := 0; row < 405; row++ {
		if row == 270 {
			base = uintptr(c - lchBufs)
		}
		line := p[row*120 : row*120+120]
		if write {
			g.bufs.put(base, line)
		} else {
			for x := range line {
				line[x] = *g.bufs.p(base + 4*uintptr(x))
			}
		}
		base += 720
	}
}
func (g *gevgShow) flip(back int) {
	g.stampPanels(back)
	ly, lc := g.lchAddr(g.bufAddr(back))
	g.lch.wr(0x210, ly)
	g.lch.wr(0x220, lc)
	g.cur = back
	now := time.Now()
	if !g.lastFlip.IsZero() && !moviePaused.Load() {
		d := now.Sub(g.lastFlip)
		if d > g.longest {
			g.longest = d
		}
		if d > 150*time.Millisecond {
			g.stalls++
		}
	}
	g.flips++
	g.lastFlip = now
}
func (g *gevgShow) endQueue() {
	if q := g.queue; q != nil {
		q.ending.Store(true)
		close(q.ready)
		<-q.done
	}
	fmt.Printf("DISPLAY flips=%d max_gap_ms=%d stalls150=%d\n", g.flips, g.longest.Milliseconds(), g.stalls)
}
