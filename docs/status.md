# Status: proven vs planned

> Historical r75–r103 snapshot except for explicitly updated measurements. Later speaker, DMA, gamepad and browser tests are in the [README](../README.md).

[Русская версия](status.ru.md)

Every fact carries an evidence class. The summary table without addresses is in the [README](../README.md).

| Tag | Meaning |
|---|---|
| `[CAM]` | confirmed on the physical camera (log lines, files, register reads) |
| `[QEMU]` | executed by real firmware or kernel code in QEMU — not on the camera |
| `[UNI]` | executed in Unicorn / on a stand with stub services |
| `[STATIC]` | derived from image bytes, disassembly, decompiled C, sources and configs — not executed |
| `[HYP]` | hypothesis, unverified |
| `[PLANNED]` | planned, not done |
| `[SDK]` | vendor documentation or sources of the same IP (the M10V family) |

## The hardware baseline

- CPU: 2 × Cortex-A7 r0p5 @ 400 MHz (constant; no PLL found in either the loader or EG — a scan of
  CGU constants, the DSC BootLoader dump and HWPROBE-4 TOP-register reads produced zero candidates)
  `[CAM]` `[STATIC]`.
- Caches: L1 32K I + 32K D per core; **no L2**. L1 prefetch is enabled under Linux: ACTLR = `0x6040`
  (L1PCTL=3 + SMP) on both cores in all logs (memcpy 139→398 MB/s); the stock EG zeroes L1PCTL
  instead (`0x1002BCE0`) `[CAM]`.
- **VFP/NEON are absent** (CPACR/NSACR cp10/cp11 RAZ/WI; the only EG routine writing CPACR is the
  disabler at `0x10035708`); KERNLOG: "VFP support v0.3: not present"
  (`out/camera-runs/run43-KERNLOG.TXT`) `[CAM]` `[STATIC]`. All userland is armel soft-float.
