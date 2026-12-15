package main
import("fmt";"sync/atomic";"sync";"time";"unsafe";"bytes")
type physWin struct {mem []byte;off uintptr}
type lcdOut struct{s,t,tc int}
type gevgShow struct{queue *pendingLCD; lastFlip time.Time; longest time.Duration; flips,stalls,cur int; lch *physWin;fd int;grey uint32;greyWin *physWin;bufs *physWin;lout *lcdOut;panels *moviePanels}
var lcdOutY=37
var hideControls, moviePaused atomic.Bool
const lcdW=720
const lchBufs=0xdfe00000
const greyBytes=3840*1080
func mapPhys(fd int,phys,size uintptr)(*physWin,error){
    if phys==0xac000000{return &physWin{mem:make([]byte,size)},nil}
    if phys!=0xdfc00000 ||size!=720*480*2{panic("unexpected mapping")}
    return &physWin{mem:bytes.Repeat([]byte{72,72,128,128},int(size/4))},nil
}
func (w *physWin) p(o uintptr) *uint32 { return (*uint32)(unsafe.Pointer(&w.mem[w.off+o])) }
func (w *physWin) rd(o uintptr) uint32 { return atomic.LoadUint32(w.p(o)) }
func (w *physWin) wr(o uintptr, v uint32) {
	atomic.StoreUint32(w.p(o), v)
}

// fill/copy with aligned 32-bit stores only (device/uncached mapping: no memmove).
func (w *physWin) fill(o uintptr, words int, v uint32) {
	for i := 0; i < words; i++ {
		*w.p(o + uintptr(i)*4) = v
	}
	atomic.StoreUint32(w.p(o), v)
}

func (w *physWin) put(o uintptr, words []uint32) {
	for i, v := range words {
		*w.p(o + uintptr(i)*4) = v
	}
	atomic.LoadUint32(w.p(o)) // barrier
}

func (g *gevgShow) bufLayout() (n int, stride, coff uintptr) {
	if g.lout != nil {
		return 3, 0xa0000, 0x50000
	}
	// Native NV16 also needs a third buffer. GEVG overwrites the bottom
	// controls before stampPanels restores them. Keep the previous scan
	// intact. Each 720x480 plane rounds up to 85 pages, six fit in 2 MiB.
	return 3, 0xaa000, 0x55000
}

func (g *gevgShow) setGrey(phys uint32) error {
	// START allocates fresh coherent DMA slabs even at the same address.
	// The mmap can be reused, but its previous contents cannot.
	if g.grey == phys && g.greyWin != nil {
		g.greyWin.fill(0, greyBytes/4, 0x80808080)
		return nil
	}
	w, err := mapPhys(g.fd, uintptr(phys), greyBytes)
	if err != nil {
		return fmt.Errorf("map grey plane %#x: %w", phys, err)
	}
	w.fill(0, greyBytes/4, 0x80808080)
	g.greyWin, g.grey = w, phys
	return nil
}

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
func (g *gevgShow) lchAddr(dy, dc uint32) (uint32, uint32) {
	if g.lout == nil {
		return dy, dc
	}
	return dy + uint32((442-g.lout.t)*lcdW), dc + uint32((442-g.lout.tc)*lcdW)
}

func (g *gevgShow) bufAddr(i int) (uint32, uint32) {
	_, stride, coff := g.bufLayout()
	y := uint32(lchBufs) + uint32(uintptr(i)*stride)
	return y, y + uint32(coff)
}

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

func main(){
 qg:=&gevgShow{bufs:&physWin{mem:make([]byte,0x200000)},lout:&lcdOut{480,270,135},lch:&physWin{mem:make([]byte,4096)}}
 stop:=make(chan struct{})
 qg.enableQueue(stop,time.Millisecond)
 for i:=0;i<20;i++{
  pic:=<-qg.queue.free
  for j:=range pic{pic[j]=uint32(j+i)}
  qg.queue.ready<-pic
 }
 qg.endQueue()
 if qg.flips!=20 || len(qg.queue.free)!=20{panic("queue length")}
 for b:=0;b<3;b++{
  got:=make([]uint32,480*405/4)
  qg.transferPreview(b,got,false)
  for j,x:=range got {if x!=uint32(j+17+b){panic("queue order")}}
 }
 fmt.Println("QUEUE-PASS")
 g0:=&gevgShow{}
 for i:=0;i<2;i++{
   if err:=g0.setGrey(0xac000000);err!=nil{panic(err)}
   if bytes.Count(g0.greyWin.mem,[]byte{128})!=greyBytes{panic("stale grey")}
   clear(g0.greyWin.mem)
 }
 fmt.Println("REFILL-PASS")

 for _,scaled:=range []bool{false,true}{
    g:=&gevgShow{bufs:&physWin{mem:make([]byte,0x200000)}}
    if scaled{g.lout=&lcdOut{480,270,135}}
    if err:=g.initPanels();err!=nil{panic(err)}
    n,stride,coff:=g.bufLayout()
    if n!=3 || n*int(stride)>0x200000 || (!scaled && (coff<720*480 || stride-coff<720*480)) || stride%4096!=0 || coff%4096!=0 {panic("layout")}
    for back:=0;back<n;back++{
        clear(g.bufs.mem)
        hideControls.Store(true);g.stampPanels(back)
        if bytes.Count(g.bufs.mem,[]byte{0})!=len(g.bufs.mem){panic("hidden overlay wrote data")}
        hideControls.Store(false);g.stampPanels(back)
        expected:=make([]byte,0x200000)
        w,h,ofs,uv:=720,480,0,0
        if scaled{w,h,ofs,uv=480,270,172,307}
        for y:=0;y<h;y++{
            sy:=y
            if scaled{sy=37+(3*y+1)/2}
            if !(sy>=38&&sy<86||sy>=334&&sy<442){continue}
            for x:=0;x<w;x++{
                off:=int(stride)*back+x
                expected[off+(ofs+y)*720]=72
                if !scaled{expected[off+int(coff)+y*720]=128}else if y%2==0{expected[off+int(coff)+(uv+y/2)*720]=128}
            }
        }
        if !bytes.Equal(g.bufs.mem,expected){panic("overlay bounds")}
        fmt.Printf("OVERLAY-PASS width=%d buffer=%d rows=%d\n",w,back,len(g.panels.rows))
    }
 }
}
