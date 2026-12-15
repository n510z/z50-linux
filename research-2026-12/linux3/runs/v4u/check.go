package main

import (
	"fmt"
	"image"
	"image/draw"
	"image/jpeg"
	"math"
	"os"
	"strconv"
	"strings"
	"sync/atomic"
	"image/color";"image/png";_ "embed"
	"time"
)

var artReady = make(chan *bootArt, 1)
var bootStep atomic.Int32
var bootClock = time.Now()
var bootElapsed time.Duration

func startBootClock() {
	if up := strings.Fields(read("/proc/uptime")); len(up) > 0 {
		sec, _, _ := strings.Cut(up[0], ".")
		n, _ := strconv.Atoi(sec)
		bootElapsed = time.Duration(n) * time.Second
	}
}

// LCD artwork is sampled from the shipped desktop wallpaper. The original
// cuts off the lower part of the round shield. Continue the radial pattern
// by a half turn, keeping the visible boss, rim and original sRGB colours.
type bootArt struct {
	face  *image.RGBA
	wheel *image.RGBA
}

const shieldX, shieldY, shieldR = 222, 308, 142

var wheelBox = image.Rect(shieldX-shieldR, shieldY-shieldR, shieldX+shieldR, shieldY+shieldR)
var messageBox = image.Rect(384, 212, 704, 350)

func loadArt(path string) *bootArt {
	f, e := os.Open(path)
	if e != nil {
		return nil
	}
	defer f.Close()
	src, e := jpeg.Decode(f)
	if e != nil || src.Bounds() != image.Rect(0, 0, 720, 480) {
		return nil
	}
	a := &bootArt{image.NewRGBA(image.Rect(0, 0, 380, 480)), image.NewRGBA(image.Rect(0, 0, 288, 288))}
	rgb := image.NewRGBA(src.Bounds())
	draw.Draw(rgb, rgb.Bounds(), src, image.Point{}, draw.Src)
	for y := 0; y < 480; y++ {
		for x := 0; x < 380; x++ {
			// Keep the original photo fixed under the rotating cutout.
			sx, sy := x*100/63+105, y*100/63-80
			c := bg
			if sy >= 0 && sy < 480 && sx < 720 {
				c = rgb.RGBAAt(sx, sy)
				t := min(64, min(min(y-50, 352-y)*2, 380-x))
				t = max(t, 0)
				mix := func(v, b byte) byte { return byte((int(v)*t + int(b)*(64-t)) >> 6) }
				c = shade(mix(c.R, bg.R), mix(c.G, bg.G), mix(c.B, bg.B))
			}
			a.face.SetRGBA(x, y, c)
		}
	}
	for y := -144; y < 144; y++ {
		for x := -144; x < 144; x++ {
			dx, dy := x*221/142, y*229/142
			// Keep the original central boss intact. Blend the join
            // outwards from its edge and along the dark side spokes.
            m:=min(32,max(0,min((dy+9)*2,(dx*dx+dy*dy-3600)/32)))
            c:=rgb.RGBAAt(457+dx,410+dy)
            if m>0{
                d:=rgb.RGBAAt(457-dx,410-dy)
                mix:=func(v,b byte)byte{return byte((int(v)*(32-m)+int(b)*m)>>5)}
                c=shade(mix(c.R,d.R),mix(c.G,d.G),mix(c.B,d.B))
            }
			a.wheel.SetRGBA(x+144,y+144,c)
		}
	}
	return a
}
func (a *bootArt) rotate(im *image.RGBA, angle int) {
	sn, cs := math.Sincos(float64(angle%360) * math.Pi / 180)
	u, v := int(cs*65536), int(sn*65536)
	for y := -shieldR; y < shieldR; y++ {
		half := int(math.Sqrt(float64(shieldR*shieldR - y*y)))
		sx, sy := (144<<16)+32768-half*u+y*v, (144<<16)+32768+half*v+y*u
		dst := im.PixOffset(shieldX-half, shieldY+y)
		for x := -half; x < half; x++ {
			off := (sy>>16)*a.wheel.Stride + (sx>>16)*4
			copy(im.Pix[dst:dst+4], a.wheel.Pix[off:off+4])
			dst += 4
			sx += u
			sy -= v
		}
	}
}

type spinClock struct {
	last, sample time.Time
	total, idle  int64
	angle, load  int
}

