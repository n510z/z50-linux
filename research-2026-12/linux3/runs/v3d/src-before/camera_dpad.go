package main

import "time"

const (
	cameraRepeatDelay = 110 * time.Millisecond
)

// A tap takes one step immediately. Holding a direction starts smooth motion
// after cameraRepeatDelay and stops immediately on release (value == 0).
// The EX MCU sends family-2 frames on button state transitions (and only
// occasionally repeats them while held), so hold motion must not require a
// second report or expire while the button stays down.
type cameraDirection struct {
	pressed, confirmed time.Time
}

func (d *cameraDirection) update(value int, at time.Time) {
	switch value {
	case 0:
		*d = cameraDirection{}
	case 1:
		*d = cameraDirection{pressed: at, confirmed: at}
	case 2:
		if !d.pressed.IsZero() {
			d.confirmed = at
		}
	}
}

func (d cameraDirection) moving(now time.Time) bool {
	return !d.pressed.IsZero() && now.Sub(d.pressed) >= cameraRepeatDelay
}
