package main

// Bounded, progressive (non-fragmented) AVC reader for Nikon MOV / MP4.
// Offsets stay 64 bit, including on ARM32. Never load a whole movie.
import (
	"bytes"
	"encoding/binary"
	"errors"
	"fmt"
	"os"
	"crypto/sha256";"io"
	"time"
)

var be = binary.BigEndian
var formatErr = errors.New("unsupported or damaged movie")

type sample struct {
	off  int64
	n    int
	sync bool
}
type movie struct {
	f             *os.File
	width, height int
	period        time.Duration
	params        []byte
	frames        []sample
}

func atom(b []byte, name string) []byte {
	for len(b) >= 8 {
		n := int(be.Uint32(b))
		if n < 8 || n > len(b) {
			return nil
		}
		if string(b[4:8]) == name {
			return b[8:n]
		}
		b = b[n:]
	}
	return nil
}
func table(b []byte, name string, stride int) []byte {
	b = atom(b, name)
	if len(b) < 8 {
		return nil
	}
	n := int(be.Uint32(b[4:]))
	if n < 1 || n > (len(b)-8)/stride {
		return nil
	}
	return b[8 : 8+n*stride]
}

// Known Nikon High profile 4:2:0, SPS id 0 and PPS without its own
// scaling lists. This stream signals implicit Flat_16, but the hardware
// applied JVT defaults on DSC_0001.MOV. Signal identical values explicitly.
// Each list uses delta_scale +8 then -16. The next zero means repeat 16.
// Prepacked 88 bits including flags. Keep other profiles/PPS untouched.
func (m *movie) explicitFlat() bool {
	original := []byte{0x67, 0x64, 0, 0x2a, 0xac, 0x56, 0xc0, 0x78, 0x02, 0x27, 0xe5, 0x9b, 0x80, 0x80, 0x80, 0xa0, 0, 0, 0x7d, 0x20, 0, 0x3a, 0x98, 0x10, 0x80}
	pps := []byte{0, 0, 0, 1, 0x68, 0xce, 0x1f, 0x2c}
	if len(m.params) != 4+len(original)+len(pps) || !bytes.Equal(m.params[4:4+len(original)], original) || !bytes.Equal(m.params[4+len(original):], pps) {
		return false
	}
	m.params = append([]byte{0, 0, 0, 1, 0x67, 0x64, 0, 0x2a, 0xad, 0x84, 0x01, 0x09, 0x08, 0x02, 0x12, 0x10, 0x04, 0x30, 0x80, 0x21, 0x56, 0xc0, 0x78, 0x02, 0x27, 0xe5, 0x9b, 0x80, 0x80, 0x80, 0xa0, 0, 0, 0x7d, 0x20, 0, 0x3a, 0x98, 0x10, 0x80}, pps...)
	return true
}
func (m *movie) parse(st []byte, size int64) error {
	desc := atom(st, "stsd")
	if len(desc) < 8 {
		return formatErr
	}
	av := atom(desc[8:], "avc1")
	if len(av) < 78 {
		return formatErr
	}
	m.width = int(be.Uint16(av[24:]))
	m.height = int(be.Uint16(av[26:]))
	if !((m.width == 3840 || m.width == 3216) && m.height == 2160 || m.width == 1920 && m.height == 1080 || m.width == 1280 && m.height == 720) {
		return fmt.Errorf("unsupported %dx%d", m.width, m.height)
	}
	cfg := atom(av[78:], "avcC")
	if len(cfg) < 7 || cfg[0] != 1 || cfg[5]&31 != 1 || cfg[4]&3 != 3 {
		return formatErr
	}

	cfg = cfg[6:]
	for _, kind := range []byte{7, 8} {
		if kind == 8 {
			if len(cfg) < 1 || cfg[0] != 1 {
				return formatErr
			}
			cfg = cfg[1:]
		}
		if len(cfg) < 2 {
			return formatErr
		}
		n := int(be.Uint16(cfg))
		cfg = cfg[2:]
		if n < 2 || n > len(cfg) || cfg[0]&31 != kind {
			return formatErr
		}
		m.params = append(m.params, 0, 0, 0, 1)
		m.params = append(m.params, cfg[:n]...)
		cfg = cfg[n:]
	}
	lengths := atom(st, "stsz")
	if len(lengths) < 12 || be.Uint32(lengths[4:]) != 0 {
		return formatErr
	}
	total := int(be.Uint32(lengths[8:]))
	lengths = lengths[12:]
	if total < 2 || total > 250000 || total > len(lengths)/4 {
		return formatErr
	}
	steps := table(st, "stsc", 12)
	chunks := table(st, "stco", 4)
	stride := 4
	if len(chunks) == 0 {
		chunks = table(st, "co64", 8)
		stride = 8
	}
	if len(steps) == 0 || be.Uint32(steps) != 1 {
		return formatErr
	}
	key := table(st, "stss", 4)
	m.frames = make([]sample, 0, total)
	for i := 1; len(chunks) > 0; i++ {
		if len(steps) > 12 && be.Uint32(steps[12:]) == uint32(i) {
			steps = steps[12:]
		}
		count := int(be.Uint32(steps[4:]))
		if count < 1 || count > total-len(m.frames) || be.Uint32(steps[8:]) != 1 {
			return formatErr
		}
		off := int64(be.Uint32(chunks))
		if stride == 8 {
			off = int64(be.Uint64(chunks))
		}
		chunks = chunks[stride:]
		for j := 0; j < count; j++ {
			n := int(be.Uint32(lengths))
			lengths = lengths[4:]
			if n < 5 || n > 8<<20 || off < 0 || off > size-int64(n) {
				return formatErr
			}
			sync := len(key) >= 4 && be.Uint32(key) == uint32(len(m.frames)+1)
			if sync {
				key = key[4:]
			}
			m.frames = append(m.frames, sample{off, n, sync || len(m.frames) == 0})
			off += int64(n)
		}
	}
	if len(m.frames) != total {
		return formatErr
	}
	return nil
}
func openMovie(f *os.File) (*movie, error) {
	stat, e := f.Stat()
	if e != nil || !stat.Mode().IsRegular() {
		return nil, formatErr
	}
	var head [16]byte
	for off, i := int64(0), 0; off+16 <= stat.Size() && i < 1024; i++ {
		if _, e = f.ReadAt(head[:], off); e != nil {
			return nil, e
		}
		n, h := int64(be.Uint32(head[:])), int64(8)
		if n == 1 {
			n = int64(be.Uint64(head[8:]))
			h = 16
		}
		if n < h || n > stat.Size()-off {
			return nil, formatErr
		}
		if string(head[4:8]) == "moov" {
			if n > 16<<20 {
				return nil, formatErr
			}
			b := make([]byte, n-h)
			if _, e = f.ReadAt(b, off+h); e != nil {
				return nil, e
			}
			for len(b) >= 8 {
				sz := int(be.Uint32(b))
				if sz < 8 || sz > len(b) {
					return nil, formatErr
				}
				if string(b[4:8]) == "trak" {
					md := atom(b[8:sz], "mdia")
					hd := atom(md, "hdlr")
					if len(hd) >= 12 && string(hd[8:12]) == "vide" {
						st := atom(atom(md, "minf"), "stbl")
						ts := atom(md, "mdhd")
						dur := table(st, "stts", 8)
						if len(ts) < 16 || len(dur) < 8 {
							return nil, formatErr
						}
						p := 12
						if ts[0] == 1 {
							p = 20
						}
						if len(ts) < p+4 {
							return nil, formatErr
						}
						scale := int64(be.Uint32(ts[p:]))
						if scale == 0 {
							return nil, formatErr
						}
						m := &movie{f: f, period: time.Second * time.Duration(be.Uint32(dur[4:])) / time.Duration(scale)}
						if m.period < 8*time.Millisecond || m.period > time.Second {
							return nil, formatErr
						}
						return m, m.parse(st, stat.Size())
					}
				}
				b = b[sz:]
			}
			break
		}
		off += n
	}
	return nil, formatErr
}

func previewFile(f *os.File, m *movie) *os.File {
	if _, err := os.Stat("runs/v4y/Z50CACHE"); err != nil {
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
	a, err := os.Open(fmt.Sprintf("runs/v4y/Z50CACHE/%x.mp4", h.Sum(nil)))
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


func main(){
 f,e:=os.Open("runs/v4y/source.mov")
 if e!=nil{panic(e)}
 defer f.Close()
 m,e:=openMovie(f)
 if e!=nil||!m.explicitFlat(){panic("source")}
 a:=previewFile(f,m)
 if a==nil{panic("no preview")}
 t,e:=openMovie(a)
 if e!=nil || len(t.frames)!=300{panic("wrong preview")}
 defer a.Close()
 fmt.Println("PROXY-PASS",m.period,len(m.frames),t.period,len(t.frames))
 m.period*=2
 if previewFile(f,m)!=nil{panic("accepted wrong duration")}
 if previewFile(a,m)!=nil{panic("accepted wrong hash")}
 fmt.Println("IDENTITY-PASS")
}
