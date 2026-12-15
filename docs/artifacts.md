# The `out/` artifacts: provenance and regeneration

[Русская версия](artifacts.ru.md)

The `out/` directory in the research workspace is a
working dump of ~100 kits and traces; only a curated selection went into this
repository. Below — what exactly, where it came from and how to regenerate it.

## Included in the repository

| Path | Origin | How to regenerate |
|---|---|---|
| [`out/desktop.png`](../out/desktop.png) | a screenshot of the QEMU-stand GUI | run the stand ([`run-qemu.ps1`](../run-qemu.ps1)) |
| [`out/menu-yyuv.png`](../out/menu-yyuv.png) (48 KB) | the LCD reference frame from the camera (LCDREF, Nov 27) | [`nka/build_lcdref.py`](../nka/build_lcdref.py) + a card read |
| `out/logs/lcd-*.log`, `lcd-*.txt` | the r49 LCD diagnostics (byte order, neutral frames, video-layer addresses) + the live replay | a kit with the `lcd`/`lcd diag` USB-console commands |
| [`out/camera-runs/run43-Z50REPORT.TXT`](../out/camera-runs/run43-Z50REPORT.TXT) + [`run43-KERNLOG.TXT`](../out/camera-runs/run43-KERNLOG.TXT) | the last full labelled boot report (Nov 23) | a camera run + `sapp/read_z50_card.py E:\` |
| [`out/camera-runs/r75-boot.log`](../out/camera-runs/r75-boot.log), [`r75-kernel.log`](../out/camera-runs/r75-kernel.log) | the first flow with the LCD scanout, 2 GiB, selftest (Nov 29) | the same |
| `out/camera-runs/r92-wifi-internet.txt` | DNS+HTTP through wlan0 on the camera (Dec 4) | the same |
| `out/camera-runs/r100-hardware-*.txt` | internet, local video, a YouTube transcript on the camera (Dec 5) | the same |
| [`out/camera-runs/r102-usb-install.txt`](../out/camera-runs/r102-usb-install.txt), [`r102-nv16-camera.txt`](../out/camera-runs/r102-nv16-camera.txt) | a USB kit install; the NV16 scan on the camera | the same |
| [`out/camera-runs/verified-lower-map-lcd.txt`](../out/camera-runs/verified-lower-map-lcd.txt), [`verified-lower-black-panel.txt`](../out/camera-runs/verified-lower-black-panel.txt) | verification of the lower LCD/panel register banks (Nov 27) | probes over the USB console |
| `out/camera-runs/h264-*`, `first-*`, `sequence8-*`, `save8-*`, `drain8-*`, [`gevg-baseline-60908bd3.txt`](../out/camera-runs/gevg-baseline-60908bd3.txt) | the H.264 decoder logs from the camera (Dec 6–7): DMA reservation, power and PD1, core cycle, first frame, eight-frame series, scheduler counters; analysis — [h264-decoder-on-camera](h264-decoder-on-camera.md) | a camera run of the [`out/h264-kits/`](../out/h264-kits/) kits (`test_h264_power_usb.py`) |
| [`out/camera-runs/sd-ui-baseline-20261207-024150.txt`](../out/camera-runs/sd-ui-baseline-20261207-024150.txt), [`boot-ui-sd-ed3da380-1796600576808737400.txt`](../out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt) | the camera, 2026-12-07 02:41: the desktop from the card on the kernel with the decoder driver, the direct card read; the second log is the desktop stage marks of the previous r102 init (the same boot as the eight-frame decoder test); analysis — [sd-card-speed](sd-card-speed.md) | the same run (USB console) |
| [`out/camera-runs/h264-clock-baseline.txt`](../out/camera-runs/h264-clock-baseline.txt), [`h264-boot-reservation-kmsg.txt`](../out/camera-runs/h264-boot-reservation-kmsg.txt) | the clock-words baseline before the decoder is powered; the reservation kmsg dump is empty — it was never taken. Publication note: the card root listing (456 lines of file names) that clock-baseline originally contained was removed before publishing — the log is shorter than the original | the same |
| [`out/h264-kits/`](../out/h264-kits/) | nine stages of the test decoder driver (`-memory-probe`, `-platform-probe`, `-pd1`, `-core`, `-first-frame`, `-first-picture`, `-sequence8`, `-save8`, `-drain8`): text metadata only — `board.dts`, `manifest.json`, `usb-install.json`, `qemu-pool-test.log` (where present) | [`tools/kernel/build_h264_memory_probe.py`](../tools/kernel/build_h264_memory_probe.py) (the stage kernel) |
| [`out/kit-r102/`](../out/kit-r102/) | a curated copy of the **text metadata** of the `linux-r102-early-desktop` kit (Dec 5): the manifests, `prepare-card.ps1`, `release/{kernel.config, board.dts, manifest.json}`. The binary kit files (ZIMAGE, Z50.DTB, INITRD.GZ, etc.) are not in the git tree — they are published as a GitHub Release: [release/README.md](../release/README.md) | [`build-kernel.sh`](../build-kernel.sh) + `build_lcd_release.py --ddr2g --kernel-dir …` (the full kit adds INITRD.GZ, DESK93.SFS, YT101.ZIP, M22A9C5A.* and SAPP.BIN/LNXSTG.BIN from `z50-sapp`) |
| [`out/kit-r103-ui/`](../out/kit-r103-ui/) | the text metadata of the `linux-r103-ui` kit (kit-7, 2026-12-07 02:37): `manifest.json`, `prepare-card.ps1`, [`release/`](../release/) (kernel.config, board.dts, manifest.json, measurements.json, patches); in the two manifests, user-profile paths are replaced by `%USERPROFILE%`; no binaries in the tree; analysis — [ui-kit-r103](ui-kit-r103.md) | `build_linux2.py --kit-name linux-r103-ui` |
| [`out/ui-bench/`](../out/ui-bench/) (`r102-1`, `r102-2`, `r103-1`, `r103-2`, `card-1`) | the QEMU-stand runs of series 2 (r103 — build kit-5): `result.json`, `serial.log` and the `series2-summary.txt` summary; screenshots in `r103-1` and `2-settings-open.png` in `r102-1`; emulator (TCG) numbers, not camera numbers; analysis — [ui-kit-r103](ui-kit-r103.md) | the [`tools/ui-bench/`](../tools/ui-bench/) stand (`ui_bench.py`) |
| `out/h264-stock-trace/*.NKA` | the codec NKA tracer (SNAKE.NKA = a build of [`nka/h264_trace.c`](../nka/h264_trace.c), prior-card-app.NKA = a stock card application) | [`nka/build.py`](../nka/build.py) |
| `out/h264-stock-trace/stock-run07/{HC06TEST.JSON, report.json}`, [`stock-run10/report.json`](../out/h264-stock-trace/stock-run10/report.json) | the stock playback tracer reports HC06/HC09: run10 — 187 measurements over 24.54 s, stock decoder settings (13 banks, two work areas, the patch table); the sample-probe reference — [`HC06TEST.JSON`](../out/h264-stock-trace/stock-run07/HC06TEST.JSON); analysis — [h264-decoder-on-camera](h264-decoder-on-camera.md) | [`nka/h264_trace.c`](../nka/h264_trace.c) on the stock firmware |

## Deliberately not included (volume/duplication)

- `out/zImage`, `out/initramfs.cpio.gz` — the build products of the QEMU stand
  and the early kits; regenerated by `pack.py` / `pack_qemu.py`, not kept in
  the tree;
- `out/linux-r1…r102/` — all the intermediate kits (only r102 was taken, as an
  example and the "latest image");
- `out/initramfs.prev.cpio.gz`, `initramfs.r7/r13.cpio.gz`, `z50-gui*`,
  `zImage.prev` — old builds;
- `out/stock-*-trace*` (~25 directories) — the stock BT/Wi-Fi/power/touch
  traces: large binary dumps; the capture methods are in `nka/`, the decoders
  are in the repository root (`btup_decode.py` etc.);
- `out/USB-R40-RESEARCH.zip` (5.7 MB), `out/debug-s70l/`,
  `out/input-capture-r1/`, `out/lcdref/` (except the photo),
  `out/sd-ddr-probe-v1/`, `out/release-sapp2-*` — adjacent research belonging
  to sibling repositories;
- `out/builds/<hash>/` — old initramfs builds;
- the r102 kit's `DESK93.SFS`, `INITRD.GZ`, `M22A9C5A.*`, `YT101.ZIP` —
  320 MB, regenerated by the `desktop/` scripts and `build_lcd_release.py`;
  the ready kit is published as a GitHub Release
  ([release/README.md](../release/README.md)).
- the r103-ui kit binaries (`INITRD.GZ`, `MEDIA93.SFS`, `ZIMAGE`, …) — built but not kept
  in the tree and not published as a release yet
  ([release/README.md](../release/README.md)).

## `usbtrace/` (three generations of USB tracers)

A curated selection: the READMEs of all three generations (RU), the current
USBTRACE3/4 states, the builders and readers of the 4th generation. These are
tools for reverse-engineering the **stock** USB stack (stand probes + camera
runs); the results (the understanding of the DWC3 gadget, the r40–r48 fixes)
went into the kernel and `debugshell_linux.go`. The full dumps are in the
workspace (`usbtrace/camera-runs`, `usbtrace/runs`).

## Other provenance

- `BCM4345C0.hcd` (the Bluetooth chip patch RAM) — extracted by
  `extract_bt_patch.py` from the stock image; not part of the tree, the
  licensing status is unclear — [firmware/README.md](../firmware/README.md).
- `font.bin` and `lcd_reference.bin` (182 KB / 1 MB) — the LCD reference frame
  and the panel font captured by the NKA application `nka/lcdref.c` from the
  stock firmware; not included in the repository (large binary dumps), although
  the Go code embeds them via `//go:embed` (`ui.go`,
  `lcd_diagnostic_linux.go`) — `go build` fails without them (see "Quick start"
  in the README). The living reference is `out/menu-yyuv.png`.
- `lcd_rgb565_live.txt`, `lcd_sequence.txt`, `z30-arm-cluster.txt` — working
  notes/generator products, included as part of the build tree.

## Provenance

workspace: [`линукс/out`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out) — the original artifacts directory (~100 kits `linux-r1…r102`, stock traces, USB research); the curated selection was copied into the repository `out/` (2026-11-20 — 2026-12-07)
workspace: [`линукс/out`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out) — the h264-linux-* decoder kits, the stock playback trace, the camera logs of 2026-12-06 — 2026-12-07
tmp: C:\tmp\z50-linux2-work\LC — the linux-r103-ui kit (build kit-7) and the QEMU-stand runs of series 2 (2026-12-07)
