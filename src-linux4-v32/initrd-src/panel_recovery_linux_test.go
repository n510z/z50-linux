package main

import (
	"testing"
	"time"
)

func TestPanelLateCompletion(t *testing.T) {
	buf := make([]byte, 64)
	past := time.Now().Add(-time.Hour)
	for _, x := range []struct {
		irq, s   uint32
		fifo, ok bool
	}{
		{1, 0, false, true}, {1, 0, true, false}, {1, 0x100, false, false}, {0, 0x20, true, true}, {5, 0, false, false}, {0, 0, false, false},
	} {
		panelStore(buf, 16, x.irq)
		panelStore(buf, 4, x.s)
		if (panelWait(buf, x.fifo, past) == nil) != x.ok {
			t.Fatal(x)
		}
	}
}
func TestPanelRestartHeld(t *testing.T) {
	var p panelInput
	down := [5]byte{1, 19, 1, 77, 0}
	up := [5]byte{}
	if pt := p.decode(down); pt == nil || !pt.press || pt.x != 275 || pt.y != 77 {
		t.Fatal(pt)
	}
	p.disconnect()
	p.disconnect()
	if p.decode(down) != nil || p.decode(up) != nil {
		t.Fatal("duplicate touch")
	}
	if pt := p.decode(down); pt == nil || !pt.press {
		t.Fatal("missing tap")
	}
	if pt := p.decode(up); pt == nil || !pt.release {
		t.Fatal("missing release")
	}
	p.disconnect()
	if p.decode(down) == nil {
		t.Fatal("idle restart lost first press")
	}
}
