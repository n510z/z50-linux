package main

import "testing"

type mockLCD29 struct {
	values map[uint32]uint32
	writes int
}

func (m *mockLCD29) read(a uint32) (uint32, error) { return m.values[a], nil }
func (m *mockLCD29) write(a, v uint32) error       { m.writes++; m.values[a] = v; return nil }
func TestRetro29Registers(t *testing.T) {
	m := &mockLCD29{values: map[uint32]uint32{0x20144100: 1, 0x20146200: 0x30001, 0x20146440: 0xdfc00000, 0x201464c0: 0xdfd80000}}
	for _, p := range state29 {
		m.values[p[0]] = p[1]
	}
	if !checkLCH29(m) {
		t.Fatal("baseline")
	}
	for a, v := range m.values {
		m.values[a] = v ^ 1
		if checkLCH29(m) {
			t.Fatal("unexpected baseline", a)
		}
		m.values[a] = v
	}
	if selectLCH29(m, 3, true) || m.writes != 0 {
		t.Fatal("invalid slot")
	}
	for i := 0; i < 6; i++ {
		if !selectLCH29(m, i%3, i == 0) {
			t.Fatal(i)
		}
		start := uint32(0xdff00000) + uint32(i%3)*0x50000
		if m.values[0x20144210] != start || m.values[0x20144220] != start+0x30000 || m.values[0x20146880] != 0 || m.values[0x20144200] != 0x300004 || m.values[0x20144204] != 0x00f00120 || m.values[0x20144404] != 517 || m.values[0x20144408] != 258 {
			t.Fatal("registers", i)
		}
	}
	if !resetLCH29(m) || !checkLCH29(m) {
		t.Fatal("restore")
	}
}
