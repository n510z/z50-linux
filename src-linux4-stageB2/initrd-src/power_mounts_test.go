package main

import "testing"

func TestPower26Card(t *testing.T) {
	const start = "/dev/mmcblk0p1 /run/z50-log exfat rw,nosuid,nodev,noexec,relatime 0 0\n"
	const home = "/dev/loop2 /run/z50-x/root/home/desktop ext4 rw,sync,nosuid,nodev,noexec,noatime 0 0\n"
	const bt = "/dev/loop3 /run/z50-x/root/var/lib/z50-private/bluetooth ext4 rw,sync,nosuid,nodev 0 0\n"
	const finish = "/dev/mmcblk0p1 /run/z50-log exfat ro,nosuid,nodev,noexec,relatime,errors=remount-ro 0 0\n"
	m, e := offMounts(start + home + bt)
	if e != nil || len(m) != 3 || m[powerCard].readonly() || m[btVolume].device != "/dev/loop3" || m[homeVolume].device != "/dev/loop2" {
		t.Fatal(e, m)
	}
	for _, s := range []string{"", home, start + finish, start + "bad " + homeVolume + " tmpfs ro 0 0\n", "/dev/sda /run/z50-log exfat rw 0 0\n"} {
		if _, e := offMounts(s); e == nil {
			t.Fatal("unsafe", s)
		}
	}
	m, e = offMounts(finish)
	if e != nil || len(m) != 1 || !m[powerCard].readonly() {
		t.Fatal(e, m)
	}
	if (offMount{options: "rw,errors=remount-ro"}).readonly() {
		t.Fatal("false ro")
	}
}
