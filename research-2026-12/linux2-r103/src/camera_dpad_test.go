package main

import (
	"testing"
	"time"
)

func TestCameraDirectionRequiresFreshHold(t *testing.T) {
	start := time.Unix(1, 0)
	var d cameraDirection
	d.update(1, start)
	if d.moving(start.Add(time.Second)) {
		t.Fatal("one press with a lost release started a hold")
	}
	d.update(2, start.Add(90*time.Millisecond))
	if d.moving(start.Add(100 * time.Millisecond)) {
		t.Fatal("short tap repeated")
	}
	if !d.moving(start.Add(cameraRepeatDelay)) {
		t.Fatal("confirmed hold did not start")
	}
	d.update(2, start.Add(400*time.Millisecond))
	if !d.moving(start.Add(700*time.Millisecond)) || d.moving(start.Add(820*time.Millisecond)) {
		t.Fatal("hold did not renew or failed to expire")
	}
	d.update(0, start.Add(821*time.Millisecond))
	d.update(2, start.Add(850*time.Millisecond))
	if d.moving(start.Add(time.Second)) {
		t.Fatal("confirmation restarted a released key")
	}
}
