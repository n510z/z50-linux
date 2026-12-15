package main

import "time"

// Sleep granularity for the camera polling loops. An active MCU/SPI
// exchange keeps the historical 250 us cadence; a silent loop drops to
// 4 ms, which still divides the 20 ms radio-check period.
const (
	pollActiveDelay = 250 * time.Microsecond
	pollIdleDelay   = 4 * time.Millisecond
)

// pendingTimeout: the controller offers a frame every 200 ms, so a frame-ready
// line that is still high this long after the frame was read is either stuck
// or its fall was never seen.
const pendingTimeout = 250 * time.Millisecond

// frameWait reports whether the receiver keeps waiting for the ready line to
// fall after it read a frame at since. That wait runs at the idle rate: the
// line stays high for most of the time between the controller's frames.
func frameWait(since, now time.Time) bool {
	return now.Sub(since) < pendingTimeout
}

// Panel touch poll periods: fast for a second after the last contact
// change, then slow. The FT controller keeps its own scan cycle and
// register 2 always returns the live contact state.
const (
	touchActivePeriod = 32 * time.Millisecond
	touchIdlePeriod   = 100 * time.Millisecond
)

// earliestTime returns the earliest non-zero of the given times, or the
// zero time when all of them are zero.
func earliestTime(times ...time.Time) time.Time {
	var best time.Time
	for _, t := range times {
		if t.IsZero() {
			continue
		}
		if best.IsZero() || t.Before(best) {
			best = t
		}
	}
	return best
}

// pollPause picks how long a poll loop may sleep. active marks an
// exchange in progress (a pending SPI shift, a BT reply or queue steps
// waiting); next is the nearest pending timer, or the zero time when
// none is scheduled. The loop wakes at the active rate while an
// exchange runs, never past a due timer, and at the idle rate in
// silence.
func pollPause(active bool, next time.Time, now time.Time) time.Duration {
	if active {
		return pollActiveDelay
	}
	if next.IsZero() {
		return pollIdleDelay
	}
	until := next.Sub(now)
	if until <= 0 {
		// Timer already due: service it at the active rate.
		return pollActiveDelay
	}
	if until >= pollIdleDelay {
		return pollIdleDelay
	}
	// The timer lands inside the idle window: sleep only until it.
	return until
}

// touchPause picks the panel-touch poll period: 32 ms for a second
// after the last contact change, 64 ms in silence. A never-seen change
// counts as silence.
func touchPause(sinceChange time.Time, now time.Time) time.Duration {
	if !sinceChange.IsZero() && now.Sub(sinceChange) < time.Second {
		return touchActivePeriod
	}
	return touchIdlePeriod
}
