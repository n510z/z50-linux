package main

import (
	"testing"
	"time"
)

func TestPower26Stages(t *testing.T) {
	const mode = byte(2)
	var p powerSequence
	now := time.Unix(1, 0)
	ask := func() ([256]byte, bool) { return p.request(now, "02.10.00", false) }
	blocked := func() {
		t.Helper()
		if q, ok := ask(); ok {
			t.Fatalf("unexpected step %d cmd %d", p.step, q[8])
		}
	}
	send := func(want [256]byte) {
		t.Helper()
		q, ok := ask()
		if !ok || q != want || !validMCUFrame(q[:]) {
			t.Fatalf("step %d layout", p.step)
		}
		p.sent(now)
	}
	reply := func(v byte) [256]byte { return cameraFrame(1, 2, []byte{9, 0, 0, 0, v}) }
	p.start(now)
	blocked()
	now = now.Add(500 * time.Millisecond)
	send(systemMode(3))
	blocked()
	ping := cameraFrame(1, 3, []byte{11})
	p.acknowledge(ping[:], now)
	blocked()
	bad := reply(3)
	bad[255]++
	p.acknowledge(bad[:], now)
	if p.step != awaitMode3 {
		t.Fatal("bad checksum")
	}
	a := reply(3)
	p.acknowledge(a[:], now)
	blocked()
	now = now.Add(100 * time.Millisecond)
	send(systemMode(mode))
	p.acknowledge(a[:], now)
	if p.step != awaitOffMode {
		t.Fatal("stale mode 3")
	}
	b := reply(mode)
	p.acknowledge(b[:], now)
	if p.step != beginDrain || p.drained(now, true) {
		t.Fatal("missing handshake")
	}
	p.enter(draining, now, 0)
	if p.drained(now, false) {
		t.Fatal("failed SD barrier")
	}
	blocked()
	cancelled := p
	cancelled.cancelled = true
	if cancelled.drained(now, true) {
		t.Fatal("cancelled shutdown")
	}
	if !p.drained(now, true) {
		t.Fatal("storage ready")
	}
	send(stopHealth())
	blocked()
	now = now.Add(10 * time.Millisecond)
	if _, ok := p.request(now, "02.10.00", true); ok {
		t.Fatal("lever ON")
	}
	want := [256]byte{0: 1, 1: 2, 2: 106, 8: 6, 14: 30, 20: 1, 23: 1, 27: 1, 28: 1, 29: 1, 36: 1, 252: 1, 253: 1, 255: 102}
	send(want)
	now = now.Add(time.Second)
	blocked()
	if p.step != watchRails {
		t.Fatal("final repeated")
	}
}
func TestPower26FailClosed(t *testing.T) {
	var p powerSequence
	now := time.Unix(1, 0)
	p.start(now)
	now = now.Add(time.Second)
	if _, ok := p.request(now, "02.09.00", false); ok {
		t.Fatal("unsupported version")
	}
	if q, ok := p.request(now, "", false); !ok || q != cameraVersionRequest() {
		t.Fatal("probe")
	}
	p.sent(now)
	if _, ok := p.request(now, "", false); ok {
		t.Fatal("repeated probe")
	}
	p.enter(awaitMode3, now, 0)
	a := cameraFrame(1, 2, []byte{9, 0, 0, 0, 3})
	p.acknowledge(a[:], p.deadline)
	if p.step != awaitMode3 {
		t.Fatal("late response")
	}
	p.enter(sendRailOff, now, 0)
	p.mode = 2
	if _, ok := p.request(now, "02.10.00", false); ok {
		t.Fatal("no SD barrier")
	}
}

func TestPower27NoChargeMode(t *testing.T) {
	now := time.Unix(4, 0)
	p := powerSequence{mode: 4, safe: true}
	p.enter(sendRailOff, now, 0)
	if _, ok := p.request(now, "02.10.00", false); ok {
		t.Fatal("charging mode must not cut rails")
	}
	p.enter(sendOffMode, now, 0)
	if q, ok := p.request(now, "02.10.00", false); !ok || q != systemMode(2) {
		t.Fatal("cold mode")
	}
	p.sent(now)
	bad := cameraFrame(1, 2, []byte{9, 0, 0, 0, 4})
	p.acknowledge(bad[:], now)
	if p.step != awaitOffMode {
		t.Fatal("unexpected charging acknowledgement")
	}
}
