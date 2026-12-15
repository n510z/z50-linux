package main

import (
	"fmt"
	"image"
	"io"
	"log"
	"os"
	"strconv"
	"sync"
	"sync/atomic"
	"syscall"
	"time"
)

// This runs in PID 1 only after the physical lever and both mode replies.
// The only caller is the private inherited socket to exmcu-rx. No filesystem
// marker, Bluetooth command or network service can acknowledge this barrier.
var powerJournal *bootJournal
var powerGate sync.Mutex
var powerScreen atomic.Uint32

const (
	savingPower uint32 = iota + 1
	readyPower
	errorPower
	failedPower
)

func drawPowerScreen(s *screen, state uint32) {
	if s == nil || s.camera == nil || s.w != 720 || s.h != 480 {
		return
	}
	if s.videoVisible {
		s.videoPlane(nil)
	}
	im := image.NewRGBA(image.Rect(0, 0, 720, 480))
	rect(im, 0, 0, 720, 480, bg)
	rect(im, 55, 119, 62, 6, accent)
	label(im, 54, 144, titleText, "Z50 Linux", ink)
	first, second := "Shutting down", "Saving data. Keep battery in."
	switch state {
	case readyPower:
		first, second = "Powering off", "Card is read-only"
	case errorPower:
		first, second = "Shutdown stopped", "Card busy or error. Check USB log."
	case failedPower:
		first, second = "Power still on", "Card read-only. Cycle ON then OFF."
	}
	label(im, 55, 220, bodyText, first, ink)
	label(im, 55, 270, bodyText, second, accent)
	encodeMenuRect(s.row, im, im.Bounds(), nil)
	copyLCDRect(s.camera, s.row, 720, im.Bounds())
}

func (j *bootJournal) endCard() error {
	j.mu.Lock()
	defer j.mu.Unlock()
	if j.file == nil {
		return nil
	}
	f := j.file
	j.file = nil
	err := f.Sync()
	if e := f.Close(); err == nil {
		err = e
	}
	return err
}

func powerVolumes() (map[string]offMount, error) {
	b, err := os.ReadFile("/proc/self/mounts")
	if err != nil {
		return nil, err
	}
	return offMounts(string(b))
}
func syncVolume(path string) error {
	f, err := os.Open(path)
	if err != nil {
		return err
	}
	defer f.Close()
	for {
		_, _, errno := syscall.Syscall(syscall.SYS_SYNCFS, f.Fd(), 0, 0)
		if errno == syscall.EINTR {
			continue
		}
		if errno != 0 {
			return fmt.Errorf("syncfs %s: %w", path, errno)
		}
		return nil
	}
}

// Only processes rooted in the desktop overlay. Let the SNES child flush
// SRAM before X11 goes away. A busy client vetoes the shutdown, no SIGKILL.
func stopDesktopClients() error {
	root, err := os.Stat(xRoot)
	if os.IsNotExist(err) {
		return nil
	}
	if err != nil {
		return err
	}
	for _, gameOnly := range []bool{true, false} {
		end := time.Now().Add(4 * time.Second)
		signalled := map[int]bool{}
		for {
			dirs, err := os.ReadDir("/proc")
			if err != nil {
				return err
			}
			count := 0
			for _, d := range dirs {
				pid, err := strconv.Atoi(d.Name())
				if err != nil || pid <= 1 || pid == os.Getpid() {
					continue
				}
				prefix := "/proc/" + d.Name()
				if gameOnly {
					name := read(prefix + "/comm")
					if name != "snes25" && name != "mednafen" {
						continue
					}
				}
				file, e := os.Stat(prefix + "/root")
				if e != nil || !os.SameFile(root, file) {
					continue
				}
				count++
				if !signalled[pid] {
					if e = syscall.Kill(pid, syscall.SIGTERM); e != nil && e != syscall.ESRCH {
						return e
					}
					signalled[pid] = true
				}
			}
			if count == 0 {
				break
			}
			if time.Now().After(end) {
				return fmt.Errorf("desktop busy, %d processes", count)
			}
			time.Sleep(80 * time.Millisecond)
		}
	}
	return nil
}

