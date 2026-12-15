package main

import (
	"io"
	"net"
	"os"
	"os/exec"
	"sync"
	"sync/atomic"
	"syscall"
	"time"
)

var movieWaiting29 atomic.Bool
var lcdOwner29 sync.Mutex

type display29 struct {
	conn             net.Conn
	cmd              *exec.Cmd
	nextCheck, until time.Time
	next             int
	visible          bool
}

const marker29 = "/run/snes-lch29"

func (d *display29) expired(now time.Time) bool { return movieWaiting29.Load() || !now.Before(d.until) }
func (d *display29) stop(f *xFrame) {
	if d.conn == nil {
		return
	}
	d.conn.Close()
	err := d.cmd.Wait()
	msg := "restored\n"
	if err != nil {
		msg = "child failed or display mismatch\n"
	}
	os.WriteFile(marker29+".status", []byte(msg), 0600)
	*d = display29{nextCheck: time.Now().Add(time.Second)}
	if f != nil {
		f.zoomFirst = true
		f.cursorChanged = true
	}
	lcdOwner29.Unlock()
}
func (d *display29) poll(s *screen, f *xFrame, now time.Time) {
	if d.conn != nil {
		if d.expired(now) {
			d.stop(f)
		}
		return
	}
	if now.Before(d.nextCheck) {
		return
	}
	d.nextCheck = now.Add(time.Second)
	// One manual 30-second trial in RAM. Missing marker means software only.
	if _, e := os.Stat(marker29); e != nil {
		return
	}
	if s.cameraMode != "yyuv" || len(s.camera) != 0x400000 || !isZ50() || movieWaiting29.Load() || !lcdOwner29.TryLock() {
		return
	}
	locked := true
	defer func() {
		if locked {
			lcdOwner29.Unlock()
		}
	}()
	if os.Remove(marker29) != nil {
		return
	}
	pair, e := syscall.Socketpair(syscall.AF_UNIX, syscall.SOCK_STREAM|syscall.SOCK_CLOEXEC, 0)
	if e != nil {
		return
	}
	local, remote := os.NewFile(uintptr(pair[0]), "parent29"), os.NewFile(uintptr(pair[1]), "child29")
	conn, e := net.FileConn(local)
	local.Close()
	if e != nil {
		remote.Close()
		return
	}
	cmd := exec.Command("/proc/self/exe", "snes-lch29")
	cmd.ExtraFiles = []*os.File{remote}
	e = cmd.Start()
	remote.Close()
	if e != nil {
		conn.Close()
		return
	}
	locked = false
	d.cmd, d.conn = cmd, conn
	var ready [1]byte
	conn.SetReadDeadline(time.Now().Add(500 * time.Millisecond))
	if _, e := io.ReadFull(conn, ready[:]); e != nil || ready[0] != 'R' {
		d.stop(f)
		return
	}
	d.until = time.Now().Add(30 * time.Second)
	f.zoomFirst = true
	os.WriteFile(marker29+".status", []byte("trial\n"), 0600)
}
func (d *display29) show(s *screen, f *xFrame) bool {
	if !f.gameNV29(s.camera, d.next, f.direct) {
		d.stop(f)
		return false
	}
	slot := [1]byte{byte(d.next)}
	d.conn.SetDeadline(time.Now().Add(100 * time.Millisecond))
	if n, e := d.conn.Write(slot[:]); n != 1 || e != nil {
		d.stop(f)
		return false
	}
	if _, e := io.ReadFull(d.conn, slot[:]); e != nil || slot[0] != 'K' {
		d.stop(f)
		return false
	}
	d.next = (d.next + 1) % 3
	d.visible = true
	return true
}

// Only this child accesses display control registers. It accepts exactly
// three fixed slot numbers, in order, via a private inherited socket.
func lchWorker29() (ok bool) {
	if !isZ50() {
		return false
	}
	sock := os.NewFile(3, "lch29")
	if sock == nil {
		return false
	}
	c, err := net.FileConn(sock)
	sock.Close()
	if err != nil {
		return false
	}
	defer c.Close()
	file, err := os.OpenFile("/dev/mem", os.O_RDWR|os.O_SYNC, 0)
	if err != nil {
		return false
	}
	defer file.Close()
	m := lcdMMIO{f: file, pages: make(map[uint32][]byte)}
	defer func() {
		for _, p := range m.pages {
			syscall.Munmap(p)
		}
	}()
	if !checkLCH29(&m) {
		return false
	}
	active := false
	defer func() {
		if active {
			if !resetLCH29(&m) {
				ok = false
			}
		}
	}()
	end := time.Now().Add(31 * time.Second)
	if c.SetDeadline(end) != nil {
		return false
	}
	if _, e := c.Write([]byte{'R'}); e != nil {
		return false
	}
	var next byte
	var buf [1]byte
	for {
		if _, e := io.ReadFull(c, buf[:]); e != nil {
			return e == io.EOF
		}
		if buf[0] != next {
			return false
		}
		first := !active
		active = true
		if !selectLCH29(&m, int(next), first) {
			return false
		}
		next = (next + 1) % 3
		if _, e := c.Write([]byte{'K'}); e != nil {
			return false
		}
	}
}
