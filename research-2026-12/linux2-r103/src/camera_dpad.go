package main

import "time"

const (
	cameraRepeatDelay = 180 * time.Millisecond
	cameraStateMaxAge = 420 * time.Millisecond
)

// A tap takes one step immediately. Continuous motion requires a second
// direction report, and stops even if the controller misses the release.
type cameraDirection struct {
	pressed, confirmed time.Time
}

func (d *cameraDirection) update(value int, at time.Time) {
	switch value {
	case 0:
		*d = cameraDirection{}
	case 1:
		*d = cameraDirection{pressed: at}
	case 2:
		if !d.pressed.IsZero() {
			d.confirmed = at
		}
	}
}

func (d cameraDirection) moving(now time.Time) bool {
	return !d.confirmed.IsZero() && now.Sub(d.pressed) >= cameraRepeatDelay &&
		now.Sub(d.confirmed) < cameraStateMaxAge
}
