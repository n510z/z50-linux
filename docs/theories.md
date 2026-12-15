# Theories of acceleration: what slows Linux down on the Z50, what each SoC block can do, and in which order to test it

> **Update to the early report.** The 2.1 fps figure comes from the early hardware test on December 6–7. After clock setup, submission-to-ready times in two eight-frame tests correspond to 42.1 fps without display. Under Linux on the camera, z50play4k presented 117 frames from a 4K MOV in 5.488 s (21.3 fps) in a short test and 404 in 22.795 s (17.7 fps) in a full pass of the same file. [Measurements and logs](dec2026/4K-PLAYBACK.md)

[Русская версия](theories.ru.md)

This document collects in one place what the working reports spread over five topics: the five real causes
of the slowness, the map of the EXPEED 6 SoC hardware blocks and the theories of the gain from each of them,
the boot levers, the kernel configuration, the video pipeline plan, the DSP verdict, the list of the
impossible, the dangerous operations and the decisions that wait for the project owner. Three topics are
covered separately and in more depth: [the H.264 decoder on the camera](h264-decoder-on-camera.md),
[the SD card speed](sd-card-speed.md), [the linux-r103-ui kit](ui-kit-r103.md).

The main rule everything here grew from: **first we measure — then we accelerate**. An optimization is
accepted only on a "before/after" pair in identical conditions; the QEMU stand is good only for such pairs,
because the absolute seconds of emulation are not the camera's seconds. That is why almost every gain below
is an estimate on top of hypotheses, and they are tagged as estimates; what has been confirmed on the camera
is tagged separately.

The state is as of 2026-12-07, around 03:00. The "before" figures were taken on the kits r98–r100; the gains
of the r103 kit were verified in the emulator and are not yet accepted on the camera.

| Tag | Meaning |
|---|---|
| `[CAM]` | confirmed on the physical camera |
| `[QEMU]` | executed by real code in QEMU (TCG emulation) — not on the camera |
| `[UNI]` | executed in Unicorn or on the stand with stub services |
| `[STATIC]` | obtained from sources, disassembly, decompilation, configs, logs — not executed |
| `[HYP]` | a hypothesis, not verified |
| `[PLANNED]` | planned, not done |
| `[SDK]` | documentation or sources of the same IP (the M10V / SC2000 family) |
| `[CODE]` | follows from our code |
| `[CALC]` | a calculation or an estimate from recorded numbers |
| `[EXT]` | an external source |

The tables have a "Status" column. It means: **in the kit** — the code is part of r103; **kernel** — a kernel
rebuild is needed; **decision** — waiting for the owner's decision; **not started**; **done** — done earlier,
no need to repeat it; **deferred** — unpromising, dangerous or blocked; **disputed** — the sources contradict
each other, measure first.

## 1. In short

- **Five causes of the slowness** (section 3): our own polling loops; a cold program start is the CPU; boot
  runs until X starts; +77 ms on every click; the frame is computed and copied to the screen by the CPU.
- **What is already done** (section 3 and [ui-kit-r103](ui-kit-r103.md)): pauses in the polling loops, damage
  rectangles instead of the whole frame, mounting the images before verification, the media layer as one
  file, Settings started in advance, a short click, a background cache warm-up. Verified in QEMU; on the
  camera it was not accepted as a kit.
- **The only real "GPU" for the desktop is GEVG** (section 4.1): a 2D accelerator, the protocol is
  deciphered, in the emulator the list submission matched the stock firmware byte for byte, but it has never
  been started on the camera: the power-enable register was not found. Estimate: a full frame from 20–31 ms
  to 6–13 ms.
- **Video — the hardware H.264 decoder** (section 4.3): eight 3840×2160 frames were decoded on the camera,
  but at 2.1 fps against the stock firmware's 30; the cause has not been found.
- **The DSP is not a GPU and is useless for the desktop** (section 4.6): per the emulator capture, the
  Nikon firmware enables its interrupt lines but does not access the block itself; the compiler exists only
  for CEVA licensees.
- **The CPU is the ceiling of everything else** (section 4.7): 2×Cortex-A7 @ 400 MHz, no FPU/NEON, no L2; no
  overclocking path was found; only integer code paths and offloading work from the CPU help.
- **Boot** (section 6): about 130–137 s to the desktop; r103 brings this down to an estimated 60–73 s; the
  target of 35–45 s is achievable without a kernel rebuild if the card-clock theory is confirmed.
- **Kernel** (section 8): one combined rebuild — the speed package, the V4L2 options for the decoder,
  interrupts instead of polling — gives an estimated 5–15 % on the kernel and X phases and opens the decoder
  driver.
- **What will not happen** (section 10): heavy JavaScript, FPU/NEON, L2, overclocking, DSP programming,
  HEVC — and testing in QEMU what QEMU does not have.

## 2. Baseline numbers of the camera

Kits r98–r100, everything `[CAM]` unless stated otherwise.

| What | Value |
|---|---|
| Power on → ready desktop | ≈ 130–137 s; `x11-ready` ≈ +122 s from entering the kernel; the loader phase was not measured |
| What the boot consists of | kernel → `/init` 6.0 s; verification of the 215.4 MiB base layer — 46.6 s (4.5 MB/s); assembling the 83.8 MiB media layer in tmpfs — 21.5 s (3.9 MB/s); mounting 3.9 s; X start — 42.7 s |
| Key press → Settings | 18.1 s cold start; 0.55–0.61 s for an already open window |
| First browser start | 46.8 s; google.com — 119 s |
| Click | +77 ms of constant delay (12 ms press + 65 ms release) |
| CPU idle | ≈ 200 % of the two cores: the key polling loop 49 %, PID 1 41 %, python3 27 %, Xvfb 21 %, USB 11.5 %, touch 7 % |
| SD card | 3.9–4.5 MB/s on cold reads |
| Desktop frame | a full frame is 20–31 ms on the CPU (an estimate, no frame profile was taken); the ceiling of 25 fps stands in our code |

Two numbers in this table are disputed by the reports themselves: the sum without the python3 meter gives
≈ 180 % of the 200 % (the meter itself contributes), and the Xvfb share may be an artifact of a session with
open windows — the idle needs to be re-measured `[HYP]`.

## 3. The five real causes of the slowness

| No. | Cause | Numbers on the camera | What r103 did | What is next | Status |
|---|---|---|---|---|---|
| 1 | **Our own polling loops** eat more kernel at idle than all the applications together | ≈ 200 % of two cores at idle (see section 2) | the EX MCU exchange — 250 us while the exchange is running and 4 ms in silence; touch 32/64 ms; the USB watchdog every 3 s; instead of comparing the whole frame — an XDamage rectangle ring | estimate: −60…70 % of one core at idle; the effect is visible only on the camera — there is no EX MCU, touch or USB bus there for these loops to poll | in the kit |
| | | | | replace polling with interrupts: `GPIOLIB` + M10V pinctrl (section 8) | kernel |
| 2 | **A cold program start is the CPU**: GTK and Xfce at 400 MHz without FPU and L2, plus reads from the card | Settings 18.1 s; browser 46.8 s; google.com 119 s | Settings is started in advance and minimized; a background page-cache warm-up in idle windows | estimate: cold starts −25…35 % (not measured); next — the kernel speed package, the card clock, hardware JPEG for the wallpaper | in the kit / kernel / decision |
| 3 | **Boot**: 46.6 s of verification and 21.5 s of layer assembly run before X starts | `x11-ready` ≈ +122 s | the images are mounted straight from the card, the hashes are computed in the background; the media layer as one file; the card handed to the kernel in the 1st second instead of the 3rd | estimate: `x11-ready` ≈ 55 s; next — the card clock (estimate −22…−26 s) and the loader (estimate up to −14 s), sections 6–7 | in the kit / decision |
| 4 | **Input**: +77 ms per click, `PREEMPT_NONE` + `HZ_100` | +77 ms on every click | press 5 ms + release 15 ms | estimate: −57 ms per click; input jitter — the kernel speed package (`PREEMPT_VOLUNTARY`, `HZ_250`) | in the kit / kernel |
| 5 | **The frame**: the BGRA→YYUV conversion and the uncached write to screen memory are on the CPU | a full frame is 20–31 ms (an estimate) | not addressed | a cached write to the screen (estimate −2…−4 ms), the `rgba` mode (estimate −10…−15 ms), GEVG (estimate −15…22 ms), sections 4.1 and 5 | decision |

Cause 1 is closed by r103 only by half: the pauses and the rectangles remove our own work, but the three
polling processes remain as long as the kernel has no interrupts on the EX MCU, touch and USB lines. Cause 5
is not closed by r103 at all. Causes 2 and 3 run into the card: while it delivers 4.5 MB/s, any read from it
sits on the critical path.

The order of work adopted in the reports is from the cheap and measurable to the expensive:

