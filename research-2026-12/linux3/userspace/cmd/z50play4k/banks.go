package main

import (
	"crypto/sha256"
	"fmt"
	"io"
	"os"
	"time"
)

// C2.60 captures HC09 and HC10: one continuous Annex B stream. A 64 MiB
// boundary can cut through a NAL. Only the first picture needs avcC insertion.
// This is a software producer. It never maps the live decoder's DMA buffers.
const inputBankSize = 64 << 20

// Merge neighbouring MOV reads (short interleaved audio gaps are discarded).
// Never cross a large hole or include a partial sample.
func videoRun(samples []sample) int {
	span := samples[0].n
	for _, s := range samples[1:] {
		delta := s.off - samples[0].off
		if delta < int64(span) || delta > int64(span)+16384 || delta+int64(s.n) > 2<<20 {
			break
		}
		span = int(delta) + s.n
	}
	return span
}
func (m *movie) writeContinuous(w io.Writer) error { return m.continuous(w, nil) }
func (m *movie) continuous(w io.Writer, layout func(int)) error {
	var buf []byte
	var base int64
	used := 0
	for frame, sample := range m.frames {
		if used == len(buf) || sample.off < base+int64(used) || sample.off+int64(sample.n) > base+int64(len(buf)) {
			span := videoRun(m.frames[frame:])
			if cap(buf) < span {
				buf = make([]byte, max(span, 2<<20))
			}
			buf = buf[:span]
			base = sample.off
			if _, err := m.f.ReadAt(buf, base); err != nil {
				return err
			}
		}
		start := int(sample.off - base)
		used = start + sample.n
		b := buf[start:used]
		split := -1
		haveSPS, havePPS := false, false
		for pos := 0; pos < len(b); {
			if len(b)-pos < 5 {
				return formatErr
			}
			n := int(be.Uint32(b[pos:]))
			if n < 1 || n > len(b)-pos-4 {
				return formatErr
			}
			be.PutUint32(b[pos:], 1)
			if frame == 0 && split < 0 {
				switch b[pos+4] & 31 {
				case 7:
					haveSPS = true
				case 8:
					havePPS = true
				case 5:
					split = pos
				case 1:
					return formatErr
				}
			}
			pos += 4 + n
		}
		if frame == 0 {
			if split < 0 || haveSPS != havePPS {
				return formatErr
			}
			if layout != nil {
				extra := 0
				if !haveSPS {
					extra = len(m.params)
				}
				layout(extra)
			}
			if !haveSPS {
				if split > 0 {
					if _, err := w.Write(b[:split]); err != nil {
						return err
					}
				}
				if _, err := w.Write(m.params); err != nil {
					return err
				}
				b = b[split:]
			}
		}
		if _, err := w.Write(b); err != nil {
			return err
		}
	}
	return nil
}

// Compare the same bytes that the stock observer sampled. Do not retain
// full frames or allocate either 64 MiB hardware bank for this diagnostic.
type bankObserver struct {
	total  int64
	sample [160]byte
	report func(int64, [32]byte)
}

func (o *bankObserver) Write(b []byte) (int, error) {
	size := len(b)
	for len(b) > 0 {
		pos := int(o.total % inputBankSize)
		n := min(len(b), inputBankSize-pos)
		if pos < 128 {
			copy(o.sample[pos:128], b[:n])
		}
		if pos < 4128 && pos+n > 4096 {
			start := max(pos, 4096)
			copy(o.sample[128+start-4096:], b[start-pos:n])
			if pos+n >= 4128 {
				o.report(o.total/inputBankSize, sha256.Sum256(o.sample[:]))
			}
		}
		o.total += int64(n)
		b = b[n:]
	}
	return size, nil
}
func probeBanks(name string) error {
	f, err := os.Open(name)
	if err != nil {
		return err
	}
	defer f.Close()
	m, err := openMovie(f)
	if err != nil {
		return err
	}
	t := time.Now()
	o := bankObserver{report: func(i int64, sum [32]byte) {
		fmt.Printf("part=%d bank=%d sha256=%x ms=%d\n", i, i%2, sum, time.Since(t).Milliseconds())
	}}
	if err = m.writeContinuous(&o); err != nil {
		return err
	}
	fmt.Printf("frames=%d bytes=%d ms=%d\n", len(m.frames), o.total, time.Since(t).Milliseconds())
	return nil
}
