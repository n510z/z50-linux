from pathlib import Path
# Copy the shipped functions verbatim for a host-side bounds/plane test.
v=Path("userspace/cmd/z50play4k")
g=(v/"gevg_show.go").read_text()
m=(v/"movie.go").read_text()
code="""package main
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
"""
for a,b in [('func (w *physWin) p(','func f32('),('func (g *gevgShow) bufLayout','func (g *gevgShow) bufAddr')]:
 code+=g[g.index(a):g.index(b)]
code+=m[m.index('type panelRow struct'):]
code+="""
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
        fmt.Printf("OVERLAY-PASS width=%d buffer=%d rows=%d\\n",w,back,len(g.panels.rows))
    }
 }
}
"""
Path("runs/v4u/bars.go").write_text(code)
