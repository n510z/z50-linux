package main

import (
	"encoding/binary"
	"errors"
	"fmt"
	"image"
	"log"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"syscall"
	"time"
	"unsafe"
)

var le = binary.LittleEndian

func ioctl(f *os.File, request uintptr, b []byte) error {
	_, _, e := syscall.Syscall(syscall.SYS_IOCTL, f.Fd(), request, uintptr(unsafe.Pointer(&b[0])))
	if e != 0 {
		return e
	}
	return nil
}

type screen struct {
	lch29                     display29
	f                         *os.File
	w, h, stride, bytes, x, y int
	channels                  [4][2]uint32
	row                       []byte
	camera                    []byte
	cameraMode                string
	alphaOpaque               bool
	videoVisible              bool
}

func openScreen() (*screen, error) {
	if isZ50() {
		return openCameraScreen()
	}
	f, e := os.OpenFile("/dev/fb0", os.O_RDWR, 0)
	if e != nil {
		return nil, e
	}
	valid := false
	defer func() {
		if !valid {
			f.Close()
		}
	}()
	var v, k [160]byte
	if e = ioctl(f, 0x4600, v[:]); e != nil {
		return nil, e
	}
	if e = ioctl(f, 0x4602, k[:]); e != nil {
		return nil, e
	}
	u := func(i int) int { return int(le.Uint32(v[i:])) }
	s := &screen{f: f, w: u(0), h: u(4), x: u(16), y: u(20), bytes: u(24) / 8, stride: int(le.Uint32(k[44:]))}
	// fb_fix_screeninfo offsets here are the 32-bit ARM userspace ABI.
	if le.Uint32(k[24:]) != 0 || le.Uint32(k[32:]) != 2 || (u(24) != 16 && u(24) != 24 && u(24) != 32) || s.w < 1 || s.h < 1 || s.w > 8192 || s.h > 8192 || (int64(s.x)+int64(s.w))*int64(s.bytes) > int64(s.stride) || (int64(s.y)+int64(s.h))*int64(s.stride) > int64(le.Uint32(k[20:])) {
		return nil, errors.New("unsupported framebuffer layout")
	}
	for i := range s.channels {
		p := 32 + i*12
		off, n := le.Uint32(v[p:]), le.Uint32(v[p+4:])
		if n > 8 || off+n > uint32(u(24)) || u(p+8) != 0 {
			return nil, errors.New("unsupported pixel channels")
		}
		s.channels[i] = [2]uint32{off, n}
	}
	s.row = make([]byte, s.w*s.h*s.bytes)
	valid = true
	return s, nil
}
func (s *screen) present(im *image.RGBA) error {
	for y := 0; y < s.h; y++ {
		for x := 0; x < s.w; x++ {
			p := im.PixOffset(x*im.Bounds().Dx()/s.w, y*im.Bounds().Dy()/s.h)
			var pixel uint32
			for i, ch := range s.channels {
				pixel |= ((uint32(im.Pix[p+i])*((1<<ch[1])-1) + 127) / 255) << ch[0]
			}
			for i := 0; i < s.bytes; i++ {
				s.row[(y*s.w+x)*s.bytes+i] = byte(pixel >> (8 * i))
			}
		}
	}
	if s.x == 0 && s.stride == s.w*s.bytes {
		_, err := s.f.WriteAt(s.row, int64(s.y)*int64(s.stride))
		return err
	}
	pitch := s.w * s.bytes
	for y := 0; y < s.h; y++ {
		if _, err := s.f.WriteAt(s.row[y*pitch:(y+1)*pitch], int64(s.y+y)*int64(s.stride)+int64(s.x*s.bytes)); err != nil {
			return err
		}
	}
	return nil
}

type touchPoint struct {
	x, y           int
	press, release bool
}

type event struct {
	at         time.Time // observation time for the camera direction keys
	touch      *touchPoint
	path       string
	kind, code uint16
	value      int
	gone       bool
	peripheral bool
	controller bool
}

