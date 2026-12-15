package main
import("fmt";"sync/atomic";"time";"unsafe";"bytes")
type physWin struct {mem []byte;off uintptr}
type lcdOut struct{s,t,tc int}
type gevgShow struct{fd int;bufs *physWin;lout *lcdOut;panels *moviePanels}
var lcdOutY=37
var hideControls atomic.Bool
func mapPhys(fd int,phys,size uintptr)(*physWin,error){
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
	return 2, 0x100000, 0x80000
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
	fresh := time.Since(p.refreshed) > 110*time.Millisecond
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
 for _,scaled:=range []bool{false,true}{
    g:=&gevgShow{bufs:&physWin{mem:make([]byte,0x200000)}}
    if scaled{g.lout=&lcdOut{480,270,135}}
    if err:=g.initPanels();err!=nil{panic(err)}
    n,stride,coff:=g.bufLayout()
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
