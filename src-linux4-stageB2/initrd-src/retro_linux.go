package main

import (
	"encoding/binary"
	"os"
	"syscall"
)

// The launcher holds an exclusive flock only while SDL has focus or it is
// learning a key. A dead launcher cannot capture the desktop after a crash.
// Byte 0 is play/pointer/learning. Bytes 1..8 are X11 codes. 9 is learned slot, 10 is controller profile.
type retroState [11]byte

func readRetro() (r retroState) {
	fd, err := syscall.Open(xRuntime+"/retro-mode", syscall.O_RDONLY|syscall.O_NONBLOCK|syscall.O_CLOEXEC|syscall.O_NOFOLLOW, 0)
	if err != nil {
		return
	}
	defer syscall.Close(fd)
	var st syscall.Stat_t
	if syscall.Fstat(fd, &st) != nil || st.Mode&syscall.S_IFMT != syscall.S_IFREG || st.Uid != 1000 || st.Size != int64(len(r)) ||
		syscall.Flock(fd, syscall.LOCK_SH|syscall.LOCK_NB) != syscall.EWOULDBLOCK {
		return
	}
	n, err := syscall.Read(fd, r[:])
	if err != nil || n != len(r) || r[0] < 1 || r[0] > 5 || r[10] > 2 {
		return retroState{}
	}
	for _, k := range r[1:9] {
		switch k {
		case 0, 53, 52, 39, 38, 24, 25, 23, 36:
		default:
			return retroState{}
		}
	}
	return
}

var retroSources = [...]string{"retro-r", "retro-l", "retro-u", "retro-d", "retro-ok", "retro-ael", "retro-half", "retro-i", "retro-rec", "retro-fn1", "retro-fn2", "retro-play"}

func releaseRetro(f *xFrame, h *desktopHID) {
	for _, src := range retroSources {
		h.release(f, src)
	}
}
func (r retroState) binding(code uint16) (int, int) {
	switch code {
	case 106:
		return 0, 114
	case 105:
		return 1, 113
	case 103:
		return 2, 111
	case 108:
		return 3, 116
	}
	for i, c := range [...]uint16{28, 30, 46, 23, 19, 59, 60, 256 + uint16(r[9])} {
		if code == c {
			return i + 4, int(r[i+1])
		}
	}
	return -1, 0
}

func (r retroState) playing() bool { return r[0] == 1 || r[0] == 4 }
func (r retroState) inGame() bool  { return r.playing() || r[0] == 2 || r[0] == 5 }

var retroTapSeq uint32

func retroTap(x, y int) bool {
	if x < 0 || x >= uiWidth || y < 0 || y >= uiHeight {
		return false
	}
	retroTapSeq++
	var data [8]byte
	binary.LittleEndian.PutUint32(data[:], retroTapSeq)
	binary.LittleEndian.PutUint16(data[4:], uint16(x))
	binary.LittleEndian.PutUint16(data[6:], uint16(y))
	const path = xRoot + "/run/z50-control/retro-tap"
	return os.WriteFile(path+".tmp", data[:], 0644) == nil && os.Rename(path+".tmp", path) == nil
}

var learnCount uint32

func (r retroState) handle(f *xFrame, h *desktopHID, e event) bool {
	if e.code == 111 { // JWM Alt+F4: normal close including save dialogs.
		if e.value == 1 {
			for _, k := range []int{64, 70, 70, 64} {
				p := hidPress{"retro-close", "key", k}
				h.press(f, p, !h.down[p])
			}
		}
		return true
	}
	if r[0] == 3 && e.code > 256 && e.value == 1 {
		learnCount++
		var b [5]byte
		binary.LittleEndian.PutUint32(b[:4], learnCount)
		b[4] = byte(e.code - 256)
		// This is the root-owned control directory, never a path provided by Retro.
		const path = xRoot + "/run/z50-control/retro-key"
		if os.WriteFile(path+".tmp", b[:], 0644) == nil {
			os.Rename(path+".tmp", path)
		}
		return true
	}
	if !r.inGame() {
		return false
	}
	if e.code == 15 {
		if e.value == 1 {
			f.send("key", 95, 1)
			f.send("key", 95, 0)
		}
		return true
	}
	if !r.playing() {
		return false
	}
	i, key := r.binding(e.code)
	if i >= 0 && key != 0 && e.value != 2 {
		h.press(f, hidPress{retroSources[i], "key", key}, e.value == 1)
	}
	return true
}
