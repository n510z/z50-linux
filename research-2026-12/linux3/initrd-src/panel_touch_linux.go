package main

import (
	"encoding/binary"
	"fmt"
	"io"
	"log"
	"os"
	"os/exec"
	"path/filepath"
	"sync/atomic"
	"syscall"
	"time"
	"unsafe"
)

// The I2C data register pops its FIFO on each physical 32-bit load.
func panelLoad(m []byte, off int) uint32 {
	return atomic.LoadUint32((*uint32)(unsafe.Pointer(&m[off])))
}

func panelStore(m []byte, off int, value uint32) {
	atomic.StoreUint32((*uint32)(unsafe.Pointer(&m[off])), value)
}

// A CPU-bound decoder may keep us off CPU for longer than the nominal
// deadline. Sample sticky hardware status *after* checking elapsed time.
// A completion still wins on the final poll. Never pop DATA in a poll.
func panelWait(bus []byte, fifo bool, deadline time.Time) error {
	for {
		expired := !time.Now().Before(deadline)
		flags := panelLoad(bus, 0x10)
		status := panelLoad(bus, 4)
		if flags&0x2ec != 0 {
			return fmt.Errorf("I2C0 interrupt %#x", flags)
		}
		if (fifo && status&0x20 != 0) || (!fifo && flags&1 != 0 && status&0x100 == 0) {
			return nil
		}
		if expired {
			return fmt.Errorf("I2C0 timeout fifo=%t status=%#x irq=%#x", fifo, status, flags)
		}
		time.Sleep(100 * time.Microsecond)
	}
}

const panelRetryExit = 75

type panelTransferError struct{ error }

// Use only I2C0. The same slave address on I2C2 belongs to the eye sensor.
func touchRead(bus []byte, register byte, data []byte) error {
	const addr = 0x38
	const tx = 0xb0e // divisor, ACK enable, 7-bit address, master
	const rx = tx | 1
	if panelLoad(bus, 4)&0x100 != 0 {
		return fmt.Errorf("I2C0 busy")
	}
	wait := func(fifo bool) error {
		return panelWait(bus, fifo, time.Now().Add(30*time.Millisecond))
	}
	panelStore(bus, 0x10, 0x2ff)
	panelStore(bus, 0, tx|0x40)
	panelStore(bus, 0xc, uint32(register))
	panelStore(bus, 8, addr)
	if err := wait(false); err != nil {
		return err
	}
	panelStore(bus, 0x10, 1)
	panelStore(bus, 0, rx|0x40)
	panelStore(bus, 0x14, uint32(len(data)))
	panelStore(bus, 8, addr)
	for i := range data {
		if err := wait(true); err != nil {
			return err
		}
		data[i] = byte(panelLoad(bus, 0xc))
	}
	return wait(false)
}

