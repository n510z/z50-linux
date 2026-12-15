# tools/sapp-sessions — build and run scripts of the Linux r5–r48 SAPP boots

[Русская версия](README.ru.md)

The scripts of the series of camera runs of Linux r5–r48 (2026-11-20 — 2026-11-29) in which the
kernel was booted on the camera from an SD card through the SAPP path of the boot ROM: kit
builders, LNXSTG loader patchers, per-run regression tests of power and clocking, run scripts and
card reading utilities. The outcome of each run is in the [`out/camera-runs/`](../../out/camera-runs/) journals of this
repository and in [docs/boot-on-camera.md](../../docs/boot-on-camera.md); the boot chain is
described there too, the kit build in [docs/build.md](../../docs/build.md). The r40–r48 series
(the "stocknopd" investigation of the DWC3 power and clock domains before the USB comes up) is
related to the [tools/usb-code43-research/](../usb-code43-research/README.md) folder, and the
latest kits (r75+, SMP, LCD, Wi-Fi) are described in [docs/status.md](../../docs/status.md).

## Where the former duplicates went

The folder used to hold exact copies of the same files in several places; the cleanup of
2026-12-06 left every file in a single instance. The loose copies `test_r30…r39*.py` at the root
of the folder were removed — the originals live in [`session-2026-11-22/`](session-2026-11-22/). [`work-share/`](work-share/) lost 24
files that were byte-identical to the dated session folders or to [`tools/kernel/`](../kernel/): `apply.py`,
`build.sh`, `post.sh`, `rebuild.sh` (now [`tools/kernel/buildvm/`](../kernel/buildvm/) and
[`tools/kernel/apply_z50_stage_led.py`](../kernel/apply_z50_stage_led.py)), `r40.sh`…`r48.sh`, `test_r40_addr.c`, `test_r41_rampd6.c`,
`test_r42_cable.c`, `test_r43_rewrite.c`, `test_r44_matrix.c`, `test_usbclk4_buffer.c`,
`dwc3-z50-r43.py`, `dwc3-z50-r46.py`, `dwc3-z50-r48.py`, `usb-z50-r47.py`, `z50-stages.c` — all
of them now live in `session-2026-11-2x-rNN/`. Besides that: `build_usbclk.py` stays only in
[`session-2026-11-22/`](session-2026-11-22/), `dwc3-z50-r43.py` only in [`session-2026-11-23-r43/`](session-2026-11-23-r43/); the leftover copy
`test_r37_stockprobe.retired.py` was removed; `scan_clkrst.py` lives in
[`tools/usb-code43-research/fix-2026-11-21/clkmap/`](../usb-code43-research/fix-2026-11-21/clkmap/); the `linux-z50-stage.h` copy from [`work-k/`](work-k/)
was removed (the original is [`tools/kernel/src/include/linux/z50-stage.h`](../kernel/src/include/linux/z50-stage.h)). The full contents of
the folder are in [FILES.tsv](FILES.tsv).

## Contents

227 files; the groups below are by sub-folder, the full list is in [FILES.tsv](FILES.tsv).

