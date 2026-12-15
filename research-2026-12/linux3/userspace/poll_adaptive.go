package z50linux3

import "time"

// AdaptivePoller reduces idle CPU burn on Nikon Z50 (2x Cortex-A7 @ 400 MHz, no L2)
// for hardware blocks that lack IRQ wakeups in Linux userspace (e.g. exmcu-rx at 250us
// and panel-touch at 20ms).
//
// In r108/r109 real camera top measurements, exmcu-rx alone consumed ~18% total CPU
// (~35% of one Cortex-A7 core) spinning in a fixed 250us sleep loop.
// Stepping up to IdleInterval after IdleAfter consecutive empty polls cuts idle wakeups
// by 16x while resetting immediately to ActiveInterval on the first event.
type AdaptivePoller struct {
	ActiveInterval time.Duration
	IdleInterval   time.Duration
	IdleAfter      int

	emptyStreak int
	current     time.Duration
}

// NewExMCUPoller returns the tuned profile for exmcu-rx UART/IPC polling:
// 250us while packets arrive, backing off to 4ms after 20 empty polls (~5ms grace).
func NewExMCUPoller() *AdaptivePoller {
	return NewAdaptivePoller(250*time.Microsecond, 4*time.Millisecond, 20)
}

// NewTouchPoller returns the tuned profile for touchscreen polling:
// 20ms while touched/active, backing off to 80ms after 25 empty polls (~500ms grace).
func NewTouchPoller() *AdaptivePoller {
	return NewAdaptivePoller(20*time.Millisecond, 80*time.Millisecond, 25)
}

// NewAdaptivePoller constructs a custom backoff poller.
func NewAdaptivePoller(active, idle time.Duration, idleAfter int) *AdaptivePoller {
	if active <= 0 {
		active = 250 * time.Microsecond
	}
	if idle < active {
		idle = active
	}
	if idleAfter < 1 {
		idleAfter = 1
	}
	return &AdaptivePoller{
		ActiveInterval: active,
		IdleInterval:   idle,
		IdleAfter:      idleAfter,
		current:        active,
	}
}

// Next returns the delay to sleep after a poll iteration.
// Passing gotEvent=true resets the poller instantly to ActiveInterval.
func (p *AdaptivePoller) Next(gotEvent bool) time.Duration {
	if gotEvent {
		p.emptyStreak = 0
		p.current = p.ActiveInterval
		return p.current
	}
	p.emptyStreak++
	if p.emptyStreak >= p.IdleAfter {
		// Smooth doubling until IdleInterval so brief gaps stay responsive.
		next := p.current * 2
		if next > p.IdleInterval {
			next = p.IdleInterval
		}
		p.current = next
	}
	return p.current
}

// Current returns the currently selected poll interval.
func (p *AdaptivePoller) Current() time.Duration {
	return p.current
}

// EmptyStreak returns how many consecutive empty polls have occurred.
func (p *AdaptivePoller) EmptyStreak() int {
	return p.emptyStreak
}
