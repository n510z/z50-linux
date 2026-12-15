# Roadmap: plans and estimates (NOT verified on the camera)

> **Update to the early report.** The 2.1 fps figure comes from the early hardware test on December 6–7. After clock setup, submission-to-ready times in two eight-frame tests correspond to 42.1 fps without display. Under Linux on the camera, z50play4k presented 117 frames from a 4K MOV in 5.488 s (21.3 fps) in a short test and 404 in 22.795 s (17.7 fps) in a full pass of the same file. [Measurements and logs](dec2026/4K-PLAYBACK.md)

[Русская версия](roadmap.ru.md)

Everything here is **plans and estimates [HYP]** unless stated otherwise; no item
of this document was ever run on the camera; what has already been done and
verified is in [status.md](status.md). The order of work and the open
decisions — at the end.

## 1. Boot speed (candidates)

| # | Change | Where | Expected effect | Risk |
|---|---|---|---|---|
| Q1 | `loglevel=3` instead of 7; the early z50card console writes only to the ring until panic | DT bootargs, [`z50-stages.c`](../z50-stages.c) | 1.5–3.5 s [HYP] (camera 4.5 s / QEMU 1.15 s) | low |
| Q2 | `-Os` → `-O2` (`CONFIG_CC_OPTIMIZE_FOR_PERFORMANCE`), `-mtune=cortex-a7` | config, [`build-kernel.sh`](../build-kernel.sh) | 5–15 % of initcalls and the Go startup [HYP] | low |
| Q3 | Defer non-essential starts (the Wi-Fi probe, X) until first use | [`main_linux.go`](../main_linux.go) | earlier first frames | low |
| Q4 | Shorten the LCD-replay pauses (2 ms × 1082 ≈ 2.2 s): down to 0.3–0.5 ms or grouped | [`lcd_linux.go`](../lcd_linux.go) | 1–2 s [HYP] | medium: the pauses may have been tuned empirically |
| Q5 | Remove pr_notice from the hot path | patches | 0.1–0.3 s [HYP] | zero |
| D1 | Slim the multi_v7 config (2453 lines → a board minimum) | config | 0.5–1.5 s of initcalls [HYP] | medium |
| D2 | `CONFIG_THUMB2_KERNEL=y` (32 KB I-cache, no L2) | config | 10–30 % of initcalls [HYP] | medium: patch regression |
| D3 | PREEMPT instead of PREEMPT_NONE | config | a more responsive UI, boot +0.1–0.3 s [HYP] | low-medium |
| D4 | Bring the display up in the loader (LNXSTG) | `sapp/build_sapp_linux.py` | 1–2 s out of /init [HYP] | medium-high |
| D5 | `CONFIG_PERF_EVENTS` + ARM PMU | config | 0 direct; an instrument | low |
| SD1 | The card clock 12.5 → 25/50 MHz (the reference in `z50_sd_clocks` + the driver limit) | [`tools/sd-clock/sd-clock.patch`](../tools/sd-clock/sd-clock.patch) | −22…−26 s of boot `[CALC]` — only if the bottleneck is the clock; first “Step 0” without a rebuild | card read errors |

Already done (do not repeat): the direct uncompressed Image instead of the
decompressor (−8 s); the initramfs is small (unpack ~40 ms); no modules. In the
r103-ui kit (verified in QEMU, not accepted on the camera as a kit): images are
mounted before verification, the media layer is a single file, `sd_handover_ms=1000`,
pauses in the polling loops, damage rectangles, a shorter click, “Settings” started
in advance — [ui-kit-r103.md](ui-kit-r103.md).

## 2. UI smoothness

