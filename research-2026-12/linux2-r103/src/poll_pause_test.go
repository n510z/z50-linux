package main

import (
	"testing"
	"time"
)

func TestPollPauseActiveExchangeKeepsFastRate(t *testing.T) {
	now := time.Unix(1000, 0)
	if d := pollPause(true, time.Time{}, now); d != 250*time.Microsecond {
		t.Fatalf("active pause %v", d)
	}
}

func TestPollPauseSilenceUsesIdleRate(t *testing.T) {
	now := time.Unix(1000, 0)
	if d := pollPause(false, time.Time{}, now); d != 4*time.Millisecond {
		t.Fatalf("idle pause %v", d)
	}
}

func TestPollPauseDistantTimerStillIdles(t *testing.T) {
	now := time.Unix(1000, 0)
	if d := pollPause(false, now.Add(50*time.Millisecond), now); d != 4*time.Millisecond {
		t.Fatalf("distant timer pause %v", d)
	}
}

// A timer that comes due soon must cut the idle sleep short instead of
// being overslept.
func TestPollPauseNearTimerNotOverslept(t *testing.T) {
	now := time.Unix(1000, 0)
	for _, until := range []time.Duration{time.Microsecond, 250 * time.Microsecond, time.Millisecond, 3999 * time.Microsecond} {
		if d := pollPause(false, now.Add(until), now); d != until {
			t.Fatalf("timer in %v: pause %v", until, d)
		}
	}
}

func TestPollPauseDueTimerPollsFast(t *testing.T) {
	now := time.Unix(1000, 0)
	if d := pollPause(false, now.Add(-time.Millisecond), now); d != 250*time.Microsecond {
		t.Fatalf("due timer pause %v", d)
	}
}

func TestPollPauseBoundaryAtIdleDelay(t *testing.T) {
	now := time.Unix(1000, 0)
	if d := pollPause(false, now.Add(4*time.Millisecond), now); d != 4*time.Millisecond {
		t.Fatalf("boundary pause %v", d)
	}
}

func TestEarliestTimeIgnoresZeroAndPicksMinimum(t *testing.T) {
	a, b := time.Unix(10, 0), time.Unix(20, 0)
	if got := earliestTime(time.Time{}, b, a); !got.Equal(a) {
		t.Fatalf("earliest %v", got)
	}
	if !earliestTime(time.Time{}).IsZero() {
		t.Fatal("no timers must give the zero time")
	}
}

// The ready line stays high for most of the 200 ms frame interval: the wait
// for it to fall is over one interval after the frame was read.
func TestFrameWaitEndsOneIntervalAfterRead(t *testing.T) {
	read := time.Unix(1000, 0)
	for _, after := range []time.Duration{0, 100 * time.Millisecond, 249 * time.Millisecond} {
		if !frameWait(read, read.Add(after)) {
			t.Fatalf("still waiting %v after the read", after)
		}
	}
	for _, after := range []time.Duration{250 * time.Millisecond, time.Second} {
		if frameWait(read, read.Add(after)) {
			t.Fatalf("waiting %v after the read", after)
		}
	}
}

func TestTouchPauseAdaptsAfterContactChange(t *testing.T) {
	now := time.Unix(1000, 0)
	if d := touchPause(now.Add(-100*time.Millisecond), now); d != 32*time.Millisecond {
		t.Fatalf("fresh contact pause %v", d)
	}
	if d := touchPause(now.Add(-999*time.Millisecond), now); d != 32*time.Millisecond {
		t.Fatalf("boundary pause %v", d)
	}
	if d := touchPause(now.Add(-time.Second), now); d != 64*time.Millisecond {
		t.Fatalf("one second after change pause %v", d)
	}
	if d := touchPause(time.Time{}, now); d != 64*time.Millisecond {
		t.Fatalf("never touched pause %v", d)
	}
}
