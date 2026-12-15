# tools/kernel — H.264 decoder probes and the kernel LED stage

[Русская версия](README.ru.md)

Research scripts and sources for bring-up of the Linux 6.1.176 kernel for the Z50. The first
direction is the hardware H.264 decoder (the C2.60 block). It started with the r99–r102 probes —
checking that the Linux DMA allocator reserves the decoder memory correctly, comparing the
compiled decoder operations against the C2.60 firmware code on simulated MMIO, generating one
baseline IDR frame for comparison with a decoder dump — and grew into the full bring-up driver
`z50-h264` (compatible `nikon,z50-h264`) in `z50_h264_platform.c` (24,061 B): the DMA reservation
check, the power → clocks → PD1 → reset sequence, the patch table upload (read from the stock
firmware data and not published), the session, the per-frame handshake by polling with
`usleep_range(50, 100)` (no interrupt handler yet) and the sysfs tests. On the camera the driver
decoded eight 3840×2160 frames; the current state, the results and the reproduction are in
[h264-decoder-on-camera.md](../../docs/h264-decoder-on-camera.md), the kernel build with the
driver — in [`../h264-build/`](../h264-build/) ([README.md](../h264-build/README.md)). The work continues with the
decoder kits `h264-linux-memory-probe` … `h264-linux-drain8` (the metadata under
[`out/h264-kits/`](../../out/h264-kits/)). The second direction is the stage labels: `apply_z50_stage_led.py` and
`z50-stage-led.patch` add LED stage marks of the boot (blinking the LED with the MMU and caches
off) on top of the repository-root `kernel-stages.patch`. Separately, the submission interface of
the two GEVG command channels lives here (`z50_gevg_submit.*`). The probes are built in a
dedicated build VM — [`buildvm/`](buildvm/).

## Files

| File | Purpose |
|---|---|
| [`z50_h264_regs.c`](z50_h264_regs.c) / [`z50_h264_regs.h`](z50_h264_regs.h) | Register interface of the C2.60 H.264 decoder (from firmware decompilation); one source builds both in the kernel and in the Unicorn test |
| [`z50_h264_platform.c`](z50_h264_platform.c) | The full bring-up driver `z50-h264` (compatible `nikon,z50-h264`): DMA reservation, power/clocks/PD1/reset, the patch table, the session, the per-frame polling handshake, the sysfs tests |
| [`z50_gevg_submit.c`](z50_gevg_submit.c) / [`z50_gevg_submit.h`](z50_gevg_submit.h) | Internal submission interface of the Z50's two GEVG command channels |
| [`build_h264_memory_probe.py`](build_h264_memory_probe.py) | Builds the SD boot files on the r102 base: the `reserved-memory` pool and the decoder node in the DT, optionally a new kernel (`--linux-image`) |
| [`h264_memory_check.py`](h264_memory_check.py) | Verifies the reservation on the running camera without touching MMIO |
| [`h264_reference.py`](h264_reference.py) | Generates one baseline IDR frame and checks the visible bytes of a Z50 decoder dump |
| [`test_h264_pool_arm.py`](test_h264_pool_arm.py) | Boots the decoder kernel on QEMU `virt` and exercises its Linux DMA allocator; the verdicts `Z50_POOL_PASS`, `Z50_FRAME_STAGING_PASS`, `Z50_SEQUENCE_IDLE_PASS` |
| [`test_h264_power_usb.py`](test_h264_power_usb.py) | A camera run over the USB console: a PD1 cycle, the full core cycle, the first frame and the eight-frame series with check-pixel and timing verification |
| [`test_h264_sequence.py`](test_h264_sequence.py) | Checks the series verifier against frames software-decoded (PyAV) from the reference clip |
| [`test_z50_h264_regs.py`](test_z50_h264_regs.py) | Compares the compiled decoder operations with the C2.60 code on simulated MMIO |
| [`apply_z50_stage_led.py`](apply_z50_stage_led.py) | Applies the LED stage marks to a Linux 6.1.176 tree that already has [`kernel-stages.patch`](../../kernel-stages.patch) |
| [`z50-stage-led.patch`](z50-stage-led.patch) | The LED patch for the "staged" tree: 11 files, 854 lines (see below) |
| [`src/include/linux/z50-stage.h`](src/include/linux/z50-stage.h) | Stage interface header for the kernel tree ([`include/linux/`](src/include/linux/)) |
| [`buildvm/`](buildvm/) | The build VM: [`vm.py`](buildvm/vm.py) — controller for an Alpine x86_64 VM (QEMU serial over TCP); [`build.sh`](buildvm/build.sh), [`rebuild.sh`](buildvm/rebuild.sh), [`post.sh`](buildvm/post.sh); [`h264-probe.sh`](buildvm/h264-probe.sh) — build on a scratch overlay of the VM that produced the r99/r102 kernel |