func (c *spinClock) advance(now time.Time) int {
	if now.Sub(c.sample) >= 500*time.Millisecond {
		fields := strings.Fields(strings.SplitN(read("/proc/stat"), "\n", 2)[0])
		if len(fields) >= 9 {
			var total, idle int64
			for i, s := range fields[1:9] {
				v, _ := strconv.ParseInt(s, 10, 64)
				total += v
				if i == 3 || i == 4 {
					idle += v
				}
			}
			if total > c.total {
				c.load = min(100, max(0, 100-int(100*(idle-c.idle)/(total-c.total))))
			}
			c.total, c.idle = total, idle
		}
		c.sample = now
	}
	if !c.last.IsZero() {
		c.angle = (c.angle + int(min(now.Sub(c.last).Milliseconds(), 250))*(225-c.load*17/10)) % 360000
	}
	c.last = now
	return c.angle / 1000
}
func splashCanvas() *image.RGBA {
	im := image.NewRGBA(image.Rect(0, 0, 720, 480))
	rect(im, 0, 0, 720, 480, bg)
	rect(im, 390, 124, 52, 5, accent)
	label(im, 388, 144, titleText, "Z50 Linux", ink)
	drawLoading(im, 0)
	return im
}
func drawLoading(im *image.RGBA, load int) {
	step := min(4, max(0, int(bootStep.Load())))
	names := [...]string{"Starting display", "Mounting card", "Starting X11", "Loading desktop", "Ready"}
	widths := [...]int{25, 70, 128, 222, 290}
	rect(im, 384, 212, 320, 138, bg)
	label(im, 390, 215, bodyText, names[step], ink)
	seconds := int((time.Since(bootClock) + bootElapsed) / time.Second)
	label(im, 390, 292, bodyText, fmt.Sprintf("%02d:%02d", seconds/60, seconds%60), accent)
	label(im, 548, 292, bodyText, fmt.Sprintf("CPU %3d%%", load), ink)
	rect(im, 390, 262, 290, 8, panel)
	rect(im, 390, 262, widths[step], 8, accent)
}
//go:embed font.bin
var font []byte

func shade(r, g, b byte) color.RGBA { return color.RGBA{r, g, b, 255} }

var bg = shade(18, 24, 32)
var panel = shade(36, 47, 60)
var ink = shade(235, 240, 245)
var accent = shade(105, 218, 178)

func rect(im *image.RGBA, x, y, w, h int, c color.RGBA) {
	draw.Draw(im, image.Rect(x, y, x+w, y+h), image.NewUniform(c), image.Point{}, draw.Src)
}

const (
	uiWidth         = 720
	uiHeight        = 480
	bodyGlyphWidth  = 16
	bodyGlyphHeight = 32
)

type glyphSet struct {
	width, height int
	masks         []byte
}

var bodyText = glyphSet{bodyGlyphWidth, bodyGlyphHeight, font[:95*bodyGlyphWidth*bodyGlyphHeight]}
var titleText = glyphSet{26, 54, font[95*bodyGlyphWidth*bodyGlyphHeight:]}

func label(im *image.RGBA, x, y int, face glyphSet, s string, c color.RGBA) {
	cell := image.Rect(0, 0, face.width, face.height)
	area := face.width * face.height
	ink := image.NewUniform(c)
	for _, r := range s {
		if r < 32 || r > 126 {
			r = '?'
		}
		offset := int(r-32) * area
		mask := image.Alpha{Pix: face.masks[offset : offset+area], Stride: face.width, Rect: cell}
		draw.DrawMask(im, cell.Add(image.Pt(x, y)), ink, image.Point{}, &mask, image.Point{}, draw.Over)
		x += face.width
	}
}

func read(path string) string {
	b, e := os.ReadFile(path)
	if e != nil {
		return "?"
	}
	return strings.TrimSpace(string(b))
}
func main(){
 a:=loadArt("wallpaper.jpg"); im:=splashCanvas()
 draw.Draw(im,a.face.Bounds(),a.face,image.Point{},draw.Src)
 bootStep.Store(3);drawLoading(im,84)
 for i:=0;i<360;i++{a.rotate(im,i);if i%45==0{f,_:=os.Create(fmt.Sprintf("proof-%d.png",i));png.Encode(f,im);f.Close()}}
}