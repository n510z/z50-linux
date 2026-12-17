# z50-linux — Linux port for the Nikon Z50 (EXPEED 6 / Socionext Milbeaut M-10V)

[Русская версия](README.ru.md)

<!-- quick-start -->
**RU**  Проект переносит Linux 6.1 на Nikon Z50. В комплект для SD-карты входят рабочий стол и эмуляторы NES, SNES и Sega Mega Drive. Для запуска [скачайте готовый комплект](https://github.com/n510z/z50-linux/releases/download/retro3-33b2/Z50-Linux-33B2-RETRO3-desktop.zip). Компилировать его не нужно.

**EN**  This project ports Linux 6.1 to the Nikon Z50. The SD kit includes a desktop and NES, SNES and Sega Mega Drive emulators. [Download the ready-to-use kit](https://github.com/n510z/z50-linux/releases/download/retro3-33b2/Z50-Linux-33B2-RETRO3-desktop.zip) to start without compiling.

## Проверить комплект · Verify the kit

| Русский | English |
|---|---|
| Для проверки нужен Python 3.12. Команда скачает архив (444 МБ) в `.retro3-cache/` из [Releases](https://github.com/n510z/z50-linux/releases/tag/retro3-33b2) и сверит контрольные суммы. | Use Python 3.12. The command saves the 444 MB [release ZIP](https://github.com/n510z/z50-linux/releases/tag/retro3-33b2) in `.retro3-cache/` and checks its contents. |
| Ожидайте `RETRO3-ZIP-PASS 11/11`. Холодный запуск всего выпуска на физической Z50 ещё не подтверждён. | Expect `RETRO3-ZIP-PASS 11/11`. A complete cold boot of this release on a physical Z50 remains unconfirmed. |

**Code → Download ZIP** · Распакуйте проект и откройте PowerShell в папке с [reproduce.py](reproduce.py). / Extract the project and open PowerShell in the folder containing [reproduce.py](reproduce.py).

```powershell
py -3.12 -B reproduce.py
```

**RU**  **Карта.** Сохраните данные. Перенесите 11 файлов из архива на отдельную SD с сохранением папок. Скопируйте `SAPP.BIN` последним. При OFF удерживайте **▶ + MENU + OK** и включите камеру. [Видео с 00:22](https://youtu.be/uACvmyoeXV8?t=22).

**EN**  **SD card.** Back up your files. Copy the 11 files to a separate card, preserving folders. Copy `SAPP.BIN` last. With power OFF, hold **▶ + MENU + OK** and switch ON. [Video at 00:22](https://youtu.be/uACvmyoeXV8?t=22).

### Пересобрать RETRO3 · Rebuild RETRO3

**RU**  Windows x64, Python 3.12 x64. Скрипт скачивает зависимости и собирает меню, NES и Sega на базе 33B.2. Выходная папка — `out-retro3/card/`. Ядро Linux и SNES берутся готовыми. Успех — `RETRO3-CARD-PASS 11/11`.

**EN**  Windows x64 and Python 3.12 x64. The script downloads the inputs and builds the menu, NES and Sega on 33B.2. Output goes in `out-retro3/card/`. The Linux kernel and SNES are prebuilt. Expect `RETRO3-CARD-PASS 11/11`.

```powershell
py -3.12 -m pip install -r requirements-retro3.txt
py -3.12 -B reproduce.py --rebuild
```

**RU** · [Установка, управление и откат](GUIDE.ru.md) · [Снимки экрана](GALLERY.ru.md)

**EN** · [Setup, controls and rollback](GUIDE.md) · [Screenshots](GALLERY.md)

[Опыты по теме / Related tests (reports in Russian)](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-06-linux-gevg-accel/README.md) · [Все 12 серий / All 12 series](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/README.md)

<!-- /quick-start -->

> **[Support the project](https://donatr.ee/zondst/)** · Development took nearly two months. Your support helps me continue researching the Nikon Z50, test new features on the camera and release updates.

**[Download Linux 33B.2 + RETRO3 and SHA-256](https://github.com/n510z/z50-linux/releases/tag/retro3-33b2)** · 11 card files. Select the ZIP ending in `-desktop.zip`.

## Boot Linux on the Nikon Z50 via SAPP

1. [Prepare the SD card](GUIDE.md) with the 11-file kit. Keep the folder structure intact and copy `SAPP.BIN` to the card root last. Insert the card with the camera off.
2. Hold **▶ (Playback) + MENU + OK** together. While holding all three buttons, switch the camera **ON**. Wait for the desktop to load.
3. To return to shooting, save your work, switch the camera **OFF** and wait for card activity to stop. Then turn the camera on without pressing any buttons.

[![Boot Linux on the Nikon Z50 via SAPP](images/z50-linux-boot.jpg)](https://youtu.be/uACvmyoeXV8?t=22)

**[Watch the boot sequence on YouTube from 00:22 (in Russian)](https://youtu.be/uACvmyoeXV8?t=22)**

[00:57 Desktop](https://youtu.be/uACvmyoeXV8?t=57) · [01:12 Bluetooth gamepad](https://youtu.be/uACvmyoeXV8?t=72) · [01:35 Super Nintendo](https://youtu.be/uACvmyoeXV8?t=95) · [01:59 Video player](https://youtu.be/uACvmyoeXV8?t=119) · [02:29 Back to Nikon](https://youtu.be/uACvmyoeXV8?t=149)

## On the Nikon Z50 display

These frames show the interface in the video. The complete RETRO3 kit still needs verification on the Z50.

| Desktop | Bluetooth and Wi-Fi settings | MOV playback |
| --- | --- | --- |
| [![Desktop](images/demo-desktop.jpg)](https://youtu.be/uACvmyoeXV8?t=60) | [![Bluetooth and Wi-Fi settings](images/demo-settings.jpg)](https://youtu.be/uACvmyoeXV8?t=75) | [![MOV playback](images/demo-player.jpg)](https://youtu.be/uACvmyoeXV8?t=130) |

[RETRO3 source archive](https://github.com/n510z/z50-linux/releases/download/retro3-33b2/RETRO3-sources.zip)

## Linux 6.1.176 · 33B.2 + RETRO3 · 16 December 2026

[Install and roll back](GUIDE.md) · [Build script](reproduce.py) · [Desktop layers](https://github.com/n510z/z50-open-gate/blob/main/collection/releases/linux/desktop-layers-33B2/README.md) · [Nine-file package](https://github.com/n510z/z50-open-gate/blob/main/collection/releases/linux/Z50-Linux-33B2-RETRO3-FULL/README.md)

Linux boots from SD using the service loader `SAPP.BIN`. See the [guide](GUIDE.md) to start Linux and return to normal camera use.

### How RETRO3 is built

[reproduce.py](reproduce.py) takes only six unchanged files from the desktop ZIP. It compiles the menu, NES and Mega Drive cores from the checkout and regenerates five files. Downloaded archives are checked against pinned SHA-256 hashes before use.

- The [desktop ZIP](https://github.com/n510z/z50-linux/releases/download/retro3-33b2/Z50-Linux-33B2-RETRO3-desktop.zip) supplies ZIMAGE, WIFI4V.BIN, SURF4V.TGZ, APPS4Z.BIN, DESK3D.SFS and MEDIA3D.SFS.
- The [33B.2 base, headers and ARM libraries](https://github.com/n510z/z50-linux/releases/download/retro3-33b2/RETRO3-build-inputs.zip) provide link and packaging inputs. SNES and the audio service come from the base.
- The [source archives](https://github.com/n510z/z50-linux/releases/download/retro3-33b2/RETRO3-sources.zip) provide FCEUmm, PicoDrive and emu2413. The script fetches Zig 0.13.0 win_amd64 from PyPI.
- The script produces RETRO/PLAYER.TGZ, INITRD.GZ, Z50.DTB, LNXSTG.BIN and SAPP.BIN, checks the loader in Unicorn and compares all 11 files against the [reference](RETRO3-SHA256.txt).

The output is in `out-retro3/card/` alongside a ZIP and checksums. For another run choose a fresh folder with `--out out-retro3-2`. Inputs remain in `.retro3-cache/`. After a successful build you can add `--offline`. Supply an existing desktop archive with `--zip path_to_zip`. ZIP timestamps can change the archive digest even when its contents match.

The legacy [build_retro3.py](build_retro3.py) assumes the maintainer’s workspace. Use the commands at the top for public builds. The test excludes rebuilding the Linux kernel from scratch and testing QEMU audio.

### SNES and Sega in RETRO3

Original QEMU tests of build `20261216-005907`. Rates use the sum of `ms` intervals. The `frames` counter measures game ticks and `displayed` counts image submissions. The static test rarely resends identical frames.

| Log | Ticks/s | Image submissions/s | PCM queue drops |
|---|---:|---:|---:|
| [NES, background test](research-2026-12/sega-builds-logs/20261216-005907/QEMU-AUDIO.log) | 60.16 | 55.7 | 0 |
| [SNES PAL, static image](research-2026-12/sega-builds-logs/20261216-005907/QEMU-AUDIO.log) | 50.07 | 6.0 | 0 |
| [SNES NTSC, changing background](research-2026-12/sega-builds-logs/20261216-005907/QEMU-NTSC.log) | 60.15 | 37.5 | 0 |
| [Sega Mega Drive, Sonic 1991](research-2026-12/sega-builds-logs/20261216-005907/QEMU-SEGA.log) | 59.46 | 38.5 | 0 |

For Sega use the section after `MEASURED`. [Snes9x](src-linux4-stageB2/tools/retro1/snes/pacing34.h) and [PicoDrive](src-linux4-stageB2/tools/sega/md.c) reduce rendering under load while continuing input and sound processing. Zero `dropped` indicates no loss in the measured queue. A PCM sink cannot measure speaker distortion.

**Recheck on another host.** The first NES startup assertion timed out and SNES PAL logged drops. [On retry](research-2026-12/sega-builds-logs/retro3-recheck-20261216/README.md), NES and SNES PAL both showed `MODE=4` and `dropped=0` in all five intervals. MOV failed its check. This retry did not measure Sega or SNES NTSC.

### What was tested

- `[QEMU]` Fast NES, SNES and Sega cores output PCM. The Sega sink received 562,933 samples, 450,990 nonzero. Fallback Mednafen is silent without ALSA. The complete RETRO3 kit has no confirmed run on a physical Z50. [RETRO3 tests](research-2026-12/sega-builds-logs/20261216-005907).
- `[CAM]` The [first launch](research-2026-12/linux3/runs/audio32/live-vol2.txt) of game audio on v32 exited with status 4. The owner heard the speaker with a temporary `pcm33` process. Snes9x ran at 22.8–28.0 game ticks/s. In a separate window the LCD received 70 frames in 5.027 s (13.9 fps). [Audio and LCD log](research-2026-12/linux3/runs/audio32/live-display33.txt).
- `[CAM]` A temporary process on 33B used DMA and logged 3,933 underruns in 31,066 completions. Smoothness and volume after a cold boot of 33B.2 still need testing. [33B.2 report](https://github.com/n510z/z50-open-gate/blob/main/collection/releases/linux/Z50-Linux-33B2-RETRO3-FULL/notes-33B2/CARD-33B2-RU.md).
- `[CAM]` [Wi-Fi and WebKit](research-2026-12/linux3/docs/16-V4V-NET-BOOT-RU.md) were tested on v4v. The owner confirmed [8BitDo](research-2026-12/linux3/docs/28-PAD-SNES-A7-RU.md) input after a temporary in-memory fix on v27. See also [Touch](research-2026-12/linux3/docs/19-V4Y-TOUCH-MOTION-RU.md) and [Power](research-2026-12/linux3/docs/27-SNES-USB-AUDIO-RU.md).

Under Linux on the camera, z50play4k presented 117 frames from a 4K MOV in 5.488 s (21.3 fps) in a short test and 404 in 22.795 s (17.7 fps) in a full pass of the same file. [Measurements and logs](docs/dec2026/4K-PLAYBACK.md)

> **Safety — read before experimenting.**
>
> - All experiments boot **from the card only**; the stock firmware is not modified. Still, writes to
>   the power and clock registers can hang the camera: the known case is writing `0` to both `RAM_PD`
>   registers (`0x04281058`/`0x0428105C`) — a green screen that only a battery pull cured. Full list —
>   [docs/pitfalls.md](docs/pitfalls.md).
> - Never read un-clocked blocks (HDMI `0x2016xxxx` before un-parking the domains): reading without a
>   clock froze the system before.
> - Use a dedicated SD card. The installer `prepare-card.ps1` never formats it and keeps the previous
>   boot files, but the rest is your responsibility.

## Results by version and subsystem

Each row refers to its test build. See above for later audio, Bluetooth and browser tests. Sensor capture and HDMI remain unconfirmed in this kit.

| Subsystem | State | Evidence |
|---|---|---|
| Card boot (FAT/exFAT, MBR, first partition) | works | the r102 files were delivered to the camera card over USB and verified by hash — [`out/camera-runs/r102-usb-install.txt`](out/camera-runs/r102-usb-install.txt) `[CAM]` |
| SMP, both cores | works | r75 `stage=selftest.pass cpus=2` — [`out/camera-runs/r75-boot.log`](out/camera-runs/r75-boot.log) `[CAM]` |
| 2 GiB RAM | works | r75 "Linux RAM: 58 / 2001 MiB used" `[CAM]` |
| LCD picture | works: YYUV 720x480, scanout from the reserved DDR window `0xDFC00000` | r75 `stage=lcd.scanout-ready`, r102 `lcd-init PASS` — `out/logs/lcd-*`, [`out/camera-runs/r102-nv16-camera.txt`](out/camera-runs/r102-nv16-camera.txt) `[CAM]` |
| USB console CDC ACM (ttyGS0) | works | used to collect early camera logs `[CAM]` |
| Wi-Fi BCM43455 (SDIO, brcmfmac) | works: wlan0, DHCP, DNS, HTTP (Go client check) | `out/camera-runs/r92-wifi-internet.txt` (unpublished log) (2026-12-04) `[CAM]` |
| Camera keys (EX MCU) | work | r75 `stage=radio.wait-for-input-and-usb` `[CAM]` |
| Card journal, mounting the card | works | run43 [`out/camera-runs/run43-Z50REPORT.TXT`](out/camera-runs/run43-Z50REPORT.TXT); r75 `stage=sd.journal-attached` `[CAM]` |
| Kit file install over USB | works (sha256 of every file) | [`out/camera-runs/r102-usb-install.txt`](out/camera-runs/r102-usb-install.txt) `[CAM]` |
| Video output to the LCD (software decoder) | works with dropped frames | r100: VLC, 192 frames in 33.6 s; r102 `NV16-PASS` — [`out/camera-runs/r100-hardware-local-video.txt`](out/camera-runs/r100-hardware-local-video.txt), [`r102-nv16-camera.txt`](out/camera-runs/r102-nv16-camera.txt) `[CAM]` |
| H.264 | The 2.1 fps figure comes from the early hardware test on December 6–7. After clock setup, submission-to-ready times in two eight-frame tests correspond to 42.1 fps without display. | [Measurements and logs](docs/dec2026/4K-PLAYBACK.md) `[CAM]` |
| The linux-r103-ui desktop kit | built and hash-verified; in QEMU the desktop is ready 6–7 s earlier and a click is twice as fast; not accepted on the camera as a kit | [docs/ui-kit-r103.md](docs/ui-kit-r103.md) `[QEMU]` `[STATIC]` |
| SD card speed | cold reads 3.9–4.5 MB/s (r98–r100); the 2026-12-07 run shows ≈11 MiB/s, the discrepancy is unexplained; the clock patch is ready, untested | [docs/sd-card-speed.md](docs/sd-card-speed.md) `[CAM]` `[HYP]` |
| X desktop (Xvfb, JWM) on the camera | starts, slowly: r98 — `desktop.x11-ready` ≈2 min 06 s after power-on; a 2026-12-07 run (the previous r102 init on the kernel with the decoder driver) — `desktop.x11-ready` at 133.7 s after the kernel start (1 min 57 s from the start of the desktop stage) | [`out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt`](out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt); the r98 timeline is in [z50-cpu-perf](https://github.com/n510z/z50-cpu-perf/blob/main/docs/sd-card-bottleneck.md) `[CAM]` |
| WebKit | r83 and r93–r99 used QEMU. On v4v a JWM session loaded Google and returned a JavaScript result. | [v4v](research-2026-12/linux3/docs/16-V4V-NET-BOOT-RU.md) `[CAM]` |
| Internet from the desktop programs, YouTube on the camera | unconfirmed | r100: three HTTP requests timed out, the YouTube test failed with a Python error — [`out/camera-runs/r100-hardware-*.txt`](out/camera-runs/) `[CAM]` |
| Bluetooth | UART confirmed on r82. On v27 the owner confirmed input from an 8BitDo Pro 2 after an in-memory fix. | [v27](research-2026-12/linux3/docs/28-PAD-SNES-A7-RU.md) `[CAM]` |
| HDMI | not working: domains parked | [docs/roadmap.md](docs/roadmap.md) `[STATIC]` |
| Sound in r102 | no driver | zero sound options in [`out/kit-r102/release/kernel.config`](out/kit-r102/release/kernel.config) and the DT `[STATIC]` |
| LCD backlight PWM | no | [docs/pitfalls.md](docs/pitfalls.md) `[CAM]` |
| Sensor capture from Linux | nothing; four strategies A–D described | [docs/roadmap.md](docs/roadmap.md) `[PLANNED]` |
| Touch screen | after an I²C timeout and a temporary in-memory restart the owner closed the player and opened Files by touch | [v4y](research-2026-12/linux3/docs/19-V4Y-TOUCH-MOTION-RU.md) `[CAM]` |
| VFP/NEON | undetected by the Linux kernel (everything is built soft-float armel) | run43 "VFP support v0.3: not present" `[CAM]` |

The full table with addresses and sources is in [docs/status.md](docs/status.md). The repository has no
full boot timing of the r9x kits on the camera with printk times; the r98–r100 timelines by the `/init`
labels are in [z50-cpu-perf](https://github.com/n510z/z50-cpu-perf/blob/main/docs/sd-card-bottleneck.md), the labelled run
(2026-12-07) is [`out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt`](out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt), the phase budget and the
speed-up theories are in [docs/theories.md](docs/theories.md).

## Status legend

| Tag | Meaning |
|---|---|
| `[CAM]` | confirmed on the physical camera (log lines, files, register reads) |
| `[QEMU]` | executed by real firmware or kernel code in QEMU — not on the camera |
| `[UNI]` | executed in Unicorn / on a stand with stub services |
| `[STATIC]` | derived from image bytes, disassembly, decompiled C, sources and configs — not executed |
| `[HYP]` | hypothesis, unverified |
| `[PLANNED]` | planned, not done |
| `[SDK]` | vendor documentation or sources of the same IP |
| `[CODE]` | read in the code or files of an external project |
| `[CALC]` | calculated or derived from recorded facts |
| `[EXT]` | stated by the authors of external projects (not verified here) |
| `[NEW]` | a new result of the research series |

## Repository map

The [`tools/`](tools/) sub-folders hold the research scripts of the experiment series: they show how every
kit was built and verified; each folder has its own README.

| Section | Contents |
|---|---|
| `*.go` in the root | The camera's user-space Linux stack (one package `z50gui`, GOARM=7,softfloat, no CGO): LCD, EX MCU and keys, Bluetooth HCI-UART, Wi-Fi SDIO, gamepad and HID, X desktop, card journal, USB console. Inventory — [docs/drivers.md](docs/drivers.md) |
| `*.py`, `*.sh`, `*.ps1` in the root | Kernel and kit builders, packing, smoke tests, radio firmware extraction. Description — [docs/build.md](docs/build.md) |
| `*.patch`, [`z50-sapp.config`](z50-sapp.config), [`z50-wifi.config`](z50-wifi.config), [`bluetooth.config`](bluetooth.config), [`z50-stages.c`](z50-stages.c), [`z50-bringup.dts`](z50-bringup.dts) | Kernel patches, kernel configurations and the [`z50-stages.c`](z50-stages.c) platform glue — [docs/build.md](docs/build.md), section 1 |
| [nka/](nka/README.md) | NKA applications for the **stock** firmware: BT/Wi-Fi/H264/power/LCD tracers — the source of the sequences Linux replays |
| [desktop/](desktop/README.md) | The X desktop layer: JWM, the WebKit browser, video output, HID, rootfs build scripts |
| [usbtrace/](usbtrace/README.md) | USB tracers (generations 2–4) used to reverse the USB stack of the stock firmware |
| [tools/sapp-sessions/](tools/sapp-sessions/README.md) | The build and run scripts of the Linux r5–r48 SAPP boots: the session folders, [`work-k/`](tools/sapp-sessions/work-k/), [`work-share/`](tools/sapp-sessions/work-share/) |
| [tools/usb-code43-research/](tools/usb-code43-research/README.md) | The USB "code 43" research series (2026-11-21/23): clocks/resets, DWC3, EG reverse, comparison with the ZV-E10 |
| [tools/research/](tools/research/README.md) | The LCD path research series (2026-11-24) and the performance/overclocking series (2026-12-04) |
| [tools/kernel/](tools/kernel/README.md) | The H.264 decoder bring-up driver and its tests (r99–r102 and the decoder kits of 2026-12-06/07), the kernel LED stage, the GEVG interface, the build VM |
| [tools/h264-build/](tools/h264-build/README.md) | The scripts of the decoder bring-up chain: static firmware analysis, the software reference, building the decoder kernels and kits, installing onto the camera (2026-12-05 — 2026-12-07) |
| [tools/sd-clock/](tools/sd-clock/README.md) | The SD host clock patch, the emulator trace analysis and the summary (2026-12-06/07) |
| [tools/ui-bench/](tools/ui-bench/README.md) | The desktop stand in QEMU: the host script, the guest script, the background cache-prewarm tests (2026-12-06/07) |
| [tools/dsp/](tools/dsp/README.md) | Capturing the DSP accesses and its interrupt lines in the emulator (2026-12-06) |
| [firmware/](firmware/README.md) | Broadcom radio firmware: where it comes from and why it is not in the tree |
| [release/](release/README.md) | The GitHub Release: the complete SD-card kit, the installer, [`make_release.py`](release/make_release.py) |
| [`out/`](out/) | Evidence and metadata: camera-run logs, LCD diagnostics, the metadata of the r102 kit ([`out/kit-r102/`](out/kit-r102/)), screenshots, the r103 kit metadata ([`out/kit-r103-ui/`](out/kit-r103-ui/)), the decoder kits ([`out/h264-kits/`](out/h264-kits/)), the stock-playback trace ([`out/h264-stock-trace/`](out/h264-stock-trace/)), the stand runs ([`out/ui-bench/`](out/ui-bench/)) — [docs/artifacts.md](docs/artifacts.md) |
| [docs/](docs/) · [guide](docs/status.md) | Status, drivers, build, boot on the camera, pitfalls, roadmap, artifacts, speed-up theories, the on-camera decoder, the SD card speed, the r103-ui kit (RU + EN) |
| [docs/theories](docs/theories.md) | The speed-up theories: the five reasons of the slowness, the SoC accelerator map, boot, the kernel, the video pipeline, the DSP, dangerous operations, owner decisions |
| [docs/h264-decoder-on-camera](docs/h264-decoder-on-camera.md) | The hardware H.264 decoder under Linux on the camera: from power to eight 4K frames, theories of the low speed |
| [docs/sd-card-speed](docs/sd-card-speed.md) | The SD card speed: the chain of causes, the clock patch, what the camera showed |
| [docs/ui-kit-r103](docs/ui-kit-r103.md) | The linux-r103-ui kit: the changes, the QEMU numbers, the verification state, the kit files |
| [docs/autoloader](docs/autoloader.md) | "Overclocking, Linux instead of T-Kernel, the SD autoloader, and 4:2:2/10-bit/HEVC" — an archival theoretical study of 2026-11-15 (RU + EN) |
| [docs/archive/](docs/archive/README.md) | archive of the original research reports: verbatim Russian originals and full English translations (addresses, experiment logs, probes) |

## How it works (boot chain)

1. **ROM / DSC BootLoader** (NOR `0x10000000`): if `SAPP*.BIN` sits in the card root (MBR, first
   partition, FAT12/16/32 or exFAT), it is loaded instead of the firmware. The gate conditions and the
   buttons rule are in the z50-sapp repository: [what-is-sapp.md](https://github.com/n510z/z50-sapp/blob/main/docs/what-is-sapp.md).
2. **SAPP.BIN** (448 B) — reads `LNXSTG.BIN` and starts the `BOOTLOG.BIN` journal.
3. **LNXSTG.BIN** (8 408 B) — reads `ZIMAGE`/`Z50.DTB`/`INITRD.GZ` through the ROM FAT API with CRC32,
   powers up clocks and domains with the `stocknopd` set (the sequence the stock firmware uses at
   startup), strokes the display clock domain (`0x04281030 ← 0x09032C00`, selector 9 = LCD), installs
   the early-label service (`0xA0002000`), switches DDR to 2 GiB. Built by `build_sapp_linux.py` from
   the [z50-sapp](https://github.com/n510z/z50-sapp/blob/main/tools/README.md) repository.
4. **Kernel** Linux 6.1.176 (revision `fdb6fcb41cc7…`) is entered directly — an uncompressed `Image`
   without a decompressor (≈8 s saved), DTB in r2. CPU1 is released from the ROM park `0x04008FF0`
   (BABEBABE marker).
5. **/init (Go)** — mounts devtmpfs/proc/sys, replays the LCD sequence (1082 writes from
   [`lcd_sequence.txt`](lcd_sequence.txt)), writes the card journal, mounts the X desktop when `DESK93.SFS` is present,
   then runs the 60 Hz GUI loop.

In detail: [docs/boot-on-camera.md](docs/boot-on-camera.md).

The first LCD frame before X comes up is the desktop splash (the [`desktop/wallpaper.jpg`](desktop/wallpaper.jpg) wallpaper):

![The desktop wallpaper (`wallpaper.jpg`): a medieval warrior with a sword and a shield — the splash that the desktop layer shows as the first LCD frame before X comes up (the r98 chronology is in z50-cpu-perf).](desktop/wallpaper.jpg)

## Boot timing

The last full labelled measurement is run43 (2026-11-23),
[`out/camera-runs/run43-Z50REPORT.TXT`](out/camera-runs/run43-Z50REPORT.TXT) and [`run43-KERNLOG.TXT`](out/camera-runs/run43-KERNLOG.TXT) `[CAM]`:

| Stage | Time | Note |
|---|---|---|
| decompressor: first instruction → cache on | +7814 ms | eliminated by the direct `Image` in current kits |
| kernel.enter → exec /init | 4.50 s | the same kernel in QEMU: 1.15 s (difference ≈ console to card) |
| exec /init → Run /init | 4.66 s | gap without journal lines, unexplained |
| Run /init → /init ready | 5.57 s | Go startup, mounts |
| first UI frame | 15.57 s from kernel.enter | the LCD was not yet up in r43 |
| journal PIO console → sdhci | ≈24.5 s | the kernel hands the card to the sdhci-milbeaut driver |

The r75 flow ([`out/camera-runs/r75-boot.log`](out/camera-runs/r75-boot.log), [`r75-kernel.log`](out/camera-runs/r75-kernel.log)): `init.enter` at +5 s from kernel
start by the `/init` journal, `lcd.scanout-ready` on the next line, the two-core selftest passes, the
USB console comes up. In the r102 kit the delay before the card is handed to the driver is shortened
by the parameter `z50_stages.sd_handover_ms=3000` ([`out/kit-r102/release/board.dts`](out/kit-r102/release/board.dts)) `[STATIC]`; the
timing above uses r102 init with a different kernel. The original r102 combination lacks a separate timing here. Up to r98 the card
appeared in the kernel at the 25th second and the desktop was ready about 2:10 after power-on — the
analysis is in [z50-cpu-perf](https://github.com/n510z/z50-cpu-perf/blob/main/docs/sd-card-bottleneck.md) `[CAM]`. The speed-up plan —
[docs/roadmap.md](docs/roadmap.md).

The r99–r100 budget by the `/init` labels `[CAM]`: kernel → `/init` 6.0 s; the verification of the
215 MiB base layer — 46.6 s; the media-layer assembly — 21.5 s; mounting 3.9 s; the X start — 42.7 s;
`x11-ready` ≈ +122 s from kernel entry. The r103-ui kit reorders the steps (the images are mounted
before verification, the media layer is a single file) — the `x11-ready` estimate is ≈ 55 s, not
measured on the camera; details are in [docs/theories.md](docs/theories.md), section 6.

## Quick start for the historical kits

### QEMU stand (PC, no hardware)

Requires `qemu-system-arm`, Go 1.22+ (built with Go 1.24), Python 3 and the Debian package
[`linux-image-6.1.0-50-armmp_6.1.176-1_armhf.deb`](https://deb.debian.org/debian/pool/main/l/linux/linux-image-6.1.0-50-armmp_6.1.176-1_armhf.deb)
(SHA-256 `ddd1d8dd0c6beabb9eb96bcfab26549eb30c63331bae31de481ffae4af0e982a`). The kernel and the stand
image are not stored in the repository — they are built from the repository root:

```sh
GOOS=linux GOARCH=arm GOARM=7,softfloat CGO_ENABLED=0 go build -trimpath \
  -ldflags='-s -w' -o out/z50-gui .
python3 pack.py
dpkg-deb --fsys-tarfile linux-image-6.1.0-50-armmp_6.1.176-1_armhf.deb > data.tar
python3 pack_qemu.py data.tar
python3 smoke.py "$(command -v qemu-system-arm)" --profile single
python3 smoke.py "$(command -v qemu-system-arm)" --profile smp
python3 smoke.py "$(command -v qemu-system-arm)" --profile full --card
```

Or [`./run-qemu.ps1`](run-qemu.ps1) (PowerShell): builds and runs the stand (two Cortex-A7, 512 MiB), where the same
Go code works through `/dev/fb0` and evdev.

![The Go shell on the QEMU stand: System/Input/Bluetooth tabs, "Online CPUs: 0-1", "RAM 38 / 2011 MiB used". This is the PC stand, not the camera: the kernel version 6.1.0-50-armmp is reported by the Debian package, on the camera 6.1.176 runs.](out/desktop.png)

*A stand screenshot: the `z50-gui` shell under the Debian kernel on the emulator. The repository has
no photograph of the camera screen running Linux.*

The Input page of the same shell — as a layout preview made on the PC:

![A layout preview of the Input page of the "Z50 / Linux" menu, 720x480: the Input tab is selected, "Input devices: 0", the hints "D-pad / stick: move pointer" and "OK / Enter / A: click. Tab: next page.". This is `preview.png` from the `linux-r49-native720` kit folder (2026-11-27) — a menu-page layout made on the PC, not a capture from the camera; hardware validation was still pending in the kit manifest.](out/menu-input-preview.png)

**Building the Go package needs three files that are not in the repository.** Without them `go build`
stops with an error (no `font.bin`):

- `usb_recovery_linux.go` — the USB gadget watchdog called from [`main_linux.go`](main_linux.go); the only copy lives in
  the sibling repository: [`../z50-sapp/usb_recovery_linux.go`](https://github.com/n510z/z50-sapp/blob/main/usb_recovery_linux.go);
- `font.bin` (182 020 B) and `lcd_reference.bin` (1 036 800 B) — a raster font and a reference frame
  captured by the NKA application [`nka/lcdref.c`](nka/lcdref.c) from the running stock firmware; they are embedded
  into the binary by the `//go:embed` directives in [`ui.go`](ui.go) and [`lcd_diagnostic_linux.go`](lcd_diagnostic_linux.go).

### Kernel and card kit for the camera

The kernel is built on a separate Linux machine with the `arm-none-eabi-` cross compiler: a clean
Linux 6.1.176 tree plus the patches, the configuration and [`z50-stages.c`](z50-stages.c) from this repository. The
card kit is built by [`build_lcd_release.py`](build_lcd_release.py), but that needs files which are not in the public
repositories (the stock firmware image, the r48 base build, the desktop layer). A build from sources
therefore cannot yet be reproduced from the repositories alone; take the ready kit from the GitHub
Release. The full list of inputs and steps — [docs/build.md](docs/build.md).

The r103-ui kit and the decoder kits are built by a variant of the same builder — [`build_linux2.py`](build_linux2.py)
(in the repository root); the command and the inputs are in [docs/build.md](docs/build.md) and
[docs/ui-kit-r103.md](docs/ui-kit-r103.md), section 7.2.

## Related repositories

- [z50-open-gate](https://github.com/n510z/z50-open-gate/blob/main/README.md) — open gate, LUT hooks and tables
- [z50-linux](README.md) — this repository: Linux on the camera
- [z50-qemu-emulator](https://github.com/n510z/z50-qemu-emulator/blob/main/README.md) — the camera emulator (Unicorn/QEMU model of the Z50)
- [z50-sapp](https://github.com/n510z/z50-sapp/blob/main/README.md) — the SAPP loader (`SAPP.BIN`, `LNXSTG.BIN`), the ROM card path, camera rescue, `usb_recovery_linux.go`
- [z50-firmware-re](https://github.com/n510z/z50-firmware-re/blob/main/README.md) — firmware reverse engineering: container, modules, USB debugging
- [z50-ghidra](https://github.com/n510z/z50-firmware-re/blob/main/z50-ghidra/README.md) — the Ghidra project, symbols, analysis scripts
- [z50-apps-menu](https://github.com/n510z/z50-apps-menu/blob/main/README.md) — the NKA application platform and the apps menu of the stock firmware
- [z50-h264-codec](https://github.com/n510z/z50-h264-codec/blob/main/README.md) — the hardware H.264 codec
- [z50-cpu-perf](https://github.com/n510z/z50-cpu-perf/blob/main/README.md) — CPU and SD-card performance, overclocking
- [nikon-research-landscape](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/README.md) — overview of the Nikon research landscape
- [z50-firmware-reconstruction](https://github.com/n510z/z50-firmware-reconstruction/blob/main/README.md) — a readable C reconstruction of the EG module by verified contracts, the symbol map with evidence classes, the EG-RECON image with self-tests

## Credits

The project stands on free software: the Linux kernel (including mainline Milbeaut M10V support), Go,
QEMU, Unicorn Engine, Debian GNU/Linux, Buildroot, BlueZ, dtc. The SAPP card path method was learned
from the work of WonderLantern (z5-sapp-rescue, z30-sapp); see the credits in
[z50-sapp](https://github.com/n510z/z50-sapp/blob/main/README.md).

## License and rights

This repository is published under a free license, **GNU GPL v3.0 or later**
(`GPL-3.0-or-later`); the license text is the [LICENSE](LICENSE) file in the
repository root. The license covers the own materials: the Go code, the Python
and shell scripts, the kernel patches, the sources of [`desktop/`](desktop/) and the desktop
wallpaper, the documentation and the stand data. Files without their own SPDX
header are covered by the repository license.

- Files carrying an explicit license header keep it: [`usbtrace/`](usbtrace/) — SPDX
  `GPL-3.0-or-later` (24 files); the header matches the repository license.

Files that carry another license keep it and are not relicensed:

| Files | License | Origin |
| --- | --- | --- |
| 19 files carrying the `GPL-2.0` header: [`z50-stages.c`](z50-stages.c) and [`z50-stage-led.patch`](z50-stage-led.patch) in the root, [`tools/kernel/z50-stage-led.patch`](tools/kernel/z50-stage-led.patch),
  [`tools/kernel/z50_h264_platform.c`](tools/kernel/z50_h264_platform.c), [`tools/kernel/src/include/linux/z50-stage.h`](tools/kernel/src/include/linux/z50-stage.h), [`tools/research/socionext-lcd/a5-lcd-controller/src/nikon-z50-fb.c`](tools/research/socionext-lcd/a5-lcd-controller/src/nikon-z50-fb.c),
  copies of [`z50-stages.c`](z50-stages.c) in [`tools/sapp-sessions/session-2026-11-23-r45/`](tools/sapp-sessions/session-2026-11-23-r45/) and [`session-2026-11-23-r46/`](tools/sapp-sessions/session-2026-11-23-r46/), ten files of [`tools/sapp-sessions/work-k/`](tools/sapp-sessions/work-k/)
  (Milbeaut driver fragments) and [`tools/usb-code43-research/fix-2026-11-21/round2/planb/dbgfs_main.c`](tools/usb-code43-research/fix-2026-11-21/round2/planb/dbgfs_main.c) | GPL-2.0 | own code for the Linux kernel and kernel driver files; headers kept |
| [`tools/research/socionext-lcd/a2-emulator/src/encmodel.h`](tools/research/socionext-lcd/a2-emulator/src/encmodel.h), [`encmodel_test.c`](tools/research/socionext-lcd/a2-emulator/src/encmodel_test.c) | GPL-2.0-or-later | own files, headers kept |
| 12 files in [`tools/research/`](tools/research/), [`tools/sapp-sessions/`](tools/sapp-sessions/) and [`tools/usb-code43-research/`](tools/usb-code43-research/) | GPL-3.0-or-later | own files, headers kept |

Third-party parts keep their licenses and are not part of the tree: the [Linux kernel](https://www.kernel.org/)
(GPL-2.0) — only patches to it; [Debian](https://www.debian.org/license) — packages for the stand and
the desktop; [Buildroot](https://buildroot.org/) and [BlueZ](http://www.bluez.org/); [QEMU](https://www.qemu.org/)
(GPL-2.0); [Go](https://go.dev/LICENSE) (BSD-3-Clause); [Unicorn Engine](https://www.unicorn-engine.org/)
and [Keystone](https://www.keystone-engine.org/) (GPL-2.0) — used by tests. The Broadcom/Cypress
radio firmware is proprietary and is extracted from the stock firmware image —
[firmware/README.md](firmware/README.md).

The desktop wallpaper and the pictures and frames of this research (including the
frames showing a room interior) are published under the repository license by the
maintainers' decision of 2026-12-06.

Anyone reusing the materials must name this repository and the original
repositories and projects listed in the Credits section.

## Provenance

workspace: [`линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102) — the project working tree: sources, scripts, logs (2026-11-20 — 2026-12-07)
workspace: [`линукс/out/linux-r102`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/linux-r102) — the r102 kit folder; its text metadata is copied into out/kit-r102/ (2026-12-05)
workspace: [`линукс/kernel`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/kernel) — kernel patches, configurations and z50-stages.c, copied into the repository root (2026-11-20 — 2026-12-04)
workspace: [`linux2`](research-2026-12/linux2-r103/) — the source tree of the linux-r103-ui kit, the QEMU stand and the r103 documents (2026-12-06 — 2026-12-07)
workspace: [`линукс/out`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out) — the h264-linux-* decoder kits, the stock-playback trace, the camera logs of 2026-12-06 — 2026-12-07 (copied into out/h264-kits, out/h264-stock-trace, out/camera-runs)
tmp: C:\tmp\z50-h264-build — the scripts of the decoder bring-up chain, copied into tools/h264-build/ (2026-12-05 — 2026-12-07)
workspace: [`линукс/usbtrace`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/usbtrace) — the USBTRACE2/3/4 documents and state notes, copied into usbtrace/ (2026-11-22 — 2026-11-23)

## Update 2026-12-16

What was added after Dec 07 and where (in Russian): [UPDATE-2026-12-16.ru.md](UPDATE-2026-12-16.ru.md). Collection-wide summary: [../GAPS-AUDIT.md](https://github.com/n510z/z50-open-gate/blob/main/collection/GAPS-AUDIT.md).

## Guides and document catalogue (2026-12-16)

[GUIDE.md](GUIDE.md) — install, start, games, build; [DOCS-INDEX.md](DOCS-INDEX.md) — all documents by topic.
