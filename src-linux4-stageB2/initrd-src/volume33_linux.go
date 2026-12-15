package main

import (
	"os"
	"syscall"
)

// Session-only, in the root-owned control directory. The desktop group can
// change the value in place, but cannot replace the file or its parent.
const volumePath33 = xRoot + "/run/z50-control/volume33"

func createVolume33() error {
	f, err := os.OpenFile(volumePath33, os.O_CREATE|os.O_EXCL|os.O_WRONLY|syscall.O_NOFOLLOW, 0600)
	if err != nil {
		return err
	}
	defer f.Close()
	if _, err = f.Write([]byte{20}); err != nil {
		return err
	}
	if err = f.Chown(0, 1000); err != nil {
		return err
	}
	return f.Chmod(0660)
}

func changeVolume33(step int) (byte, error) {
	f, err := os.OpenFile(volumePath33, os.O_RDWR|syscall.O_NOFOLLOW|syscall.O_NONBLOCK, 0)
	if err != nil {
		return 0, err
	}
	defer f.Close()
	var data [1]byte
	if _, err = f.ReadAt(data[:], 0); err != nil {
		return 0, err
	}
	data[0] = level33(data[0], step)
	_, err = f.WriteAt(data[:], 0)
	return data[0], err
}