| Stage | What to do | Expectation | What is needed |
|---|---|---|---|
| 0 | The r103 userland accelerations | Settings on a tap in 0.55–0.61 s; idle −60…70 % of the kernel; `x11-ready` 122 → 52–58 s (estimates) | write to the card and check on the camera — the owner's decision |
| 1 | Measurements: boot instrumentation via the loader log, CPU snapshots at idle, the frame cost by stages, the cold speed of the card, the `lcd-mode rgba` test | turns estimates into numbers; settles the disputes (xz, the card clock) | the camera; the `sh` and `user` commands are already in the kit |
| 2 | The frame and input path: a cached write to the screen, then `rgba`; the 25 → 30 fps ceiling against the criterion; a Settings page in the camera menu; readahead | −2…−4 ms per frame (the cache), −10…−15 ms (`rgba`, only together with the cache); the X phase −5…15 s (estimates) | the camera |
| 3 | One kernel rebuild: the speed package + the V4L2 options + GPIO interrupts + an SDHCI clock experiment; Thumb-2 as a separate second step | −5…15 % on the kernel and X phases; less input jitter; polling without load (estimates) | the build virtual machine (≈ 2 h for a full build), coordination with the other session |
| 4 | GEVG — the "video card": clock and power → interrupt → a single-rectangle test → a fill and a copy of the frame → direct desktop rendering | −15…22 ms out of the 20–31 ms full frame (an estimate); the CPU is freed; the frame rate will not go above 25 | the camera + a decision on enabling the power |
| 5 | Video and sound: eight frames → a continuous stream → a V4L2 driver → GStreamer `v4l2h264dec` → the frame straight into the display's video layer → a YouTube client; sound — a separate driver | hardware 4Kp30 decode; the CPU is free during video | the camera + a kernel rebuild |
| 6 | The rest by priority: the card clock, the loader, HDMI, sensor capture, video recording, a fast resume from hibernation, the DSP | the card clock −22…−26 s of boot (an estimate, true only if the bottleneck is the clock); the loader up to −14 s (an estimate) | the owner's decisions on each item |

Every expectation in this table is `[CALC]`, except those marked as measured.

## 4. The SoC hardware blocks: what there is and what each gives the desktop

The SoC is a Socionext Milbeaut M-10V ("EXPEED 6"). The interrupt numbering rule is the same everywhere: the
GIC line number = the SPI number + 32.

| Block | Base on the Z50 | Interrupts (SPI) | What it gives the desktop | Proven | Gain | Main risk | Status |
|---|---|---|---|---|---|---|---|
| **GEVG** — a 2D accelerator of the OpenVG 1.1 class | `0x20180000` | 97, 98, 99 | desktop rendering: fills, copies, a blit with color conversion, the cursor, scrolling, text, scaling | the model and Unicorn `[STATIC]` `[UNI]`; it was never started on the camera | a frame 20–31 → 6–13 ms; −30…60 % of the desktop CPU `[CALC]` | the power register was not found; reading without a clock hangs the camera | decision |
| **The JDSDISP display controller**, the LCD instance | LCH `0x20144000`, DCORE `0x20145000`, GRCH0 `0x20146000`, GRCH1 `0x20147000` | 79 or 111 — disputed | an RGBA screen layer, a video layer straight from the decoder banks, a scaler, double buffering, layer blending | the LCD works `[CAM]`; the video layer and `rgba` were not checked on the camera | `rgba` −10…−15 ms per frame; sprites and the scaler "almost for free" `[CALC]` | the vsync interrupt number is unsettled; `0x00034204` for video is not confirmed by a picture | decision |
| **The display controller**, instance 0 (HDMI/EVF) | `0x20140000`; HDMI `0x2016C000`, `0x2017F800`, `0x20160600` | 100, 101; the HDMI frame 112 | a second output — to a TV set | untouched `[STATIC]` `[HYP]` | — | reading `0x2016C000` without a clock killed a session `[CAM]` | decision |
| H.264 | The 2.1 fps figure comes from the early hardware test on December 6–7. After clock setup, submission-to-ready times in two eight-frame tests correspond to 42.1 fps without display. | [Measurements and logs](dec2026/4K-PLAYBACK.md) `[CAM]` |
| **The H.264 encoder** — the second half of the same block | `0x24070000` | 78 + 106 ("the frame is encoded") | video recording | the interface partially `[STATIC]` `[UNI]`; recording works in the stock | nothing for the desktop | the protocol was not brought to "a frame on input — a stream on output"; there is no sensor capture under Linux | deferred |
| **The DSP** — CEVA, computer vision | the windows were not checked | 195–197; TL4 215–216 | nothing | the emulator capture of 2026-12-06: the interrupt lines are enabled, zero accesses to the windows `[QEMU]` | 0 | no image, no compiler, no addresses; the presence in the Z50 instance is not proven | deferred |
| **The CPU** — 2×Cortex-A7 | — | PMU 218 | everything else | FPU/NEON/L2 are absent `[CAM]` `[STATIC]` | overclocking ×1.2–1.64 `[HYP]` — less than offloading the work `[CALC]` | the frequency register was not found | decision (reads only) |
| **JPEG JP7** | the base was not found (a candidate `0x298C0000` `[HYP]`) | 73, 74 | wallpapers without software decode (now ≈ 10 s to the first frame `[CAM]`), photo thumbnails | the API per the SDK `[SDK]` | — | the base is unknown | not started |
| **HEVC** | — | — | — | not declared in the stock Z50 firmware `[HYP]` | — | the `0xE00`/`0xE04` registers do not match a WAVE-class block | do not plan for it |
| **XDMAC** — memory-to-memory | the base was not found | 13–16 | copies and fills without the CPU | the SDK driver [`milbeaut-xdmac.c`](../tools/sapp-sessions/work-k/milbeaut-xdmac.c) `[SDK]` | a copy of 1.38 MB ≈ 3.5 ms `[CALC]` | — | not started |
| **Audio** AUIF/I2S | the base was not found | 135, 136 | sound for video | `[SDK]` | 2–4 weeks of work `[CALC]` | the board codec is unknown | not started |
| **MXIC** — memory access priority | not found | 96 | bus arbitration when the display and the codec work together | `[SDK]` | — | — | not started |
| **Not identified** | — | TL4 215–216, MPO 86, PSPR 88, LLI 95, TM 83, SFLT 92, DAFI 91, MIPU 67/68, IIP 70 | unknown | — | — | — | not started |

### 4.1. GEVG — the only real "GPU" for the desktop

What is known `[STATIC]` (a decompilation of the stock firmware C2.60) and `[SDK]`:

- The base is `0x20180000`. Two command channels: channel 0 — paths, channel 1 — rendering. List submission:
  the list address (offset +4, 8-byte alignment), the length in 8-byte words (+12) and the "doorbell" — a one
  (+0) are written to the port `0x10D0` (channel 0) or `0x10E0` (channel 1). Before the submission,
  `0xFFFF` / `0x0100FFFF` and zero are written to the registers `0x1214` and `0x1298`.
- Readiness: bit 26 of the register `0x58` — "busy". Interrupts: SPI 97 (general), 98, 99.
- The clock — bit 28 of the word `0x04280084` (0 — running, 1 — stopped). The stock firmware requests power
  and clock from the resource controller `0x04281000` over the lines `0x152` (clocks) and `0xe8` (power,
  bits 9 and 0xb). The power-enable register itself was **not found**.
