# Release: the Linux SD-card kit for the Nikon Z50 (r102)

> Historical r102 instructions. [Current Linux 33B.2 + RETRO3 kit](https://github.com/n510z/z50-linux/releases/tag/retro3-33b2)

[Русская версия](README.ru.md)

The original r102 package was designed to carry the **complete SD-card kit** `linux-r102-early-desktop`
(built 2026-12-05): the Linux kernel, an initramfs with the Go stack and the desktop layers — everything
that goes into the card root so that a Nikon Z50 boots Linux instead of its stock firmware. The git tree
keeps only the text metadata of the kit ([`out/kit-r102/`](../out/kit-r102/)); the archive is assembled from the built kit
folder by [make_release.py](make_release.py).

> **Safety.** Linux starts from the card through the `SAPP*.BIN` service path of the boot ROM; the stock
> firmware is not modified, and removing the card is enough to make the camera boot normally again. But the
> code you run from the card writes to the power and clock registers of the camera: some writes are known
> to leave the camera unresponsive until the battery is removed. Read the "Warnings" section and
> [docs/pitfalls.md](../docs/pitfalls.md) before the first run.

## Status and legend

The r102 kit is a research build, not a ready alternative firmware: as a camera, Linux here does not work —
sensor, sound and HDMI are unavailable.

| Tag | Meaning |
|---|---|
| `[CAM]` | confirmed on the physical camera (log lines, files, register reads) |
| `[QEMU]` | executed by real firmware or kernel code in QEMU — not on the camera |
| `[UNI]` | executed in Unicorn / on a stand with stub services |
| `[STATIC]` | derived from image bytes, disassembly, decompiled C, sources and configs — not executed |
| `[HYP]` | hypothesis, unverified |
| `[PLANNED]` | planned, not done |
| `[SDK]` | vendor documentation or sources of the same IP |

## Release contents

| Asset | Size, bytes | What it is |
|---|---|---|
| `z50-linux-kit-r102.zip` | 326 433 838 | the folder `z50-linux-kit-r102/` with the kit files (data is not compressed a second time) |
| `SHA256SUMS.txt` | — | SHA-256 of the archive |

The archive is deterministic: entries in name order, data stored uncompressed, one timestamp for all
files. With `--timestamp 2026-12-05T00:00:00` its SHA-256 is
`7d9de384726c0ab8467fcf9cb9687f541dea4da007979fc5494d957f22ef8174`. With another timestamp the archive hash
differs (the hashes of the files inside do not). The archive contains its own `SHA256SUMS.txt` with the
hash of every file.

### Kit files (16 files, 326 430 252 bytes)

| File | Bytes | SHA-256 | Purpose |
|---|---|---|---|
| `SAPP.BIN` | 448 | `c11ef7b1123068945cb47e598a64e4991eb38581936e619478a22d2d3122b41b` | loader stage 1 (the `SAPP*.BIN` ROM gate) |
| `LNXSTG.BIN` | 8 408 | `b4112e91c8ef9d4e1c1778a4d08a448dbc3fef897409b39c66812034909ce553` | stage 2: image reading, the `stocknopd` power-up, early-label service, 2 GiB DDR |
| `BOOTLOG.BIN` | 512 | `56b576ac31e6192738e52ebc8fbfffae2e1deff438325646df58bc73fc4369ee` | loader journal (rewritten on every run) |
| `KERNLOG.BIN` | 262 144 | `a6628301217c636fd5e8eca4cf5fc7f97626bc4c73a6de3423423ee3c160f2a0` | kernel ring journal (rewritten by the kernel) |
| `ZIMAGE` | 6 618 036 | `3a66bcbb72b408c61150dd9f1f840ed26bbb6faa3fed0fad0013b86171237fd4` | the Linux 6.1.176 kernel, an uncompressed `Image` (direct ARM entry) |
| `Z50.DTB` | 3 145 | `168c7c414c9d7a68a3a82b0dc851dd669c421d86e36900e84e7818e9eda495e2` | board device tree (source: [`out/kit-r102/release/board.dts`](../out/kit-r102/release/board.dts)) |
| `INITRD.GZ` | 11 089 460 | `bbc0b8add7725fa2fcbd21a7521ab2db3d62f2d4e908328effabfea76ef59d04` | initramfs: the Go `/init`, Wi-Fi tools, radio firmware, desktop helpers |
| `DESK93.SFS` | 215 404 544 | `84b57676d3575027e2ba3a18fcbf232053308df5596a7e60c765ef37fa486a50` | base desktop layer (squashfs: Xvfb, JWM, WebKitGTK, GTK, Python) |
| `YT101.ZIP` | 9 268 563 | `7b19e9d09de7718dc9d169b81f440f30d6022001258339a7b0a8c8821f629ec2` | the yt-dlp library (CPython 3.11) |
| `M22A9C5A.000` | 16 777 216 | `5ba2cb6052b610751dbcde4b56651b066b85ba16117d7888d4c1ae0ad49f8cef` | desktop media layer, part 1 of 5 |
| `M22A9C5A.001` | 16 777 216 | `40b839849afb0d6b921696208e5ff48c577833e7d5978ad9a6772fa46f3b750a` | media layer, part 2 |
| `M22A9C5A.002` | 16 777 216 | `71e1cbd20f680ffe7606adbb7ef75d86b6639d5071ef227ec9d2730b25303aab` | media layer, part 3 |
| `M22A9C5A.003` | 16 777 216 | `9b20c5500d80039d2288a54fb960d89b158df0bc80634616ed199a04846edc15` | media layer, part 4 |
| `M22A9C5A.004` | 16 654 336 | `1e65a1d71acece1e80fc9ce6bc5575aa07c99d94ad8eeadfcfad72ad8ef8b50f` | media layer, part 5 (XFCE settings, Thunar, VLC, GStreamer plugins) |
| `manifest.json` | 7 580 | `f1e1654bfe06c7cf9d97519a56acbd7c316dd1a0aeda8a5bc50ae7834d9e8338` | file sizes and SHA-256, memory regions, revision history |
| `prepare-card.ps1` | 4 212 | `c57f9ae6db15494f1c01af163c6acf259eeb605356a24f81614c931c0d44ddeb` | Windows PowerShell installer: card check, backup, verified write |

The `release/`, `src/` and `src-desktop/` folders of the original kit directory are not part of the
archive: the sources are in the git tree, and `release/` repeats the kernel and the initramfs.

### Release candidate: linux-r103-ui

The next kit build is assembled and hash-checked but **not published as a release yet**: the git
tree keeps only the text metadata ([`out/kit-r103-ui/`](../out/kit-r103-ui/)). Build **kit-7** of 2026-12-07 02:37:
10 card files, 326 430 659 bytes in total; `INITRD.GZ` is 11 101 659 bytes, sha256
`4f669e68fdf63f923a8b6c2376c3acebb67d738c9b72bb37b72f87d2e43907c1`. The kernel is unchanged
(r102), the userspace part was reworked. `hardware_validation` in the manifest is `pending`:
the kit was not accepted on the camera, and there are no stand runs on this exact build.
Install only with `prepare-card.ps1` from the kit folder: `bt_console.py install` does not
know `MEDIA93.SFS` — r103 will not boot with it; rollback — the files from the
`linux-backup-*` folder. Details and the stand numbers —
[docs/ui-kit-r103.md](../docs/ui-kit-r103.md).

The decoder kits `h264-linux-*` (nine stages of the test H.264 driver) are research kits, not
releases: their text metadata is under [`out/h264-kits/`](../out/h264-kits/), the on-camera chronology is in
[docs/h264-decoder-on-camera.md](../docs/h264-decoder-on-camera.md).

## What is proven and what is not

Confirmed on the camera with this kit and its predecessors `[CAM]` (logs are in [`out/camera-runs/`](../out/camera-runs/) of the
repository): boot from the card, both cores, 2 GiB RAM, the LCD picture (YYUV 720x480), the USB console,
camera keys through the EX MCU, the card journal, Wi-Fi (wlan0, DHCP, DNS, HTTP — r92), kit file install
over USB (r102), local video output to the LCD with dropped frames (r100, r102).

QEMU only `[QEMU]`: the WebKit browser and Bluetooth HID pairing of a keyboard, mouse and gamepad.

Not working or not started `[CAM]`/`[STATIC]`: HDMI, sound, the backlight PWM, sensor capture, the touch
panel (unconfirmed), VSYNC/double buffering; the Bluetooth module is not powered up through the EX MCU.
Internet access from the desktop programs and YouTube on the camera are unconfirmed: in r100 the HTTP
requests timed out and the YouTube test ended with a Python error. Full description —
[docs/status.md](../docs/status.md).

The `hardware_validation` field of `manifest.json` is `pending`: the builder sets it, and it is not a test
result.

## Installing

You need: a Nikon Z50 with a charged battery, a dedicated SD card, a card reader, Windows with PowerShell
(the installer script uses the `Get-Volume`, `Get-Partition` and `Get-Disk` cmdlets).

1. Unpack the archive and check the hashes: `sha256sum -c SHA256SUMS.txt` (inside `z50-linux-kit-r102/`).
2. Format the card **in the camera** (FAT32 or exFAT): the boot ROM reads FAT12/16/32 and exFAT and needs
   an MBR partition table with the kit on the first partition.
3. Install the kit (the script never formats):

   ```powershell
   powershell -ExecutionPolicy Bypass -File prepare-card.ps1 -CardRoot E:\
   ```

   The script checks the file system, the MBR and the partition type against the ROM whitelist, verifies
   every file against `manifest.json`, moves the previous boot files and journals into
   `linux-backup-<date>-<time>`, writes the new files and verifies them by reading back from the card.
4. Eject the card safely and insert it into the switched-off camera.
5. Switch the camera on while holding **Playback + MENU + OK**.

The boot chain and the buttons rule (on an unresponsive camera the buttons are held **before** the battery
goes in) are described in the z50-sapp repository: [README.md](https://github.com/n510z/z50-sapp/blob/main/README.md),
[what-is-sapp.md](https://github.com/n510z/z50-sapp/blob/main/docs/what-is-sapp.md), [rescue-guide.md](https://github.com/n510z/z50-sapp/blob/main/docs/rescue-guide.md).

Updating the card files without pulling the card — over the USB console: `python bt_console.py install
<kit folder>`, then switch the camera off and on (see [docs/boot-on-camera.md](../docs/boot-on-camera.md)).

How the release archive is assembled from a kit folder — [docs/build.md](../docs/build.md), section 7.

## Warnings

- **This is a research build.** Linux here does not work as a camera: the sensor, ISP, sound, HDMI and the
  battery indicator are unavailable. Watch the battery charge manually.
- **Do not update the camera firmware and do not write to the camera flash.** The kit lives on the card
  only; everything it writes are journals onto that same card.
- **Camera hangs.** Writing `0` to both `RAM_PD` registers (`0x04281058`/`0x0428105C`), reading un-clocked
  HDMI blocks or writing to neighbouring bits of the domain registers can hang the camera until the battery
  is removed. Do not `poke` these addresses from the USB console; the full list is in
  [docs/pitfalls.md](../docs/pitfalls.md) and [forbidden-operations.md](https://github.com/n510z/z50-sapp/blob/main/docs/forbidden-operations.md).
- **Third-party software and firmware inside the image.** `DESK93.SFS`, `M22A9C5A.*`, `INITRD.GZ` and
  `YT101.ZIP` contain Debian bookworm (armel) packages, BusyBox, wpa_supplicant, iw, BlueZ, the
  regulatory.db database, yt-dlp and the Go runtime. `INITRD.GZ` also contains Broadcom/Cypress radio
  firmware (`BCM4345C0.hcd`, `brcmfmac43455-sdio.bin`, `brcmfmac43455-sdio.nikon,z50.txt`) extracted from
  the stock firmware image of the camera: no separate redistribution terms were obtained for it. The list
  of Debian packages is stored inside the image at `/usr/share/z50-packages.tsv`.
- **Freeing the SD card.** Delete the kit files from the card (or move them into a subfolder) and the
  camera boots its stock firmware again. Backups of the previous journals stay in `linux-backup-*`.
- **At your own risk.** Neither the authors nor the maintainers are responsible for the consequences of
  running this image on your equipment.

## Related repositories

- [z50-sapp](https://github.com/n510z/z50-sapp/blob/main/README.md) — the `SAPP.BIN`/`LNXSTG.BIN` loader, the ROM card path, camera rescue
- [z50-linux](../README.md) — this repository: sources, kernel patches, logs
- [z50-qemu-emulator](https://github.com/n510z/z50-qemu-emulator/blob/main/README.md) — the camera emulator (Unicorn/QEMU)
- [z50-firmware-re](https://github.com/n510z/z50-firmware-re/blob/main/README.md) — reverse engineering of the firmware container and modules
- [z50-ghidra](https://github.com/n510z/z50-firmware-re/blob/main/z50-ghidra/README.md) — the Ghidra project, symbols, analysis scripts
- [z50-apps-menu](https://github.com/n510z/z50-apps-menu/blob/main/README.md) — the NKA application platform and the apps menu
- [z50-h264-codec](https://github.com/n510z/z50-h264-codec/blob/main/README.md) — the hardware H.264 codec
- [z50-cpu-perf](https://github.com/n510z/z50-cpu-perf/blob/main/README.md) — CPU and SD-card performance
- [z50-open-gate](https://github.com/n510z/z50-open-gate/blob/main/README.md) — open gate
- [nikon-research-landscape](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/README.md) — overview of the research landscape

## Credits

The project uses: the Linux kernel (including mainline Milbeaut M10V support), Debian GNU/Linux, BusyBox,
wpa_supplicant, BlueZ, Xvfb, JWM, WebKitGTK, VLC, yt-dlp, the Go runtime, Buildroot, QEMU. The SAPP card
path method was learned from the work of WonderLantern (z5-sapp-rescue, z30-sapp).

## License and rights

Own files that carry a license header keep it: [`usbtrace/`](../usbtrace/) — GPL-3.0-or-later; `z50-stages.c` and the
files added by `z50-stage-led.patch` — GPL-2.0 (like the kernel they are applied to). The repository
license is GNU GPL v3.0 or later (the [LICENSE](../LICENSE) file in the repository root); the files without a header are covered by it. Third-party components of the image keep their own
terms: [Debian](https://www.debian.org/license) (per-package licenses), [Linux](https://www.kernel.org/)
(GPL-2.0), [Go](https://go.dev/LICENSE) (BSD-3-Clause), [BusyBox](https://busybox.net/) (GPL-2.0),
[wpa_supplicant](https://w1.fi/) (BSD-3-Clause), [BlueZ](http://www.bluez.org/) (GPL-2.0),
[WebKitGTK](https://webkitgtk.org/) (LGPL-2.1 / BSD), [JWM](http://joewing.net/projects/jwm/) (GPL-2.0),
[VLC](https://www.videolan.org/vlc/) (GPL-2.0+), [yt-dlp](https://github.com/yt-dlp/yt-dlp) (Unlicense).
The Broadcom/Cypress firmware is proprietary; its redistribution terms are not established (see the
warning above).

## Provenance

workspace: [`линукс/out/linux-r102`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/linux-r102) — the kit folder built by `build_lcd_release.py` on 2026-12-05 (its text metadata is copied into [`out/kit-r102/`](../out/kit-r102/) of the git tree)
