package main

import (
	"bytes"
	"fmt"
	"log"
	"net"
	"os"
	"os/exec"
	"sync"
	"time"
)

// The helper is part of init. No commands, filenames or addresses from clients.
var speaker32 struct {
	sync.Mutex
	stopping bool
	done     chan struct{}
}

func drainSpeaker32() error {
	speaker32.Lock()
	speaker32.stopping = true
	done := speaker32.done
	speaker32.Unlock()
	if done == nil {
		return nil
	}
	select {
	case <-done:
		return nil
	case <-time.After(3 * time.Second):
		return fmt.Errorf("speaker still restoring")
	}
}

func serveSpeaker31() {
	if len(speakerImage31) == 0 || !isZ50() {
		return
	}
	if _, err := os.Lstat("/run/z50-log/PCM31.OFF"); !os.IsNotExist(err) {
		log.Printf("stage=speaker32.disabled")
		return
	}
	if err := servePCM32(); err != nil {
		log.Printf("stage=speaker32.failed error=%v", err)
	}
}

func servePCM32() error {
	if err := createVolume33(); err != nil && !os.IsExist(err) {
		log.Printf("stage=volume33.failed error=%v", err)
	}
	const binary = "/run/z50-speaker31"
	f, err := os.OpenFile(binary, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0700)
	if err != nil {
		return err
	}
	defer os.Remove(binary)
	n, werr := f.Write(speakerImage31)
	if f.Close() != nil || werr != nil || n != len(speakerImage31) {
		return fmt.Errorf("speaker image write")
	}
	const path = xRoot + "/run/z50-control/pcm31"
	ln, err := net.ListenUnix("unixpacket", &net.UnixAddr{Name: path, Net: "unixpacket"})
	if err != nil {
		return err
	}
	defer ln.Close()
	if err = os.Chown(path, 0, 1000); err != nil {
		return err
	}
	if err = os.Chmod(path, 0660); err != nil {
		return err
	}
	log.Print("stage=speaker32.ready")
	// Leave the next client in the kernel backlog during reset/restore.
	// The sender is nonblocking. Only one process can own SIO6 and IF0.
	for {
		c, err := ln.AcceptUnix()
		if err != nil {
			return err
		}
		fd, err := c.File()
		c.Close()
		if err != nil {
			continue
		}
		speaker32.Lock()
		if speaker32.stopping {
			speaker32.Unlock()
			fd.Close()
			return nil
		}
		done := make(chan struct{})
		speaker32.done = done
		speaker32.Unlock()
		cmd := exec.Command(binary)
		cmd.Stdin = fd
		var out bytes.Buffer
		cmd.Stdout = &out
		err = cmd.Run()
		fd.Close()
		close(done)
		log.Printf("stage=speaker32 exit=%v stats=%q", err, out.String())
		// A timing rejection (11) is recoverable only after verified cleanup.
		// Keep listening for the next session without retrying an unsafe state.
		if err != nil && (cmd.ProcessState == nil || (cmd.ProcessState.ExitCode() != 10 && cmd.ProcessState.ExitCode() != 11)) {
			return err
		}
	}
}