// EVIOCGPROP identifies a direct-input surface (INPUT_PROP_DIRECT).
// Consume one synchronized single-touch report before moving or clicking.
func directTouch(f *os.File, spans map[uint16][2]int) bool {
	var props [4]byte
	var keys [64]byte
	return ioctl(f, 0x80044509, props[:]) == nil && props[0]&2 != 0 &&
		ioctl(f, 0x80404521, keys[:]) == nil && keys[330/8]&(1<<(330%8)) != 0 &&
		spans[0][1] > spans[0][0] && spans[1][1] > spans[1][0]
}

func screenCoordinate(raw int, span [2]int, size int) int {
	offset := int64(max(span[0], min(span[1], raw))) - int64(span[0])
	return int(offset * int64(size-1) / (int64(span[1]) - int64(span[0])))
}

func input(path string, ch chan<- event) {
	defer func() { ch <- event{path: path, gone: true} }()
	f, e := os.Open(path)
	if e != nil {
		return
	}
	defer f.Close()
	spans := map[uint16][2]int{}
	var point [2]int
	for _, axis := range []uint16{0, 1} {
		var data [24]byte
		if ioctl(f, uintptr(0x80184540+uint32(axis)), data[:]) == nil {
			point[axis] = int(int32(le.Uint32(data[:4])))
			spans[axis] = [2]int{int(int32(le.Uint32(data[4:]))), int(int32(le.Uint32(data[8:])))}
		}
	}
	touch := directTouch(f, spans)
	var deviceID [8]byte
	_ = ioctl(f, 0x80084502, deviceID[:])
	bus := le.Uint16(deviceID[:])
	external := bus == 5 || bus == 3 || bus == 6 || bus == 0x11
	var keys [96]byte
	var pad padReport
	var lastMask uint16
	if !touch && ioctl(f, 0x80604521, keys[:]) == nil {
		pad.layout = padLayout(keys[:], le.Uint16(deviceID[2:]), le.Uint16(deviceID[4:]))
		if pad.layout != 0 {
			log.Printf("stage=input.pad28 device=%s layout=%d", path, pad.layout)
			for _, axis := range []uint16{2, 3, 4, 5, 9, 10} {
				var data [24]byte
				if ioctl(f, uintptr(0x80184540+uint32(axis)), data[:]) == nil {
					spans[axis] = [2]int{int(int32(le.Uint32(data[4:]))), int(int32(le.Uint32(data[8:])))}
				}
			}
		}
	}
	down, clicked := false, false
	var buf [16 * 32]byte
	for {
		n, e := f.Read(buf[:])
		if e != nil {
			return
		}
		for p := 0; p+16 <= n; p += 16 {
			kind, code := le.Uint16(buf[p+8:]), le.Uint16(buf[p+10:])
			v := int(int32(le.Uint32(buf[p+12:])))
			if kind == 0 && code == 3 {
				return
			}
			if touch {
				switch {
				case kind == 0 && code == 3: // SYN_DROPPED: reopen and query current coordinates.
					return
				case kind == 3 && code <= 1:
					point[code] = v
				case kind == 1 && code == 330:
					down = v != 0
				case kind == 0 && code == 0:
					if down {
						x := screenCoordinate(point[0], spans[0], uiWidth)
						y := screenCoordinate(point[1], spans[1], uiHeight)
						ch <- event{path: path, touch: &touchPoint{x: x, y: y, press: !clicked}}
					} else if clicked {
						ch <- event{path: path, touch: &touchPoint{release: true}}
					}
					clicked = down
				}
				continue
			}
			if pad.layout != 0 && (kind == 0 || kind == 3 || kind == 1 && code >= 288) {
				if kind == 0 && code == 0 {
					mask := pad.mask()
					if mask != lastMask {
						ch <- event{path: path, controller: true, value: int(mask), at: time.Now()}
						lastMask = mask
					}
				} else if kind == 3 && code != 16 && code != 17 {
					span, ok := spans[code]
					if !ok || span[1] <= span[0] {
						continue
					}
					pad.update(kind, code, normalize28(v, span, code == 9 || code == 10))
				} else {
					pad.update(kind, code, v)
				}
				continue
			}
			if kind == 3 && code <= 1 {
				s := spans[code]
				r := int64(s[1]) - int64(s[0])
				if r <= 0 {
					continue
				}
				pos := 2*(int64(v)-int64(s[0])) - r
				v = 0
				if pos > r/4 {
					v = 1
				}
				if pos < -r/4 {
					v = -1
				}
			}
			if kind >= 1 && kind <= 3 {
				ch <- event{path: path, kind: kind, code: code, value: v, peripheral: external}
			}
		}
	}
}

