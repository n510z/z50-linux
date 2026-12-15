package main

import (
	"testing"
	"time"
)

func TestCameraDirectionSmoothHoldAndRelease(t *testing.T) {
	start := time.Unix(1, 0)
	var d cameraDirection
	d.update(1, start)
	if d.moving(start.Add(50 * time.Millisecond)) {
		t.Fatal("short tap repeated too early")
	}
	if !d.moving(start.Add(cameraRepeatDelay)) {
		t.Fatal("hold did not start after repeat delay")
	}
	if d.moving(start.Add(cameraStale)) {
		t.Fatal("lost release kept the pointer moving")
	}
	d.update(2, start.Add(1900*time.Millisecond))
	if !d.moving(start.Add(2 * time.Second)) {
		t.Fatal("continuous hold expired before release")
	}
	d.update(0, start.Add(2*time.Second+10*time.Millisecond))
	if d.moving(start.Add(2*time.Second + 20*time.Millisecond)) {
		t.Fatal("released key kept moving")
	}
	d.update(2, start.Add(2*time.Second+50*time.Millisecond))
	if d.moving(start.Add(3 * time.Second)) {
		t.Fatal("stale repeat restarted a released key")
	}
}
