# Build: kernel, initramfs, GUI, kits

[Русская версия](build.ru.md)

Full build cycle: the Linux kernel for the camera, the initramfs, the Go GUI,
Wi-Fi tools, the BlueZ profile, the X desktop, and a card-kit release. Environment
quirks (mandatory reading) are at the end and in [pitfalls.md](pitfalls.md).

## 1. Kernel for the camera

- **Source:** vanilla Linux **6.1.176**, revision
  `fdb6fcb41cc741ad5eaa7995f278dfcb94fdf795` (6.1.y; Milbeaut/M10V support is
  already mainline). The kernel tree is **not part of this repository** — get it
  from linux-stable and check out that commit.
- **Config base:** `multi_v7_defconfig`, then `scripts/config` enables
  `ARCH_MILBEAUT`, `ARCH_MILBEAUT_M10V`, `SMP`, `HIGHMEM`, `BLK_DEV_INITRD`,
  `RD_GZIP`, `FB`, `FB_SIMPLE`, FAT/VFAT/EXFAT + NLS, `PROC_PAGE_MONITOR`,
  `AUTO_ZRELADDR`; disables `SUSPEND`, `HIBERNATION`, `HOTPLUG_CPU`. The
  `bluetooth.config` fragment is merged on top (`CONFIG_BT`,
  `CONFIG_BT_HCIUART` H4, `CONFIG_SERIAL_DEV_BUS`, etc.), then `olddefconfig`.
- **Patches (in this repo):**
  - `milbeaut-smp-bounds.patch` — SMP bounds/cells from the DT resource (the
    driver takes the number of cores from the DT resource size);
  - `kernel-stages.patch` — the `kernel.enter`, `kernel.arch-ready`,
    `kernel.irq-init-returned`, `kernel.time-init-returned` ring-buffer labels.
- **More patches, configs and glue (in this repo):** `z50-stage-led.patch`
  (LED labels), `z50-wifi-sdhci.patch` (Wi-Fi SDIO1), `z50-sd-handover-time.patch`
  (the `z50_stages.sd_handover_ms` parameter — the delay before the card is handed
  over to the sdhci driver), the platform glue `z50-stages.c` (mach-milbeaut: CPU1
  release from the ROM park `0x04008FF0`, the card-journal console through PIO
  SDHCI, handover to sdhci), the series config `z50-sapp.config` (`make allnoconfig
  KCONFIG_ALLCONFIG=…`), `z50-wifi.config`, the devicetree `z50-bringup.dts`.
- **Script:** `build-kernel.sh REPO PROFILE MEASUREMENTS.json RELEASE_DIR` —
  creates a temporary `git worktree` at the revision, applies both patches,
  configures, builds `zImage`, then builds the Go GUI (`out/z50-gui`), packs the
  initramfs (`pack.py`) and releases the kit (`release.py`).

### Profiles (release.py)

`single` (1 CPU / 368 MiB), `smp` (2 CPUs / 368 MiB), `full` (2 CPUs / 2 GiB).
The measurements JSON contains `memory_survey` (a link to the measurements),
`reserved` (permanent reserves of the window: owner, evidence, base, size) and
`placement` (addresses of zImage, kernel, dtb, initramfs). For `smp`/`full` you
need measured `mpidr_affinity` (CPU0, CPU1), `smp_sram_base` + `smp_evidence`.
Optional `logdev` — the SD partition. **No confirmed parameter set exists for a
cold-boot Z50 — the working chain goes through the SAPP loader, not a standalone
zImage start.**

### Build VM (critical quirks)

In the original series the kernel was built in a dedicated Alpine x86_64 VM on
the host: the working copy of the kernel tree, the VM-launch helper script and
the HTTP share for file transfer were all part of the research workspace (see
"Provenance" at the end of this document and [artifacts.md](artifacts.md)).
Inside the VM the tree and the objects lived in separate directories; a full
build took ≈ 2 h, an incremental one ≈ 7 min.

- **Always** export `ARCH=arm CROSS_COMPILE=arm-none-eabi-` before any `make`:
  a bare `make olddefconfig` rewrites `.config` for x86 (keep a saved base
  `.config` around for restoration).