type consoleTap struct {
	x, y    int
	applied chan int
}

var consoleTaps = make(chan consoleTap)

// lcdReady only confirms scanout. The first frame still has to program
// the display mode. Do not start other MMIO workers during that commit.
var firstFrame = make(chan struct{})

func framePresented() {
	if frameCount.Add(1) == 1 {
		close(firstFrame)
	}
}

func startCameraInputs(ch chan<- event) {
	select {
	case <-firstFrame:
	case <-time.After(12 * time.Second):
		// Leave the power lever usable if the splash failed.
		log.Print("stage=input.first-frame-timeout")
	}
	log.Print("stage=input.exmcu-start")
	go cameraButtonEvents(ch)
	time.Sleep(350 * time.Millisecond)
	go panelTouchEvents(ch)
}

// Read only one byte on a fresh press. The unprivileged desktop owns the path.
func pointerScale(path string) int {
	fd, err := syscall.Open(path, syscall.O_RDONLY|syscall.O_NONBLOCK|syscall.O_NOFOLLOW|syscall.O_CLOEXEC, 0)
	if err != nil {
		return 100
	}
	defer syscall.Close(fd)
	var st syscall.Stat_t
	if syscall.Fstat(fd, &st) != nil || st.Mode&syscall.S_IFMT != syscall.S_IFREG || st.Size != 1 {
		return 100
	}
	var v [1]byte
	if n, err := syscall.Read(fd, v[:]); n == 1 && err == nil {
		if v[0] == '0' {
			return 60
		}
		if v[0] == '2' {
			return 135
		}
	}
	return 100
}

