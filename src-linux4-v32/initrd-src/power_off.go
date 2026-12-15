package main

import (
	"encoding/binary"
	"time"
)

// Z50 C2.60 system service, not the EXMCU firmware update channel.
func systemMode(mode byte) [256]byte {
	return cameraFrame(1, 2, []byte{8, 0, 0, 0, mode})
}
func modeConfirmed(frame []byte, mode byte) bool {
	return validMCUFrame(frame) && frame[0] == 1 && frame[1] == 2 &&
		binary.LittleEndian.Uint16(frame[2:4]) == 5 &&
		binary.LittleEndian.Uint32(frame[8:12]) == 9 && frame[12] == mode &&
		frame[252] == 1 && frame[253] == 1
}
func stopHealth() [256]byte {
	return cameraFrame(1, 2, []byte{10, 0, 0, 0, 0, 10, 10, 0})
}

// EG 1023f246 (off, no alarm) and 10243c62. Use the complete 106-byte
// object. Zero is off at +5. A missing wake mask is not a valid fallback.
func railOff() [256]byte {
	body := [106]byte{0: 6, 6: 30, 0x0c: 1, 0x0f: 1, 0x13: 1, 0x14: 1, 0x15: 1, 0x1c: 1}
	return cameraFrame(1, 2, body[:])
}

// OFF is a cold power cut even with a USB data cable. A configured
// DWC3 gadget is not a Nikon charging-state report. On the physical Z50
// the mode 4 experiment failed to wake, while mode 2 booted Nikon.
const coldOffMode byte = 2

type powerStep byte

const (
	idlePower powerStep = iota
	settleLever
	awaitIdentity
	sendMode3
	awaitMode3
	sendOffMode
	awaitOffMode
	beginDrain
	draining
	disableHealth
	sendRailOff
	watchRails
)

type powerSequence struct {
	step          powerStep
	due, deadline time.Time
	mode          byte
	cancelled     bool
	safe          bool
}

func (p *powerSequence) enter(step powerStep, now time.Time, after time.Duration) {
	p.step = step
	p.due = now.Add(after)
	p.deadline = p.due.Add(2 * time.Second)
}
func (p *powerSequence) start(now time.Time) {
	if p.step != idlePower {
		return
	}
	*p = powerSequence{}
	p.enter(settleLever, now, 450*time.Millisecond)
}
func (p *powerSequence) acknowledge(frame []byte, now time.Time) {
	if !now.Before(p.deadline) {
		return
	}
	switch {
	case p.step == awaitMode3 && modeConfirmed(frame, 3):
		p.enter(sendOffMode, now, 100*time.Millisecond)
	case p.step == awaitOffMode && modeConfirmed(frame, p.mode):
		p.enter(beginDrain, now, 0)
	}
}
func (p *powerSequence) drained(now time.Time, ok bool) bool {
	if p.step != draining || !ok || p.cancelled || !now.Before(p.deadline) {
		return false
	}
	p.safe = true
	p.enter(disableHealth, now, 0)
	return true
}

// Only a completed shift advances a request. A partial write aborts
// the whole sequence in the caller. Never retransmit on a timeout.
func (p *powerSequence) request(now time.Time, version string, on bool) ([256]byte, bool) {
	if on || p.cancelled || p.step == idlePower || now.Before(p.due) || !now.Before(p.deadline) {
		return [256]byte{}, false
	}
	if p.step == settleLever || p.step == awaitIdentity {
		if version != "02.10.00" {
			if version == "" && p.step == settleLever {
				return cameraVersionRequest(), true
			}
			return [256]byte{}, false
		}
		p.step = sendMode3
	}
	if version != "02.10.00" {
		return [256]byte{}, false
	}
	switch p.step {
	case sendMode3:
		return systemMode(3), true
	case sendOffMode:
		p.mode = coldOffMode
		return systemMode(p.mode), true
	case disableHealth:
		if p.safe {
			return stopHealth(), true
		}
	case sendRailOff:
		if p.safe && p.mode == coldOffMode {
			return railOff(), true
		}
	}
	return [256]byte{}, false
}
func (p *powerSequence) sent(now time.Time) {
	switch p.step {
	case settleLever:
		p.enter(awaitIdentity, now, 0)
	case sendMode3:
		p.enter(awaitMode3, now, 0)
	case sendOffMode:
		p.enter(awaitOffMode, now, 0)
	case disableHealth:
		p.enter(sendRailOff, now, 10*time.Millisecond)
	case sendRailOff:
		p.enter(watchRails, now, time.Second)
	}
}
