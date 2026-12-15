// Command z50play4k streams H.264 Annex-B video through Nikon Z50 /dev/z50-h264
// and (with -show) puts it on the LCD: GEVG 3-pass NV12 -> NV16 into the JDSDISP LCH
// video layer, desktop layer made transparent while playing (see gevg_show.go).
package main

import (
	"flag"
	"fmt"
	"os"
	"os/signal"
	"strings"
	"sync"
	"syscall"
	"time"
	"unsafe"
)

const (
	z50H264FBlitLCD = 1 << 0
)

// Matches kernel/z50_media_uapi.h (Linux ARM32 _IOWR('Z', nr, struct))
func iowr(typ, nr, size uintptr) uintptr {
	return (3 << 30) | (size << 16) | (typ << 8) | nr
}

func ioNone(typ, nr uintptr) uintptr {
	return (typ << 8) | nr
}

type h264Start struct {
	Width     uint32
	Height    uint32
	LCDDstDMA uint32
	Flags     uint32
	InputCap  uint32
	PoolBase  uint32
}

type h264Step struct {
	UserPtr     uint64
	DataLen     uint32
	InputOffset uint32
	Flags       uint32
	GotFrame    uint32
	Bank        uint32
	YDMA        uint32
	CDMA        uint32
	CodedWidth  uint32
	CodedHeight uint32
	DecodeUS    uint32
	BlitUS      uint32
	Pad         uint32 // ARM32 EABI pads struct with uint64 to 8-byte multiple (56 bytes)
}

func ioctl(fd uintptr, req uintptr, arg unsafe.Pointer) error {
	_, _, errno := syscall.Syscall(syscall.SYS_IOCTL, fd, req, uintptr(arg))
	if errno != 0 {
		return errno
	}
	return nil
}

type frame struct {
	n    int
	y, c uint32
	w, h int
}

type renderer struct {
	g       *gevgShow
	ch      chan frame
	wg      sync.WaitGroup
	mu      sync.Mutex
	shown   int
	dropped int
	totalUS uint64
	err     error
}

func newRenderer(g *gevgShow) *renderer {
	r := &renderer{g: g, ch: make(chan frame, 1)}
	r.wg.Add(1)
	go func() {
		defer r.wg.Done()
		lastSample, count, previous := time.Now(), 0, 0
		for f := range r.ch {
			if r.failed() {
				continue
			}
			us, err := g.drawFrame(f.y, f.c, f.w, f.h)
			r.mu.Lock()
			if err != nil {
				r.err = fmt.Errorf("frame %d: %w", f.n, err)
			} else {
				if f.n != previous {
					r.shown++
					count++
					previous = f.n
				}
				if delta := time.Since(lastSample); overlayMode && delta >= time.Second {
					if !moviePaused.Load() {
						fmt.Printf("FPS %d\n", int((time.Second*time.Duration(count)+delta/2)/delta))
					}
					count, lastSample = 0, time.Now()
				}
				r.totalUS += uint64(us)
			}
			r.mu.Unlock()
		}
	}()
	return r
}

func (r *renderer) failed() bool {
	r.mu.Lock()
	defer r.mu.Unlock()
	return r.err != nil
}

// offer hands the newest frame to the GPU; if it is still busy the older pending frame is dropped.
func (r *renderer) offer(f frame) {
	select {
	case r.ch <- f:
		return
	default:
	}
	select {
	case <-r.ch:
		r.mu.Lock()
		r.dropped++
		r.mu.Unlock()
	default:
	}
	select {
	case r.ch <- f:
	default:
		r.mu.Lock()
		r.dropped++
		r.mu.Unlock()
	}
}

func (r *renderer) finish() {
	if r.ch != nil {
		close(r.ch)
		r.wg.Wait()
		r.ch = nil
	}
}

type stats struct {
	stream         *bankStream
	progress       func(int)
	steps, outputs int
	decUS, blitUS  uint64
	verbose        bool
}