func gui() {
	d := desktop{x: 144, y: 140}
	active := map[string]bool{}
	held := map[string][2]int{}
	var cameraDirections [4]cameraDirection
	ch := padInput
	if isZ50() {
		go startCameraInputs(ch)
	}
	var s *screen
	dirty := true
	shown := false
	var renderer menuRenderer
	refresh := true
	nextMaintenance := time.Time{}
	lastStep := time.Now()
	var motion pointerMotion
	lastErr := ""
	var frame *xFrame
	var hid desktopHID
	var retro retroState
	pads := make(map[string]*padRoute)
	resetMotion := func() {
		cameraDirections = [4]cameraDirection{}
		clear(held)
		motion = pointerMotion{scale: motion.scale}
		for path := range pads {
			if frame != nil {
				hid.release(frame, path)
			}
			delete(pads, path)
		}
	}
	var nextRetro time.Time
	syncRetro := func(now time.Time) {
		nextRetro = now.Add(60 * time.Millisecond)
		var r retroState
		if frame != nil && xVisible.Load() {
			r = readRetro()
		}
		if r == retro {
			return
		}
		retro = r
		resetMotion()
		if frame != nil {
			hid.release(frame, "exmcu")
			releaseRetro(frame, &hid)
			frame.hideCursor = r.playing()
			if s != nil && r[0] != 4 {
				s.lch29.stop(frame)
			}
			frame.setRetroView(r[0])
			frame.cursorChanged = true
		}
	}
	var wasX bool
	var nextX time.Time
	var interactiveUntil time.Time
	var splash *image.RGBA
	var nextSplash time.Time
	var spin spinClock
	var art *bootArt
	var messageAt time.Time
	var lastPower uint32
	var lastStepDrawn int32
	click := func() {
		if xStarting.Load() && !xVisible.Load() {
			return
		}
		if frame != nil && xVisible.Load() {
			frame.send("click", d.x, d.y)
			frame.lastSentPoint = image.Pt(d.x, d.y)
			frame.lastSentAt = time.Now()
			nextX = time.Time{}
			interactiveUntil = time.Now().Add(600 * time.Millisecond)
			return
		}
		d.click()
	}
	var meter volumeBar34
	const fastTick = time.Second / 60
	const idleTick = 100 * time.Millisecond
	curTick := fastTick
	timer := time.NewTicker(curTick)
	defer timer.Stop()
	setTick := func(d time.Duration) {
		if curTick != d {
			curTick = d
			timer.Reset(d)
		}
	}
	wakeFast := func() {
		// Repeated Reset on every event can postpone a tick indefinitely.
		// Kick once when leaving idle, then let the fast ticker run.
		if curTick >= idleTick {
			setTick(time.Millisecond)
		}
	}
	for {
		select {
		case nextFrame := <-xFrames:
			if s != nil {
				s.lch29.stop(frame)
			}
			if frame != nil && frame != nextFrame && frame.direct != nil {
				snesFree <- frame.direct
				frame.direct = nil
				frame.zoomFirst = true
			}
			frame = nextFrame
			dirty = true
			wakeFast()
		case raw := <-frameQueue29(len(ch)):
			now := time.Now()
			if !now.Before(nextRetro) {
				syncRetro(now)
			}
			if frame == nil || s == nil || !xVisible.Load() || !frame.zoomSNES || frame.first || s.camera == nil || s.videoVisible || powerScreen.Load() != 0 || s.w != 720 || s.h != 480 || now.Sub(raw.received) > 125*time.Millisecond {
				snesFree <- raw
				continue
			}
			previous := frame.direct
			if previous == nil {
				frame.zoomFirst = true
			}
			if !frame.zoomBar {
				s.lch29.poll(s, frame, now)
			}
			frame.wait29 = max(frame.wait29, time.Since(raw.received).Microseconds())
			frame.direct = raw
			if !frame.directLast.IsZero() {
				frame.directGap = max(frame.directGap, int(now.Sub(frame.directLast).Milliseconds()))
			}
			frame.directLast = now
			frame.directCount++
			frame.renderPacket29(s, image.Pt(d.x, d.y), previous)
			if frame.zoomBar || previous == nil {
				meter.paint(s)
			}
			if previous != nil {
				snesFree <- previous
			}
		case packet := <-videoPackets:
			if s != nil {
				s.lch29.stop(frame)
			}
			allowed := s != nil && (packet.data == nil || (powerScreen.Load() == 0 && frame != nil && xVisible.Load() && s.alphaOpaque))
			packet.done <- allowed && s.videoPlane(packet.data)
		case lines := <-d.scanResult:
			d.bluetoothLines = lines
			d.scanResult = nil
			refresh = true
			dirty = true
			wakeFast()
		case tap := <-consoleTaps:
			if powerScreen.Load() != 0 {
				tap.applied <- d.page
				continue
			}
			d.x, d.y = tap.x, tap.y
			click()
			refresh = true
			dirty = true
			wakeFast()
			tap.applied <- d.page
		case e := <-ch:
			if e.path == "volume33" {
				if powerScreen.Load() == 0 && s != nil {
					meter.makeTile(e.value, time.Now())
					meter.paint(s)
				}
				continue
			}
			if powerScreen.Load() != 0 && !e.gone {
				continue
			}
			if xVisible.Load() && e.kind == 1 {
				nextX = time.Time{}
				interactiveUntil = time.Now().Add(600 * time.Millisecond)
			}
			wakeFast()
			if e.touch != nil {
				if frame != nil && xVisible.Load() {
					if e.touch.press {
						syncRetro(time.Now())
					}
					// The fullscreen SDL window can own the X pointer. Forward
					// panel taps directly to the launcher that holds the lease.
					if e.touch.press && retro.inGame() && retroTap(e.touch.x, e.touch.y) {
						hid.release(frame, e.path)
						continue
					}
					p := hid.touchEvent(frame, e.path, *e.touch, image.Pt(d.x, d.y))
					d.x, d.y = p.X, p.Y
					nextX = time.Time{}
					interactiveUntil = time.Now().Add(600 * time.Millisecond)
				} else if !e.touch.release {
					d.x, d.y = e.touch.x, e.touch.y
				}
				if e.touch.press && !xVisible.Load() {
					click()
					refresh = true
				}
				dirty = true
				continue
			}
			if e.controller {
				now := time.Now()
				if !now.Before(nextRetro) {
					syncRetro(now)
				}
				mask := padProfile(uint16(e.value), retro[10])
				route := pads[e.path]
				if route == nil {
					route = &padRoute{}
					pads[e.path] = route
				}
				if frame != nil && xVisible.Load() && retro.playing() {
					route.apply(frame, &hid, e.path, mask, now)
				} else {
					vec := padVector(mask)
					key := e.path + ":stick"
					if vec == [2]int{} {
						delete(held, key)
					} else {
						held[key] = vec
					}
					ok := mask&(padA|padB) != 0
					if frame != nil && xVisible.Load() {
						if retro.inGame() && mask&padMenu != 0 && route.sent&padMenu == 0 {
							frame.send("key", 95, 1)
							frame.send("key", 95, 0)
						}
						if (route.sent&(padA|padB) != 0) != ok {
							v := 0
							if ok {
								v = 1
							}
							hid.forward(frame, event{kind: 1, code: 304, value: v, path: e.path}, d.x, d.y)
						}
					} else if ok && route.sent&(padA|padB) == 0 {
						click()
						refresh = true
					}
					route.sent = mask
					interactiveUntil = now.Add(250 * time.Millisecond)
					dirty = true
				}
				continue
			}
			id := fmt.Sprintf("%s:%d:%d", e.path, e.kind, e.code)
			if e.gone {
				if e.path == "exmcu" {
					cameraDirections = [4]cameraDirection{}
					releaseRetro(frame, &hid)
				}
				hid.release(frame, e.path)
				delete(active, e.path)
				delete(pads, e.path)
				nextMaintenance = time.Time{}
				for key := range held {
					if len(key) > len(e.path) && key[:len(e.path)+1] == e.path+":" {
						delete(held, key)
					}
				}
				continue
			}
			if e.path == "exmcu" && e.kind == 1 && frame != nil && xVisible.Load() {
				if e.value != 2 {
					syncRetro(time.Now())
				}
				if retro.handle(frame, &hid, e) {
					continue
				}
			}
			if e.path == "exmcu" && e.kind == 1 && e.code == 28 && frame != nil && xVisible.Load() {
				hid.cameraOK(frame, e.value, d.x, d.y)
				continue
			}
			if e.peripheral && frame != nil && xVisible.Load() && hid.forward(frame, e, d.x, d.y) {
				continue
			}
			switch e.kind {
			case 1:
				dirs := map[uint16][2]int{105: {-1, 0}, 106: {1, 0}, 103: {0, -1}, 108: {0, 1}, 544: {0, -1}, 545: {0, 1}, 546: {-1, 0}, 547: {1, 0}}
				if dir, ok := dirs[e.code]; ok {
					if e.path == "exmcu" {
						if e.value == 1 && frame != nil {
							motion.scale = pointerScale(xRuntime + "/pointer-speed")
						}
						for i, button := range cameraButtons[:4] {
							if e.code == button.code {
								cameraDirections[i].update(e.value, e.at)
								break
							}
						}
						if e.value == 1 && time.Since(e.at) < cameraStale {
							d.move(dir[0]*6, dir[1]*6)
						}
					} else if e.value == 0 {
						delete(held, id)
					} else if e.value == 1 {
						held[id] = dir
						d.move(dir[0]*6, dir[1]*6)
					}
				}
				if e.value == 1 {
					switch e.code {
					case 28, 352, 272, 304, 305, 288, 289:
						click()
						refresh = true
					case 15:
						if frame != nil && xVisible.Load() {
							frame.send("tab", d.x, d.y)
						} else {
							d.page = (d.page + 1) % 3
						}
					}
				}
			case 2:
				if e.code == 0 {
					d.move(e.value, 0)
				} else if e.code == 1 {
					d.move(0, e.value)
				}
			case 3:
				switch e.code {
				case 0, 16:
					held[id] = [2]int{e.value, 0}
				case 1, 17:
					held[id] = [2]int{0, e.value}
				}
			}
			dirty = true
		case <-timer.C:
			now := time.Now()
			meter.expire(now, s, frame)
			if s != nil && s.lch29.conn != nil && (s.lch29.expired(now) || frame == nil || !frame.zoomSNES || frame.zoomBar || !xVisible.Load() || powerScreen.Load() != 0 || now.Sub(frame.directLast) > 500*time.Millisecond) {
				s.lch29.stop(frame)
			}
			if frame != nil && frame.direct != nil && now.Sub(frame.directLast) > 500*time.Millisecond {
				snesFree <- frame.direct
				frame.direct = nil
				frame.zoomFirst = true
				frame.cursorChanged = true
				frame.directLast = time.Time{}
			}
			if !now.Before(nextRetro) {
				syncRetro(now)
			}
			if frame != nil && retro.playing() {
				for path, route := range pads {
					route.tick(frame, &hid, path, now)
				}
			}
			if !now.Before(nextMaintenance) {
				if s == nil {
					nextMaintenance = now.Add(250 * time.Millisecond)
				} else {
					nextMaintenance = now.Add(900 * time.Millisecond)
				}
				refresh = true
				paths, _ := filepath.Glob("/dev/input/event*")
				for _, p := range paths {
					if !active[p] {
						active[p] = true
						log.Printf("stage=input.discovered device=%s", p)
						go input(p, ch)
					}
				}
				if s == nil {
					var err error
					s, err = openScreen()
					if err == nil {
						log.Printf("stage=display.open width=%d height=%d", s.w, s.h)
					}
					if err != nil && err.Error() != lastErr {
						log.Print(err)
						lastErr = err.Error()
					}
				}
				dirty = true
			}
			if state := powerScreen.Load(); state != 0 && s != nil && s.camera != nil {
				if lastPower != state {
					resetMotion()
					if frame != nil {
						hid.release(frame, "")
					}
				}
				if lastPower != state || s.videoVisible {
					drawPowerScreen(s, state)
					lastPower = state
				}
				setTick(100 * time.Millisecond)
				continue
			}
			var cameraVector [2]int
			anyKeyDown := false
			for i, direction := range [...][2]int{{1, 0}, {-1, 0}, {0, -1}, {0, 1}} {
				if !cameraDirections[i].pressed.IsZero() && now.Sub(cameraDirections[i].confirmed) < cameraStale {
					anyKeyDown = true
				}
				if cameraDirections[i].moving(now) {
					cameraVector[0] += direction[0]
					cameraVector[1] += direction[1]
				}
			}
			held["exmcu:direction"] = cameraVector
			dx, dy := motion.step(held, now.Sub(lastStep))
			lastStep = now
			if dx != 0 || dy != 0 {
				ox, oy := d.x, d.y
				d.move(dx, dy)
				dirty = dirty || d.x != ox || d.y != oy
				interactiveUntil = now.Add(500 * time.Millisecond)
			}
			showX := frame != nil && xVisible.Load()
			if showX != wasX {
				if !showX && s != nil && s.videoVisible {
					s.videoPlane(nil)
				}
				if !showX {
					resetMotion()
					hid.release(frame, "")
				}
				renderer = menuRenderer{}
				if frame != nil {
					frame.first = true
				}
				refresh, dirty, wasX = true, true, showX
			}
			if showX && s != nil {
				splash = nil
				art = nil
				p := image.Pt(d.x, d.y)
				due := !now.Before(nextX)
				// Sample a new damage generation only after finishing the
				// previous pass, so a redraw behind the scan is observed.
				direct := frame.direct != nil && frame.zoomSNES && !frame.zoomBar
				scan := !direct && frame.nextRow == 0 && due && frame.needsScan(now)
				if s.camera != nil {
					frame.scanBudget = 6 * time.Millisecond
					if p != frame.point || anyKeyDown || now.Before(interactiveUntil) {
						frame.scanBudget = 5 * time.Millisecond
					}
				}
				if frame.nextRow == 0 {
					frame.dragging = false
					for k := range hid.down {
						if k.op == "button" && k.code == 1 {
							frame.dragging = true
							break
						}
					}
				}
				if frame.dragging {
					frame.scanBudget = 11 * time.Millisecond
				}
				pendingMove := p != frame.lastSentPoint && (p == frame.point || now.Sub(frame.lastSentAt) >= 16*time.Millisecond)
				if scan || p != frame.point || pendingMove || frame.cursorChanged || frame.first || frame.nextRow != 0 {
					first := frame.first
					if err := frame.render(s, p, scan); err != nil {
						log.Print(err)
						xVisible.Store(false)
					} else if first {
						log.Print("stage=display.x11-frame")
						go prioritizeInput()
						framePresented()
					}
					meter.paint(s)
				}
				if due {
					interval := time.Second / 10
					if now.Before(interactiveUntil) || now.Sub(frame.lastDamage) <= 600*time.Millisecond {
						interval = time.Second / 45
						if frame.zoomSNES {
							interval = time.Second / 30
						}
					} else if frame.damage != nil {
						interval = time.Second / 8
					} else {
						interval = time.Second / 6
					}
					// Preserve the phase across 60 Hz timer quantization and slow frames.
					nextX = nextX.Add(interval)
					if !nextX.After(now) || nextX.Sub(now) > interval {
						nextX = now.Add(interval)
					}
				}
				busy := anyKeyDown || dx != 0 || dy != 0 || frame.nextRow != 0 ||
					p != frame.lastSentPoint || now.Before(interactiveUntil) ||
					now.Sub(frame.lastDamage) <= 600*time.Millisecond
				if busy {
					setTick(fastTick)
				} else {
					setTick(idleTick)
				}
				continue
			}
			if s != nil && xStarting.Load() && !showX {
				setTick(85 * time.Millisecond)
				if splash == nil {
					var err error
					select {
					case art = <-artReady:
					default:
					}
					splash, err = showStartupPhoto(s, art)
					if err != nil {
						log.Printf("desktop startup photo: %v", err)
						xStarting.Store(false)
					} else {
						log.Print("stage=display.first-frame desktop-splash")
						framePresented()
					}
				} else if !now.Before(nextSplash) && s.camera != nil {
					paint := func(r image.Rectangle) {
						encodeMenuRect(s.row, splash, r, nil)
						copyLCDRect(s.camera, s.row, s.w, r)
					}
					angle := spin.advance(now)
					if art == nil {
						select {
						case art = <-artReady:
							if art != nil {
								art.place(splash, angle)
								paint(art.face.Bounds())
								log.Print("stage=display.shield")
							}
						default:
						}
					} else {
						art.rotate(splash, angle)
						paint(wheelBox)
					}
					if !now.Before(messageAt) || bootStep.Load() != lastStepDrawn {
						lastStepDrawn = bootStep.Load()
						drawLoading(splash, spin.load)
						paint(messageBox)
						messageAt = now.Add(480 * time.Millisecond)
					}
					nextSplash = now.Add(70 * time.Millisecond)
				}
				continue
			}
			setTick(fastTick)
			if dirty && s != nil {
				if err := renderer.render(s, &d, refresh); err != nil {
					log.Print(err)
					if s.camera != nil {
						syscall.Munmap(s.camera)
					}
					s.f.Close()
					renderer = menuRenderer{}
					s = nil
					shown = false
				} else {
					meter.paint(s)
					framePresented()
					if !shown {
						shown = true
						log.Print("stage=display.first-frame")
					}
				}
				dirty = false
				refresh = false
			}
		}
	}
}
func showStartupPhoto(s *screen, art *bootArt) (*image.RGBA, error) {
	im := splashCanvas()
	if art != nil {
		art.place(im, 0)
		log.Print("stage=display.shield initial=true")
	} else if s.camera != nil && s.w == 720 && s.h == 480 {
		// Keep the portrait from lcd-init in place until artReady arrives.
		// prime the local row cache as well for later partial updates.
		encodeMenuRect(s.row, im, im.Bounds(), nil)
		seedEarlyArt(s.row)
		s.alphaOpaque = true
		s.cameraMode = "yyuv"
		copyLCDRect(s.camera, s.row, s.w, messageBox)
		return im, nil
	}
	if s.camera != nil {
		log.Print("stage=display.splash-present")
		return im, s.presentCamera(im, "yyuv", "ui")
	}
	return im, s.present(im)
}

