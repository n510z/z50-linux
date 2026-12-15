// Verify known LZ4 blocks on the test card before exposing an experimental
// UHS mount to the journal, loop devices, or the desktop.
package main

import (
	"bytes"
	"crypto/sha256"
	"fmt"
	"io"
	"os"
	"syscall"
)

func sampleSDLayer(path string, index []byte) error {
	const block = 1 << 20
	f, err := os.Open(path)
	if err != nil {
		return err
	}
	defer f.Close()
	s, err := f.Stat()
	if err != nil {
		return err
	}
	n := len(index) / sha256.Size
	if n < 2 || len(index)%sha256.Size != 0 || s.Size() <= int64(n-1)*block || s.Size() > int64(n)*block {
		return fmt.Errorf("unexpected SD layer size")
	}
	buf := make([]byte, block)
	for _, i := range []int{0, n / 2, n - 1} {
		size := min(int64(block), s.Size()-int64(i)*block)
		b := buf[:size]
		if _, err = io.ReadFull(io.NewSectionReader(f, int64(i)*block, size), b); err != nil {
			return err
		}
		h := sha256.Sum256(b)
		if !bytes.Equal(h[:], index[i*32:i*32+32]) {
			return fmt.Errorf("SD hash %s block %d", path, i)
		}
	}
	return nil
}
func testSDCard(dev, fs string) error {
	const m = "/run/uhs-check"
	if err := os.MkdirAll(m, 0700); err != nil {
		return err
	}
	if err := syscall.Mount(dev, m, fs, syscall.MS_RDONLY|syscall.MS_NODEV|syscall.MS_NOSUID|syscall.MS_NOEXEC, ""); err != nil {
		return err
	}
	for _, p := range [][2]string{{"DESK3D.SFS", "image"}, {"MEDIA3D.SFS", "media"}} {
		index, err := os.ReadFile("/etc/z50-desktop/" + p[1] + ".blocks")
		if err == nil {
			err = sampleSDLayer(m+"/"+p[0], index)
		}
		if err != nil {
			syscall.Unmount(m, 0)
			return err
		}
	}
	return syscall.Unmount(m, 0)
}
