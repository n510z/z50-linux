# The H.264 hardware decoder under Linux on the camera: from power-up to eight 4K frames

> **Update to the early report.** The 2.1 fps figure comes from the early hardware test on December 6–7. After clock setup, submission-to-ready times in two eight-frame tests correspond to 42.1 fps without display. Under Linux on the camera, z50play4k presented 117 frames from a 4K MOV in 5.488 s (21.3 fps) in a short test and 404 in 22.795 s (17.7 fps) in a full pass of the same file. [Measurements and logs](dec2026/4K-PLAYBACK.md)

[Русская версия](h264-decoder-on-camera.ru.md)

The H.264 decoder — the same `0x24070000` block as the encoder — has worked under Linux **on the camera
itself** for the first time: on 2026-12-06 at 19:22 it produced the first 3840×2160 frame, and by the
morning of 2026-12-07 — eight frames in a row in the correct order with matching check pixels. Working
from the journals, the document describes how this was reached, how the test driver is arranged, what the
speed measurement shows (about 2.1 fps versus 29.97 for the stock firmware) and which theories about the
cause exist.

This is a test driver over sysfs, not a video player: screen output was not part of the test.

| Tag | Meaning |
|---|---|
| `[CAM]` | confirmed on the physical camera (log lines, register reads) |
| `[QEMU]` | executed by real kernel code in QEMU — not on the camera |
| `[UNI]` | executed in Unicorn (firmware code on simulated registers) |
| `[STATIC]` | derived from image bytes, disassembly, sources and configs — not executed |
| `[SDK]` | documentation or sources from the vendor of the same IP |
| `[CALC]` | a calculation or inference from recorded numbers |
| `[HYP]` | a hypothesis, unverified |

## 1. The result in brief

- **It works.** The decoder's power, clocks and reset are controllable under Linux; a 320 MiB DMA pool is
  reserved and verified; the driver loads the patch table, opens a session and feeds frames with the stock
  "handshake". Eight 3840×2160 frames of the test clip were decoded in the correct order, and the check
  pixels of every frame matched the software-decoded reference `[CAM]`.
- Under Linux on the camera, z50play4k presented 117 frames from a 4K MOV in 5.488 s (21.3 fps) in a short test and 404 in 22.795 s (17.7 fps) in a full pass of the same file. [Measurements and logs](dec2026/4K-PLAYBACK.md)
  time passes between feeding a frame to the decoder and the ready signal; the rest of the handshake takes
  milliseconds. The stock firmware plays the same clip at 29.97 fps — a difference of roughly 14 times
  `[CAM]` `[CALC]`.
- **What is already ruled out.** Polling latency: the driver reads the status register every 50–100 us,
  and the last two frames complete with an interval of 22–26 us `[CALC]`.
- **What to check next.** The decoder's clock source and divider, its memory-access settings and the clock
  strobe words — by comparison with the working stock firmware (section 7).

## 2. Timeline

All the journals are in `out/camera-runs/`. `boot_id` is a random boot identifier, the same for all runs
on one kernel; it shows which kernel was in place in each run.

