package main

import (
	"os"
	"os/exec"
	"testing"
)

func TestWiFiPackage(t *testing.T) {
	if os.Getenv("TEST_WIFI_PACKAGE") != "1" {
		t.Skip("isolated ARM initramfs only")
	}
	const path = "/run/z50-log/WIFI4V.BIN"
	if _, err := os.Stat("/usr/sbin/iw"); !os.IsNotExist(err) {
		t.Fatal("iw must be deferred")
	}
	if prepareWiFiTools() == nil {
		t.Fatal("accepted missing package")
	}
	if err := os.Rename(path+".test", path); err != nil {
		t.Fatal(err)
	}
	f, err := os.OpenFile(path, os.O_RDWR, 0)
	if err != nil {
		t.Fatal(err)
	}
	var one [1]byte
	if _, err = f.ReadAt(one[:], 200); err != nil {
		t.Fatal(err)
	}
	if _, err = f.WriteAt([]byte{one[0] ^ 1}, 200); err != nil {
		t.Fatal(err)
	}
	if prepareWiFiTools() == nil {
		t.Fatal("accepted corruption")
	}
	if _, err = f.WriteAt(one[:], 200); err != nil {
		t.Fatal(err)
	}
	f.Close()
	if err := prepareWiFiTools(); err != nil {
		t.Fatal(err)
	}
	for _, args := range [][]string{{"/usr/sbin/iw", "--version"}, {"/sbin/wpa_cli", "-v"}, {"/sbin/wpa_supplicant", "-v"}} {
		out, e := exec.Command(args[0], args[1:]...).CombinedOutput()
		if e != nil {
			t.Fatalf("%v: %s %v", args, out, e)
		}
		t.Log(string(out))
	}
	t.Log("WIFI-PACKAGE-PASS")
}
