package main

// Narrow register interface shared by the probe child and the in-memory test.
// The Y and C addresses always come from the reserved framebuffer, never X.
type regs29 interface {
	read(uint32) (uint32, error)
	write(uint32, uint32) error
}

const lchBase29 = 0x20144000
const alpha29 = 0x20146880

var state29 = [...][2]uint32{
	{0x20144200, 0x00300000}, {0x20144204, 0x01e002d0},
	{0x20144240, 720}, {0x20144250, 720},
	{0x20144400, 0}, {0x20144404, 0x101}, {0x20144408, 0x101},
	{0x20144600, 0}, {0x20144210, 0xdfe00000}, {0x20144220, 0xdfe80000},
	{alpha29, 255},
}

func checkLCH29(m regs29) bool {
	for _, r := range state29 {
		if v, e := m.read(r[0]); e != nil || v != r[1] {
			return false
		}
	}
	for _, r := range [][2]uint32{{0x20144100, 1}, {0x20146200, 0x30001}, {0x20146440, 0xdfc00000}, {0x201464c0, 0xdfd80000}} {
		if v, e := m.read(r[0]); e != nil || v != r[1] {
			return false
		}
	}
	return true
}
func selectLCH29(m regs29, slot int, first bool) bool {
	if slot < 0 || slot >= 3 {
		return false
	}
	if first {
		// Input width includes a 16-pixel border on both sides. Keep pitch 720.
		for _, r := range [][2]uint32{{0x204, 240<<16 | 288}, {0x400, 1}, {0x404, 0x205}, {0x408, 0x102}} {
			if m.write(lchBase29+r[0], r[1]) != nil {
				return false
			}
		}
	}
	y := uint32(0xdfc00000) + uint32(lch29Offset(slot))
	if m.write(0x20144210, y) != nil || m.write(0x20144220, y+lch29UV) != nil {
		return false
	}
	if first {
		if m.write(0x20144200, 0x00300004) != nil || m.write(alpha29, 0) != nil {
			return false
		}
	}
	return true
}
func resetLCH29(m regs29) bool {
	// Only reached after ALL original values were checked. Cover before restoring.
	ok := m.write(alpha29, 255) == nil
	for _, r := range state29[:len(state29)-1] {
		if m.write(r[0], r[1]) != nil {
			ok = false
		}
	}
	return ok
}