| Date, time | Journal | Kernel (`boot_id`) | What was done | Result |
|---|---|---|---|---|
| 12-05 22:23 | [`h264-linux-idle-r102.txt`](../out/camera-runs/h264-linux-idle-r102.txt) | r102 `564881aa` | before the driver was installed: the device `24070000.video-codec` is visible, `waiting_for_supplier=0` | no decoder line in `/proc/interrupts` `[CAM]` |
| 12-05 22:50 | [`h264-platform-r102.txt`](../out/camera-runs/h264-platform-r102.txt) | r102 `564881aa` | reading the `0x2407xxxx` registers before the memory reservation | all read back as zeros; `0x04280088 = 0xEE` `[CAM]` |
| 12-05 22:50 | [`h264-linux-memory-live.txt`](../out/camera-runs/h264-linux-memory-live.txt) | r102 `564881aa` | the pool nodes in the live system | in `/proc/iomem` the hole `0xA9000000–0xACFFFFFF` — the reserved `h264-dma-pool` `[CAM]` |
| 12-05 23:00 | [`h264-usb-preinstall.txt`](../out/camera-runs/h264-usb-preinstall.txt) | r102 `564881aa` | checksums of the uploaded files; the phandle of the pool | the phandle of the device's `memory-region` matched the phandle of `h264-dma-pool` `[CAM]` |
| 12-06 10:15 | [`h264-usb-20261206-101513.txt`](../out/camera-runs/h264-usb-20261206-101513.txt) | `a1f250a2` | `test_4k` — a check of the DMA layout | `layout_4k=verified` `[CAM]` |
| 12-06 10:17 | [`h264-clock-baseline.txt`](../out/camera-runs/h264-clock-baseline.txt) | `a1f250a2` | a baseline of the clock strobe words before the decoder is powered up | `0x04280078..84: 00000000 ffffffff 01ffc1ff 11ffffc3`, `0x04280088: 000000ee` `[CAM]` |
| 12-06 10:19 | [`h264-v7-staged.txt`](../out/camera-runs/h264-v7-staged.txt) | `e5a8d3d3` | the v7 kernel on the camera | `layout_4k=untested`; sha256 of `HC06TEST.264` = `84e9d5c4…2275b` `[CAM]` |
| 12-06 10:49 | [`h264-hc06-linux-recheck.txt`](../out/camera-runs/h264-hc06-linux-recheck.txt), [`h264-hc06-dma-recheck.txt`](../out/camera-runs/h264-hc06-dma-recheck.txt) | `e5a8d3d3` | `test_4k` again | `layout_4k=verified`; `0x0428700c = 0x3C`, `0x04280080 = 0x01ffc1ff` `[CAM]` |
| 12-06 10:56 | [`h264-domain1-before.txt`](../out/camera-runs/h264-domain1-before.txt), [`h264-v8-linux-before.txt`](../out/camera-runs/h264-v8-linux-before.txt) | `e5a8d3d3` | a "before" snapshot: the resources `0x04281038..48`, the PD domain, the clocks | `04281038: 00860b00 0e0f0000 dd900900 b03db08a`, `04281048: 00000080 30bbbbbb` `[CAM]` |
| 12-06 11:21 | [`h264-hc07-linux.txt`](../out/camera-runs/h264-hc07-linux.txt) | `fca6eb08` | the v8 kernel, `test_4k` | `layout_4k=verified` `[CAM]` |
| 12-06 11:39 | [`h264-pd1-baseline.txt`](../out/camera-runs/h264-pd1-baseline.txt) | `fca6eb08` | a baseline of the PD1 power domain | `04287000: 00003110 00000000 00000001 0000003c`, `04287010: 00000000 0000003c 0000003c` `[CAM]` |
| 12-06 17:09 | [`h264-pd1-820a9536.txt`](../out/camera-runs/h264-pd1-820a9536.txt), `-confirmed.txt`, [`h264-after-pd1-820a9536.txt`](../out/camera-runs/h264-after-pd1-820a9536.txt) | `820a9536` | the first PD1 cycle: enable the domain and disable it | `PD1 cycle verified: 0x3c -> 0x3e -> 0x3c`, twice `[CAM]` |
| 12-06 17:46 | [`h264-core-60908bd3.txt`](../out/camera-runs/h264-core-60908bd3.txt), `-confirmed.txt`, [`gevg-baseline-60908bd3.txt`](../out/camera-runs/gevg-baseline-60908bd3.txt) | `60908bd3` | a full cycle of the decoder core: power → clocks → reset → flags → power-off, without a frame | `codec local flags: 0x0 -> 0xf -> 0x0`; `codec core verified: PD1, clocks, reset, flags, power-off` `[CAM]` |
| 12-06 18:27 | [`first-frame-877dae21.txt`](../out/camera-runs/first-frame-877dae21.txt) | `877dae21` | the first attempt at feeding a frame | **failure**: `result=-110` (timeout), `events=0x80`, only the slot acknowledgement arrived, no frame `[CAM]` |
| 12-06 19:22 | [`first-picture-857fbbba.txt`](../out/camera-runs/first-picture-857fbbba.txt), `-repeat.txt` | `857fbbba` | the first frame — the step "select the slot, wait for the acknowledgement, feed the frame" was added | **`result=0`**, `events=0x880 count=3 size=0xef86 status=0x8`, bank 0 filled `[CAM]` |
| 12-06 23:51 | [`sequence8-90fa345c.txt`](../out/camera-runs/sequence8-90fa345c.txt), `-repeat.txt` | `90fa345c` | eight frames in a row | eight completions, but all with the same check line of frame 1 and in bank 0 — the frame repeated, the last one never came out `[CAM]` |
| 12-07 00:17 | [`save8-596dc167-1796591857222395500.txt`](../out/camera-runs/save8-596dc167-1796591857222395500.txt), [`save8-596dc167-repeat.txt`](../out/camera-runs/save8-596dc167-repeat.txt) | `596dc167` | after the frame acknowledgement a slot operation "save" was added | banks 0–7 filled, frames 3–8 differ; `slot checkpoint acks=7`; 466–467 ms per frame `[CAM]` |
| 12-07 02:28 | [`drain8-ed3da380.txt`](../out/camera-runs/drain8-ed3da380.txt), [`drain8-ed3da380-repeat.txt`](../out/camera-runs/drain8-ed3da380-repeat.txt) | `ed3da380` | at the end the buffered output of the decoder was requested | `output drain: descriptor=0x747 pictures=8 outputs=8 result=0`; **8 frames in the correct order**; 3,742,893 and 3,733,187 us `[CAM]` |
| 12-07 02:31 | [`h264-sched-ed3da380-1796599889798365800.txt`](../out/camera-runs/h264-sched-ed3da380-1796599889798365800.txt), `.json` | `ed3da380` | the same test with idle-counter snapshots before and after | 3,732,278 us; the snapshots are in the json `[CAM]` |

