package main

// Bounded, progressive (non-fragmented) AVC reader for Nikon MOV / MP4.
// Offsets stay 64 bit, including on ARM32. Never load a whole movie.
import (
	"bytes"
	"encoding/binary"
	"errors"
	"fmt"
	"os"
	"sync/atomic"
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
	quickSeek     bool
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

// Split only on a random-access sample. Copy consecutive samples in runs,
// then convert each four-byte NAL size to an Annex B start code in place.
func (m *movie) segment(begin, end int) ([]byte, int, error) {
	n, last := len(m.params), begin
	// A small movie needs only one START. Preserve early playback for
	// long files and keep the existing guard before the neutral plane.
	large := false
	if begin == 0 && end > 100 {
		left := inputCap - 4096 - n
		for _, f := range m.frames[:end] {
			if f.n > left {
				large = true
				break
			}
			left -= f.n
		}
	}
	i := begin
	for ; i < end; i++ {
		if m.frames[i].sync {
			// UHD needs the first full segment as runway for SD prefetch.
			if m.width != 3840 && (large || (m.quickSeek && end-begin > 100)) && i-begin >= 30 && n > 16<<20 {
				break
			}
			last = i
		}
		if n+m.frames[i].n > inputCap-4096 {
			break
		}
		n += m.frames[i].n
	}
	if i < end && !m.frames[i].sync {
		i = last
	}
	if i <= begin {
		return nil, begin, formatErr
	}
	n = len(m.params)
	for _, f := range m.frames[begin:i] {
		n += f.n
	}
	buf := make([]byte, n+256)
	pos := copy(buf, m.params)
	idr := false
	for j := begin; j < i; {
		off := m.frames[j].off
		run := m.frames[j].n
		k := j + 1
		for k < i && m.frames[k].off == off+int64(run) && run < 2<<20 {
			run += m.frames[k].n
			k++
		}
		if _, e := m.f.ReadAt(buf[pos:pos+run], off); e != nil {
			return nil, begin, e
		}
		for ; j < k; j++ {
			endPos := pos + m.frames[j].n
			for pos < endPos {
				if endPos-pos < 5 {
					return nil, begin, formatErr
				}
				l := int(be.Uint32(buf[pos:]))
				if l < 1 || l > endPos-pos-4 {
					return nil, begin, formatErr
				}
				if j == begin && buf[pos+4]&31 == 5 {
					idr = true
				}
				be.PutUint32(buf[pos:], 1)
				pos += 4 + l
			}
		}
	}
	if !idr {
		return nil, begin, formatErr
	}
	copy(buf[n:], []byte{0, 0, 0, 1, 10, 128, 0, 0, 0, 1, 11, 128})
	return buf, i, nil
}
func playMovie(f *os.File, show, probe bool, limit, seek int, stop <-chan struct{}) error {
	m, e := openMovie(f)
	if e != nil {
		return e
	}
	if m.explicitFlat() {
		fmt.Println("MATRIX flat16")
		if show && !probe {
			if alt := previewFile(f, m); alt != nil {
				defer alt.Close()
				m, e = openMovie(alt)
				if e != nil {
					return e
				}
				fmt.Println("MATRIX cached-preview")
			}
		}
	}
	end := len(m.frames)
	if limit > 0 && limit < end {
		end = limit
	}
	fmt.Printf("AVC %dx%d frames=%d period=%v\n", m.width, m.height, len(m.frames), m.period)
	var r *renderer
	var g *gevgShow
	var st stats
	var period time.Duration
	start := time.Now()
	type part struct {
		data []byte
		next int
		err  error
	}
	ready := make(chan part, 1)
	pos := int(time.Duration(seek) * time.Millisecond / m.period)
	if pos >= end {
		pos = end - 1
	}
	if pos < 0 {
		pos = 0
	}
	for pos > 0 && !m.frames[pos].sync {
		pos--
	}
	fmt.Printf("TOTAL %d %d\n", (time.Duration(len(m.frames)) * m.period).Milliseconds(), (time.Duration(pos) * m.period).Milliseconds())
	if !probe && m.width == 3840 && m.height == 2160 && os.Getenv("Z50_LEGACY_SEGMENTS") != "1" {
		n := int64(len(m.params))
		for _, f := range m.frames[pos:end] {
			n += int64(f.n)
		}
		if n > inputCap-4096 {
			supported, err := bankSupport()
			if err != nil {
				return err
			}
			if supported {
				st.stream = streamMovie(m, pos, end, stop)
				defer st.stream.close()
			}
		}
	}
	readPart := func(i int) {
		v := *m
		v.quickSeek = seek > 0 && i == pos
		b, j, err := v.segment(i, end)
		ready <- part{b, j, err}
	}
	if st.stream != nil {
		ready <- part{next: end}
	} else {
		go readPart(pos)
	}
	var shown int
	var playing time.Duration
	// Decode in bounded IDR-aligned sessions. Stop if a codec error is reported.
	for i, sessions := pos, 0; i < end; sessions++ {
		select {
		case <-stop:
			return nil
		default:
		}
		if sessions >= 30 {
			return fmt.Errorf("decoder session limit")
		}
		seg := <-ready
		data, next, e := seg.data, seg.next, seg.err
		select {
		case <-stop:
			return nil
		default:
		}
		if e != nil {
			return e
		}
		fmt.Printf("segment %d:%d bytes=%d\n", i, next, len(data))
		if probe {
			return nil
		}
		if show && g == nil {
			period = m.period
			fastLuma = true
			rgbaChroma = m.width == 3840
			if rgbaChroma && lcdOutW == 0 {
				lcdOutW = 480
			}
			if !rgbaChroma {
				lcdOutW = 0
			}

			g, e = openGevgShow(1)
			if e != nil {
				return e
			}
			defer g.close()
			if overlayMode {
				hideControls.Store(true)
				if err := g.initPanels(); err != nil {
					return err
				}
			}
			g.show()
			// On the Z50, copying scaled NV12 back through the CPU starves
			// scanout. Keep hardware triple buffering and the source cadence.
			if next < end && g.lout != nil && g.lout.s == 480 && g.lout.t == 270 && os.Getenv("Z50_TEST_QUEUE") == "1" && os.Getenv("Z50_NOQUEUE") == "" {
				g.enableQueue(stop, period)
				period = period * 4 / 5
			}
			defer g.endQueue()
		}
		if show {
			r = newRenderer(g)
		}
		if next < end {
			go readPart(next)
		}
		t := time.Now()
		st.progress = func(j int) { fmt.Printf("POS %d\n", (time.Duration(i+j) * m.period).Milliseconds()) }
		e = decodeOnce(data, uint32(m.width), uint32((m.height+15)&^15), 0, 0, next-i, period, r, &st, stop)
		if r != nil {
			r.finish()
			shown += r.shown
			playing += time.Since(t)
			fmt.Printf("shown=%d dropped=%d\n", r.shown, r.dropped)
			if r.err != nil {
				return r.err
			}
		}
		if e != nil {
			return e
		}
		if show && r.shown == 0 {
			return fmt.Errorf("no picture produced")
		}
		i = next
	}
	fmt.Printf("outputs=%d total=%v shown=%d playing=%v\n", st.outputs, time.Since(start), shown, playing)
	return nil
}

var overlayMode bool
var moviePaused, hideControls atomic.Bool

func controlMovie() {
	var b [1]byte
	for {
		if _, e := os.Stdin.Read(b[:]); e != nil {
			return
		}
		switch b[0] {
		case 'V':
			hideControls.Store(false)
		case 'H':
			hideControls.Store(true)
		case 'P':
			moviePaused.Store(true)
		case 'R':
			moviePaused.Store(false)
		}
	}
}

// Read the two button strips from the existing YYUV desktop. Composite only
// into a completed back buffer, never into the surface scanned by the LCD.
// GR0 stays hidden throughout playback. Both source and destination are
// device mappings: use aligned word loads/stores and a cached RAM copy.
type panelRow struct {
	yoff, coff uintptr
	y, c       []uint32
	src        int
}
type moviePanels struct {
	src       *physWin
	rows      []panelRow
	refreshed time.Time
	paused    bool
}

func (g *gevgShow) initPanels() error {
	src, e := mapPhys(g.fd, 0xdfc00000, 720*480*2)
	if e != nil {
		return e
	}
	g.panels = &moviePanels{src: src}
	w, h, y0, c0 := 720, 480, 0, 0
	if g.lout != nil {
		if g.lout.s != 480 || g.lout.t != 270 || lcdOutY != 37 {
			return fmt.Errorf("unexpected overlay geometry")
		}
		w, h, y0, c0 = 480, 270, 172, 307
	}
	for i := 0; i < h; i++ {
		sy, cy := i, i
		if w == 480 {
			sy = 37 + (i*3+1)/2
			cy = i / 2
		}
		if sy < 38 || sy >= 442 || (sy >= 86 && sy < 334) {
			continue
		}
		row := panelRow{src: sy, yoff: uintptr((y0 + i) * 720), coff: uintptr((c0 + cy) * 720), y: make([]uint32, w/4)}
		if w == 720 || i%2 == 0 {
			row.c = make([]uint32, w/4)
		}
		g.panels.rows = append(g.panels.rows, row)
	}
	return nil
}
func (g *gevgShow) stampPanels(back int) {
	p := g.panels
	if p == nil {
		return
	}
	if hideControls.Load() {
		p.refreshed = time.Time{}
		return
	}
	paused := moviePaused.Load()
	fresh := p.paused != paused || time.Since(p.refreshed) > 275*time.Millisecond
	p.paused = paused
	if fresh {
		p.refreshed = time.Now()
	}
	_, stride, coff := g.bufLayout()
	base := uintptr(back) * stride
	for _, r := range p.rows {
		if fresh {
			off := uintptr(r.src * 720 * 2)
			for j := range r.y {
				a, b := *p.src.p(off), *p.src.p(off + 4)
				off += 8
				y := a&65535 | b<<16
				if g.lout != nil {
					c := *p.src.p(off)
					off += 4
					y = (a & 255) | ((b & 65535) << 8) | (c&0xff00)<<16
					b = c
				}
				r.y[j] = y
				if r.c != nil {
					r.c[j] = a>>16 | b&0xffff0000
				}
			}
		}
		g.bufs.put(base+r.yoff, r.y)
		if r.c != nil {
			g.bufs.put(base+coff+r.coff, r.c)
		}
	}
}