- Channel 1 can do a fill (mode 8), a blit (2), a blit with modulation (14). The destination format:
  RGBA8888, semi-planar Y+UV, `Y0Y1UV` — the screen format, YCbCr 4:2:2 with alpha. The color conversion
  matrix is 3×3 in fixed point. Our list length is limited to 65 536 bytes (the stock's limit is unknown),
  the addresses are physical memory only, an alignment of 8.

What was checked `[UNI]`: the submission interface `z50_gevg_submit.c` (in `tools/kernel/`) was cross-checked
against the firmware on Unicorn — six submissions matched byte for byte on both channels in two modes, four
invalid lists were rejected. GEVG has never been started on the camera; none of the seven known GPL trees of
the family has a driver — there is nothing to port.

The gain theory `[CALC]` on top of `[HYP]`: today a desktop frame is computed by the CPU in 20–31 ms. GEVG
takes the fill, the copy and the color conversion — about 6–13 ms remain; the latency of a large frame drops
by 15–22 ms; at 10 full updates per second about 0.38 of a core is freed, that is −9.5 % of the total
two-core load. The result is ≈ 2–3 times (the old estimate of "3–6 times" is outdated — it was made before
the fast software YYUV encoder). This does not raise the frame rate by itself: the 25 fps ceiling stands in
our code. Before naming a figure, one has to measure once on the camera what a frame consists of — that
measurement has never been made.

The plan and its risks:

1. Enable the clock and the power strictly in the stock order: the line `0x152` → bit 28 of the register
   `0x04280084` ← 0 (keep the other bits — the register is shared) → the line `0xe8` → power (bits 9 and
   0xb) → only after that read `0x20181214` (`0x1214`/`0x1298`). Risk: reading the block without a clock has
   already hung the camera (the HDMI case); the rollback — powering off, in the worst case removing the
   battery. **Waiting for the owner's decision.**
2. A single-rectangle test: channel 0 — begin, a path, commit; channel 1 — the format, the size, the
   address, the fill mode, the color, `DRAW`; a list submission and waiting for bit 26 to clear.
3. A BGRA → YYUV blit with the matrix: a cross-check against the software `encodeXRows`. It closes the
   questions of the color conversion and the YYUV byte order.
4. A driver in the kernel modeled on the decoder driver: coherent DMA memory, a cache flush before the
   submission and a flush of the destination after the interrupt, `interrupts = <0 97 4>` in the device
   tree; as an interim — polling without an interrupt. Samples: `exynos_drm_g2d.c` (two channels — two
   queues), STM32 DMA2D.
5. A full frame by blit, then the cursor, scrolling with a clip, text as glyph paths, scaling and rotation by
   a matrix. There is no hardware rotation in the display controller.

Not found and not understood: the power register; the semantics of `0x1214`, `0x1298`, `0x1248`; the
interrupt handlers 98 and 99; the timeout and the error flag of a list; a queue of more than two tasks; the
real limit of a list; the Nikon color conversion matrix (full-range BT.601 or the studio shift of 16); the
speed of the block itself; cache coherence; what exactly the stock firmware draws through GEVG.

### 4.2. The display controller and the video layer

The LCD instance is laid out with a step of `0x4000`: LCH `+0x0000` (the video layer), DCORE `+0x1000`,
GRCH0 `+0x2000` (the screen layer), GRCH1 `+0x3000`; above — debug, the MIPI DSI transmitter, panel control,
HDMI control. The registers are known from the SDK and from the headers of the stock RTOS `[SDK]` `[STATIC]`;
verify the addresses on the camera, because the offsets were taken from the SC2000.

What works `[CAM]`: YYUV 720×480 output from the reserved memory `0xDFC00000` (4 MiB, stride 1440); LCD
initialization by replaying 1082 writes of the stock sequence with a 2 ms pause; the interrupt register is
read; the `lcd-mode` commands with patterns — but only for the camera menu, the X path does not read them.

Theories and estimates `[CALC]`:

- **The `rgba` mode.** The screen layer accepts RGBA8888 directly (the format register, the component order
  `0x03000102`, stride 2880). Then the BGRA→YYUV conversion on the CPU disappears: −10…−15 ms per frame,
  −40…50 % of the desktop CPU path. The frame is twice as large — 1.38 MB against 0.69. The result is not
  recorded on the hardware: the writes were made in r49, they were checked only in QEMU. A precedent — the
  open-source Ricoh GR III driver with the same values. The rollback is `lcd-mode yyuv`.
- **A cached write to the screen.** Now the screen memory is mapped without cache: 691 KiB are copied in
  4.6–6.9 ms. With the cache — 1.7–2.6 ms plus a cache flush by a `__ARM_NR_cacheflush` call over the
  rectangle boundaries: −2…−4 ms. The coherence with the controller was not checked. Do it only together
  with `rgba`.
- **The video layer.** The controller accepts YCC 4:2:0 straight from the decoder banks — without a single
  copy: the Y and C addresses, the strides, bank switching on the vertical scan, the scaler (1080p → 720×480
  as 3/8 `[HYP]`), alpha and blending with the screen layer on top. The value `0x00034204` was calculated
  from the SDK and is not confirmed by a picture. The estimate is a week of work; this is the "minimal path
  to smooth video".
- **Double buffering and sprites.** Two banks of the screen layer or four banks of the video layer remove
  the copy of 691 KiB (≈ 1.7 ms) from the frame window `[HYP]`; up to ten sprites with their own position,
  size, blinking and raster operations; a second OSD layer on GRCH1.
- **Scanout by interrupt.** Bit 16 of the interrupt register — "a frame". The interrupt number is disputed:
  79 by some data and SPI 111 by others; until it is settled — polling.
- **The LCD replay pause.** 2 ms after every write → 300 us: up to −1.9 s to the splash screen. A
  measurement first: the pause is read from the command line (`z50.pokedelay_us`), it is reversible.
- **HDMI** — an eight-step bring-up and a thirteen-step test plan with a fault map, high risk; the writes
  are not rolled back in any way other than powering the camera off. Only after a separate decision. EDID
  commands are forbidden until the stock firmware handler is deciphered.

Do not touch without need: the `GRALP` registers (0 in the stock, the vendor driver sets `0xFF`) and `GRY2R`
(configured for YYUV).

### 4.3. The H.264 decoder

In detail — in the [separate document](h264-decoder-on-camera.md). Here — only the place of the decoder in
the overall picture.

The block `0x24070000`, SPI 78, a stateful decoder up to 4Kp30, NV12 on the output. On the camera the test
driver brings up the power, the clocks and the reset, loads a table into the microcode memory, opens a
session and decodes frames; eight 3840×2160 frames from the beginning of the clip arrived in the correct
order with the control pixels matching — in 3.74 s, that is ≈ 2.1 fps `[CAM]`. The stock firmware plays the
same clip at 29.97 fps. 99.7 % of the time is between the submission of a frame and the ready signal; the
milliseconds go to everything else.

The theories of the cause (all `[HYP]`, in detail in the decoder document): the clock frequency of the block
is lower than in the stock firmware (the driver only opens gates 6–8 of the word `0x04280080`, it does not
program the divider); the wrong gates are open (bits 0–5 are active in the stock frame phase); slow memory
access (466 ms for 12.4 MB ≈ 27 MB/s); the polling latency — refuted (the gap between readiness and the
submission of the next frame is 22–26 us); one frame in flight (no more than a twofold loss); the block
mode. The nearest steps planned the same evening: measure the maximum pause between the polls, then compare
the clock source and divider and the memory settings with the stock firmware; then — outputting the frame to
the display's video layer.

The gain estimate for the desktop `[CALC]`: software decoding of 720p/1080p30 takes about a core, hardware —
0.1–0.15 of a core. The V4L2 driver and the pipeline — section 9.

### 4.4. The H.264 encoder

The second half of the same block `[STATIC]` `[UNI]` `[SDK]`: the width `0xE00`, the height `0xE04`, the
number of macroblocks per frame `0xC80`, the profile and level `0xE30`/`0xE34`, the GOP size `0xE10`, the
"frame encoded" interrupt SPI 106. Eight bits, 4:2:0; the performance limit of 1.28–1.31 million macroblocks
per second — measured in the stock. A NAL record is 8 bytes: the address is 32 bits, the length is 24 bits
and the type. Recording works in the stock firmware. Not finished: the handshake of the first frame, the
meaning of the register `0x4FC` and of the status bits 16/17. The encoder gives the desktop nothing, and
there is no sensor capture under Linux — deferred. RIBERY as a "related encoder" model is not proven.

### 4.5. JPEG, HEVC, memory-to-memory, sound, bus priority

- **JPEG JP7.** A hardware encoder and decoder are present in the silicon, the API is known from the SDK
  (encoding, decoding, quality, downscaling at decode by 2 and 4 times, marker skipping), interrupts SPI 73
  and 74. The base on the Z50 was not found (a candidate `0x298C0000` `[HYP]`). What it gives: wallpapers
  without software decode — now ≈ 10 s to the first frame `[CAM]` — and fast thumbnails in the file manager.
  Software decoding at 400 MHz without NEON is seconds per megapixel, the hardware is milliseconds. The
  effort estimate is 3–5 days after the base is found.
- **HEVC.** A WAVE-class block is not declared in the stock Z50 firmware; the supposed registers do not
  match. Do not plan for it.
- **XDMAC / HDMAC.** Memory-to-memory copying and a fill without the CPU: a copy of 1.38 MB ≈ 3.5 ms
  `[CALC]`. The SDK has the drivers `milbeaut-xdmac.c`, `milbeaut-hdmac.c`; the base on the Z50 was not
  found (on the debug board — `0x1C250000`; on the Z50 only interrupts 110–125 are known).
- **Sound.** The AUIF/I2S interface per the SDK, interrupts 135 and 136, the clocking "PLL864/125 × {96, 98,
  128}". The base and the board codec are unknown. The path: find the addresses from the sound service of
  the stock firmware, then ALSA SoC with DMA sound; the estimate is 2–4 weeks. An alternative is USB sound
  (1–2 weeks), but it breaks the USB console. For video, earlier than a sound driver, video clocks are
  needed — timestamps from the container. Decoding AAC in fixed point instead of floating point
  (`aac_fixed`, Opus) — so as not to pay 25–50 % of a core for software floating-point arithmetic `[HYP]`.
- **MXIC.** Arbitration of the memory access: the priority of the display and GEVG over the codecs. Needed
  only when the display, GEVG and a codec work at the same time.

### 4.6. The DSP: the verdict

The M10V generation of silicon has a CEVA DSP for computer vision — stabilization, stitching, scene
detection. It is not a GPU. That such a DSP is physically present in the Z50 instance is an assumption, not
proven (the risk of "a variant without a DSP" remains); the Nikon firmware does not access it.

The evidence `[QEMU]` (a capture of 2026-12-06: the stock firmware C2.60 in the project emulator, 132 s of
boot):

