package main

import (
	"fmt"
	"strings"
)

const powerCard = "/run/z50-log"
const homeVolume = "/run/z50-x/root/home/desktop"
const btVolume = "/run/z50-x/root/var/lib/z50-private/bluetooth"

type offMount struct{ device, kind, options string }

func offMounts(data string) (map[string]offMount, error) {
	m := make(map[string]offMount)
	for _, line := range strings.Split(data, "\n") {
		cols := strings.Fields(line)
		if len(cols) < 4 {
			continue
		}
		switch cols[1] {
		case powerCard, homeVolume, btVolume:
			if _, exists := m[cols[1]]; exists {
				return nil, fmt.Errorf("stacked %s", cols[1])
			}
			vol := offMount{cols[0], cols[2], cols[3]}
			if cols[1] == powerCard {
				if (vol.device != "/dev/mmcblk0p1" && vol.device != "/dev/mmcblk0") || (vol.kind != "exfat" && vol.kind != "vfat") {
					return nil, fmt.Errorf("unexpected card %s %s", vol.device, vol.kind)
				}
			} else if !strings.HasPrefix(vol.device, "/dev/loop") || vol.kind != "ext4" {
				return nil, fmt.Errorf("unexpected store %s %s", vol.device, vol.kind)
			}
			m[cols[1]] = vol
		}
	}
	if _, ok := m[powerCard]; !ok {
		return nil, fmt.Errorf("missing SD mount")
	}
	return m, nil
}
func (m offMount) readonly() bool { return strings.Contains(","+m.options+",", ",ro,") }