The full list with sizes, dates and the first comment is in [FILES.tsv](FILES.tsv).

## The two variants of z50-stage-led.patch

The repository root holds `z50-stage-led.patch` (16 files, ≈3000 lines); `tools/kernel/` carries
its own variant (11 files, 854 lines). Both add the same LED stage mechanism
(`CONFIG_Z50_STAGE_LED`, `z50_mark_phys`), but they were made for different base trees: the root
variant is the complete one, for a clean tree (besides the stages it includes the DWC3
`core.c`/`ep0.c`/`gadget.c`, `f_acm.c` and `arm_arch_timer.c` changes); the `tools/kernel/`
variant is the LED stage marks only, for a tree that already carries `kernel-stages.patch` (that
is the patch `apply_z50_stage_led.py` applies). The hunks of the shared files do not match, so
neither variant is a subset or an older version of the other; both are kept.

## How to run

- Dependencies (the imports column of `FILES.tsv`): `unicorn`, `numpy`, `av` (PyAV). The module
  `bt_console` lives in the root of this repository; the modules `build_sapp_linux` (the
  [z50-sapp](https://github.com/n510z/z50-sapp/blob/main/tools/README.md) repository), `build_nka` (the z50-apps-menu
  repository) and `pack` (this repository's root) are dependencies of the research workspace;
  they are not part of the repository as importable modules.
- The scripts of this folder carry no hard-coded workstation paths (USERPATH = 0 in `FILES.tsv`),
  so no path editing is needed before a run.
- Two scripts mention stock firmware files (FWREF = 1): `build_h264_memory_probe.py` and
  `test_h264_power_usb.py`. The images themselves are not in the tree; the decoder patch table is
  read from the stock firmware data and is not published; the ready kit is published in the
  GitHub Release.

## Status

The early probes (the decoder DMA reservation in r99–r102, the LED stage marks) are kept as the
record of how each result was obtained. The decoder files (`z50_h264_*`, `test_h264_*`,
`build_h264_*`) are actively maintained: the state of the work and the camera-run results are in
[h264-decoder-on-camera.md](../../docs/h264-decoder-on-camera.md), the journals are in
[`out/camera-runs/`](../../out/camera-runs/); the r99–r102 results are in [docs/status.md](../../docs/status.md).

## License and rights

`z50_h264_platform.c` and [`src/include/linux/z50-stage.h`](src/include/linux/z50-stage.h) carry the SPDX header GPL-2.0; the
files added by `z50-stage-led.patch` (`z50-stages.c`, `z50-stage.h`) inherit the license of the
kernel (GPL-2.0) they are applied to. The other files of the folder carry no license header;
they are covered by the repository license — GNU GPL v3.0 or later (the [LICENSE](../../LICENSE) file in the repository root).

## Provenance

workspace: [`линукс/kernel`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/kernel) — H.264 decoder probes, the LED stage, the GEVG interface and the build VM scripts (2026-11-20 — 2026-12-07)