- The DSP_0/1/2 interrupt lines (SPI 195–197) and TL4 (215–216) are enabled en masse between the 15th and
  the 26th second from power-on — together with about a hundred other lines (about 125 interrupt numbers);
  this is the common initialization layer, there are no DSP handlers in the firmware.
- To the DSP windows — **zero accesses** over 306 953 MMIO events (132 s from power-on); zero "unmodeled
  block" stops.
- The instruction that enables the lines was not caught: a breakpoint on the register caught only the
  initial zeroing loop. The camera itself was not touched in this capture.

What is needed for the DSP to work under Linux, and what is missing: the base addresses (the windows
`0x41000000–0x417FFFFF`, `0x1D000000+`, `0x1C000000–0x1C2FFFFF` were not checked on the Z50 and were
deliberately not included in the checklist — reading an unclocked block has hung the camera); clocks and
reset (they are described in the SC2000 SDK); a DSP firmware image (the Z50 stock has none; the neighboring
K-3 III camera has a `06_DSP.bin` section of 112 384 bytes — someone else's firmware, that is reverse
engineering and legal questions `[EXT]`); a compiler (only for CEVA licensees); the services protocol. A
vendor driver sample exists (GoPro GP2).

The verdict: for the desktop and the start-up speed the DSP is useless even theoretically; the only
meaningful use is the shooting pipeline, and sensor capture has not been started. Do not take it up without
a new task. The capture tools are in `tools/dsp/` ([README](../tools/dsp/README.md)).

### 4.7. The CPU

Proven `[CAM]` `[STATIC]`:

- 2×Cortex-A7 r0p5 at a constant 400 MHz (eight measurements — 399.9 MHz by two methods), L1 32 KiB +
  32 KiB per core, **no L2**, 1.9 DMIPS/MHz, both cores work.
- **There is no FPU or NEON in the silicon.** Four independent facts: the only firmware code that writes the
  coprocessor disable registers is the disabler; per the Cortex-A7 reference manual, accesses to cp10/cp11
  have no effect; the kernel prints "VFP support v0.3: not present"; a scan of the image found zero real
  VMRS/VMSR instructions (nine false hits of the decoder). Everything is built as soft-float.
- The L1 prefetch is already enabled under Linux (ACTLR = `0x6040`): memcpy 139 → 398 MB/s, reads are
  3.3 times faster. There is no need to "fix" it back. Why Nikon turns it off in the stock is unknown.
- The r102 kernel is built in ARM mode (without Thumb-2), with `-Os`, `HZ_100`, `PREEMPT_NONE`. The Go init
  process is soft-float, without cgo, about 8 MB.

The CPU gain theories `[HYP]` `[CALC]`: integer code paths instead of floating point (software
floating-point arithmetic is 10–30 times slower; SHA-256 — ≈ 20–26 MB/s per core); a faster YYUV encoder
(1.5–2.5 times; a full 720×480 frame — 5–15 ms `[CAM]`); a table for the color conversion (up to 3 times);
instruction packings (1.2–1.5 times); spreading the processes over the cores and a separate rendering
thread.

