package main

import "time"

// Accumulate fractional pixels so speed stays the same across timer jitter,
// with smooth acceleration from precise positioning (240 px/s) to fast
// traversal (600 px/s) over 350 ms of continuous hold.
type pointerMotion struct {
	scale                int // percent, zero selects the default
	direction, remainder [2]int
	hold                 time.Duration
}

func (m *pointerMotion) step(held map[string][2]int, elapsed time.Duration) (int, int) {
	var dir, delta [2]int
	for _, v := range held {
		dir[0] += v[0]
		dir[1] += v[1]
	}
	for i := range dir {
		dir[i] = max(-1, min(1, dir[i]))
	}
	if dir[0] == 0 && dir[1] == 0 {
		m.direction = [2]int{}
		m.remainder = [2]int{}
		m.hold = 0
		return 0, 0
	}
	dt := min(max(elapsed, time.Duration(0)), 50*time.Millisecond)
	m.hold = min(m.hold+dt, 350*time.Millisecond)
	// Ramp smoothly from 240 px/s to 600 px/s over 350 ms.
	const minSpeed = 240
	const maxSpeed = 600
	speed := minSpeed + int((maxSpeed-minSpeed)*m.hold.Microseconds()/350000)
	if m.scale == 60 || m.scale == 135 {
		speed = speed * m.scale / 100
	}
	if dir[0] != 0 && dir[1] != 0 {
		speed = speed * 707 / 1000
	}
	us := int(dt.Microseconds())
	for i := range dir {
		if dir[i] != m.direction[i] {
			m.remainder[i] = 0
		}
		value := m.remainder[i] + dir[i]*speed*us
		delta[i], m.remainder[i] = value/1000000, value%1000000
	}
	m.direction = dir
	return delta[0], delta[1]
}
