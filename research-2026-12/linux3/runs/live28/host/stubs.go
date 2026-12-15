package main
import("os";"fmt";"image";"time")
const xRoot="TEST"
const uiWidth=720
const uiHeight=480
type xFrame struct{input *os.File;lastSentPoint image.Point; lastSentAt time.Time;snesColors []uint32}
type touchPoint struct {
	x, y           int
	press, release bool
}

type event struct {
	at         time.Time // observation time for the camera direction keys
	touch      *touchPoint
	path       string
	kind, code uint16
	value      int
	gone       bool
	peripheral bool
	controller bool
}

func (f *xFrame) send(op string, x, y int) {
	if f.input != nil {
		fmt.Fprintf(f.input, "%s %d %d\n", op, x, y)
	}
}