The first successful frame and everything after it were obtained on one and the same r102 initramfs
(`INITRD.GZ` sha256 `bbc0b8ad…`, 11,089,460 B); only the kernel changed — driver steps were added to it.
The kit texts of every stage (`board.dts`, `manifest.json`, `usb-install.json`, the QEMU-verification
journal) are in `out/h264-kits/`.

## 3. What got in the way at first

1. **Memory.** The decoder needs a contiguous pool: two input banks of 64 MiB each, thirteen banks for a
   3840×2160 frame and two working areas of 12 MiB each. The pool `0xA9000000`, 320 MiB, is described in
   the device tree as `reserved-memory` with `no-map` and is bound to the device through `memory-region`
   `[STATIC]` `[CAM]`.
2. **Power and order.** The block is unpowered; its registers may be touched only after the three signals:
   "resources", the clocks and the acknowledgement of the PD1 domain. The first full cycle without a frame
   (17:46) proved that power-off and the return to the initial state work: the flags word `0x4F0` passes
   through `0x0 -> 0xf -> 0x0` `[CAM]`.
3. **The frame handshake.** The first attempt (18:27) fed a frame right after the session was opened and
   got only the slot acknowledgement (`events=0x80`), no frame. The stock firmware has three actions
   before a frame is started: select the slot, wait for the acknowledgement, feed the frame. With them
   (19:22) the first frame came out `[CAM]` `[STATIC]`.
4. **Output lag.** In the test clip the output lags one frame behind: interrupts 2…8 brought frames 1…7.
   Hence the "repeat of the first frame and the loss of the last one" in the 23:51 series. Fixed in two
   steps: a slot operation after the frame acknowledgement (00:17) and a request for the buffered output
   at the end (02:28) `[CAM]`.

## 4. How the test driver is arranged