| Group | Files | What it is |
|---|---|---|
| root | 14 | Common runners and tests: [`run_kernel_unicorn.py`](run_kernel_unicorn.py) (the real `zImage`+DTB+initramfs in Unicorn), [`test_sapp_linux.py`](test_sapp_linux.py), [`test_ddr_windows.py`](test_ddr_windows.py), the per-run tests [`test_r27_powerup.py`](test_r27_powerup.py), [`test_r28_domain.py`](test_r28_domain.py), [`test_r40_stocknopd.py`](test_r40_stocknopd.py)…[`test_r48_stocknopd.py`](test_r48_stocknopd.py) |
| [`session-2026-11-22/`](session-2026-11-22/) | 44 | The r27–r39 series: kit builders [`make_r27.py`](session-2026-11-22/make_r27.py)…[`make_r39.py`](session-2026-11-22/make_r39.py), patchers [`patch_r27_loader.py`](session-2026-11-22/patch_r27_loader.py)…[`patch_r39.py`](session-2026-11-22/patch_r39.py), tests [`test_r27_powerup.py`](test_r27_powerup.py)…[`test_r39_stocknopd.py`](session-2026-11-22/test_r39_stocknopd.py), the USB clock `usbclk.c` + [`build_usbclk.py`](session-2026-11-22/build_usbclk.py) |
| [`session-2026-11-22-r40/`](session-2026-11-22-r40/), `-r41/` | 5 + 5 | The r40, r41 runs: `rNN.sh`, `edit_rNN.py`, `gen_test_rNN.py`, [`fix_bundle_dtb.py`](session-2026-11-22-r41/fix_bundle_dtb.py), C tests ([`test_r40_addr.c`](session-2026-11-22-r40/test_r40_addr.c), [`test_r41_rampd6.c`](session-2026-11-22-r41/test_r41_rampd6.c)), `usbclk.c`, [`test_usbclk4.py`](session-2026-11-22-r40/test_usbclk4.py) |
| [`session-2026-11-23-r42/`](session-2026-11-23-r42/)…`-r48/` | 5, 6, 4, 3, 5, 3, 3 | The r42–r48 runs: `rNN.sh`, `edit_rNN.py`, `gen_test_rNN.py`, `fix_bundle_dtb_rNN.py`, C-code tests ([`test_r42_cable.c`](session-2026-11-23-r42/test_r42_cable.c), [`test_r43_rewrite.c`](session-2026-11-23-r43/test_r43_rewrite.c)), [`z50-stages.c`](../../z50-stages.c), `dwc3-z50-rNN.py`, [`usb-z50-r47.py`](session-2026-11-23-r47/usb-z50-r47.py) |
| [`work-k/`](work-k/) | 101 | The master folder of the kernel edits: [`edit_r5.py`](work-k/edit_r5.py)…`edit_r48.py`, the builders [`apply.py`](work-k/apply.py), [`dt.py`](work-k/dt.py), [`bsl.py`](work-k/bsl.py), [`build_sapp_linux.py`](work-k/build_sapp_linux.py), the EG/loader emulation (`emu_eg*.py`, [`emu_loader.py`](work-k/emu_loader.py)), kit builds [`kit9.sh`](work-k/kit9.sh)…[`kit26.sh`](work-k/kit26.sh), card utilities ([`read_z50_card.py`](work-k/read_z50_card.py), [`prepare-card.ps1`](work-k/prepare-card.ps1), [`format-card-fat32.ps1`](work-k/format-card-fat32.ps1)), Milbeaut sources ([`clk-milbeaut.c`](work-k/clk-milbeaut.c), [`timer-milbeaut.c`](work-k/timer-milbeaut.c), [`milbeaut-xdmac.c`](work-k/milbeaut-xdmac.c), [`platsmp.c`](work-k/platsmp.c)), copies of [`z50-stages.c`](../../z50-stages.c), [`z50-stage.h`](work-k/z50-stage.h), [`debugshell_linux.go`](../../debugshell_linux.go), the console [`z50_console.py`](work-k/z50_console.py) |
| [`work-share/`](work-share/) | 29 | Run scripts of the runs without a session folder of their own: [`r5.sh`](work-share/r5.sh)…[`r26.sh`](work-share/r26.sh), [`r29.sh`](work-share/r29.sh), [`r76.sh`](work-share/r76.sh); helpers [`dwc3-z50.py`](work-share/dwc3-z50.py), [`peek.sh`](work-share/peek.sh), [`release.py`](../../release.py), [`r29_mmio_test.c`](work-share/r29_mmio_test.c) |

## How to run

- Dependencies (the imports column of `FILES.tsv`): `unicorn` (27 scripts), `capstone` (4),
  `serial` (pyserial, 1). Modules of the research workspace that are not part of the repository:
  `build_sapp_linux` (37 imports; the builder from the
  [z50-sapp](https://github.com/n510z/z50-sapp/blob/main/tools/README.md) repository), `z50_service`, `klog_v2`,
  `sapp_pio_log`, `build_sapp_filelog`, `build_nka`, `z50_ptp`, `video_profiles_lab`,
  `build_z50`, `build_usb_debug_s69`, `test_apps_s140` and others.
- **Hard-coded workstation paths:** 106 of the 227 files (the USERPATH mark in `FILES.tsv`)
  carry hard-coded paths of the research machine — edit the paths at the top of a script before
  running it. Most of them are in [`work-k/`](work-k/) (63) and [`session-2026-11-22/`](session-2026-11-22/) (31); [`work-share/`](work-share/)
  and [`session-2026-11-22-r40/`](session-2026-11-22-r40/) are clean.
- 29 scripts mention a firmware image or module file (FWREF = 29 in `FILES.tsv`); the images
  themselves are not in the tree — the ready kits are published in the GitHub Release.

## Status

Historical research scripts: they are kept as the record of how each r5–r48 run was built and
verified (including the failed r27–r39 power/clocking variants and the successful r40–r48
"stocknopd" series). The folder is not maintained; the current r9x and r102 kits are built by the
scripts of the repository root ([docs/build.md](../../docs/build.md)).

## License and rights

Some own files of the folder carry an SPDX header (`GPL-3.0-or-later` in [`work-k/z50_linux_dump.py`](work-k/z50_linux_dump.py),
[`work-k/z50_usb_dump2.py`](work-k/z50_usb_dump2.py), [`work-k/build_usb_debug_s70l.py`](work-k/build_usb_debug_s70l.py), [`session-2026-11-22/usbclk.c`](session-2026-11-22/usbclk.c),
[`session-2026-11-22-r40/usbclk.c`](session-2026-11-22-r40/usbclk.c); `GPL-2.0` in
`z50-stages.c`, `z50-stage.h`, `asm-z50-stage.h` — see the first lines of the files); the other own
scripts and sources carry no license header; they are covered by the repository license — GNU GPL
v3.0 or later (the [LICENSE](../../LICENSE) file in the repository root). The Milbeaut files
(`clk-milbeaut.c`, `platsmp.c` etc.) are fragments of the Linux kernel and keep GPL-2.0.

## Provenance

workspace: [`линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102) — the build and run scripts of the r5–r48 kits (the work-k, work-share and session-2026-11-* folders), 2026-11-20 — 2026-11-29