func decodeOnce(data []byte, w, h uint32, lcd uint32, flags uint32, frames int,
	period time.Duration, r *renderer, st *stats, stop <-chan struct{}) error {
	dev, err := os.OpenFile("/dev/z50-h264", os.O_RDWR, 0)
	if err != nil {
		return fmt.Errorf("open /dev/z50-h264: %w", err)
	}
	defer dev.Close()

	iocStart := iowr('Z', 0x10, unsafe.Sizeof(h264Start{}))
	iocStep := iowr('Z', 0x11, unsafe.Sizeof(h264Step{}))
	iocDrain := iowr('Z', 0x12, unsafe.Sizeof(h264Step{}))
	iocStop := ioNone('Z', 0x13)

	start := h264Start{Width: w, Height: h, LCDDstDMA: lcd}
	if st.stream != nil {
		start.Flags = 1
	}
	if err := ioctl(dev.Fd(), iocStart, unsafe.Pointer(&start)); err != nil {
		fmt.Printf("CODEC op=START completed=%d error=%v\n", st.steps, err)
		return fmt.Errorf("Z50_H264_IOC_START: %w", err)
	}
	defer ioctl(dev.Fd(), iocStop, nil)
	// Drain the final render before STOP releases all decoder DMA banks.
	if r != nil && st.progress != nil {
		defer r.finish()
	}
	if r != nil {
		if start.PoolBase == 0 || start.InputCap < greyOff+greyBytes {
			return fmt.Errorf("decoder pool base %#x / input cap %#x: no room for the grey plane", start.PoolBase, start.InputCap)
		}
		if !rgbaChroma {
			if err := r.g.setGrey(start.PoolBase + greyOff); err != nil {
				return err
			}
		}
	}

	if st.stream != nil {
		if start.InputCap != inputBankSize || (r != nil && !rgbaChroma) {
			return fmt.Errorf("invalid 4K bank configuration")
		}
		st.stream.attach(dev)
		if err := st.stream.prime(); err != nil {
			return err
		}
		fmt.Printf("CODEC continuous primed=%d\n", st.stream.written)
	}
	var last frame
	emit := func(s *h264Step, tag string) {
		st.outputs++
		if st.verbose || st.outputs%30 == 1 || tag == "drain" {
			fmt.Printf("  %s %d: bank=%d %dx%d y=0x%08x c=0x%08x dec=%dus\n",
				tag, st.outputs, s.Bank, s.CodedWidth, s.CodedHeight, s.YDMA, s.CDMA, s.DecodeUS)
		}
		if r != nil {
			last = frame{n: st.outputs, y: s.YDMA, c: s.CDMA, w: int(s.CodedWidth), h: int(s.CodedHeight)}
			r.offer(last)
		}
	}

	next := time.Now()
	for i := 0; i < frames; i++ {
		if r != nil && r.failed() {
			return fmt.Errorf("renderer stopped")
		}
		select {
		case <-stop:
			return nil
		default:
		}
		if overlayMode && r != nil {
			for {

				if !moviePaused.Load() {
					break
				}
				select {
				case <-stop:
					return nil
				case <-time.After(145 * time.Millisecond):
					if last.n != 0 {
						r.offer(last)
					}
				}
				next = time.Now()
			}
		}
		if st.stream != nil {
			if err := st.stream.before(i); err != nil {
				return err
			}
		}
		var s h264Step
		s.Flags = flags
		if i == 0 && len(data) > 0 {
			s.UserPtr = uint64(uintptr(unsafe.Pointer(&data[0])))
			s.DataLen = uint32(len(data))
		}
		if err := ioctl(dev.Fd(), iocStep, unsafe.Pointer(&s)); err != nil {
			fmt.Printf("CODEC op=STEP frame=%d completed=%d error=%v\n", i+1, st.steps, err)
			return fmt.Errorf("frame %d step: %w", i+1, err)
		}
		st.steps++
		if st.stream != nil {
			if err := st.stream.after(i, s.InputOffset); err != nil {
				return err
			}
		}
		if st.progress != nil && (i%6 == 0 || i == frames-1) {
			st.progress(i)
		}
		st.decUS += uint64(s.DecodeUS)
		st.blitUS += uint64(s.BlitUS)
		if s.GotFrame != 0 {
			emit(&s, "frame")
		}
		if period > 0 {
			next = next.Add(period)
			if rem := time.Until(next); rem > 0 {
				time.Sleep(rem)
			} else {
				next = time.Now()
			}
		}
	}
	var d h264Step
	d.Flags = flags
	if err := ioctl(dev.Fd(), iocDrain, unsafe.Pointer(&d)); err == nil && d.GotFrame != 0 {
		st.blitUS += uint64(d.BlitUS)
		emit(&d, "drain")
	}
	return nil
}

