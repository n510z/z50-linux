package main

import "encoding/binary"

// Offsets from the Z50 family-2 frame in the E-01 camera captures.
var cameraButtons = [...]struct {
	offset int
	code   uint16
}{{0x2a, 106}, {0x2b, 105}, {0x2c, 103}, {0x2d, 108}, {0x52, 28}, {0x4b, 15},
	{0x4d, 111}, {0x50, 23}, {0x24, 30}, {0x0f, 46}, {0x11, 19}, {0x43, 59}, {0x44, 60}}

func decodeCameraButtons(frame []byte) (uint16, bool) {
	if len(frame) != 256 || frame[0] != 2 || frame[1] != 2 || binary.LittleEndian.Uint16(frame[2:4]) != 121 || frame[8] != 1 {
		return 0, false
	}
	var sum byte
	var buttons uint16
	for _, v := range frame {
		sum += v
	}
	if sum != 255 {
		return 0, false
	}
	if frame[12] != 1 {
		return 0, true
	}
	for i, button := range cameraButtons {
		v := frame[button.offset]
		if v > 1 {
			// A different optional key encoding must not break the D-pad.
			if i >= 6 {
				continue
			}
			return 0, false
		}
		buttons |= uint16(v) << i
	}
	return buttons, true
}

func cameraVersionRequest() [256]byte {
	frame := [256]byte{0: 1, 1: 1, 2: 24, 8: 1, 9: 1, 252: 1, 253: 1}
	copy(frame[12:], "02.60.00")
	copy(frame[24:], "Z 50")
	return checkedRequest(frame)
}

// 01/03 is the periodic health check, not the rail-off command.
func cameraHealthPing(frame []byte) bool {
	return validMCUFrame(frame) && frame[0] == 1 && frame[1] == 3 &&
		binary.LittleEndian.Uint16(frame[2:4]) == 1 && frame[8] == 0x0b &&
		frame[252] == 1 && frame[253] == 1
}

func cameraHealthReply() [256]byte {
	return checkedRequest([256]byte{0: 1, 1: 3, 2: 1, 8: 0x0c, 252: 1, 253: 1})
}

func checkedRequest(frame [256]byte) [256]byte {
	frame[255] = 255
	for _, b := range frame[:255] {
		frame[255] -= b
	}
	return frame
}

func cameraVersionReply(frame []byte) (string, bool) {
	if len(frame) != 256 || frame[0] != 1 || frame[1] != 1 || binary.LittleEndian.Uint16(frame[2:4]) != 24 || frame[8] != 2 {
		return "", false
	}
	var sum byte
	for _, b := range frame {
		sum += b
	}
	if sum != 255 {
		return "", false
	}
	for i, b := range frame[12:20] {
		if i == 2 || i == 5 {
			if b != '.' {
				return "", false
			}
		} else if b < '0' || b > '9' {
			return "", false
		}
	}
	return string(frame[12:20]), true
}

// Z50 EG 0x1005c646 validates the transport header before asserting RX ACK.
func validMCUFrame(frame []byte) bool {
	if len(frame) != 256 || frame[0] == 0 {
		return false
	}
	pages, page := int(frame[252]), int(frame[253])
	if page == 0 || page > pages || int(binary.LittleEndian.Uint16(frame[2:4])) > 240*pages {
		return false
	}
	var sum byte
	for _, b := range frame {
		sum += b
	}
	return sum == 255
}

// Offset 0x0c in the Z50 family-2 report falls from 1 to 0 when switched off.
type cameraPowerLever struct{ on bool }

func (lever *cameraPowerLever) turnedOff(value byte) bool {
	switch value {
	case 1:
		lever.on = true
	case 0:
		wasOn := lever.on
		lever.on = false
		return wasOn
	}
	return false
}

// cameraFrame is one checked page of the MCU transport: family, route,
// payload length, the payload from byte 8, page 1 of 1, checksum.
func cameraFrame(family, route byte, payload []byte) [256]byte {
	frame := [256]byte{0: family, 1: route, 252: 1, 253: 1}
	binary.LittleEndian.PutUint16(frame[2:4], uint16(len(payload)))
	copy(frame[8:], payload)
	return checkedRequest(frame)
}

// C2.60 WDC requests to the power controller (FUN_10246538): family 17,
// route 2, two little-endian words вЂ” code 1 prepare with on/off, code 2
// power with on/off, code 3 listener on, code 5 with a byte. The stock
// service sends the listener request before the first prepare request
// (FUN_102ec158) and waits for its completion event.
func cameraRadioRequest(code, arg uint32) [256]byte {
	words := make([]byte, 8)
	binary.LittleEndian.PutUint32(words, code)
	binary.LittleEndian.PutUint32(words[4:], arg)
	return cameraFrame(0x11, 2, words)
}

func cameraRadioPower(on bool) [256]byte {
	arg := uint32(0)
	if on {
		arg = 1
	}
	return cameraRadioRequest(2, arg)
}

func cameraRadioPrepare() [256]byte { return cameraRadioRequest(1, 1) }

func cameraRadioListener() [256]byte { return cameraRadioRequest(3, 1) }

// Limit learning to otherwise unused binary slots in the two key groups.
// Exclude gauges, dials, the all-events flag at 0x5f and all known buttons.
func retroCandidate(frame []byte) byte {
	if len(frame) != 256 || frame[12] != 1 {
		return 0
	}
	var found byte
	for i := 0x1a; i <= 0x5e; i++ {
		if i >= 0x30 && i < 0x40 || i == 0x1d || i == 0x1e || frame[i] != 1 {
			continue
		}
		known := false
		for _, b := range cameraButtons {
			if b.offset == i {
				known = true
				break
			}
		}
		if known {
			continue
		}
		if found != 0 {
			return 0
		}
		found = byte(i)
	}
	return found
}

// Z50 rear command dial beside AE-L/AF-L. A fresh report carries a signed
// delta. Ignore a re-read of the same packet while the ready line stays high.
func rearDial33(frame []byte, fresh bool) int {
	if !fresh || !validMCUFrame(frame) || frame[0] != 2 || frame[1] != 2 || binary.LittleEndian.Uint16(frame[2:4]) != 121 || frame[8] != 1 || frame[12] != 1 || frame[252] != 1 || frame[253] != 1 {
		return 0
	}
	v := int(int8(frame[0x13]))
	if v < -30 || v > 30 {
		return 0
	}
	return v
}
func level33(level byte, step int) byte {
	if level > 30 {
		level = 20
	}
	n := int(level) + step
	if n < 0 {
		return 0
	}
	if n > 30 {
		return 30
	}
	return byte(n)
}