func lockPowerCard() error {
	if os.Getpid() != 1 || !isZ50() || powerJournal == nil {
		return fmt.Errorf("wrong board or supervisor")
	}
	powerGate.Lock()
	defer powerGate.Unlock()
	m, err := powerVolumes()
	if err != nil {
		return err
	}
	powerScreen.Store(savingPower)
	if err = stopDesktopClients(); err != nil {
		return err
	}
	if err = drainSpeaker32(); err != nil {
		return err
	}
	// Also drops the private desktop namespace's copies of these mounts.
	for _, path := range []string{btVolume, homeVolume} {
		vol, ok := m[path]
		if !ok {
			continue
		}
		if err = syncVolume(path); err != nil {
			return err
		}
		if err = syscall.Unmount(path, 0); err != nil {
			return fmt.Errorf("unmount %s: %w", path, err)
		}
		log.Printf("stage=off.store-closed dev=%s", vol.device)
	}
	log.Print("stage=off.card-barrier")
	if err = powerJournal.endCard(); err != nil {
		return err
	}
	card := m[powerCard]
	if !card.readonly() {
		if _, statErr := os.Stat(powerCard + "/Z50LINUX/LOG.ENABLE"); statErr == nil {
			f, e := os.OpenFile(powerCard+"/Z50LINUX/POWER.LOG", os.O_WRONLY|os.O_APPEND, 0)
			if e == nil {
				_, e = fmt.Fprintln(f, "z50: stores closed, remounting SD read-only before rail-off")
				if e == nil {
					e = f.Sync()
				}
				if ce := f.Close(); e == nil {
					e = ce
				}
				if e != nil {
					return e
				}
			} else if !os.IsNotExist(e) {
				return e
			}
		}
		if err = syncVolume(powerCard); err != nil {
			return err
		}
		// Loop autoclear and the first kernel-log snapshot can outlive umount.
		limit := time.Now().Add(3 * time.Second)
		for {
			err = syscall.Mount("", powerCard, "", syscall.MS_REMOUNT|syscall.MS_RDONLY|syscall.MS_NOSUID|syscall.MS_NODEV|syscall.MS_NOEXEC, "")
			if err != syscall.EBUSY || time.Now().After(limit) {
				break
			}
			time.Sleep(100 * time.Millisecond)
		}
		if err != nil {
			return fmt.Errorf("SD remount: %w", err)
		}
	}
	if err = syncVolume(powerCard); err != nil {
		return err
	}
	m, err = powerVolumes()
	if err != nil {
		return err
	}
	if len(m) != 1 || m[powerCard].device != card.device || !m[powerCard].readonly() {
		return fmt.Errorf("SD barrier verification")
	}
	syscall.Sync()
	return nil
}
func powerSupervisor(control *os.File) {
	defer control.Close()
	var b [1]byte
	for {
		if _, err := io.ReadFull(control, b[:]); err != nil {
			return
		}
		switch b[0] {
		case 'F':
			if powerScreen.Load() == readyPower {
				powerScreen.Store(failedPower)
			}
			continue
		case 'T':
			powerScreen.Store(errorPower)
			continue
		case 'S':
			err := lockPowerCard()
			if err != nil {
				log.Printf("stage=off.storage-error err=%v", err)
				if os.Getpid() == 1 {
					_ = os.WriteFile("/run/z50-off.error", []byte(err.Error()+"\n"), 0600)
				}
				powerScreen.Store(errorPower)
				b[0] = '!'
			} else {
				powerScreen.Store(readyPower)
				b[0] = 'R'
			}
			if _, err := control.Write(b[:]); err != nil {
				return
			}
		default:
			return
		}
	}
}
