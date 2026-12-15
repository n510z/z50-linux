package main

import (
	"encoding/binary"
	"os"
	"os/exec"
	"time"
)

// Feed only independent samples to the sandboxed desktop preview.
func previewMovie(f *os.File, seek int, color bool, limit int) error {
	m, e := openMovie(f)
	if e != nil {
		return e
	}
	mode := "--frames"
	if color {
		mode = "--color-frames"
	}
	c := exec.Command("/opt/z50/media", mode)
	c.Stdout, c.Stderr = os.Stdout, os.Stderr
	w, e := c.StdinPipe()
	if e != nil {
		return e
	}
	if e = c.Start(); e != nil {
		return e
	}
	defer func() {
		if c.ProcessState == nil {
			c.Wait()
		}
	}()
	defer w.Close()
	i := min(len(m.frames)-1, max(0, int(time.Duration(seek)*time.Millisecond/m.period)))
	for i > 0 && !m.frames[i].sync {
		i--
	}
	if color {
		// Each packet is one complete access unit. Reordering and reference
		// management belong to libavcodec. Do not reset it on P/B frames.
		var buf []byte
		for first := i; i < len(m.frames) && (limit <= 0 || i-first < limit); i++ {
			s := m.frames[i]
			n := s.n
			if s.sync {
				n += len(m.params)
			}
			if n > 16<<20 {
				return formatErr
			}
			if cap(buf) < n {
				buf = make([]byte, n)
			}
			data := buf[:n]
			pos := 0
			if s.sync {
				pos = copy(data, m.params)
			}
			if _, err := f.ReadAt(data[pos:], s.off); err != nil {
				return err
			}
			for pos < n {
				if n-pos < 5 {
					return formatErr
				}
				length := int(be.Uint32(data[pos:]))
				if length < 1 || length > n-pos-4 {
					return formatErr
				}
				be.PutUint32(data[pos:], 1)
				pos += length + 4
			}
			header := [3]uint32{uint32((time.Duration(i) * m.period).Milliseconds()), uint32((time.Duration(len(m.frames)) * m.period).Milliseconds()), uint32(n)}
			if err := binary.Write(w, binary.LittleEndian, header); err != nil {
				return err
			}
			if _, err := w.Write(data); err != nil {
				return err
			}
		}
		w.Close()
		return c.Wait()
	}
	for ; i < len(m.frames); i++ {
		if !m.frames[i].sync {
			continue
		}
		if m.frames[i].n > 15<<20 {
			return formatErr
		}
		data, _, e := m.segment(i, i+1)
		if e != nil {
			return e
		}
		header := [3]uint32{uint32((time.Duration(i) * m.period).Milliseconds()), uint32((time.Duration(len(m.frames)) * m.period).Milliseconds()), uint32(len(data) - 256)}
		if e = binary.Write(w, binary.LittleEndian, header); e != nil {
			return e
		}
		if _, e = w.Write(data[:len(data)-256]); e != nil {
			return e
		}
	}
	return nil
}