| # | Change | Effect |
|---|---|---|
| S1 | Double buffer + flip: two banks inside the `0xDFC00000` window (4 MiB is enough), update `GRSA0[0]` `0x20146440`/`GRASA0` `0x201464C0` + RPGEN `0x20145224=1`; fallback — copy inside the VF window (poll INTF `0x20145214` bit 16) | no tearing |
| S2 | An IRQ 143 (SPI 111 VF) handler in the kernel (uio/char-dev in the z50-stages.c style) | an exact flip moment |
| S3 | Damage-driven X scan (an event instead of 1/15 s) | less load |
| S4 | A fast YYUV encoder: integer formulas over pixel pairs without bounds checks | 1.5–2.5× the blit [HYP] |
| S5 | A cache of rasterized strings/glyphs | fewer copies |
| S6 | Render in a separate thread (GOMAXPROCS=2 already) | smoother under the X desktop |
| S7 | ACTLR L1PCTL=3 — **already in effect** [CAM]; do not "fix" it back | — |
| S8 | A 50 ms touch debounce | flicker protection |

## 3. HDMI (8 steps; steps 1–4 read-only)

1. Un-park the domains: `poke 0x04281238 0x00020000` (0x04281038.17),
   `poke 0x04281240 0x00002000` (0x04281040.13); verification reads restricted
   to `0x20160414`/`0x20160600`. The known risk: reading without a clock froze
   the system before.
2. The clock map: find the CLKSEL feeding the HDMI coder (a stock snapshot
   with a cable connected — an LCDSNAP-style NKA app).
3. Hot-plug/EDID: poll `0x20160414` on cable events; commands/replies
   `0x2017F810/850 → 0x2017F8C0/C4` (the DisSvD00 service, ISR `0x10268efc`).
4. Instance selection: the main question — a second JDSDISP instance (then
   LCD+HDMI at once) or the same DCORE with IFS 1→2 (then not possible).
5. DCORE timings: IFS=2 in reset, CEA 720x480p59.94 (HCYC=858, VCYC=525) or
   1280x720p60, POLSEL, DOMD from `__jdsdisp_hdmi.h` + the stock words.
6. The OSD layer: YYUV+alpha on GRCH0 of the chosen instance (the LCD method).
7. Frame IRQs: with IFS=2 the frame flag is on SPI 112 (Linux intid 144);
   INTF.VF polling is enough.
8. Output format: the MILB HDMI TX supports YCC422/RGB444 8/10 bits; start
   with 8-bit 480p.

## 4. Sensor capture (strategies A–D)

The whole pipeline is known from statics: sensor 5568x3712 → the T1/T2
resizer `0x20069000` → IMP `0x20380000` → DDR slots (4K `0x82800000` stride
`0x11A8000`; the preview channel `0x20069300`, slots `0x87CB1400`). The sensor
port is serial channel 8 of USIO, `0x2C0A0800` (frame
`0x81,addr_hi,addr_lo,data…`). The capture island is group 3 of the
`0x04287000` controller (the loader does not enable it: status `0x34` versus
the stock `0x3C`).

- **B (recommended first):** replay of capture sequences captured from the
  stock firmware — the method that made the LCD work. Needs a stock CAPSNAP
  snapshot with live view running (0x2006xxxx, 0x2C0Axxxx, the slots) +
  enabling island 3 (the ready experiment: `0x04287000 ← 0x3100`, `+0x10 ←
  0xA1`, wait, `+4 ← 1`).
- **D:** an NKA application next to a live EG pushes frames into a ring buffer
  in an agreed DDR window; Linux reads the ring (the AMP school of GoPro GP1 /
  Pentax K-3 III Mono).
- **A:** the stock EG as a "camera server", Linux reads its pools (needs a
  non-destructive entry into Linux — the LINUXAPP path; the code is written,
  never executed).
- **C:** a real V4L2 driver from the vendor headers (`jdsraw.h`,
  `__jdsraw3a.h`, `__jdsrdma*.h`); the M10V BSP has no capture drivers.

Order: B → D → A/C.

## 5. Browser / YouTube (the verdict)

- Chromium/Firefox — **no**: soft-float builds do not exist, armhf does not
  execute (hard-float ABI), and the CPU is weak: 2×A7 @ 400 MHz without NEON
  ≈ 0.22× a Raspberry Pi 2 in raw DMIPS, and media operations without NEON are
  another ×2–5 slower [HYP].
