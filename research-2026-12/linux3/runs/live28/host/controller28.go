package main

import "time"

// Normalize a full evdev report once, before routing it to either desktop
// or game. Never expose an evdev descriptor (especially a keyboard) to X.
const (
	padStandard byte = iota + 1
	padGeneric
	padPro2
)
const (
	padA uint16 = 1 << iota
	padB
	padX
	padY
	padL
	padR
	padSelect
	padStart
	padLeft
	padRight
	padUp
	padDown
	padMenu
)

var padKeycodes = [...]int{53, 52, 39, 38, 24, 25, 23, 36, 113, 114, 111, 116, 95}

func padLayout(key []byte, vendor, product uint16) byte {
	if len(key) < 40 {
		return 0
	}
	if key[38]&3 != 0 {
		if vendor == 0x2dc8 && product == 0x6006 {
			return padPro2
		}
		return padStandard
	}
	if key[36]&3 != 0 {
		return padGeneric
	}
	return 0
}

type padReport struct {
	layout  byte
	buttons uint32
	arrows  uint16
	axes    [18]int8
}

func (p *padReport) update(kind, code uint16, v int) {
	if kind == 1 && v != 2 {
		if code >= 544 && code <= 547 {
			bit := [...]uint16{padUp, padDown, padLeft, padRight}[code-544]
			p.arrows &^= bit
			if v != 0 {
				p.arrows |= bit
			}
		}
		if p.layout == padGeneric && code >= 288 && code < 304 {
			code += 16
		}
		if code >= 304 && code < 320 {
			bit := uint32(1) << (code - 304)
			p.buttons &^= bit
			if v != 0 {
				p.buttons |= bit
			}
		}
	}
	if kind == 3 && code < uint16(len(p.axes)) {
		p.axes[code] = int8(v)
	}
}
func (p padReport) mask() uint16 {
	m := p.arrows
	// Logical D layout. X mode swaps the two pairs in the router.
	keys := [16]uint16{padA, padB, 0, padX, padY, 0, padL, padR, padL, padR, padSelect, padStart, padMenu, padSelect, padStart, 0}
	if p.layout == padGeneric {
		keys = [16]uint16{padA, padB, padX, padY, padL, padR, padL, padR, padSelect, padStart, padSelect, padStart, padMenu}
	}
	if p.layout == padPro2 {
		keys[2] = padStart
		keys[5] = padSelect
	}
	for i, k := range keys {
		if p.buttons&(1<<i) != 0 {
			m |= k
		}
	}
	for i := 0; i < 2; i++ {
		v := p.axes[16+i]
		if v == 0 {
			v = p.axes[i]
		}
		if v == 0 && p.layout == padPro2 {
			v = p.axes[2+3*i]
		}
		if v == 0 && p.layout != padPro2 {
			v = p.axes[3+i]
		}
		if i == 0 {
			if v < 0 {
				m |= padLeft
			}
			if v > 0 {
				m |= padRight
			}
		} else {
			if v < 0 {
				m |= padUp
			}
			if v > 0 {
				m |= padDown
			}
		}
	}
	if p.axes[10] > 0 {
		m |= padL
	}
	if p.axes[9] > 0 {
		m |= padR
	}
	return m
}
func padProfile(m uint16, profile byte) uint16 {
	if profile != 2 {
		return m
	}
	return m&^15 | (m&5)<<1 | (m&10)>>1
}
func padVector(m uint16) (v [2]int) {
	if m&padLeft != 0 {
		v[0]--
	}
	if m&padRight != 0 {
		v[0]++
	}
	if m&padUp != 0 {
		v[1]--
	}
	if m&padDown != 0 {
		v[1]++
	}
	return
}

type padRoute struct {
	sent      uint16
	exitAfter time.Time
	escaped   bool
}

func (p *padRoute) apply(f *xFrame, h *desktopHID, path string, mask uint16, now time.Time) {
	if mask&(padSelect|padStart) == padSelect|padStart {
		if p.exitAfter.IsZero() {
			p.exitAfter = now.Add(600 * time.Millisecond)
		}
		mask = 0
	} else {
		p.exitAfter = time.Time{}
		p.escaped = false
	}
	for i, code := range padKeycodes {
		bit := uint16(1) << i
		if (p.sent^mask)&bit != 0 {
			h.press(f, hidPress{path, "key", code}, mask&bit != 0)
		}
	}
	p.sent = mask
}
func (p *padRoute) tick(f *xFrame, h *desktopHID, path string, now time.Time) {
	if !p.exitAfter.IsZero() && !p.escaped && !now.Before(p.exitAfter) {
		k := hidPress{path, "key", 9}
		h.press(f, k, true)
		h.press(f, k, false)
		p.escaped = true
	}
}

func normalize28(v int, span [2]int, trigger bool) int {
	length := int64(span[1]) - int64(span[0])
	if length <= 0 {
		return 0
	}
	pos := 2*(int64(v)-int64(span[0])) - length
	if trigger {
		if pos > 0 {
			return 1
		}
		return 0
	}
	if pos*5 > length*2 {
		return 1
	}
	if pos*5 < -length*2 {
		return -1
	}
	return 0
}