The sources: `tools/kernel/z50_h264_platform.c` (the platform driver and the tests),
`tools/kernel/z50_h264_regs.c`, `tools/kernel/z50_h264_regs.h` (the register interface, from the
decompilation of firmware C2.60). The register operations were checked against the firmware code with a
Unicorn test (`tools/kernel/test_z50_h264_regs.py`) `[UNI]`.

### 4.1. What the driver exposes in sysfs

The device `/sys/bus/platform/devices/24070000.video-codec/`:

| File | Action |
|---|---|
| `dma_probe` (read) | the pool address and size, the tested page, the interrupt number, the result of the layout check; on the camera: `pool=0xa9000000 size=0x14000000 tested_page=0xa9000000 irq=28 cpu_readback=ok work_banks=2x12MiB layout_4k=verified` |
| `test_4k` (write `1`) | allocates a layout from the pool, writes marks to the beginning and the end of every bank, reads them back, frees |
| `test_pd1` (write `cycle-after-lcd`) | one cycle of the PD1 power domain: enable, wait for the acknowledgement, disable |
| `test_core` (write) | `reset-after-lcd` — reset and flags without a frame; `stage-first-frame` — only the preparation of the buffers and files; `first-frame-after-lcd` — one frame; `sequence-after-lcd` — eight frames |
| `frame_samples` (read) | 128 check bytes of each of the 13 banks after the power is switched off |
| `sequence_samples` (read) | the frame number, the bank, the completion time and 128 check bytes of every frame of the series |

### 4.2. Memory

| Piece | Size | Purpose |
|---|---|---|
| slab 1 | 128 MiB | two input banks of 64 MiB each — the bitstream |
| slab 2 | 128 MiB | eight frame banks of 12,441,600 B each (3840×2160×3/2), followed by two working areas of 12 MiB and a 4 KiB table |
| slab 3 | 64 MiB | five more frame banks |

Thirteen frame banks in total — as in the capture of the stock firmware (`bank_count: 13`). The slabs are
powers of two so that the coherent-memory allocator can allocate each of them in one go; the decoder is
accessed with identical physical addresses (32-bit DMA, no IOMMU) `[STATIC]`.

### 4.3. Power, clocks, reset

The full cycle (`z50_core_cycle`) is performed only from a known resting state: the domains word `0x3C`,
the selector `0x3110`, no outstanding requests, all three resource lines and all three gates in "stop".
Then, in order `[STATIC]` `[CAM]`:

1. **Resource lines** — the controller `0x04281000`: write `1<<28`, `1<<30`, `1<<31` to the offset
   `0x240` (acquire) or `0x140` (release); wait until bits 28/30/31 of the word `+0x40` clear.
2. **Clocks** — the shared CLKSTOP register `0x04280080`, bits 6, 7, 8: clear = run, set = stop; the
   remaining bits are preserved.
3. **The PD1 domain** — the controller `0x04287000`: set bit 8 of the selector (enable), clear the
   `[3:0]` field, the `[6:4] = 0x1` field, the `[14:12] = 0x1` field, trigger `+8 = 1`,
   `+0x10 = 0xA1`; wait for bit 0 in `+4`, write the acknowledgement `+4 = 1`, wait for bit 0 to clear;
   the domains word `+0xC` must become `0x3E` (it was `0x3C`).
4. **Codec reset**: `0xC00 = 0x800`, a pause of 1–2 ms, restore the four low bits of `0x4F0`,
   `0xC24 = 0x1FFEB0`, `0x4FC = 0`.
5. **Local flags** `0x4F0`: set bits 8, 2, 1, 4, then clear them; the journal must show
   `0x0 -> 0xf -> 0x0`.
6. Working with frames (below).
7. The reverse order: release the resource lines, stop the clocks, switch PD1 off, restore the selector.

If a power transition is not acknowledged, the driver sets the `pm_uncertain` flag and refuses to work
with the block until a reboot; all the memory slabs stay reserved so that a late bus transaction does not
land in someone else's memory `[STATIC]`.

### 4.4. The patch table and the session