- Realistic: NetSurf-fb (no X), WebKitGTK armel (10–60 s per page [HYP]); the
  WebKit X desktop we built works in QEMU (r93–r95), never carried to the
  camera.
- The YouTube path: our Go UI + yt-dlp/Invidious + mpv: H.264 360p ≈ 23 fps,
  480p ≈ 13 fps [HYP, never measured]; audio via Opus (AAC in ffmpeg is float,
  on soft-float it would eat 25–50 % of a core [HYP]). 720p+ only through the
  hardware decoder (`0x24070000`, the `DECEVENT_*` events; see the sibling
  `z50-h264-codec`); the decoder has been brought to eight 4K frames on the
  camera (2.1 fps), the video-pipeline plan is in [theories.md](theories.md),
  section 9.
- The VFP/NEON replacement arsenal: integer paths, LUTs, both cores, Thumb-2,
  PMU profiling (enable `CONFIG_PERF_EVENTS`).

## 6. Hardware media blocks (from the audit)

| Block | Base | IRQ | State of knowledge |
|---|---|---|---|
| H.264 encoder | `0x24070000` | 78, 106 | the only one with a measured interface (89 config records); the DMA protocol is not yet "frame→bitstream" |
| H.264 | The 2.1 fps figure comes from the early hardware test on December 6–7. After clock setup, submission-to-ready times in two eight-frame tests correspond to 42.1 fps without display. | [Measurements and logs](dec2026/4K-PLAYBACK.md) `[CAM]` |
| JPEG | not found | 73/74 | the SDK `jdsjp7.h` |
| ISP/IIP | IMP0 `0x20380000`, IMP1 `0x203C0000` | 70 | a tiled coprocessor; the stock LUT hooks are known |
| Capture | `0x20060000` | 87/89/90/92 | see §4 |
| DMA | mainline dtsi | XDMAC 13–16, HDMAC 110–125 | ready GPL drivers of the same family exist (m10v BSP/mainline) |
| Audio | not mapped | 135/136 | nothing |

## 7. Open decisions

The full list of 24 decisions with the state of 2026-12-07 is in
[theories.md](theories.md), section 13.

1. Priority: a "fast and smooth terminal" (Q1–Q4, S4, S1) vs "camera-ness" (§4)
   vs YouTube/decoder.
2. Permission for read-only camera experiments: a fresh r95/r102 timing, a
   loglevel 7/3 pair, HDMI domain un-parking + reads, CAPSNAP, reading the
   live-view slot from an NKA app.
3. Downloading Debian armel packages (NetSurf, mpv, ffmpeg, weston) — yes/no.
4. A Thumb-2/-O2 build with patch regression.
5. HDMI experiments of steps 4+ (writes into un-clocked blocks — risky).
6. Continue or shelve the overclocking topic.
7. Accepting the r103-ui kit on the camera.
8. One combined kernel rebuild.
9. The card clock 25 MHz (“Step 0” first).
10. Enabling the GEVG clocks and power and the “rectangle” test.

## 8. Order of work (2026-12-07)

Stages 0–6 with the expectations and the requirements are in
[theories.md](theories.md), section 3. The three nearest steps:

- accept the r103-ui kit on the camera;
- one combined kernel rebuild (the speed package + the V4L2 options + the GPIO interrupts);
- the decoder speed and the frame output to the display video layer.

## Provenance

workspace: [`линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102) — the project working tree: the plans and estimates come from the research journals of 2026-11-20 — 2026-12-07; the vendor SDK headers (`__jdsdisp_hdmi.h`, `jdsraw.h`, `__jdsrdma*.h`, `jdsjp7.h`, `h264_decode.c`) are quoted from the local copy in the working tree
workspace: [`linux2/docs`](../research-2026-12/linux2-r103/docs/) — the r103 plans and decisions (2026-12-06 — 2026-12-07)
