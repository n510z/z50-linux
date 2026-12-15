package main

import (
	"os"
	"syscall"
	"testing"
	"time"
)

// Run in the kit's ARM test process, never PID 1. Use the same IPC and a
// temporary regular file. Never touch SPI or a mounted camera volume.
func TestPower26IPC(t *testing.T) {
	if os.Getpid() == 1 || isZ50() {
		t.Skip("test guest only")
	}
	dir := t.TempDir()
	f, err := os.CreateTemp(dir, "journal")
	if err != nil {
		t.Fatal(err)
	}
	j := bootJournal{file: f}
	if _, err = j.Write([]byte("card")); err != nil {
		t.Fatal(err)
	}
	if err = j.endCard(); err != nil {
		t.Fatal(err)
	}
	j.Write([]byte("memory"))
	b, err := os.ReadFile(f.Name())
	if err != nil || string(b) != "card" || j.pending.String() != "memory" {
		t.Fatal(err, string(b))
	}
	if err = syncVolume(dir); err != nil {
		t.Fatal(err)
	}
	pair, err := syscall.Socketpair(syscall.AF_UNIX, syscall.SOCK_SEQPACKET|syscall.SOCK_CLOEXEC, 0)
	if err != nil {
		t.Fatal(err)
	}
	parent := os.NewFile(uintptr(pair[0]), "test-parent")
	child := os.NewFile(uintptr(pair[1]), "test-child")
	defer child.Close()
	old := powerScreen.Load()
	defer powerScreen.Store(old)
	go powerSupervisor(parent)
	result := make(chan bool, 1)
	go func() {
		var b [1]byte
		_, w := child.Write([]byte{'S'})
		n, r := child.Read(b[:])
		result <- w == nil && r == nil && n == 1 && b[0] == '!'
	}()
	select {
	case denied := <-result:
		if !denied {
			t.Fatal("accepted non-PID1 supervisor")
		}
	case <-time.After(5 * time.Second):
		t.Fatal("power handshake timeout")
	}
}