- **The patch**: the DMA address of the table is written to the register `0x4B8`, the command
  `0xC00 = 0x400`, wait for bit 4 in `0xC20` to clear, then 34 coefficients: 16 to `0xA40…`, 16 to
  `0xC40…`, one each to `0xCE0` and `0xDDC` `[STATIC]`.
- **The session** (`z50_codec_start_first`): `0x440 = 0x7F000000`, `0xC00 = 0x1000`, `0xC24 = 0x1FFEB0`,
  `0x464 = 0`; the chroma plane offset `0x4D4`; the working-area addresses `0x400`/`0x404`; the input
  rings `0x490`/`0x498` (address, then size); the bank map through the index/value pair `0x438`/`0x43C`;
  `0xF14 = 0xFF81`, `0xF18 = 0xD8FF`, `0xF1C` = the number of banks; `0xD00 = 6`; `0xD1C = 0x100`; at the
  end `0x454 = 2` `[STATIC]`.
- **A frame** (four phases): **select** (`0xC00 = 0x1000`, `0x464 = 0`, `0x454 = 1`) → wait for the slot
  acknowledgement (bit 7 of the status `0xC28`) → acknowledge (`0xC30 = raw`) → **feed**
  (`0xC00 = 0x4000`) → wait for the frame to be ready (bit 11) → read the descriptor `0xFC0`,
  acknowledge, perform the slot operation `0x454 = 2` ("save") → wait for the acknowledgement → the next
  frame `[STATIC]` `[CAM]`.
- **The finale**: the command `0xC00 = 0x80` requests the buffered output, the descriptor is read after
  bit 7 clears; closing the session — `0xC00 = 0x1000`, `0x464 = 0x10`, `0x454 = 1`, `0xC00 = 0x8000`
  `[STATIC]`.

Errors are bits 13 (a decoding error) and 14 (an AXI error) of the status `0xC28`.

**The interrupt is not used.** No handler is registered in the GIC (there is no `request_irq` in the
driver); the driver polls `0xC28` with a `usleep_range(50, 100)` pause and reads the same latched status
as the stock firmware's handler `[STATIC]`. Interrupt numbers that are easy to mix up: `irq=28` in
`dma_probe` is the Linux number from `platform_get_irq`; `interrupts = <0 78 4>` in the device tree is
SPI 78; 110 is the number in the firmware (SPI + 32); in `/proc/interrupts` there is no decoder line.

**Frame geometry**, from the register `0xD08`: width = ((byte 1) + 1) × 16, height = (low byte + 1) × 16.
`0xEF86` → 3840×2160; `0x7743` in the failed run → 1920×1088 `[CALC]`.

### 4.5. Check pixels

Four points are taken from every frame bank — x = 256, 960, 1920, 3072 at y = 256, 640, 1080, 1600 — 16
bytes of luma and 16 bytes of chroma each, 128 bytes per frame in total. The reference is the same points
from the frames decoded in software (PyAV) from the same file; the script `tools/h264-build/series_ref.py`
compares them and checks that the verifier rejects a missing frame, corrupted pixels, a repeated timestamp
and repeated pixels `[STATIC]`. The test does not keep the full frame — only these samples.

## 5. Test data

| File on the card | What it is | In the repository |
|---|---|---|
| `/run/z50-log/H264TEST/HC06TEST.264` | 6,939,446 B, sha256 `84e9d5c4d7d497dc21b7e754a8a51f7f649dda6d96e37986603935a59cd2275b`, CRC32 `0xE0128DAF`. An Annex B stream of the first eight frames of the movie `DSC_0002.MOV`, shot on this camera; the frame sizes are 1,287,698, 904,109, 1,085,907, 811,565, 782,995, 777,502, 649,337, 640,333 B. Prepared by the script [`desktop/h264_feed.py`](../desktop/h264_feed.py) | no — shoot your own clip and prepare the stream with the same script; the reference for the samples is [`out/h264-stock-trace/stock-run07/HC06TEST.JSON`](../out/h264-stock-trace/stock-run07/HC06TEST.JSON) |
| `/run/z50-log/H09TABLE.BIN` | 4,116 B = a 20-byte header + 4096 bytes of the decoder patch table, sha256 `743831560dca45f449f4c6a843d1c0ea1bd59b140b2ec580f7eb7d93280874f5`. Captured by the HC09 tracer (run 10) from the working stock firmware; per the tracer report the bytes match the C2.60 firmware image (offset 30,360,692) | **no, and there never will be**: this is stock-firmware data. The driver reads the file skipping 20 bytes, 4096 bytes, CRC32 `0x31D49DFE` |

