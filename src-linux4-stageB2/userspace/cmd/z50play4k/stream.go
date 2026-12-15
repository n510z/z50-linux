package main

import (
	"errors"
	"fmt"
	"io"
	"os"
	"runtime"
	"syscall"
	"unsafe"
)

const feedSize = 1 << 20

type feedRequest struct {
	addr                       uint64
	part, offset, length, last uint32
}

// This driver advertises support before START. Old kernels ignore START
// flags, so never infer support from an apparently successful START.
func bankSupport() (bool, error) {
	f, err := os.OpenFile("/dev/z50-h264", os.O_RDWR, 0)
	if err != nil {
		return false, err
	}
	defer f.Close()
	var cap uint32
	err = ioctl(f.Fd(), (2<<30)|(4<<16)|('Z'<<8)|0x14, unsafe.Pointer(&cap))
	if errors.Is(err, syscall.ENOTTY) {
		return false, nil
	}
	if err != nil {
		return false, err
	}
	if cap != inputBankSize {
		return false, fmt.Errorf("unexpected bank size %d", cap)
	}
	return true, nil
}

type feedChunk struct {
	data []byte
	last bool
}
type bankStream struct {
	stop              <-chan struct{}
	cancel, done      chan struct{}
	free              chan []byte
	ready             chan feedChunk
	partial           []byte
	err               error // read after ready closes
	written, consumed int64
	released          uint32
	ends              []int64
	eof               bool
	send              func(uint32, uint32, []byte, bool) error
}

func (s *bankStream) attach(dev *os.File) {
	s.send = func(part, off uint32, b []byte, last bool) error {
		req := feedRequest{addr: uint64(uintptr(unsafe.Pointer(&b[0]))), part: part, offset: off, length: uint32(len(b))}
		if last {
			req.last = 1
		}
		err := ioctl(dev.Fd(), (1<<30)|(unsafe.Sizeof(req)<<16)|('Z'<<8)|0x15, unsafe.Pointer(&req))
		runtime.KeepAlive(b)
		return err
	}
}

func (s *bankStream) flush(last bool) error {
	select {
	case <-s.cancel:
		return io.ErrClosedPipe
	case <-s.stop:
		return io.ErrClosedPipe
	case s.ready <- feedChunk{s.partial, last}:
		s.partial = nil
		return nil
	}
}
func (s *bankStream) Write(p []byte) (int, error) {
	total := len(p)
	for len(p) > 0 {
		if len(s.partial) == feedSize {
			if err := s.flush(false); err != nil {
				return total - len(p), err
			}
		}
		if s.partial == nil {
			select {
			case <-s.cancel:
				return total - len(p), io.ErrClosedPipe
			case <-s.stop:
				return total - len(p), io.ErrClosedPipe
			case s.partial = <-s.free:
			}
		}
		n := min(feedSize-len(s.partial), len(p))
		s.partial = append(s.partial, p[:n]...)
		p = p[n:]
	}
	return total, nil
}

func streamMovie(m *movie, first, end int, stop <-chan struct{}) *bankStream {
	s := &bankStream{stop: stop, cancel: make(chan struct{}), done: make(chan struct{}), free: make(chan []byte, 20), ready: make(chan feedChunk, 20), ends: make([]int64, end-first)}
	for i := 0; i < cap(s.free); i++ {
		s.free <- make([]byte, 0, feedSize)
	}
	v := *m
	v.frames = m.frames[first:end]
	go func() {
		defer close(s.done)
		defer close(s.ready)
		// First AU can already contain parameter sets. Use the actual
		// inserted byte count, not the MOV container's sample offsets.
		s.err = v.continuous(s, func(extra int) {
			n := int64(extra)
			for i, sample := range v.frames {
				n += int64(sample.n)
				s.ends[i] = n
			}
		})
		if s.err == nil {
			var tail [256]byte
			copy(tail[:], []byte{0, 0, 0, 1, 10, 128, 0, 0, 0, 1, 11, 128})
			_, s.err = s.Write(tail[:])
		}
		if s.err == nil {
			s.err = s.flush(true)
		}
	}()
	return s
}
func (s *bankStream) close() { close(s.cancel); <-s.done }

// Use a second guard in addition to the driver's IRQ check. Even if an
// interrupt arrives early, do not reuse a bank until a complete decoded
// access unit has reached the next bank. Never use wall time as ownership.
func (s *bankStream) permitted() bool {
	part := s.written / inputBankSize
	return part < 2 || (int64(s.released) >= part-1 && s.consumed >= (part-1)*inputBankSize)
}
func (s *bankStream) transfer(block bool) error {
	if !s.permitted() {
		return fmt.Errorf("bank not released at %d", s.written)
	}
	var chunk feedChunk
	var ok bool
	if block {
		select {
		case <-s.stop:
			return io.ErrClosedPipe
		case chunk, ok = <-s.ready:
		}
	} else {
		select {
		case chunk, ok = <-s.ready:
		default:
			return nil
		}
	}
	if !ok {
		if s.err != nil {
			return s.err
		}
		return io.ErrUnexpectedEOF
	}
	part, off := uint32(s.written/inputBankSize), uint32(s.written%inputBankSize)
	err := s.send(part, off, chunk.data, chunk.last)
	if err != nil {
		return fmt.Errorf("bank feed part=%d off=%d: %w", part, off, err)
	}
	s.written += int64(len(chunk.data))
	s.eof = chunk.last
	s.free <- chunk.data[:0]
	return nil
}
func (s *bankStream) prime() error {
	for !s.eof && s.written < 2*inputBankSize {
		if err := s.transfer(true); err != nil {
			return err
		}
	}
	return nil
}
func (s *bankStream) before(i int) error {
	// Always submit complete AUs, including a lookahead picture and
	// Annex B end markers on the last picture. Never advance on underrun.
	target := s.ends[min(i+1, len(s.ends)-1)]
	if i+2 >= len(s.ends) {
		target += 256
	}
	for s.written < target {
		if s.eof {
			return io.ErrUnexpectedEOF
		}
		if err := s.transfer(true); err != nil {
			return err
		}
	}
	// STEP requires at least one committed bank after the last IRQ.
	// FEED commits only the final chunk of a bank (or EOF). Bytes queued
	// for individual pictures alone cannot satisfy that contract.
	for !s.eof && s.written/inputBankSize <= int64(s.released) {
		if err := s.transfer(true); err != nil {
			return err
		}
	}
	// Follow consumption with a small lead. Limit background copies per
	// frame so a burst from SD does not monopolize the display thread.
	goal := s.consumed + inputBankSize + 12*feedSize
	for k := 0; k < 2 && !s.eof && s.written < goal && s.permitted(); k++ {
		start := s.written
		if err := s.transfer(false); err != nil {
			return err
		}
		if s.written == start {
			break
		}
	}
	return nil
}
func (s *bankStream) after(i int, released uint32) error {
	s.consumed = s.ends[i]
	if released == s.released {
		return nil
	}
	if released != s.released+1 || int64(released)*inputBankSize > s.consumed+8<<20 {
		return fmt.Errorf("unexpected input event %d at frame %d", released, i+1)
	}
	s.released = released
	fmt.Printf("CODEC retired=%d frame=%d consumed=%d uploaded=%d\n", released, i+1, s.consumed, s.written)
	return nil
}