Overclocking. The CPU frequency register was not found: 400 MHz is set before the loader, the loader itself
does not program the PLL, the pages of the power controller read by the probe on the camera contain no words
that look like a multiplier, and the firmware has no constants of the family. The details — in the CPU
research: [proven-cpu-facts](https://github.com/n510z/z50-cpu-perf/blob/main/docs/proven-cpu-facts.md),
[overclock-dead-ends](https://github.com/n510z/z50-cpu-perf/blob/main/docs/overclock-dead-ends.md). What remains is read-only
experiments, and each of them waits for the owner's decision: confirm that the `CLKSEL` field with the
400 MHz code reads back as 400 (then it can be temporarily set to 200 and one can see whether the
performance counter changes — a check of the method); an 800 MHz attempt (a 30–40 % chance: the mainline
kernel describes only the /2 and /4 dividers); a ladder of 480 → 532 → 600 → 656 MHz with a fifteen-minute
run; above ≈ 530 MHz the core voltage must be known (a 10 % chance). The agreed conclusion of the reports:
a 50–65 % frequency increase gives less than offloading work from the CPU — and items 1–5 of section 3
remove 40–100 % of the core load.

## 5. The frame and input path

Today the frame goes like this `[CODE]`: Xvfb draws into its own memory; the init process compares it with
the previous frame (a full comparison of 2.76 MiB, a budget of 10 ms; in r103 — an XDamage rectangle ring);
the changed row bands are encoded by `encodeXRows` from BGRA into YYUV; `copyLCDRect` copies them into the
uncached-mapped screen memory `0xDFC00000`. The ceiling is a throttling of 15/25/6 fps depending on the load.

| Step | What it gives | Estimate | Status |
|---|---|---|---|
| A cached write to the screen + `__ARM_NR_cacheflush` | −2…−4 ms per frame | `[CALC]`; the coherence with the controller was not checked | not started |
| The `rgba` mode of the screen layer | −10…−15 ms per frame; only together with the cache | `[CALC]` | decision |
| GEVG fill and copy | −15…22 ms out of 20–31 ms | `[CALC]` on top of `[HYP]` | decision |
| Double buffering, sprites, a second layer | the copy leaves the frame window; the cursor and overlays "almost for free" | `[HYP]` | not started |
| The 25 → 30 fps ceiling | smoother; only if `perf max_cursor_us` < 12 ms | an acceptance criterion | not started |
| A compiled input helper instead of python | a shorter X phase | `[HYP]`; a cross-toolchain is needed | not started |

Input: the +77 ms per click consisted of 12 ms of press and 65 ms of release; in r103 — 5 and 15 ms. The input
jitter beyond that comes from `PREEMPT_NONE` and `HZ_100`: the timer outliers are visible in the kernel log
as "hrtimer: interrupt took"; it is treated by the speed package. Dragging a window with a finger is not
implemented — only with the mouse.

## 6. Boot: the budget and the levers

The chain `[STATIC]` `[CAM]`: power → ROM → the DSC loader (NOR `0x10000000–0x1003FFFF`; it skips further if
the first file `SAPP*.BIN` is present on the card) → `SAPP.BIN` (448 bytes) → `LNXSTG.BIN` (8408 bytes) →
the kernel (an uncompressed Image, the MMU off) → `/init` in Go. The addresses: the kernel `0x80008000`, the
device tree `0xA8000000`, the initramfs `0xA8100000`. The stock EG firmware is not executed along this path.

The budget of r99–r100 `[CAM]`:

| Phase | Time | What it consists of |
|---|---|---|
| The loader | not measured; estimates 6–9 s `[CALC]`, 8–15 s `[HYP]`, a spread of 14–42 s | reads ≈ 18.0 MB (the kernel, the initramfs, the tree, the log) through the ROM with 128-byte requests and a bit-wise CRC32 — ≈ 140 275 requests, ≈ 566 million instructions without cache |
| Kernel → `/init` | 6.0 s | ≈ 3 s of waiting for the card handover (in r103 — 1 s), 0.9–1.6 s of CPU self-test, initcalls, ≈ 0.5 s of the Go start |
| Verification of the base layer | 46.6 s | SHA-256 of 215.4 MiB at 4.5 MB/s |
| Assembling the media layer | 21.5 s | 83.8 MiB into tmpfs + SHA, 3.9 MB/s |
| Mounting | 3.9 s | — |
| X start | 42.7 s | dbus → Xvfb → JWM → two python3 → xfsettingsd → xfconf; these are process starts, not reads (in QEMU the X phase is 38.8 s with 7.4 s of reads) `[CAM]` `[QEMU]` |
| Total | `x11-ready` ≈ +122 s; power → desktop ≈ 130–137 s | |

What r103 removes `[CODE]`: the images are mounted from the card before the verification, the hashes are
computed in the background with a 4 ms pause after every 1 MiB block (≈ 20 % occupancy: 299 MiB is ≈ 66 s of
pure reading; at that pace the verification finishes by 100–130 s and does not starve); the media layer as
one file from the card; an upper tmpfs layer of 32 MiB instead of 192; the card handed to the kernel in the
1st second. The estimate: `x11-ready` ≈ 55 s, power → desktop ≈ 60–73 s `[CALC]`. The realistic ceiling
beyond that: cheap edits of the boot arguments −2…−3 s; initcall profiling −1…−5 s; the loader up to −14 s;
the card clock −22…−26 s. In total, the target of ≈ 35–45 s to the desktop is achievable without a kernel
rebuild `[CALC]`.

The X phase grew from 29.3 to 42.7 s between the revisions, and its composition by processes was never
captured — the cause has not been taken apart.

All the boot levers (28, from the boot report):

| No. | What to do | Gain | Status |
|---|---|---|---|
| 1 | Instrument the loader phase: decode `BOOTLOG.BIN` (a stage + a 48 MHz counter) into "a label → seconds"; if the labels are not enough, add 2–3 checkpoints to the loader | turns the "8–15 s" estimate into numbers | not started |
| 2 | ROM requests of 128 → 512 bytes in the loader read functions | up to −12 s in the worst case `[CALC]`; zero if the ROM caches the sector tail | not started |
| 3 | A table-driven CRC32 (a nibble ×2–3 or slice-by-4) instead of the bit-wise one | −0.5…−1.6 s `[CALC]` | not started |
| 4 | The kernel log on the card 256 → 32 KiB | −0.2 s `[CALC]` | not started |
| 5 | A permanent overclock from the loader: a write into the CPU PLL after the power step 0xA1 | overclocking without a kernel edit — but the register was not found | not started |
| 6 | Study the stubby loader (Socionext, < 36 KiB) as a model of loading from a card | ideas: a device tree edit, a splash screen before Linux; a fallback path | not started |
| 7 | LCD initialization in the loader before the jump into the kernel | −1…−2 s to the splash screen `[HYP]`; a large effort | deferred |
| 8 | A compressed zImage / initramfs in xz | −0.5…−1 s by one estimate against a probable minus (+1…+3 s for the xz decompression) | disputed; rejected |
| 9 | initcall profiling (`initcall_debug`, `printk.time=1`); remove the empty device tree nodes; asynchronous driver probing | −1…−5 s `[CALC]`; "the empty nodes are often the fastest single fix" | not started |
| 10 | Remove `z50.testcpus=2` from the arguments of the working kit | −1…−1.6 s `[CAM]`; only the device tree is edited | not started |
| 11 | The card handover to the kernel: 3000 → 1000 ms | up to −2 s `[CALC]` | in the kit; check it on the camera |
| 12 | printk silence after entering init; a batched log writing | −1.5…−3.5 s `[CALC]` and tens of seconds on the X phase | not started |
| 13 | The 4.66 s gap between the exec init and the start of `/init` | up to 4.66 s `[CAM]` (not visible in r99/r100) | not started |
| 14 | `loglevel` 7 → 3; a card delay parameter instead of `msleep(20000)` | −5…7 s and −12…17 s `[CAM]` | done |
| 15 | Mounting before the verification, a paced background verification, the fallback path preserved | `x11-ready` 122 → ≈ 55 s `[CALC]` | in the kit |
| 16 | A banner on the `verify-failed` marker and the refusal rules | honest behavior on a broken image | not started |
| 17 | Starting X before the media layer: the media as one file from the card | −21.5…−28 s `[CAM]` `[CALC]` | in the kit |
| 18 | A background verification with a low priority or after the input is ready | protects the gain of No. 15 from the X starvation `[CALC]` | not started |
| 19 | Readahead of 128 → 512–1024 KiB (the card and the loop devices) | +5–15 % on sequential reads `[HYP]`; −0.2…−0.5 s of the X phase | not started |
| 20 | Defer the secondary starts (Wi-Fi, the desktop until the first request) | the first frames earlier `[CALC]` | not started |
| 21 | Recalculate the read speeds of the layers | done: the base ≈ 5.5 MB/s, the media 2.97 MB/s | done |
| 22 | Coordination of the edits and the build order | — | done |
| 23 | The order of applying the edits on the camera | by gain and risk | not started |
| 24 | The LCD replay pause 2 ms → 0.3–0.5 ms (`z50.pokedelay_us`) | up to −1.9 s `[CALC]` | not started |
| 25 | The card clock 12.5 → 25/50 MHz | −22…−26 s `[CALC]`; the risk of read errors | decision; the patch is ready — [sd-card-speed](sd-card-speed.md) |
| 26 | A cold measurement of the card: a cache drop + a timer around sha256/dd | honest MB/s | not started |
| 27 | Find out what the SD_11 channel is (interrupts 201–203) — a built-in eMMC? | a possible boot speedup `[HYP]` | not started |
| 28 | The SDIO Wi-Fi clock | the Wi-Fi throughput; a 20–30 % chance | not started |

Done before r103 and not to be repeated: `loglevel=3`, the card delay parameter, an uncompressed Image
instead of a zImage (it removed ≈ 8 s of decompression), two cores, 2 GiB of memory, the USB console, the
kernel log to the card.

Rejected for boot: a compressed zImage and initramfs in xz (decompression on an A7 without NEON is more
expensive than the gain; one report is against — hence "disputed"); the non-standard boot option "an
asynchronous pool of initcalls"; unpacking the base layer into tmpfs (memory); upx for the Go binary; a
return to the card delay of 20 s.

What the camera showed on 2026-12-07 at 02:41–02:42 (a single run with an r103-style init on a kernel with
the decoder driver): the stamps go in the **old** order — image verification 47.6 s, then the media layer
21.3 s, mounting at 1 min 14 s, the ready desktop at 1 min 57 s from the start of the desktop stage
(133.7 s from the kernel start); a direct read of the card ≈ 11 MiB/s. That is, the budget of r99–r100
reproduced itself, and the "mounting before the verification" path did not show up in this run. The details
and the two hypotheses — in [sd-card-speed](sd-card-speed.md), section 6.

## 7. The SD card

The theory is laid out in [sd-card-speed](sd-card-speed.md); here is the essence.

- The SD host driver in Linux receives the 50 MHz base clock not from a register but as a guess: the base
  field in the capabilities register reads as zero, and the loader registers a fixed 50 MHz. The vendor
  driver divides the base by four — 12.5 MHz comes out, a ceiling of 6.25 MB/s on a four-bit bus;
  3.9–4.5 MB/s was measured `[CAM]`. A device tree edit does not help: the `max-frequency = <25000000>`
  limit only lowers, and touching the loader is useless — it reads the kit through the ROM and runs into
  the 128-byte requests.
- The real base per the SDK is `uhs1clk0` from the 1600 MHz PLL7 with the dividers 2/3/4/8/16; the stock
  constants — 50 MHz the base mode, 100 SDR50, 175 SDR104 `[SDK]`.
- The patch is ready: raise the guess 50 → 200 MHz and the limit 25 → 50 MHz; verify in two steps (25, then
  50 MHz), with a rollback by a reboot. The expectation: the base 46.6 → 23–26 s, the media 21.6 → 11–12 s
  `[CALC]` — "only if the bottleneck is really the clock (not measured)".
- The 02:41 camera run contradicts the premises: the host works through ADMA, the card was recognized as a
  high speed SDXC, reads ≈ 11 MiB/s — above the theoretical ceiling of the 12.5 MHz bus. Two hypotheses:
  the card really goes faster than 12.5 MHz, or `perf sd` hit the page cache. It is resolved by five console
  commands without any build ("Step 0": `/sys/kernel/debug/mmc0/ios`, a cold read after a cache drop, the
  kernel log).

The order: first "Step 0", then one rebuild — per the owner's decision.

## 8. The kernel: the configuration now and the target

The base `[STATIC]`: Linux 6.1.176 (commit `fdb6fcb41cc741ad5eaa7995f278dfcb94fdf795`), the compiler
`arm-none-eabi-gcc` 16.1.0 (Alpine), the configuration is assembled from `allnoconfig` with a file of
minimal options. The build runs in a separate virtual machine (Alpine x86_64 under QEMU): a full one — about
2 hours, an incremental one — about 7 minutes. `ARCH=arm CROSS_COMPILE=arm-none-eabi-` is mandatory: a bare
`olddefconfig` rewrites the configuration for x86. The built kernel is verified by a complete run in QEMU
`virt`, then the kit is assembled from `zImage`, `Image`, `System.map` and `.config`. The camera boots the
uncompressed `Image`; the `zImage` is needed by the QEMU stand and by the builder.

In r103 the kernel was not touched. Any kernel edit must preserve the mandatory options of the kit: the
network stack, Bluetooth (including HCI UART and H4), the Milbeaut serial driver, the common clock
framework, the USB gadget with the serial console, HIGHMEM, SMP — without them the kit builder refuses to
build; plus not a single enabled option of the old r48 config may be lost; with Wi-Fi — all the options of
`kernel/z50-wifi.config` and the Milbeaut SDHCI driver; for the desktop — SquashFS, loop, OverlayFS, user
and process namespaces, seccomp; for Bluetooth keyboards and mice — HID, UHID, HIDP, evdev. The kernel
patches of the kit: `milbeaut-smp-bounds.patch`, `kernel-stages.patch`, `z50-stage-led.patch`,
`z50-sd-handover-time.patch`, `z50-wifi-sdhci.patch`.

| Option | Now | Target | Why | Risk |
|---|---|---|---|---|
| `CC_OPTIMIZE_FOR_SIZE` | y (`-Os`) | `-O2` (`CC_OPTIMIZE_FOR_PERFORMANCE`) | the speed package | low; boot +0.1–0.3 s `[CALC]` |
| `PREEMPT_NONE` | y | `PREEMPT_VOLUNTARY` | input responsiveness | low; do not take the fully preemptible mode |
| `HZ_100` | y | `HZ_250` | smoothness | low |
| `PERF_EVENTS`, `HW_PERF_EVENTS` | no | y | perf on the camera (the PMU counters are there, measured) | low |
| `THUMB2_KERNEL` | no (ARM) | y — a second step | the instruction cache (32 KiB, no L2) | medium: a regression of all the patches, one control boot |
| `VFP`, `VFPv3`, `NEON` | y | `NEON=n` | configuration honesty: there is no NEON in the silicon | harmless — everything is soft-float |
| `JUMP_LABEL` | no | y | the speed package | — |
| `GPIOLIB`, `GPIO_SYSFS`, Milbeaut pinctrl | no (`PINCTRL=y`) | y | interrupts instead of polling the EX MCU, the touch, USB | medium: dead keys and touch |
| `MEDIA_SUPPORT`, `VIDEO_DEV`, `V4L2_MEM2MEM_DEV`, `VIDEOBUF2_*` | no | y | the decoder driver | medium: the option renames 4.19 → 6.1 |
| `VIDEO_Z50_H264` | no | y | the decoder driver | the same |
| `SOUND`, `SND_SOC`, `SND_SIMPLE_CARD`, `SND_DMAENGINE_PCM` | no | y | sound | — |
| `DMADEVICES` | no | y | DMA drivers | — |
| The SquashFS compressors | gzip + xz | + LZ4, LZO, ZSTD | cheap decompression on random access; `EROFS_FS` | low |
| `DMA_CMA`, `CMA_SIZE_MBYTES` | no | disputed | the accelerator buffers | measure first (the pool in the device tree is already verified) |
| `DRM`, `DRM_KMS_HELPER` | no | by decision | needed only for kmssink, mpv `vo=drm`, Weston | — |
| `FTRACE`, `FRAME_POINTER`, `KPROBES` | no | a debug build | measurements | not into the working kit |
| `CPU_FREQ`, `CPU_IDLE`, `PM_SUSPEND`, `SWAP`, `ZRAM` | no/not set | do not enable | there is no frequency driver | — |
| The base not to touch | SMP=2, HIGHMEM, VMSPLIT_3G, AEABI, VDSO, io_uring, seccomp, the namespaces, the Milbeaut timers, SDHCI, exFAT/FAT/ext4, SquashFS, OverlayFS, tmpfs, USB DWC3, Bluetooth, cfg80211, fbdev, virtio for the stand | — | the integrity of the kit | — |

**The speed package** (one build, the first priority): `-O2` with `-mtune=cortex-a7 -mcpu=cortex-a7`,
`PREEMPT_VOLUNTARY`, `HZ_250`, `PERF_EVENTS`, `NEON=n`, `JUMP_LABEL`. The expectation: −5…15 % on the kernel
and X phases (the X phase 42.7 s → −2…−6 s; boot −3…−7 s) `[CALC]`, the main thing — input predictability.
All three known builds of the M10V family with PREEMPT and Thumb-2 (GoPro HERO7, the Milbeaut
configuration, Ricoh) go the same way. The image grows by about 10 % `[CALC]`. The verification: a couple of
boots, "hrtimer: interrupt took" lines in the kernel log, `perf stat`. Thumb-2 — a second step: another
−5…15 % `[CALC]`, +25–30 % of the instruction cache capacity, 10–30 % of initcalls `[HYP]`.

**Interrupts instead of polling.** Today three processes poll the hardware `[CAM]`: the EX MCU exchange —
4000 wakeups per second at ≈ 122 us each — 48.9 % of the kernel; the touch — an I2C poll every 32 ms —
7.1 %; the USB watchdog — 11.5 %. Enabling `GPIOLIB` and pinctrl moves them to interrupts; the lines come
out to the GIC (the external interrupts 33–48, USB and card detection 204/205). The risk — dead keys and
touch; the check — the polling processes disappear from `top`, the tap latency.

**Trimming the configuration**: now 2453 lines, the kernel ≈ 4.5 MB, init 180 KiB; the gain is 0.5–1.5 s of
initcalls `[HYP]`; cross-check every edit against the list of the mandatory options. Illustratively about
the compressors (the report's numbers, not measurements on this machine): XZ 4.5 MB → 430 ms of
decompression, gzip 6.0 → 190 ms, LZO 7.5 → 110 ms, LZ4 8.0 → 85 ms.

The drivers that are absent from every one of the seven known GPL trees of the family (checked by a full
search — there is nothing to port), and what exists for them:

| Block | Address / interrupts | What exists | Status |
|---|---|---|---|
| GPIO/pinctrl → interrupts | the EX MCU window `0x0426F000`; the mux `0x04280030–44`, `0x04282000+0x100–400`; SPI 33–48 | the mux match is confirmed on the camera `[CAM]` | kernel |
| The SDHCI clock | `0x2A100000` | a patch and a test plan | decision |
| The V4L2 decoder driver | `0x24070000`, SPI 78 | a test driver; the references `coda-common.c`, `s5p_mfc_dec.c`, `v4l2-mem2mem` | kernel |
| DMA XDMAC/HDMAC | no bases found on the Z50; SPI 110–125 | vendor drivers (420 and 582 lines) | not started |
| The fbdev display | `0x20146200`, `0x20145214` | now `/dev/mem`; a sample `disp8m-fb.c` (1310 lines) with three layers, pan and vsync | not started |
| Mini-DRM/KMS | vblank SPI 111 `[HYP]` | simple-KMS + atomic + GEM CMA | decision |
| The vsync interrupt | SPI 111 or 79 | a mini-patch in the style of [`z50-stages.c`](../z50-stages.c) | not started |
| XH2D — a 2D blitter | SC2000: `0x288C0000`; on the Z50 — `0x2038xxxx`/`0x203Cxxxx` `[HYP]` | the SDK headers: copy, fill, decimation | not started |
| JPEG JP7 | a candidate `0x298C0000` `[HYP]`; SPI 73/74 | the SDK API | not started |
| MXIC | not found on the Z50; SPI 96 | an SDK header | not started |
| The GEVG interrupt framework | `0x20180000`, SPI 97–99 | `z50_gevg_submit.c`; the power and the clocks are not implemented | not started |
| Sound | SPI 135/136 | the SDK AUIF; no bases found on the Z50 | not started |
| HDMI | `0x2016xxxx`, `0x2017Fxxx` | an eight-step plan | decision, high risk |
| The PWM backlight | the packets `0x042822xx` `[CAM]` | the brightness is fixed now | not started |
| The USB gadget: mass storage, network, UVC | DWC3 `0x2AA00000` | now only the serial console | not started |
| Sensor capture + ISP, libcamera | SDES `0x20065000`, TG `0x20061230`, RAW `0x20068500`, RSZ `0x20069000`, IMP `0x20380000`/`0x203C0000` | no ready drivers; the scaler limits are known from the stock | not started, a high effort |
| Watchdog | SPI 12 | — | not started (a fed watchdog — endless reboots; `PANIC_TIMEOUT=0` is enough) |
| cpufreq | — | the register was not found | deferred |
| IPCU / ARM926 | — | only the Bluetooth command groups are mapped; the "RTOS decodes — Linux displays" bridge is not to be ported (~2 thousand lines) | not started / deferred |

The vendor GPL samples (GPL-2.0, acceptable in the kernel): the Milbeaut DMA drivers, the display drivers
`disp8m-fb.c`, `mlb_ipcu_fb.c`, `f_hdmi_tx14.c`, the clocks `clk-m8m.c`, `reset-exstop.c`, the power
domains, DRM/V4L2 samples (G2D Exynos, DMA2D STM32, R-Car, coda, hantro). The MILB RTOS headers are
proprietary reference material: read, do not copy.

## 9. The video pipeline: from eight frames to YouTube

| Step | What | State |
|---|---|---|
| H.264 | The 2.1 fps figure comes from the early hardware test on December 6–7. After clock setup, submission-to-ready times in two eight-frame tests correspond to 42.1 fps without display. | [Measurements and logs](dec2026/4K-PLAYBACK.md) `[CAM]` |
| 2 | A continuous stream, the speed of the stock | the next step; the theories — in the decoder document |
| 3 | A V4L2 stateful driver (m2m: H.264 Annex B on the input, NV12 on the output) | not started; an estimate of 3–6 weeks `[CALC]`; a kernel rebuild is needed |
| 4 | The frame straight into the video layer of the display — without a copy | not started; an estimate of ≈ a week `[CALC]` |
| 5 | GStreamer `v4l2h264dec`, mpv `--hwdec=v4l2m2m-copy` | the elements are in the image; there is no driver |
| 6 | A YouTube client (`yt-dlp` + one's own IP or self-hosting), a resolution of 360p/480p | not started |
| 7 | Sound — a separate driver (section 4.5) | not started |

What is already in the userland image (Debian armel): GStreamer 1.22 (`v4l2h264dec` in plugins-good), mpv
0.35.1, ffmpeg 5.1.9 (`h264_v4l2m2m`, `aac_fixed`), weston 10.0.1, netsurf 3.11, libwebkit2gtk 4.1. There is
no Chromium, Firefox, Qt6 WebEngine, quickjs, node.

The driver project: `drivers/media/platform/nikon/z50-h264/` (V4L2, depends on `VIDEO_DEV` and OF), do not
change the device tree; first a uio/mmap wrapper, then an m2m queue; on the input — descriptors of NAL rings
with a depth of 2, back pressure by the number of the occupied banks, the end of the stream — by a reset
command; no more than 30 banks, a minimum of 4. The landmarks: `coda-common.c`, `s5p_mfc_dec.c` (the GoPro
GP2 tree). The reference checks: `v4l2-compliance`, B-frames, a reset. The emulator: a decoder model for the
QEMU stand (the guest bitstream → the host decoder → the planes into the guest memory → an interrupt) —
1–2 days `[CALC]`, but that is an edit of someone else's stand and it waits for permission; without it the
driver is debugged only on the camera.

External constraints `[EXT]`: the public Invidious instances (about three are left) and Piped (declared
dead) do not work — what remains is `yt-dlp` from one's own IP or self-hosting.

## 10. What will not work and what was rejected

**Impossible in principle:**

- **Heavy JavaScript.** Chromium and Firefox do not build under soft-float; WebKitGTK goes, but slowly
  (google.com — 119 s `[CAM]`). Realistically — light pages and a YouTube client without a browser.
- **FPU, NEON and L2** — they are not in the silicon.
- **Overclocking** — no path was found: the 400 MHz clock is set by neither the loader nor the firmware.
- **Programming the DSP** — there is no compiler and there will be none without a CEVA license; one's own
  DSP firmware is impossible.
- **HEVC** — there is no block.
- **Testing in QEMU what QEMU does not have:** the hardware blocks, the card speed, the polling loops of
  the MCU/touch/USB, the write to the screen. The models of the codec, the LCD controller, the DSP and the
  sensor capture are absent from the stand; the models of GEVG and the ISP are there.

**Rejected — do not repeat:** one's own ioctl interface instead of V4L2; the stateless Request API;
DMA-heap; unpacking the base layer into tmpfs; upx for the Go binary; cpufreq; a compressed zImage and
initramfs in xz; a browser pre-start by default; the boot option "an asynchronous pool of initcalls"; an
RGB→YCbCr table "by quality"; the "RTOS decodes — Linux displays" bridge; the "Chromium/Firefox/the YouTube
site in WebKit" path; RIBERY as a "related encoder of the Z50".

## 11. Dangerous operations

The five most dangerous things:

1. **Reading an unpowered or unclocked block hangs the camera**: `0x04294000`, `0x04009000`, `0x2013xxxx`,
   `0x2021xxxx`, GEVG `0x2018xxxx`, HDMI `0x2016xxxx`. The rule: first the clock and the power, then the
   reading.
2. **Killer writes:** `poke` without isolation into a child process; `0x20016000` (kills the bus); RAM_PD
   `0x04281058`/`0x0428105C` (bit 29; zeroing both words — the green screen, only removing the battery
   saves it); bits 1/4/6 of the word `0x0428103C` (bit 4 killed the system in r44);
   `GCTL.CORESOFTRESET`.
3. **Flashing the flash at `0x12A40000`** — the only real "brick"; it is never executed in the experiments.
   A bad device tree on the card does not lead to a brick: the camera does not boot until the old file is
   returned.
4. **An uncertain power state** (`pm_uncertain`): after it, no repeated tests until a reboot; do not free
   the DMA regions until a reboot.
5. **Actions on the camera and on the card, and edits of the shared tree without the owner's decision** and
   the coordination of the sessions.

The rest from the safety card:

- Writes into `CLKSEL10` — read-modify-write only: the memory fields are in the same word, a blind write
  will divide or double the whole domain. Do not touch the clock stops and gates (`0x04280078–88`,
  `0x04281038/40`) without need.
- The EDID commands (`0x2017F810`/`0x2017F850`) are forbidden until the interrupt handler of the stock
  firmware is deciphered.
- The USIO ch8 sensor port (`0x2C0A0808`): never read the TX (+0x00) and RX (+0x04) registers — reading the
  RX pops the FIFO; start with +0x08.
- Do not retune the PLL of the DDR memory: without a specification all the memory falls apart.
- Blind IPCU commands into the ARM926 are forbidden (without a static mapping of the slots) — up to a power
  off on the EX MCU. A blind write into the PMIC (the voltage) is forbidden.
- HDMI, the steps with writes: a high risk, the rollback — only powering the camera off; execute only as
  Linux child processes, not NKA applications (there is no isolation there). `peek` is isolated in a child
  process, `poke` is not.
- The decoder: after a fault state — only a reboot; a bus hang with an unclocked core.
- The kernel: do the rebuilds only with `ARCH=arm CROSS_COMPILE=arm-none-eabi-`; do not kill the build
  virtual machine of the other session; one QEMU per host.
- Reversible: `lcd-mode rgba/yyuv`, `z50.pokedelay_us` (restore `lcd-mode yyuv` / 2000 us), the replacement
  of `SNAKE.NKA` with a size and sha256 check.

The full list with the precedents — in [pitfalls](pitfalls.md) and in the SAPP repository
([forbidden-operations](https://github.com/n510z/z50-sapp/blob/main/docs/forbidden-operations.md)).

## 12. How to measure so as not to be deceived

1. **The absolute QEMU times are not the camera times.** The `virt` stand does not model the SoC
   peripherals, the screen-write path, the codec, the DSP or the camera timings; it is good only for
   "before/after" pairs.
2. **The meter itself distorts the snapshot.** A python script taking the CPU load adds its own 27 % —
   take the snapshot through the USB console, not with a process inside the camera.
3. **A warm page cache passes itself off as the card speed.** `perf sd` gives 10.7–11 MB/s almost certainly
   from the cache (669 MiB in the cache at that moment); the cold speed — only after a cache drop
   (`echo 3 > /proc/sys/vm/drop_caches`).
4. **A session with open windows spoils the idle measurement.** The Xvfb share in r98 could have been an
   artifact of the open file manager and browser.
5. **The timer outliers in QEMU are a QEMU fact only.** On the camera, look for "hrtimer: interrupt took"
   in the kernel log.
6. **The camera console is single-threaded**, its shell has no pipelines, `cat` of a binary file corrupts
   the file; read the binary with `peek` or write it into a file on the card. The `sh` and `user` commands
   — with a mandatory timeout (10 and 20 s), this is a debug set.
7. **The measurements are read-only.** The "loglevel 7 against 3" pair requires an edit of the device tree
   on the card — also without a rebuild.
8. **The children of PID 1 show in the process list as `exe`** — identify them by the arguments, not by the
   name; look at the `/proc` of the desktop in its namespace.
9. **BOOTLOG.BIN is not decoded**: the stamps are a stage and a 48 MHz counter, they are read from the
   report with 128-byte requests; without a decoder the loader phase remains an estimate.
10. **Estimates on top of estimates.** The breakdown of a frame by stages has never been measured; all the
    GEVG gain figures are estimates on top of estimates until one frame profile is taken on the camera.
11. **Scrub the logs before publishing:** the listing of the card root in a camera log is the contents of a
    personal card (it has been removed from the repository).
12. **A run on an unloaded host.** Stand runs during a kit build on the same host give distorted numbers and
    get cut off; repeating a series — only on a quiet host.

## 13. Decisions waiting for the owner

Of the 24 decisions only two have been answered explicitly — by the instruction of 2026-12-06 (a broken
block does not stop the boot; Settings are to be kept open); one answer is indirect (the kit contents are
assembled); the rest are waiting. The eight-frame test was in fact performed by the decoder session (eight
frames on the camera), but there is no formal record of that decision.

| Decision | What it opens | Risk | The state as of 2026-12-07 |
|---|---|---|---|
| The r103 contents: whether to prepare the edits in the copy of the tree and who applies them | the start of r103 | zero | partially closed: the kit is assembled, not accepted on the camera |
| A broken block of the image does not stop the boot | the `x11-ready` path 122 → ≈ 55 s `[CALC]` | — | approved by the instruction of 2026-12-06; in the kit, not flashed |
| Keep Settings open (+15–30 MB) and the instant list | a tap in 0.55–0.61 s `[CAM]` instead of 18.1 s | +15–30 MB of memory | approved by the instruction of 2026-12-06; in the kit, not flashed |
| Write the eight-frame test to the card and run it | the gate of the whole V4L2 project | — | in fact done: eight frames decoded `[CAM]` |
| One kernel rebuild: `-O2`, `PREEMPT_VOLUNTARY`, `HZ_250`, `PERF_EVENTS`, `NEON=n`, the SquashFS compressors + V4L2 — together, as a separate kit with a before/after measurement | the decoder driver; the whole kernel line | medium | waiting (the build machine belongs to the other session) |
| The card clock 25 MHz: allow the experiment or defer it | speeds up every read from the card | card read errors | waiting; first "Step 0" |
| Bring GEVG up and read the registers strictly in the stock order | a confirmation that the block is alive | a hang → the button/the battery | waiting |
| Where to start the graphics: GEVG or the cheap measures (the rectangles, the frame breakdown, `lcd-mode rgba`) | the order of all the graphics work | — | waiting; the recommendation of the reports — the cheap measures, GEVG in parallel |
| One `lcd-mode rgba` test on the camera | opens the `rgba` mode | temporary writes, a simple rollback | waiting |
| Enabling the GEVG clocks and power and the "rectangle" test | the whole GEVG line on the hardware | a hang | waiting |
| The order of the boot work: in one kit or one after another | avoids inseparable regressions | — | waiting |
| Timestamps in the loader | the first figure of the phase before the kernel | a small edit | waiting |
| Hibernation on the GoPro model (a fast start from the saved memory) | a distant goal | a large separate topic; the GoPro mechanism is not described | waiting |
| The HDMI output framework (`hdmi_linux.go`) | output to a TV set | `hdmi-on` — a high risk | waiting |
| The HDMI test plan and the fault map (13 steps; do not execute the step with EDID) | a safe order of the experiments | a high risk from the first writing step | waiting |
| Running SLOTDUMP on the camera (the mini-application is not written) | a live video slot next to Linux | read-only | waiting |
| Emulator edits: a decoder model into the QEMU stand | driver debugging without the camera | an edit of someone else's stand | waiting |
| YouTube: what to fund first | external dependencies | — | waiting |
| `CONFIG_THUMB2_KERNEL=y` as a separate build | 10–30 % of initcalls `[HYP]` | medium | waiting |
| Downloading the Debian armel packages for a run over NFS/SD | a confirmation of the browser and player chain | external downloads | waiting |
| The meaning of "a fully working emulator" = encoding on the host | fixed expectations | — | agreed |

What matters most now, per the project index: accept r103 on the camera (without that all the gains of the
kit are estimates); allow one combined kernel rebuild; the risky experiments — one at a time (the card
clock, the GEVG power, `lcd-mode rgba`, HDMI, downloading the packages).

## 14. Contradictions and outdated statements

Outdated — do not repeat anymore: the kernel is Linux 6.1.176 (not 4.19); hardware-decoded frames exist
(the statements "there is no decoded frame" and "the decoder interrupt never fired" are outdated); the GEVG
base and its "doorbell" are known (`0x20180000`, the ports `0x10D0`/`0x10E0`); the XDamage counter was
there even before r103, now it is a rectangle ring; the GEVG estimate of "3–6 times, a frame of 35–50 ms"
is outdated (≈ 2–3 times, 20–31 ms); "JPEG is impossible in principle" is outdated (the codec is in the
silicon, the base was not found); "the GEVG clocks are probably already enabled by the loader" is outdated
— they are enabled explicitly.

The discrepancies to be closed by a measurement:

| Topic | The discrepancy | How to close it |
|---|---|---|
| The display vsync interrupt | 79 against SPI 111 | read the registers on the camera |
| The address of the video layer size register | `0x20144204` against `0x20144208` | a cross-check against the SDK and on the camera |
| The accelerator buffers | the pool in the device tree (320 MiB, verified) against CMA of 16 or 64–128 MiB | the pool by default; CMA — after a measurement |
| The timer frequency | 48 MHz (ours), 40 (the mainline), 24 (GoPro) | check on the camera |
| XCH/XH2D | a blitter or a display switch | a cross-check against the SDK |
| Wi-Fi | worked in r86–r92, no confirmations in r99–r102 | a repeated test on the camera |
| The card | a cold 4.5 against a warm 10.7–11 MB/s; the 02:41 run — 11 MiB/s, ADMA, high speed | "Step 0" |
| The kernel size | "≈ 4.5 MB" against an Image of 6 618 036 bytes | a different metric (vmlinux?) |
| XDMAC on the debug board | EVB `0x1C250000` against the Z50 unknown | read-only probes only |
| "The first frame" | "decoded" against "after the first frame nothing was checked" | outdated: eight frames were checked |
| The CPU load at idle | 180 % against 200 %; Xvfb — an artifact? | re-measure without the meter |
| The decoder interrupt | "the interrupt path works" against "SPI 78 was never used" | in the tests — a firing, no `request_irq` in the driver |
| "A full frame of 35–50 ms" and "a gain of 3–6 times" | against 20–31 ms and 2–3 times | a frame profile on the camera |
| Thumb-2 with the uncompressed Image | the Thumb entry is confirmed by a single boot | one control boot |
| The decoder in QEMU | the stand's UI has no codec model; the "r103 + decoder" run fell on the network path to the kernel | a separate test; a local limitation |

## 15. Open questions

**Boot and the card:** does the ROM cache the sector tail between the 128-byte requests; are the needed
console records lost at the card handover in the 1st second; is the banner enough on a broken block; how
`BOOTLOG.BIN` is deciphered; the true base clock of the SDHCI; whether the Z50 has a built-in eMMC (the
SD_11 channel); what the X phase consists of and why it grew from 29.3 to 42.7 s; the decompression speed of
zlib/xz on this CPU; the loader phase — 6–9, 8–15 or 14–42 s.

**Accelerators:** the GEVG power register and the semantics of its service registers; the limits of the
lists and the queue; the speed of the block; what the stock draws through GEVG; the vsync interrupt number;
the format codes of the video layer (semi-planar NV12 or packed YYUV); the bases of XDMAC, HDMAC, JPEG,
XH2D, audio, MXIC, IPCU; the decoder power domain in the PMU controller; the meaning of "FELST" in the
decoder registers `0xBD0–0xBE0`; the order of the decoder banks and the "buffer free" bits; B-frames; the
reset `0x2000` against `0x4000`; the handshake of the first frame of the encoder.

**Kernel:** the option renames 4.19 → 6.1 (settled by `make olddefconfig`); entering Thumb-2 with the
uncompressed Image; why Nikon turns off the L1 prefetch; why the mksquashfs of the base layer was not
found.

**The CPU and the system:** the CPU frequency register (the under-read pages `0x04261000–0x04263000`,
`0x04265000`, `0x04267000`, `0x04269000`, `0x0426B000`, `0x0426D000–0x0426E000`,
`0x04280120`/`0x04280220`); who writes `0x04280074` (`0xC8` in the stock against `0xA4` under Linux);
whether the ARM926 RTOS is alive under Linux; the purpose of the TM/TL4/MPO/PSPR/LLI/SFLT/DAFI blocks and
their interrupts; the MPIDR and the work of the second core — not checked live.

**Emulator:** the "Err" state with a dialog (a write is rejected — the codec model cannot be checked); the
GPL source tarball of the Z8 was not checked; there is no documentation of the GEVG, the SC2000A or a TRM
reference.

**Other:** the touch and the sound are not confirmed on the camera; the Wi-Fi speed was not measured; the
contents of `h264-boot-reservation-kmsg.txt` were not captured (the file is empty).

**Why the decoder is slow** — six theories in the [decoder document](h264-decoder-on-camera.md).

## Provenance

workspace: [`linux2/docs/00-INDEX-RU.md`](../research-2026-12/linux2-r103/docs/00-INDEX-RU.md) — the "where we are" index: what works, the five causes, the order of work, the "GPU" map (2026-12-06/07)
workspace: [`linux2/docs/01-BOOT-RU.md`](../research-2026-12/linux2-r103/docs/01-BOOT-RU.md) — boot: the chain, the chronologies r75/r88/r98/r99/r100, 28 levers, open questions
workspace: [`linux2/docs/02-UI-AND-WINDOWS-RU.md`](../research-2026-12/linux2-r103/docs/02-UI-AND-WINDOWS-RU.md) — the desktop, input, the frame path, windows
workspace: [`linux2/docs/03-ACCELERATORS-RU.md`](../research-2026-12/linux2-r103/docs/03-ACCELERATORS-RU.md) — the accelerators: GEVG, the display controller, the H.264 decoder and encoder, the DSP, the CPU, JPEG, sound
workspace: [`linux2/docs/04-KERNEL-AND-DRIVERS-RU.md`](../research-2026-12/linux2-r103/docs/04-KERNEL-AND-DRIVERS-RU.md) — the kernel: the configuration, the speed package, the missing drivers, the emulator
workspace: [`linux2/docs/05-MEASUREMENTS-SAFETY-DECISIONS-RU.md`](../research-2026-12/linux2-r103/docs/05-MEASUREMENTS-SAFETY-DECISIONS-RU.md) — the measurements, the dangerous operations, the 24 owner decisions
workspace: [`linux2/dsp/REPORT-RU.md`](../research-2026-12/linux2-r103/dsp/REPORT-RU.md) — the DSP capture and the verdict (2026-12-06)
workspace: [`linux2/sd/REPORT-RU.md`](../research-2026-12/linux2-r103/sd/REPORT-RU.md) and TEST-PLAN-RU.md — the card clock, the patch, the test plan
workspace: [`linux2/tests/INTEGRATION-RU.md`](../research-2026-12/linux2-r103/tests/INTEGRATION-RU.md), STAND-RU.md, KIT-FILES-RU.md — the r103 integration, the QEMU stand, the kit files
workspace: [`линукс/out/camera-runs`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/camera-runs) — camera logs: the decoder runs, the SD, a boot with timestamps (2026-12-06 — 2026-12-07)
tmp: C:\tmp\z50-linux-update\facts — fact extracts from the documents listed above, collected for this update (2026-12-07)