The tracer reports of the stock playback: `out/h264-stock-trace/stock-run07/report.json` (HC06),
`out/h264-stock-trace/stock-run10/report.json` (HC09: 187 measurements over 24.54 s; the decoder
settings — 13 banks, two working areas, the patch table).

## 6. Results and speed

The last three runs on the kernel `ed3da380` (the time from the start of the test, us):

| Run | First frame | Total | Intervals between frames | Waits: open / select / feed→frame / save |
|---|---|---|---|---|
| `drain8-ed3da380` | 933,143 | 3,742,893 | 466,902, 466,520, 468,892, 471,709, 466,835, 468,870, 22 | 249 / 3,395 / 3,731,953 / 7,057 |
| `drain8-ed3da380-repeat` | 932,388 | 3,733,187 | 467,323, 466,732, 466,851, 466,279, 466,357, 467,231, 26 | 224 / 2,627 / 3,727,864 / 2,093 |
| `h264-sched-ed3da380-…` | 933,534 | 3,732,278 | 466,223, 466,360, 467,421, 466,298, 466,252, 466,167, 23 | 227 / 2,158 / 3,727,173 / 2,477 |

- Eight frames in 3.74 and 3.73 s — **about 2.14 fps**; 466–472 ms per frame, the spread is less than
  1.2% `[CAM]`.
- The time between feeding a frame and the ready signal is **99.7% of the whole test** (3,731,953 of
  3,742,893 us); opening, the slot selection and the saving take milliseconds `[CALC]`.
- The first frame comes out after 933 ms — two intervals: the output of the stream lags one frame behind.
  The last interval, 22–26 us, is the sampling of the buffered output, not decoding `[CALC]`.
- All eight frames are in presentation order, the check samples matched the reference
  (`8 pictures verified in presentation order`) `[CAM]`.
- The stock firmware plays `DSC_0002.MOV` with a timestamp step of 1001/30000 s — 29.97 fps; 501 frames
  (264,457,164 B) were packaged and verified by the stock path in 11.9–23.5 s. The statement "in 10 s the
  camera went from frame 198 to 498" is 300 frames × 1001/30000 s = 10.01 s `[CAM]` `[CALC]`.
- The measurement is of decoding into memory: screen output was not part of the test. This is **not** a
  measurement of the block's top speed: the frames are fed one at a time.

The file `h264-sched-ed3da380-1796599889798365800.json` is three snapshots (idle, before, after) of ten
counters with pairs of numbers at the keys 1, 72–75, 84, 85, 92–94 and the durations
`baseline_s = 5.125`, `job_s = 4.39`. The purpose of the keys is not described in the saved scripts; what
can be seen is that over the test counter 74 grew from 12,270 to 26,158, counter 72 by ~1,300 per
snapshot, and the rest barely changed. No meaning has been attributed to these pairs in the repository so
far.

## 7. Why it is slow: theories

There is no proven explanation. Below is what follows from the journals and what is being checked against
it.

**Uniformity.** The interval of 466–472 ms per frame is the same in all three runs, with a spread of about
1%. A delay caused by the scheduler or by polling does not look like this: it would be uneven. It looks
like a deterministic limit — the clock or the bus bandwidth `[HYP]`.