- The build VM and the camera emulator share the process name
  `qemu-system-arm.exe` — tell them apart by the command line
  (`Get-CimInstance Win32_Process`); never kill a build VM of another session.
- QEMU on Windows cannot open the `\\vmware-host\…` UNC form that
  `Path.resolve()` returns for files on a network drive — use `os.path.abspath`
  and short relative names.

### Known kernel-config mismatches (for a dedicated build)

Verified against the r9x kits' `release/kernel.config`:
`CC_OPTIMIZE_FOR_SIZE=y` (-Os), `THUMB2_KERNEL` off (ARM mode), `PREEMPT_NONE`,
`PERF_EVENTS` off (while the PMU hardware does count), `VFP=y`/`NEON=y` although
VFP/NEON are absent from the silicon (the kernel prints "VFP support v0.3: not
present"). For a faster build: `CONFIG_CC_OPTIMIZE_FOR_PERFORMANCE`,
`-mtune=cortex-a7`, drop `CONFIG_NEON`, enable `CONFIG_PERF_EVENTS`, consider
Thumb-2 (patch regression risk).

### The kernel with the H.264 decoder driver

A separate build branch is the kernel with the H.264 decoder platform driver. The files
`z50_h264_platform.c`, `z50_h264_regs.c`, `z50_h264_regs.h` from `tools/kernel/` are placed
into `drivers/soc/` of the Linux 6.1.176 tree, and the lines `obj-y += z50_h264_platform.o`
and `obj-y += z50_h264_regs.o` are added to `drivers/soc/Makefile`. The build runs in the same
Alpine x86_64 VM; the scripts are in `tools/h264-build/`: `drain_vm.py` starts the machine,
`drain_setup.py` installs the packages, `drain_build.py` transfers the sources and builds,
`drain_export.py` exports `Image`/`zImage` with a SHA-256 check. Before `make` the script
exports `ARCH=arm CROSS_COMPILE=arm-none-eabi-` and the reproducibility variables
`KBUILD_BUILD_USER=z50`, `KBUILD_BUILD_HOST=builder`, `KBUILD_BUILD_VERSION=1` and a fixed
`KBUILD_BUILD_TIMESTAMP`; the build command is `make O=… -j3 zImage`, and a driver symbol is
checked in `System.map` afterwards. An
incremental build takes about 7 minutes after the first package installation. The
`output drain` marker confirms that the kernel carries the needed driver version. The
details, including the device tree and the kit installation, are in section 8 of
[h264-decoder-on-camera.md](h264-decoder-on-camera.md).

## 2. GUI and initramfs

- The GUI is a single Go package (`module z50gui`, go 1.22 in `go.mod`; built
  with Go 1.24): `GOOS=linux GOARCH=arm GOARM=7,softfloat CGO_ENABLED=0 go
  build -trimpath -ldflags='-s -w' -o out/z50-gui .` — **soft-float** is
  mandatory: VFP/NEON are absent from the silicon, armhf binaries die with SIGILL.
- `pack.py` packs `out/initramfs.cpio.gz` (a minimal initramfs: needs devtmpfs,
  procfs, sysfs, evdev, truecolor fbdev with 16/24/32 bpp). Layout check:
  `python3 -m unittest test_layout`.
- The big r9x kits carry `INITRD.GZ` (~11 MB, Debian armel userland) and
  `DESK93.SFS` (the X-desktop squashfs, ~215 MB) built by the `desktop/`
  scripts (`build-rootfs.sh`, `build-app-layer.sh`, `pack_youtube.py`) on a
  Linux host.
- Project Go-SDK quirks: the series used a trimmed Go 1.24.4 (the linux/arm
  build; the path is in "Provenance") that has no `encoding/hex`; `syscall` for
  linux/arm lacks `Poll`/`PollFd`/`CRTSCTS` and
  `Termios.Speed` (raw `SYS_POLL` is used, an own hex codec, the baud rate is
  set through the CBAUD bits of `Cflag`, B3000000 = 0x100d). Unit tests run
  natively only on pure file pairs: `go.exe test bt_hci.go bt_hci_test.go`.
  A cross-build of the whole package from the network drive takes 5–10 minutes —
  run it in the background. `gofmt -l .` in the root recurses into
  `out/` — pass file names.

## 3. Wi-Fi and Bluetooth

- **Wi-Fi tools (armel):** `build_wifi_armel.py` / `build-wifi-tools.sh` build
  wpa_supplicant/wpa_cli and clients for soft-float armel; the build checks the
  ELF (hard-float died with SIGILL on the camera). `wifi-dhcp.sh`,
  `wifi_connect.py`, `smoke_wifi.py` — the DHCP/DNS/HTTP check (the same check
  that passed on the camera in r92).
- **BlueZ:** `build-bluez.sh /path/to/buildroot-2025.02.19` — a Buildroot
  profile with D-Bus, bluetoothd, bluetoothctl; the result lands in
  `~/z50-buildroot/images/rootfs.cpio.gz` by default. The profile build and a
  real pairing still need verification.

## 4. QEMU stand (PC)

- `run-qemu.ps1` builds the GUI and runs `qemu-system-arm -M virt` (2 Cortex-A7,
  512 MiB) with the Debian `6.1.0-50-armmp` kernel (`out/zImage`) and
  `out/qemu.cpio.gz` (GUI + VirtIO modules). QEMU is taken from PATH or
  `-Qemu <path>`.
- `pack_qemu.py data.tar` extracts the kernel/modules from
  `linux-image-6.1.0-50-armmp_6.1.176-1_armhf.deb`
  (SHA-256 `ddd1d8dd0c6beabb9eb96bcfab26549eb30c63331bae31de481ffae4af0e982a`;
  the armhf kernel runs on the stand because the QEMU machine has VFP/NEON —
  unlike the real Z50).
- `smoke.py` checks: `--profile single|smp|full`, `--card` (an SD exercise),
  `--exfat normal|full|absent` (needs the Python FATtools 1.1.23 package;
  screenshots need Pillow). The check reads the virtual display, sends Tab and
  verifies the tab change.
- Stand tabs: System (cores/memory/kernel version), Input (evdev devices),
  Bluetooth (the number of HCI controllers). Controls: arrows/stick, Enter/OK/A.

The menu pages in the pictures:

![The "Z50 / Linux" menu on the QEMU stand, the System page: Online CPUs 0–1, RAM 38 / 2011 MiB used, Kernel 6.1.0-50-armmp. This is the PC stand, not the camera: the kernel version 6.1.0-50-armmp is reported by the Debian package, the camera runs 6.1.176.](../out/desktop.png)

![A layout preview of the Input page of the "Z50 / Linux" menu, 720x480: the Input tab is selected, "Input devices: 0", the hints "D-pad / stick: move pointer" and "OK / Enter / A: click. Tab: next page.". This is `preview.png` from the `linux-r49-native720` kit folder (2026-11-27) — a menu-page layout made on the PC, not a capture from the camera; hardware validation was still pending in the kit manifest.](../out/menu-input-preview.png)

## 5. Card-kit release

```sh
python3 build_lcd_release.py --ddr2g --kernel-dir <dir with kernel> out/linux-rXXX
python3 verify_kit.py out/linux-rXXX
```

`build_lcd_release.py` (the `sapp2` profile) checks the mandatory kernel-config
options, regenerates `lcd_sequence.txt` (`make_lcd_sequence.generate()`), builds
the card files `SAPP.BIN`/`LNXSTG.BIN`/`BOOTLOG.BIN`/`KERNLOG.BIN`/`ZIMAGE`/
`Z50.DTB`/`INITRD.GZ` (plus optionally `DESK93.SFS`, `YT101.ZIP`, the
`M22A9C5A.*` split), the SHA-256 manifest and `prepare-card.ps1`.
`verify_kit.py` checks the kit without hardware. A sample manifest and release
descriptors live in `out/kit-r102/` in this repository.

`prepare-card.ps1 -CardRoot E:\` validates (never formats): exFAT/FAT32/FAT,
MBR, first partition, a partition type from the boot-ROM whitelist; backs up
the old boot files; writes the new files with SHA-256 verification. If you want the camera to
start Linux from the card automatically, without manual steps, see the archival analysis of the
autoloading theory in a separate document: [autoloader.md](autoloader.md).

### The r103-ui kit: build_linux2.py

For the desktop kit r103 the builder is `build_linux2.py` in the repository root (up to and
including r102 it was `build_lcd_release.py`):

```
python -I -X utf8 -u build_linux2.py --src <source tree> --ddr2g --bluetoothd <bluetoothd> ^
    --media-single --sd-handover-ms 1000 --kit-name linux-r103-ui <new directory>
```

`--bluetoothd` is mandatory. The build takes about 2.5 minutes; the output directory must not
exist. The builder does not rebuild the kernel — it reconstructs it from the r102 kit files
with hash checks; on its own it builds the Go init from a copy of the tree, generates
`lcd_sequence.txt`, rebuilds the loaders and writes `manifest.json` with the hashes and the
list of inputs; a trimmed Go SDK is recognized by the absence of `go/src/net/http/client.go`
and the builder unpacks `go.zip`. Some of the inputs do not live in the public repositories:
the r102 kit as a whole (the `zImage` kernel and the card `ZIMAGE`, `System.map`,
`kernel.config`, `DESK93.SFS`, the five media-layer parts, `YT101.ZIP`), `bluetoothd` from
Debian bookworm armel, the Wi-Fi utilities (soft-float armel), the `WLANID.BIN` report, the
`BCM4345C0.hcd` firmware, the fwpatch build helpers, an EG module dump for the loader builder,
the Go SDK and `dtc` — a build from the repositories alone is not reproducible yet. Such a kit
is installed only with `prepare-card.ps1` from the kit directory: `bt_console.py install`
knows nothing about `MEDIA93.SFS`. The full kit description is in
[ui-kit-r103.md](ui-kit-r103.md).

## 6. Regenerating the `out/` build products

Build products are not kept in the git tree (see
[artifacts.md](artifacts.md)); the commands below recreate them locally.

| Artifact | How to obtain |
|---|---|
| `out/initramfs.cpio.gz` | `go build … -o out/z50-gui .` → `python3 pack.py` |
| `out/zImage` (QEMU stand) | `dpkg-deb --fsys-tarfile linux-image-6.1.0-50-armmp_6.1.176-1_armhf.deb > data.tar` → `python3 pack_qemu.py data.tar` |
| `out/kit-r102/release/{kernel.config, board.dts, manifest.json}` | [`build-kernel.sh`](../build-kernel.sh) + `build_lcd_release.py --ddr2g --kernel-dir …` (the binary kit files are not kept in the tree; the ready kit is published in the GitHub Release) |
| `out/logs/lcd-*` | camera: a kit with the `lcd`/`lcd_diagnostic` USB-console commands, logs via `bt_console.py log` |
| `out/camera-runs/*` | USB-console transcripts and card reads (`sapp/read_z50_card.py E:\`) from camera runs |
| [`out/desktop.png`](../out/desktop.png), [`out/menu-yyuv.png`](../out/menu-yyuv.png) | a QEMU-stand GUI screenshot / an on-camera frame dump (LCDREF) |
| `out/h264-stock-trace/*.NKA` | [`nka/build.py`](../nka/build.py) + [`nka/h264_trace.c`](../nka/h264_trace.c) (see z50-sapp on building NKA) |

In the research workspace `out/` holds ~100 more kit directories
(`linux-r1…r102`), stock traces (`stock-bt-start-trace*`, `stock-wifi-*`,
`stock-power-trace*`), USB research, etc. — not included here (volume), see
[artifacts.md](artifacts.md).

## Provenance

workspace: [`линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102) — the project working tree: build scripts, the environment, journals (2026-11-20 — 2026-12-05)
workspace: [`линукс/kernel`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/kernel) — kernel patches, configurations and z50-stages.c, copied into the repository root (2026-11-20 — 2026-12-04)
workspace: Z:\proshivka\линукс\buildenv (local only) — the trimmed Go 1.24.4 for linux/arm (`buildenv/z50-go-sdk/go`) — not part of the repository
workspace: [`линукс/tools`](../tools/) — the build-VM and file-share scripts (`start-vm.sh`, `serve.sh`) — not part of the repository