- RAM: 2 GiB DDR (after `--ddr2g`); the SoC is a Socionext Milbeaut M-10V, "EXPEED 6".
- The PMU counts (`BY_PMU=4000` in HWPROBE), but `CONFIG_PERF_EVENTS` is off `[CAM]` `[STATIC]`.
- Further facts about the CPU, the clocks and the overclocking attempts — in the performance research:
  [proven-cpu-facts](https://github.com/n510z/z50-cpu-perf/blob/main/docs/proven-cpu-facts.md),
  [overclock-dead-ends](https://github.com/n510z/z50-cpu-perf/blob/main/docs/overclock-dead-ends.md).

## Proven on the camera

| Subsystem | Fact | Evidence |
|---|---|---|
| Card boot | the SAPP gate in ROM, FAT12/16/32 + exFAT, MBR, first partition | r48+; the r102 files were delivered to the card over USB and verified — [`out/camera-runs/r102-usb-install.txt`](../out/camera-runs/r102-usb-install.txt) `[CAM]` |
| SMP | both cores; CPU1 is released from the ROM park `0x04008FF0` (BABEBABE) | r75 `stage=selftest.pass cpus=2` — [`out/camera-runs/r75-boot.log`](../out/camera-runs/r75-boot.log), [`r75-kernel.log`](../out/camera-runs/r75-kernel.log) `[CAM]` |
| 2 GiB RAM | "Linux RAM: 58 / 2001 MiB used" | r75 `[CAM]` |
| LCD picture | YYUV 720x480, scanout `0xDFC00000`, a 1082-record replay | r75 `stage=lcd.scanout-ready`; r102 `lcd-init PASS` — `out/logs/lcd-*`, [`out/camera-runs/verified-lower-map-lcd.txt`](../out/camera-runs/verified-lower-map-lcd.txt), [`r102-nv16-camera.txt`](../out/camera-runs/r102-nv16-camera.txt) `[CAM]` |
| USB console | CDC ACM ttyGS0 (the fix: bit 3 in `0x2B000004` = EXIU EISRCSEL) | all December logs; the r45 note in [`out/kit-r102/manifest.json`](../out/kit-r102/manifest.json) `[CAM]` |
| File install over USB | `bt_console.py install`, sha256 of every file, then a power cycle | [`out/camera-runs/r102-usb-install.txt`](../out/camera-runs/r102-usb-install.txt) `[CAM]` |
| Wi-Fi | wlan0, DHCP, DNS, HTTP (Go client) | `out/camera-runs/r92-wifi-internet.txt` (2026-12-04) `[CAM]` |
| Keys (EX MCU) | key events, family 1 | r75 `stage=radio.wait-for-input-and-usb` `[CAM]` |
| Card journal | KERNLOG.BIN is written by the kernel itself through PIO SDHCI until the card is handed to the driver | run43 [`out/camera-runs/run43-Z50REPORT.TXT`](../out/camera-runs/run43-Z50REPORT.TXT) `[CAM]` |
| Local video on the camera | VLC with the software decoder: 192 decoded frames in 33.6 s, first frame at 12.2 s, massive drops ("computer too slow") | [`out/camera-runs/r100-hardware-local-video.txt`](../out/camera-runs/r100-hardware-local-video.txt) `[CAM]` |
| NV16 output to the LCD | frames of the test clips were accepted by the video layer (`NV16-PASS`) | [`out/camera-runs/r102-nv16-camera.txt`](../out/camera-runs/r102-nv16-camera.txt) `[CAM]` |
| X desktop | starts, slowly: r98 — `desktop.x11-ready` ≈ 2 min 06 s after power-on; a fresh 2026-12-07 run (the previous r102 init on the kernel with the decoder driver) — `desktop.x11-ready` at 133.7 s after the kernel start (1 min 57 s from the start of the desktop stage) | [`out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt`](../out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt); the r98 timeline is in [sd-card-bottleneck](https://github.com/n510z/z50-cpu-perf/blob/main/docs/sd-card-bottleneck.md) `[CAM]` |
| H.264 | The 2.1 fps figure comes from the early hardware test on December 6–7. After clock setup, submission-to-ready times in two eight-frame tests correspond to 42.1 fps without display. | [Measurements and logs](dec2026/4K-PLAYBACK.md) `[CAM]` |
| The r99–r100 timeline | `x11-ready` ≈ +122 s from kernel entry: the base-layer verification 46.6 s, the media-layer assembly 21.5 s, the X start 42.7 s | [theories.md](theories.md), section 6 `[CAM]` |
| Bluetooth: UART + patchram | UART_2 straight from the A7, ARM926 held in reset; all patch records and the post-launch requests at 115200 with RTS/CTS (r82) | r77–r82; notes in [`out/kit-r102/manifest.json`](../out/kit-r102/manifest.json) (no separate BT logs in the repository) `[CAM]` |
| Boot timing | run43: see [boot-on-camera.md](boot-on-camera.md) | `out/camera-runs/run43-*` `[CAM]` |

![The LCD reference frame: the stock firmware menu ("MOVIE SHOOTING MENU"), 720x480. Captured by the LCDREF NKA application inside the running stock firmware on 2026-11-27 and stored as `out/menu-yyuv.png`. This is not a picture of Linux: the frame shows the panel format (YYUV) that Linux then replays. The repository has no photograph of the camera screen running Linux.](../out/menu-yyuv.png)

The Input page of the same menu — as a layout preview made on the PC:

![A layout preview of the Input page of the "Z50 / Linux" menu, 720x480: the Input tab is selected, "Input devices: 0", the hints "D-pad / stick: move pointer" and "OK / Enter / A: click. Tab: next page.". This is `preview.png` from the `linux-r49-native720` kit folder (2026-11-27) — a menu-page layout made on the PC, not a capture from the camera; hardware validation was still pending in the kit manifest.](../out/menu-input-preview.png)

## Proven in QEMU — not on the camera

- The X desktop: Xvfb + JWM + WebKit, `x11-ready` at +45 s (r93/r94) `[QEMU]`;
- HID pairing of a keyboard, mouse and gamepad (r83/r94) `[QEMU]`;
- the desktop VLC/video pipeline (r96–r99) `[QEMU]`;
- the `smoke.py` set (single/smp/full, the card exercise, the exFAT scenarios) `[QEMU]`;
- the linux-r103-ui kit: boot, dragging a window by its title bar (15 of 15 positions), a click,
  “Settings” on a tap at 0.24 s, the zombie reaper, 38 Go tests as PID 1 — series 2 of the stand on
  build kit-5 `[QEMU]`; the final build kit-7 without runs — [ui-kit-r103.md](ui-kit-r103.md)

## Not working, not started or unconfirmed

| Item | State | What is known |
|---|---|---|
| HDMI | not working: domains parked | blocks `0x2016C000`/`0x2017F800`/`0x20160600`, IRQ 132/133, IFS=2; the 8-step plan is in [roadmap.md](roadmap.md) `[STATIC]`; the open question is whether HDMI has its own JDSDISP instance |
| Sound in r102 | no driver. [Later tests](../README.md) | zero sound options in [`out/kit-r102/release/kernel.config`](../out/kit-r102/release/kernel.config) and the DT; IRQ names 135/136 AUDIO_IF `[STATIC]` |
| Backlight PWM | no | the timer counter `0x2C01110C` does not tick; brightness is currently GPIO p9 b1 at max; the stock/Linux channel-0 differences are known (`+0x24`, `+0x30`) `[CAM]` `[STATIC]` |
| Sensor capture | nothing in Linux | the whole pipeline is known from statics (port `0x2C0A0800`, capture `0x20060000`, IMP `0x20380000`, DDR slots); the capture island (group 3) is switched off by the loader; strategies A–D in [roadmap.md](roadmap.md) `[STATIC]` `[PLANNED]` |
| Touch panel in r95 | a worker in the tree ([`panel_touch_linux.go`](../panel_touch_linux.go)), the r95 kit built | not confirmed on the camera `[HYP]` |
| Internet from the desktop programs | unconfirmed | r100: three HTTP requests ended in a timeout (curl rc=28) — [`out/camera-runs/r100-hardware-internet.txt`](../out/camera-runs/r100-hardware-internet.txt); the Go client check passed in r92 `[CAM]` |
| YouTube on the camera | not working | r100: the test failed with `RuntimeError: field is not writable` in `browser.py` — [`out/camera-runs/r100-hardware-youtube.txt`](../out/camera-runs/r100-hardware-youtube.txt) `[CAM]` |
| VSYNC / double buffering | no | one buffer, IRQ 111 unhandled, RPGEN unused `[CAM]` |
| Overclocking | no verified path | the CPU PLL was not found; see [overclock-dead-ends](https://github.com/n510z/z50-cpu-perf/blob/main/docs/overclock-dead-ends.md) `[CAM]` `[STATIC]` |
| 4K 29.97 without drops | The full pass skipped 97 of 501 frames. | [Measurements and logs](dec2026/4K-PLAYBACK.md) `[CAM]` |
| GEVG (2D accelerator) | never run on the camera | base `0x20180000`, the submit ports `0x10D0`/`0x10E0`, IRQs SPI 97–99; the power register is not found; the list submission was verified in Unicorn `[UNI]` `[STATIC]` — [theories.md](theories.md), section 4.1 |
| Bluetooth module power through the EX MCU | does not switch on | the MCU does not answer family `0x11` — [pitfalls.md](pitfalls.md), item 6 `[CAM]` `[STATIC]` |

## Kernel configuration mismatches

In `out/kit-r102/release/kernel.config`: `CC_OPTIMIZE_FOR_SIZE=y` (-Os), `THUMB2_KERNEL` off,
`PREEMPT_NONE`, `PERF_EVENTS` off, `VFP=y`/`NEON=y` (although the hardware is absent),
`MEDIA_SUPPORT`/`DRM` off (the plan: the hardware decoder) `[STATIC]`. `build_lcd_release.py` checks
the mandatory options at kit build time. The target configuration and the speed package are in
[theories.md](theories.md), section 8; at kit build time the mandatory options are checked by
`build_lcd_release.py` and `build_linux2.py`.

## What we do not know

1. The "LCD clock ↔ capture island (group 3)" link and the CLKSEL3/4 fields — experiments only `[HYP]`.
2. The tick source of PWM channel 0 (selector 0x00) and the brightness register `[HYP]`.
3. Which PLL bit 4 of `0x0426A000` belongs to (EG never reads that word) `[HYP]`.
4. The meaning of `+0x08` and bit 4 of the `0x04287000` block; the engine at `0x20070000`, the block
   `0x20205000` `[HYP]`.
5. The JPEG codec and audio bases — IRQ names only, no addresses; the H.264 decoder base is known
   (`0x24070000`, SPI 78), but its power domain in the PMU controller and the cause of the low speed
   are not found `[STATIC]` `[HYP]`.
6. A full on-camera boot timing of the r9x kits with printk times (a fresh labelled r95/r102 run).
7. The family `0x11` handler inside the EX MCU `[STATIC]`.
8. How can we reduce drops during 4K playback from SD? [Measurements and logs](dec2026/4K-PLAYBACK.md)
9. The true reference clock of the SD host and the cause of the 4.5 vs 11 MB/s discrepancy —
   [sd-card-speed.md](sd-card-speed.md) `[HYP]`.
10. The display frame-sync interrupt number: 79 or SPI 111 `[HYP]`.

## Provenance

workspace: [`linux2/docs`](../research-2026-12/linux2-r103/docs/) — the r103 documents: the index, boot, the accelerators, the kernel, the measurements and the decisions (2026-12-06 — 2026-12-07)