| No. | Theory | For | Against | How to check |
|---|---|---|---|---|
| T1 | **The decoder clock is below the stock one.** The driver only opens the gates (bits 6–8 of the word `0x04280080`) and programs neither the selector nor the divider of the codec clock. Per the SDK the codec clock is a separate field (RIBCLK, up to 466 MHz) `[SDK]`; where it is on the Z50 was not found. If the selector remained in the loader's position, the block computes at a low clock | the ratio of 467 ms to 33.4 ms ≈ 14 — looks like a division factor; the uniformity | the word `0x04280088` reads as `0xEE` under Linux — the same as in the stock playback `[CAM]` | capture the strobe words `0x04280074–8C` and the clock page during the stock playback (an NKA tracer) and compare against Linux before/after the test |
| T2 | **The wrong gates are open.** A comparison of the word `0x04280080` (1 = the clock is stopped): under Linux at idle `0x01FFC1FF` (bits 0–8 stopped), during the test the driver opens only 6–8; the stock firmware during frames — `0x01FFC1C0`, that is, **bits 0–5 are running** `[CAM]` | the numbers are taken from two journals of one camera | bits 0–5 may feed other blocks that are active during the stock playback (for example, the display); decoding does proceed without them | open bits 0–5 one at a time for the duration of the test and measure; first capture a snapshot of the word on the stock side in pause and during playback |
| T3 | **Memory access.** The decoder writes a 12.4 MB frame and reads the reference ones; if the memory-channel bridges or the AXI priorities are left in their default state, the DMA may be slow. In the driver the port map `0x438/0x43C` is filled with its own addresses | 466 ms to write a 12.4 MB frame amounts to ≈ 27 MB/s — a low DMA bandwidth | on the stock side the port map leads to its pools; the pixels are correct, there were no AXI errors (bit 14) — only the settings can be compared, not the addresses | compare the codec registers (`0x4F0`, `0xC20`, `0xD08`, `0x4D4`, `0xF1C`) between the stock capture (the fields `codec_4f0_c20_d08_4d4_f1c` in report.json) and Linux after a session |
| T4 | **Polling latency.** The driver learns that the result is ready late | — | polling every 50–100 us; the last two frames are 22–26 us apart, so the detection takes tens of microseconds, not hundreds of milliseconds `[CALC]` | register an interrupt handler and repeat the measurement — that will settle the question once and for all |
| T5 | **Frames one at a time.** The test feeds strictly one frame at a time, the stock pipeline keeps several | on the stock side the buffers are fed ahead | a one-frame output lag explains at most a twofold loss, not a fourteenfold one `[CALC]` | feed two frames without waiting for readiness and see whether the intervals come back to back |
| T6 | **The block mode.** The 34 coefficients and the mode words (`0xD00 = 6`, `0xD1C = 0x100`, a zero options mask) are taken from the stock capture; a different mode could enable power saving | the coefficients match the capture | the pixels of all the frames are correct — the block works in the stock mode in substance | a diff of the session registers between the stock capture and Linux |

The order of checking adopted in this work: first the maximum pause between polls (done — T4 is
practically ruled out), then the clock source, the divider and the memory-access settings against the
stock mode (T1–T3), and after every change — both the speed and the frame match. Once the decoder keeps
the pace of the clip — connect its output to the video layer of the screen and check the smoothness on
the display.

## 8. How to reproduce

1. **Build the kernel with the driver.** The driver goes into `drivers/soc/` of the kit's Linux 6.1.176
   tree, `make O=… zImage` with `ARCH=arm CROSS_COMPILE=arm-none-eabi-`. The recipe and the scripts of
   the build VM are in `tools/h264-build/` (`drain_vm.py` starts the machine, `drain_setup.py` installs
   the packages, `drain_build.py` transfers the sources and builds, `drain_export.py` exports
   `Image`/`zImage` with a sha256 check). A build takes ~7 minutes after the first installation of the
   packages. The marker in the image (`output drain`) confirms that the kernel has the needed driver
   version.
2. **Device tree.** A `video-codec@24070000` node with `compatible = "nikon,z50-h264"`, four `reg`
   ranges named `codec`, `pmu`, `resources`, `clock-stop` and a `memory-region` — the ready-made
   `out/h264-kits/h264-linux-drain8/board.dts`.