// Z50_H264 decoder input buffer is 64 MiB (cfg.input_cap); its last 4 MiB hold the
// grey plane of the GEVG passes (greyOff), so a session carries at most 60 MiB of stream.
const inputCap = greyOff

// countPictures counts slice NAL units (types 1 and 5) whose first_mb_in_slice
// is 0, i.e. the first slice of each coded picture.
func countPictures(b []byte) int {
	n := 0
	for i := 0; i+4 < len(b); i++ {
		if b[i] != 0 || b[i+1] != 0 || b[i+2] != 1 {
			continue
		}
		t := b[i+3] & 0x1f
		if (t == 1 || t == 5) && b[i+4]&0x80 != 0 {
			n++
		}
		i += 2
	}
	return n
}

func main() {
	filePath := flag.String("file", "/run/z50-log/H264TEST/HC06TEST.264", "Annex-B H.264 bitstream path")
	width := flag.Uint("w", 3840, "coded width (multiple of 16)")
	height := flag.Uint("h", 2160, "coded height (multiple of 16)")
	frames := flag.Int("frames", 0, "access units to decode in total (0 = every picture of every loop)")
	lcdDMA := flag.Uint("lcd", 0xdfc00000, "physical LCD framebuffer address for the old in-kernel blit")
	blit := flag.Bool("blit", false, "old in-kernel GEVG blit (Z50_H264_F_BLIT_LCD); not verified, prefer -show")
	show := flag.Bool("show", false, "show video on the LCD: GEVG 3-pass -> LCH video layer, desktop hidden while playing")
	filt := flag.Uint("filt", 1, "GEVG texture filter (1 = fast, 7 = stock)")
	loops := flag.Int("loop", 1, "play the stream this many times (copies put back to back in one decoder session, up to 64 MiB)")
	restart := flag.Bool("restart", false, "old looping: restart the decoder for every loop (wedges the codec after ~40 restarts)")
	verbose := flag.Bool("v", false, "print every decoded frame (default: every 30th)")
	hold := flag.Duration("hold", 3*time.Second, "keep the last frame on screen before restoring the desktop")
	fpsCap := flag.Float64("fps", 0, "decode pacing in fps (0 = unthrottled; -show defaults to 30)")
	dumpDir := flag.String("dumplists", "", "write the GEVG pass lists for -dy/-dc and bank 0xb1000000 to this dir and exit")
	dumpDst := flag.Uint("dy", 0xdfe00000, "dumplists: NV16 target Y (C = Y + 0x80000)")
	flag.BoolVar(&noIdentity, "stockcm", false, "keep the stock colour matrices in the chroma pass (clips saturated colours)")
	flag.BoolVar(&fastLuma, "fastluma", false, "luma passes read CbCr from the Y plane with Y-only matrices (no grey plane traffic)")
	flag.BoolVar(&rgbaChroma, "rgbac", false, "chroma pass as a 32bpp texture into a 180-wide 32bpp target (4x fewer pixels)")
	flag.IntVar(&lcdOutW, "lcdw", 0, "GEVG draws an NV12 picture this wide (360..720, needs -fastluma -rgbac); LCH scales it to 720x405")
	flag.IntVar(&lcdOutY, "lcdy", 37, "with -lcdw: LCH display start row (LDSTA.DSV) of the scaled picture")
	lut := flag.Uint("lut", 0x108, "GEVG reg 0x186 for every pass: 0x108 = no sRGB LUTs (exact), 0x10f = stock")
	bankShow := flag.Bool("bank", false, "no decoding: show the frame left in decoder bank 0 (0xb1000000) for -hold, to test the GEVG path")
	preview := flag.Bool("preview", false, "desktop key frames")
	colorMode := flag.Bool("color", false, "decode original scaling lists in software")
	movieMode := flag.Bool("movie", false, "read AVC samples from MOV or MP4")
	bankProbe := flag.Bool("bank-probe", false, "compare continuous stream with stock samples, no decoder access")
	probe := flag.Bool("probe", false, "validate movie without touching decoder")
	seek := flag.Int("seek", 0, "movie target time in milliseconds")
	flag.BoolVar(&overlayMode, "overlay", false, "show X11 controls in the LCD overlay")
	flag.Parse()
	if *bankProbe {
		if err := probeBanks(*filePath); err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		return
	}
	if *preview || *colorMode {
		f, e := os.Open(*filePath)
		if e == nil {
			e = previewMovie(f, *seek, *colorMode, *frames)
			f.Close()
		}
		if e != nil {
			fmt.Fprintln(os.Stderr, e)
			os.Exit(1)
		}
		return
	}
	if *movieMode {
		f, err := os.Open(*filePath)
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		stop := make(chan struct{})
		sig := make(chan os.Signal, 1)
		signal.Notify(sig, syscall.SIGINT, syscall.SIGTERM, syscall.SIGHUP)
		go func() { <-sig; close(stop) }()
		if overlayMode {
			go controlMovie()
		}
		err = playMovie(f, *show, *probe, *frames, *seek, stop)
		if err != nil {
			switch {
			case strings.Contains(err.Error(), "timed out"):
				fmt.Println("TIMEOUT")
			case strings.Contains(err.Error(), "busy"):
				fmt.Println("BUSY")
			case strings.Contains(err.Error(), "session limit"):
				fmt.Println("LIMIT")
			case strings.Contains(err.Error(), "unsupported"):
				fmt.Println("FORMAT")
			default:
				fmt.Println("FAILED")
			}
		}
		f.Close()
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		return
	}
	lutMode = uint32(*lut)

	if *bankShow {
		g, err := openGevgShow(uint32(*filt))
		if err == nil {
			g.show()
			if err = g.setGrey(0xa9000000 + greyOff); err == nil {
				var us uint32
				us, err = g.drawFrame(0xb1000000, 0xb17e9000, int(*width), int(*height))
				fmt.Printf("SHOW bank0: gevg=%dus passes=%v clear=%dus wait=%dus\n", us, g.passUS, g.clearUS, g.clearWaitUS)
				time.Sleep(*hold)
			}
			g.close()
		}
		if err != nil {
			fmt.Fprintln(os.Stderr, "bank:", err)
			os.Exit(1)
		}
		return
	}

	if *dumpDir != "" {
		if err := dumpLists(*dumpDir, 0xb1000000, 0xb17e9000, int(*width), int(*height), uint32(*dumpDst), uint32(*dumpDst)+0x80000, 0xa9000000+greyOff, uint32(*filt)); err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		return
	}

	data, err := os.ReadFile(*filePath)
	if err != nil {
		fmt.Fprintf(os.Stderr, "read %s: %v\n", *filePath, err)
		os.Exit(1)
	}

	var flags uint32
	if *blit {
		flags |= z50H264FBlitLCD
	}
	fps := *fpsCap
	if *show && fps == 0 {
		fps = 30
	}
	var period time.Duration
	if fps > 0 {
		period = time.Duration(float64(time.Second) / fps)
	}

	var g *gevgShow
	var r *renderer
	stop := make(chan struct{})
	if *show {
		if g, err = openGevgShow(uint32(*filt)); err != nil {
			fmt.Fprintf(os.Stderr, "show: %v\n", err)
			os.Exit(1)
		}
		defer g.close()
		sig := make(chan os.Signal, 1)
		signal.Notify(sig, syscall.SIGINT, syscall.SIGTERM, syscall.SIGHUP)
		go func() {
			<-sig
			close(stop)
		}()
		g.show()
		r = newRenderer(g)
	}

	fmt.Printf("z50play4k: %s (%d bytes) %dx%d show=%v filt=%d fps=%.1f loops=%d\n",
		*filePath, len(data), *width, *height, *show, *filt, fps, *loops)

	// The codec reads one Annex-B buffer of up to 64 MiB per START and decodes
	// one picture per STEP. Looping by restarting the decoder wedges it after
	// ~40 STARTs (table DMA timeout until reboot), so loops are put back to
	// back in one buffer: each copy begins with SPS/PPS/IDR, which H.264 allows.
	aus := countPictures(data)
	if aus == 0 {
		fmt.Fprintln(os.Stderr, "no H.264 pictures found in the stream")
		os.Exit(1)
	}
	copies, sessions := *loops, 1
	if *restart {
		copies, sessions = 1, *loops
	} else if maxCopies := inputCap / len(data); copies > maxCopies {
		if maxCopies < 1 {
			fmt.Fprintf(os.Stderr, "stream is larger than the %d MiB decoder input\n", inputCap>>20)
			os.Exit(1)
		}
		sessions = (copies + maxCopies - 1) / maxCopies
		copies = maxCopies
	}
	buf := data
	if copies > 1 {
		buf = make([]byte, 0, copies*len(data))
		for i := 0; i < copies; i++ {
			buf = append(buf, data...)
		}
	}
	steps := aus * copies
	fmt.Printf("stream: %d pictures, %d copies per decoder session, %d session(s)\n", aus, copies, sessions)

	var st stats
	st.verbose = *verbose
	tAll := time.Now()
	var runErr error
	for l := 0; l < sessions && runErr == nil; l++ {
		n := steps
		if *frames > 0 {
			if left := *frames - st.steps; left < n {
				n = left
			}
			if n <= 0 {
				break
			}
		}
		runErr = decodeOnce(buf, uint32(*width), uint32(*height), uint32(*lcdDMA), flags,
			n, period, r, &st, stop)
		select {
		case <-stop:
			l = sessions
		default:
		}
	}
	if r != nil {
		r.finish()
	}
	wall := time.Since(tAll)
	if runErr != nil {
		fmt.Fprintf(os.Stderr, "decode: %v\n", runErr)
	}
	avgDec := 0.0
	if st.steps > 0 {
		avgDec = float64(st.decUS) / float64(st.steps) / 1000.0
	}
	fmt.Printf("DONE: steps=%d outputs=%d wall=%.2fms avg_dec=%.2fms (%.2f fps decoded)\n",
		st.steps, st.outputs, float64(wall.Microseconds())/1000.0, avgDec, float64(st.outputs)/wall.Seconds())
	if r != nil {
		avgDraw := 0.0
		if r.shown > 0 {
			avgDraw = float64(r.totalUS) / float64(r.shown) / 1000.0
		}
		fmt.Printf("SHOW: shown=%d dropped=%d avg_gevg=%.2fms last_passes=%v clear=%dus wait=%dus (%.2f fps shown)\n",
			r.shown, r.dropped, avgDraw, g.passUS, g.clearUS, g.clearWaitUS, float64(r.shown)/wall.Seconds())
		if r.err != nil {
			fmt.Fprintf(os.Stderr, "show: %v\n", r.err)
		}
		select {
		case <-stop:
		case <-time.After(*hold):
		}
	}
	if runErr != nil || (r != nil && r.err != nil) {
		if g != nil {
			g.close()
		}
		os.Exit(1)
	}
}
