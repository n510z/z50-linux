package main

import (
	"encoding/binary"
	"fmt"
	"image"
	"image/draw"
	"image/jpeg"
	"io"
	"log"
	"math"
	"os"
	"strconv"
	"strings"
	"sync/atomic"
	"syscall"
	"time"
)

var artReady = make(chan *bootArt, 1)
var bootStep atomic.Int32
var preKernelMS atomic.Int64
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
			m := min(32, max(0, min((dy+9)*2, (dx*dx+dy*dy-3600)/32)))
			c := rgb.RGBAAt(457+dx, 410+dy)
			if m > 0 {
				d := rgb.RGBAAt(457-dx, 410-dy)
				mix := func(v, b byte) byte { return byte((int(v)*(32-m) + int(b)*m) >> 5) }
				c = shade(mix(c.R, d.R), mix(c.G, d.G), mix(c.B, d.B))
			}
			a.wheel.SetRGBA(x+144, y+144, c)
		}
	}
	return a
}
func (a *bootArt) place(im *image.RGBA, angle int) {
	draw.Draw(im, a.face.Bounds(), a.face, image.Point{}, draw.Src)
	a.rotate(im, angle)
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
	names := [...]string{"Starting Linux", "Mounting card", "Starting X11", "Loading desktop", "Ready"}
	widths := [...]int{138, 154, 182, 236, 290}
	rect(im, 384, 212, 320, 138, bg)
	label(im, 390, 215, bodyText, names[step], ink)
	seconds := int((time.Since(bootClock) + bootElapsed + time.Duration(preKernelMS.Load())*time.Millisecond) / time.Second)
	if preKernelMS.Load() > 0 || step > 0 {
		label(im, 390, 292, bodyText, fmt.Sprintf("%02d:%02d", seconds/60, seconds%60), accent)
	}
	label(im, 548, 292, bodyText, fmt.Sprintf("CPU %3d%%", load), ink)
	rect(im, 390, 262, 290, 8, panel)
	rect(im, 390, 262, widths[step], 8, accent)
}
func boostThreads(pid string, priority int) {
	// Ordinary fair scheduling. Leave CPU time for decoder and applications.
	tasks, _ := os.ReadDir("/proc/" + pid + "/task")
	for _, t := range tasks {
		if id, e := strconv.Atoi(t.Name()); e == nil {
			syscall.Setpriority(syscall.PRIO_PROCESS, id, priority)
		}
	}
}
func prioritizeInput() {
	boostThreads("1", -5)
	// A desktop process must not be able to nominate arbitrary PIDs.
	entries, _ := os.ReadDir("/proc")
	for _, p := range entries {
		if _, e := strconv.Atoi(p.Name()); e != nil {
			continue
		}
		exe, _ := os.Readlink("/proc/" + p.Name() + "/exe")
		switch read("/proc/" + p.Name() + "/comm") {
		case "input":
			if strings.HasSuffix(exe, "/opt/z50/input") {
				boostThreads(p.Name(), -5)
			}
		case "Xvfb":
			if strings.HasSuffix(exe, "/usr/bin/Xvfb") {
				boostThreads(p.Name(), -2)
			}
		}
	}
}

// Check the report without trusting file size or executing card contents.
// The generic counter restarts before Linux. Only subtract within one epoch.
func bootFileTimes() {
	f, err := os.Open("/run/z50-log/BOOTLOG.BIN")
	if err != nil {
		return
	}
	defer f.Close()
	var b [512]byte
	if _, err = io.ReadFull(f, b[:]); err != nil || string(b[:4]) != "SLG1" {
		return
	}
	word := func(o int) uint32 { return binary.LittleEndian.Uint32(b[o:]) }
	var sum uint32
	for i := 0; i < 64; i += 4 {
		sum += word(i)
	}
	if sum != 0 || word(4) != 0x224 || word(12) != 48000000 || word(440) == 0 {
		return
	}
	for i, n := range []string{"ZIMAGE", "Z50.DTB", "INITRD.GZ"} {
		o := 440 + i*12
		log.Printf("stage=loader.file name=%s read_ms=%d crc_ms=%d", n, (word(o+4)-word(o))/48000, (word(o+8)-word(o+4))/48000)
	}
	// Files together exceed the 89.48s low-counter wrap. Differences
	// between adjacent checkpoints individually fit in one cycle.
	var ticks uint64
	for o := 444; o <= 472; o += 4 {
		ticks += uint64(word(o) - word(o-4))
	}
	elapsed := ticks
	counter := func(off int) uint64 { return binary.LittleEndian.Uint64(b[off:]) }
	start, stop, post := counter(368), counter(376), counter(384)
	const limit = 48000000 * 1200
	if start > 0 && start < stop && stop < limit && post > 0 && post < limit && stop-start >= ticks {
		elapsed = stop + post
		log.Printf("stage=loader.timers entry_ms=%d io_phase_ms=%d remap_ms=%d total_ms=%d", start/48000, (stop-start)/48000, post/48000, elapsed/48000)
	}
	preKernelMS.Store(int64(elapsed / 48000))
	log.Printf("stage=loader.files span_ms=%d counter_low=%d", ticks/48000, word(56))
}