3. **Check in QEMU.** `tools/kernel/test_h264_pool_arm.py` boots this kernel on `virt` and runs the
   allocator and the tests; the verdicts `Z50_SEQUENCE_IDLE_PASS`, `Z50_FRAME_STAGING_PASS`,
   `Z50_POOL_PASS` (the journal `out/h264-kits/h264-linux-drain8/qemu-pool-test.log`). There is no
   decoder in QEMU — the checks there are only about memory and error handling `[QEMU]`.
4. **Build the kit and install it.** `tools/kernel/build_h264_memory_probe.py` builds a kit from r102
   with the new kernel; `bt_console.py install <kit>` writes the boot files over the USB console (CDC
   ACM, VID `0x0525`, PID `0xA4A7`) with a per-file sha256 verification. A new kit starts only after the
   camera is switched off and on again.
5. **Put the test files** into `/H264TEST/` and the card root (the table in section 5), switch the camera
   on with the Playback + Menu + OK combination.
6. **Run the test.** `tools/kernel/test_h264_power_usb.py` (the script `drain_wait_camera.py` waits for
   the camera over USB and starts it itself) or manually from the console:

```
write /sys/bus/platform/devices/24070000.video-codec/test_4k 1
cat /sys/bus/platform/devices/24070000.video-codec/dma_probe
sha256 /run/z50-log/H09TABLE.BIN /run/z50-log/H264TEST/HC06TEST.264
write /sys/bus/platform/devices/24070000.video-codec/test_core sequence-after-lcd
dmesg 256
cat /sys/bus/platform/devices/24070000.video-codec/sequence_samples
```

## 9. Safety

- The test is started **only** from a known resting state; if the power domain did not acknowledge the
  transition, repeated tests are blocked until a reboot, and the memory slabs stay held.
- The codec registers are read only after the resource lines, the clocks and the PD1 acknowledgement:
  reading the unpowered block hung the camera (the HDMI incident) `[CAM]`.
- `peek` runs as a child process — a read fault kills only that child; `poke` has no protection. The
  dangerous addresses are in [pitfalls](pitfalls.md).
- Everything happens in RAM; the flash is not written. The rollback of any experiment — switching the
  camera off.

## 10. Open questions

1. The cause of the low speed (section 7) — not established.
2. The clock strobe word `0x04280088` matches the stock one, while the gates of the word `0x04280080` do
   not (the table, T2); what exactly bits 0–5 feed is not known.
3. Why the first frame attempt (18:27) got only the slot acknowledgement is not explained in the files;
   only the result changed after the slot-selection step was added.
4. The purpose of the counters in `h264-sched-*.json` is not described.
5. The decoder interrupt is not connected; the number in `dma_probe` (28 on the camera, 29 in QEMU),
   SPI 78 in the device tree and 110 in the firmware refer to one and the same line.
6. Frame output to the screen, a V4L2 driver, a continuous stream, sound — not started.
7. The stock packaging time of `camera-linux-feed` is 23.53 s versus 11.867 s in the repeat, on the same
   501 frames; there is no explanation in the files.

## Provenance

workspace: [`линукс/out/camera-runs`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/camera-runs) — the journals of the camera runs h264-*, first-*, sequence8-*, save8-*, drain8-* (2026-12-05 — 2026-12-07)
workspace: Z:\proshivka\линукс\out\h264-linux- (local only)* — the kits of the nine stages (board.dts, manifest.json, usb-install.json, qemu-pool-test.log)
workspace: [`линукс/out/h264-stock-trace`](../out/h264-stock-trace/) — captures of the stock playback by the HC06/HC09 tracers (report.json); the tracers themselves are nka/h264_trace.c
workspace: [`линукс/kernel`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/kernel) — the sources of the driver and the tests (copied into tools/kernel)
tmp: C:\tmp\z50-h264-build — the scripts of the build machine and the installation (copied into tools/h264-build)
tmp: C:\tmp\z50-h264-build\irq-local.txt, worker.txt, workscan.txt — firmware disassembly listings, not included in the repository