func panelTouchWorker() error {
	adapters, _ := filepath.Glob("/sys/class/i2c-adapter/i2c-*")
	if !isZ50() || len(adapters) != 0 {
		return fmt.Errorf("direct I2C0 unavailable")
	}
	f, err := os.OpenFile("/dev/mem", os.O_RDWR|os.O_SYNC, 0)
	if err != nil {
		return err
	}
	defer f.Close()
	bus, err := syscall.Mmap(int(f.Fd()), 0x2c018000, 4096, syscall.PROT_READ|syscall.PROT_WRITE, syscall.MAP_SHARED)
	if err != nil {
		return err
	}
	defer syscall.Munmap(bus)
	// Nikon's I2C0 descriptor has clock ID 0x10018. Clock word 1,
	// bit 24 is active low; its CLR/SET aliases only affect this channel.
	clocks, err := syscall.Mmap(int(f.Fd()), 0x04281000, 4096, syscall.PROT_READ|syscall.PROT_WRITE, syscall.MAP_SHARED)
	if err != nil {
		return err
	}
	defer syscall.Munmap(clocks)
	const clockBit = 1 << 24
	if panelLoad(clocks, 0x3c)&clockBit != 0 {
		panelStore(clocks, 0x23c, clockBit)
		defer panelStore(clocks, 0x13c, clockBit)
		if panelLoad(clocks, 0x3c)&clockBit != 0 {
			return fmt.Errorf("I2C0 clock did not enable")
		}
	}
	original := panelLoad(bus, 0)
	if original != 0 || panelLoad(bus, 4)&0x100 != 0 {
		return fmt.Errorf("I2C0 already active ctrl=%#x", original)
	}
	defer func() {
		panelStore(bus, 0, 0x40)
		panelStore(bus, 0x10, 0x2ff)
		panelStore(bus, 0, original)
	}()
	var fw [1]byte
	if err := touchRead(bus, 0xa6, fw[:]); err != nil {
		return panelTransferError{err}
	}
	fmt.Fprintf(os.Stderr, "panel 0x38 firmware register=%02x\n", fw[0])
	last := [5]byte{0xff} // Always publish an initial idle report after restart.
	var lastChange time.Time
	for {
		// 16 ms for a second after the last contact change, 60 ms in
		// silence; the chip keeps scanning on its own.
		if last[0] == 1 {
			time.Sleep(touchActivePeriod)
		} else {
			time.Sleep(touchPause(lastChange, time.Now()))
		}
		var raw [5]byte // number of contacts, first X high/low, Y high/low
		if err := touchRead(bus, 2, raw[:]); err != nil {
			return panelTransferError{err}
		}
		x := uint16(raw[1]&15)<<8 | uint16(raw[2])
		y := uint16(raw[3]&15)<<8 | uint16(raw[4])
		n := raw[0] & 15
		var msg [5]byte
		if n == 1 && raw[1]>>6 != 1 && raw[1]>>6 != 3 && x < uiWidth && y < uiHeight {
			msg[0] = 1
			binary.LittleEndian.PutUint16(msg[1:3], x)
			binary.LittleEndian.PutUint16(msg[3:], y)
		}
		if msg != last {
			if _, err = os.Stdout.Write(msg[:]); err != nil {
				return err
			}
			last = msg
			lastChange = time.Now()
		}
	}
}

func panelTouchEvents(ch chan<- event) {
	for !lcdReady.Load() {
		time.Sleep(time.Second)
	}
	report, err := os.Create("/run/touch.log")
	if err != nil {
		log.Printf("touch log: %v", err)
	}
	var out io.Writer = io.Discard
	if report != nil {
		defer report.Close()
		out = report
	}
	var input panelInput
	delay := 250 * time.Millisecond
	for {
		start := time.Now()
		err := input.run(ch, out)
		ch <- event{path: "panel", gone: true}
		// Do not replay a click if a finger remained on the glass.
		input.disconnect()
		ex, ok := err.(*exec.ExitError)
		if !ok || ex.ExitCode() != panelRetryExit {
			log.Printf("stage=input.touch-exit error=%v", err)
			return
		}
		if time.Since(start) >= 10*time.Second {
			delay = 250 * time.Millisecond
		}
		log.Printf("stage=input.touch-retry delay=%v", delay)
		fmt.Fprintf(out, "transfer failed, retry in %v\n", delay)
		time.Sleep(delay)
		delay = min(30*time.Second, 2*delay)
	}
}

type panelInput struct{ down, untilUp bool }

func (p *panelInput) disconnect() {
	p.untilUp = p.untilUp || p.down
	p.down = false
}

func (p *panelInput) decode(msg [5]byte) *touchPoint {
	if msg[0] == 0 {
		wasDown := p.down
		p.down = false
		p.untilUp = false
		if wasDown {
			return &touchPoint{release: true}
		}
		return nil
	}
	if p.untilUp {
		return nil
	}
	pt := &touchPoint{x: int(binary.LittleEndian.Uint16(msg[1:3])), y: int(binary.LittleEndian.Uint16(msg[3:])), press: !p.down}
	p.down = true
	return pt
}

func (p *panelInput) run(ch chan<- event, report io.Writer) error {
	cmd := exec.Command("/proc/self/exe", "panel-touch")
	cmd.Stderr = report
	pipe, err := cmd.StdoutPipe()
	if err != nil {
		return err
	}
	if err = cmd.Start(); err != nil {
		pipe.Close()
		return err
	}
	var msg [5]byte
	for {
		if _, err = io.ReadFull(pipe, msg[:]); err != nil {
			break
		}
		if pt := p.decode(msg); pt != nil {
			ch <- event{path: "panel", touch: pt}
		}
	}
	return cmd.Wait()
}
