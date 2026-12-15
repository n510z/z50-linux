package main

import (
	"log"
	"os"
	"strconv"
	"strings"
	"syscall"
	"time"
)

// reapOrphans collects zombies reparented to PID 1. Every exec.Cmd in the
// tree is waited on, so the only zombies under init are orphans. A pid is
// reaped only after it stayed a zombie across two scans, so a child one of
// our own Waits is about to collect (a zombie for microseconds) is never
// touched.
func reapOrphans() {
	prev := map[int]bool{}
	for {
		time.Sleep(10 * time.Second)
		cur := map[int]bool{}
		entries, _ := os.ReadDir("/proc")
		for _, e := range entries {
			pid, err := strconv.Atoi(e.Name())
			if err != nil || pid == 1 {
				continue
			}
			b, err := os.ReadFile("/proc/" + e.Name() + "/stat")
			if err != nil {
				continue
			}
			fields := strings.Fields(string(b)[strings.LastIndexByte(string(b), ')')+2:])
			if len(fields) < 2 || fields[0] != "Z" || fields[1] != "1" {
				continue
			}
			cur[pid] = true
		}
		for pid := range cur {
			if !prev[pid] {
				continue
			}
			var status syscall.WaitStatus
			if wpid, err := syscall.Wait4(pid, &status, syscall.WNOHANG, nil); err == nil && wpid == pid {
				log.Printf("stage=reap pid=%d status=%d", pid, status.ExitStatus())
			}
		}
		prev = cur
	}
}