func main() {
	if len(os.Args) == 2 && os.Args[1] == "snes-lch29" {
		if !lchWorker29() {
			os.Exit(1)
		}
		return
	}
	if len(os.Args) == 2 && os.Args[1] == "desktop-session" {
		if err := pivotDesktop(); err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		return
	}
	if len(os.Args) == 2 && os.Args[1] == "usb-recovery" {
		if err := cameraUSBRecovery(); err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		return
	}
	if len(os.Args) == 2 && (os.Args[1] == "radio-stage" || os.Args[1] == "radio-stage-pins") {
		if err := stageRadioImage(os.Args[1] == "radio-stage-pins"); err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		return
	}
	if len(os.Args) == 2 && os.Args[1] == "panel-touch" {
		if err := panelTouchWorker(); err != nil {
			fmt.Fprintln(os.Stderr, err)
			if _, ok := err.(panelTransferError); ok {
				os.Exit(panelRetryExit)
			}
			os.Exit(1)
		}
		return
	}
	if len(os.Args) == 2 && os.Args[1] == "radio-image-check" {
		if err := checkRadioImage(); err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		return
	}
	if len(os.Args) == 2 && os.Args[1] == "exmcu-rx" {
		boostThreads("self", -5)
		if err := readCameraButtons(); err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		return
	}
	if len(os.Args) == 3 && os.Args[1] == "lcd-mode" {
		if err := cameraLCDMode(os.Args[2]); err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		return
	}
	if len(os.Args) > 1 && os.Args[1] == "lcd-init" {
		if err := cameraLCDInit(); err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		return
	}
	if len(os.Args) > 1 && (os.Args[1] == "peek" || os.Args[1] == "poke") {
		os.Exit(memTool(os.Args[1:]))
	}
	j := startJournal()
	powerJournal = j
	if os.Getpid() == 1 {
		for _, m := range [][2]string{{"devtmpfs", "/dev"}, {"proc", "/proc"}, {"sysfs", "/sys"}} {
			os.MkdirAll(m[1], 0755)
			if e := syscall.Mount(m[0], m[1], m[0], 0, ""); e != nil && e != syscall.EBUSY {
				log.Print(e)
			}
		}
	}
	if os.Getpid() == 1 {
		log.Print("stage=filesystems.ready")
		go reapOrphans()
		initLED(j)
		log.Print("stage=init.version v4z")
		startBootClock()
		startCameraLCD()
		cardDone := make(chan struct{})
		go func() {
			defer close(cardDone)
			j.mountLogCard()
			bootFileTimes()
		}()
		if _, err := os.Stat("/etc/z50-desktop/wallpaper.jpg"); err == nil {
			xStarting.Store(true)
			if isZ50() {
				go func() { artReady <- loadArt("/etc/z50-desktop/wallpaper.jpg") }()
			}
		}
		go func() {
			defer xStarting.Store(false)
			if !strings.Contains(read("/proc/cmdline"), "z50.desktop_test=1") {
				<-cardDone
			}
			if err := startXDesktop(); err != nil {
				log.Printf("stage=desktop.failed error=%v", err)
			}
		}()
		log.Print("stage=modules.begin")
		loadBootModules()
		log.Print("stage=modules.done")
		logBluetoothCore()
		go acceptance()
		go usbShell()
		if isZ50() {
			go func() {
				cmd := exec.Command("/proc/self/exe", "usb-recovery")
				cmd.Stdout, cmd.Stderr = j, j
				if err := cmd.Run(); err != nil {
					log.Printf("stage=usb.recovery-exit error=%v", err)
				}
			}()
		}
	}
	log.Printf("Z50 Linux GUI started. Online CPUs %s. %s", read("/sys/devices/system/cpu/online"), memory())
	gui()
}
