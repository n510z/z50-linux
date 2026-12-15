package main

import (
	"image"
	"time"
)

// Flush the local position before either edge, including a release between
// two throttled motion reports. Share the left button with Bluetooth mice.
func (h *desktopHID) cameraOK(f *xFrame, value, x, y int) {
	if value != 0 && value != 1 {
		return
	}
	f.send("move", x, y)
	f.lastSentPoint, f.lastSentAt = image.Pt(x, y), time.Now()
	h.press(f, hidPress{"exmcu", "button", 1}, value == 1)
}

// Track presses by input device so unplugging one keyboard or mouse cannot
// leave a modifier or mouse button held in X, including with two keyboards.
type hidPress struct {
	path string
	op   string
	code int
}

// Keep the finger down across every motion. Ignore sub-4px jitter at
// the initial contact so a tap near the edge of a key stays on that key.
func (h *desktopHID) touchEvent(f *xFrame, path string, t touchPoint, p image.Point) image.Point {
	k := hidPress{path, "button", 1}
	if t.release {
		if h.down[k] {
			f.send("move", p.X, p.Y)
			h.press(f, k, false)
		}
		return p
	}
	if !t.press && !h.down[k] {
		return p
	}
	q := image.Pt(t.x, t.y)
	if !t.press && (p.X-q.X)*(p.X-q.X)+(p.Y-q.Y)*(p.Y-q.Y) < 16 {
		return p
	}
	f.send("move", q.X, q.Y)
	f.lastSentPoint, f.lastSentAt = q, time.Now()
	h.sendPress(f, k, true, "touch")
	return q
}

func padOK(code uint16) bool {
	return code == 304 || code == 305 || code == 288 || code == 289
}

type desktopHID struct {
	down map[hidPress]bool
}

func (h *desktopHID) press(frame *xFrame, k hidPress, down bool) {
	h.sendPress(frame, k, down, k.op)
}

// A finger shares button ownership with the mouse. Only its leading edge
// is tagged so the X bridge can defer a tap inside a browser viewport.
func (h *desktopHID) sendPress(frame *xFrame, k hidPress, down bool, op string) {
	if h.down[k] == down {
		return
	}
	if down {
		if h.down == nil {
			h.down = make(map[hidPress]bool)
		}
		h.down[k] = true
	} else {
		delete(h.down, k)
	}
	for other := range h.down {
		if other != k && other.op == k.op && other.code == k.code {
			return
		}
	}
	value := 0
	if down {
		value = 1
	}
	frame.send(op, k.code, value)
}

func (h *desktopHID) release(frame *xFrame, path string) {
	for k := range h.down {
		if k.path == path || path == "" {
			h.press(frame, k, false)
		}
	}
}

func (h *desktopHID) forward(frame *xFrame, e event, x, y int) bool {
	if e.kind == 2 && (e.code == 6 || e.code == 8) { // REL_HWHEEL, REL_WHEEL
		frame.send("move", x, y)
		first := 4
		if e.code == 6 {
			first = 7
		}
		button := first
		if e.value < 0 {
			button = 5
			if e.code == 6 {
				button = 6
			}
		}
		frame.send("scroll", button, max(min(e.value, 32), -32))
		return true
	}
	if e.kind != 1 {
		return false
	}
	k := hidPress{path: e.path}
	switch {
	case e.code > 0 && e.code <= 247:
		k.op, k.code = "key", int(e.code)+8 // XKB evdev keycodes
	case padOK(e.code):
		// 8BitDo D/X and generic HID layouts. Match the camera OK down/up
		// sequence, including the final pointer position and disconnect release.
		if e.value == 0 || e.value == 1 {
			fpoint := image.Pt(x, y)
			frame.send("move", x, y)
			frame.lastSentPoint, frame.lastSentAt = fpoint, time.Now()
			h.press(frame, hidPress{e.path, "button", 1}, e.value == 1)
		}
		return true
	case e.code >= 272 && e.code <= 279:
		buttons := [...]int{1, 3, 2, 8, 9, 10, 11, 12}
		k.op, k.code = "button", buttons[e.code-272]
		frame.send("move", x, y)
	default:
		return false // gamepad buttons and axes use the normal camera pointer
	}
	if e.value == 0 || e.value == 1 {
		h.press(frame, k, e.value == 1)
	}
	return true
}
