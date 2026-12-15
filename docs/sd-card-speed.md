# SD card: why 3.9–4.5 MB/s and how to raise the clock to High Speed

[Русская версия](sd-card-speed.ru.md)

The Linux kit lives on the card, and the camera reads it 5–6 times slower than the card itself
allows. Hence almost half of the desktop boot time. The document takes the cause apart through
registers and sources, gives a ready-made patch, console commands that answer — without a rebuild —
the question of whether the patch will bring a gain, and a plan for checking on the camera. At the
end — what the 2026-12-07 camera run showed that differed from what the report led one to expect.

| Tag | Meaning |
|---|---|
| `[CAM]` | confirmed on the physical camera (log lines, register readings) |
| `[STATIC]` | derived from image bytes, sources and configs — not executed |
| `[SDK]` | vendor documentation or sources of the same IP (the M10V / SC2000 family) |
| `[CODE]` | read in the code or files of an external project (the mainline kernel, third-party BSPs) |
| `[CALC]` | a calculation or an estimate from recorded numbers |
| `[HYP]` | hypothesis, unverified |
| `[PLANNED]` | planned, not done |

## 1. In short

- **What is proven.** The SD host at `0x2A100000` does not report its base clock to the kernel: the
  base clock field in the CAPS register reads as zero. Our boot glue plugs in 50 MHz as a guess for
  this, and the driver divides that figure by 4 — the result is a limit of 12.5 MHz `[CAM]` `[STATIC]`.
- **What is assumed.** The real base of the host is `uhs1clk0`, a divider of PLL7 (1600 MHz), and it
  is certainly higher than 50 MHz; the stock firmware keeps the card at a base of at least 50 MHz
  `[SDK]` `[HYP]`.
- **What has been done.** A two-line patch (`tools/sd-clock/sd-clock.patch`) and a test plan
  ([`tools/sd-clock/README.ru.md`](../tools/sd-clock/README.ru.md)). The patch **was not applied**: it requires a kernel rebuild and
  the owner's decision `[PLANNED]`.
- **What the camera showed on 2026-12-07 02:41.** The guess about "50 MHz plugged in blindly" was
  confirmed to the letter. But in the same run the kernel prints `using ADMA` and
  `new high speed SDXC card`, and a direct read of the card gave ≈11 MiB/s — above the ceiling of
  the 12.5 MHz bus. The premise "the card stays at 12.5 MHz in Default Speed" is not confirmed by
  this; the discrepancy is not explained yet — section 6 `[CAM]`.

## 2. The chain of causes

1. The SDHCI CAPS (`0x2A100040`) of the Z50 in the boot log is `0x21EA0000`: the base clock field
   (bits 13:8) = 0, the timeout clock field (bits 5:0) = 0 — the hardware does not report the base
   clock of the host to the kernel `[CAM]`.
2. The mainline 6.1 kernel, on a zero field, requires a `get_max_clock` operation from the driver,
   otherwise probe ends with `-ENODEV` (`sdhci.c:4438-4447`) `[CODE]`. In the tree of our kit
   `sdhci-milbeaut.c` implements such an operation — the card works with the zero field; the
   mainline version of the driver has none. Hence the conclusion that the kit's tree carries a
   vendor edit: `get_max_clock` returns `clk_get_rate(core) / 4` (a port from the GoPro 4.19.124
   tree, `sdhci-milbeaut.c:278-292`) `[STATIC]` `[SDK]`. The text of the function in the kit's tree
   has been verified by no one — the driver file exists only in the build virtual machine `[HYP]`.
3. The "core" reference is fictitious. When the card is handed over to the kernel, `z50_sd_clocks()`
   (`z50-stages.c:1616-1638`) reads CR_SET (`0x2A100220`) — it equals `0x0`: in an SAPP-path boot
   nobody programmed the bridge, the ROM reads the card with its own driver. The field in CAPS is
   zero too — the function plugs in 50 MHz and registers the fictitious `z50-sd-core` clock
   `[STATIC]`. Camera log: `z50: sd: CR_SET 0x0 CAPS 0x21ea0000 CDR 0x1 WP_CD 0x6 -> core
   clock 50000000 Hz` `[CAM]`.
4. The outcome: `max_clk` = 50 MHz / 4 = **12.5 MHz**. The `max-frequency = <25000000>` property in
   the DT does not raise the limit, it only clamps it from above (`sdhci.c:4482-4483`) `[CODE]`. A
   bus of 12.5 MHz × 4 bits = 6.25 MB/s theoretically; in practice 3.9–4.5 MB/s `[CAM]`.
5. The real base of the host per the SC2000/M10V school: the host BCLK = `uhs1clk0`, parent PLL7
   (1600 MHz), the CLKSEL1 field bits 7:3, codes 0..4 = /2, /3, /4, /8, /16 → 800 / 533 / 400 /
   200 / 100 MHz (`clk-milbeaut.c:172-176, 265`; `sc2000-clk.h`) `[SDK]`. In our chain nobody
   touches it: it stands in the position the loader left it in, and the kernel does not know about
   it.

The clock chain: PLL7 (1600 MHz) → `uhs1clk0` (CLKSEL1, bits 7:3) = the host BCLK → BCLKSELCTRL
inside the host (/1…/256) = the divider base of the SDHCI → ClockControl (a 10-bit even divider) =
the card clock `[SDK]`.

## 3. How the stock firmware drives the card

- The RTOS-SDK constants for the SD0 host: Base = **50 MHz** ("200000/4"), SDR50 = 100 MHz
  ("400000/4"), SDR104 = 175 MHz ("700000/4"), Trn = 25 MHz; the "/4" is the BCLKSELCTRL divider
  inside the host itself (`mw_user_custom.c:380-409, 544-548`, `mw_user_custom.h:54-60`) `[SDK]`.
- The Z50 writes 4K to a UHS-I card, which means the stock firmware drives the card at High Speed at
  the very least (a 50 MHz base), most likely SDR50/SDR104 at 1.8 V — judging by the SDK constants
  together with the host capabilities `[HYP]`.
- **The emulator trace** (a boot capture of 2026-12-06: 306 291 MMIO events, of which 158 inside
  the `0x2A100000` window). All stock writes into the SD-host window over the boot `[QEMU]`:

| Register | Value | Function by symbol index |
|---|---|---|
| `0x2A100200` SOFT_RESET | 0x0 → 0x1 | `FUN_1026adfe+0x92/+0x6a` — bridge reset and releasing the reset |
| `0x2A100230` CDR_SET | 0 → **0x1** | `FUN_1026adfe+0x96/+0xa0` — the CDR timer (mainline writes 3) |
| `0x2A100210` WP_CD_LED_SET | 0 → **0x2** | `FUN_1026adfe+0xa4`; RMW `FUN_103b81f0` |
| `0x2A100124` ESD_CONTROL | → **0x200** | `FUN_1026aef4+0x58`; RMW `FUN_103b5fac` |
| `0x2A100204` | → 0x0 (RMW) | `FUN_103b5ca6` |
| `0x2A100100` TUNING_SETTING | → **0xF** | `FUN_103b94b6+0x40` |

  There are **no** writes to the SDHCI registers `0x00–0xFF` (ClockControl `0x2C`, HostControl
  `0x28`, PowerControl `0x29`), to CR_SET `0x220` or to the CLKSEL words in the trace — this is an
  artifact of the model: the emulator intercepts the card at the level of the vendor registers
  (`nikon-z50-display.c:3879-3884`), and the stock code sets the clocks before the trace begins
  (ROM/IPL). The exact stock mode during video recording is not visible from the trace `[QEMU]`.

The trace filter is `tools/sd-clock/sd1_filter.py`, the digest is `tools/sd-clock/trace-summary.txt`.

## 4. Why a loader-side change will not help

The SAPP/LNXSTG loader reads the kit through the ROM FAT API (`lf_read`/`kl_read`, the ROM calls
`0x6b4`/`0x6ec`) with 128-byte requests and a bitwise CRC32. The whole kit — ZIMAGE 6 618 036 +
INITRD.GZ + Z50.DTB + KERNLOG.BIN 262 144 ≈ 18.0 MB ≈ 140 275 requests. The loader phase is limited
by the overhead of the ROM protocol, not by the card clock `[CALC]` `[HYP]`.

Even if CR_SET is written from the loader, the kernel reprograms the bridge at startup: the driver
probe rewrites CR_SET from `clk_get_rate(core)`, and the limit is set by `get_max_clock = core/4`.
The loader can only fake the reference (write BCLKFREQ = 50 so that the kernel "guesses" 200 MHz) —
fragile, and the same thing is done by a single line in `z50-stages.c`. The loader is needed only
to change `uhs1clk0` itself — and the 25 MB/s goal does not require that `[STATIC]`.

## 5. Fix options

The goal is a bus of ≥ 25 MHz, preferably 50 MHz (High Speed = 200 Mbit/s as declared by the card).
The DT already has `cap-sd-highspeed` and `no-1-8-v` (3.3 V ⇒ DS/HS only, UHS-I is off — safe)
`[STATIC]`.

| Option | What changes | Result | Status |
|---|---|---|---|
| **1 (recommended)** | the reference 50 → 200 MHz in `z50_sd_clocks()` + DT `max-frequency` 25 → 50 MHz | `max_clk` = 200/4 = 50 MHz; the kernel performs the HS switch; 15–22 MB/s expected `[CALC]` | the patch is ready, not applied `[PLANNED]` |
| **1a (the first step)** | only the reference → 200 MHz, the DT stays at 25 MHz | a 25 MHz bus (Default Speed), 12.5 MB/s theoretical, ≈ 2.5× over the current value; no HS switching — the safest as far as signaling goes | `[PLANNED]` |
| 2 | an edit of `get_max_clock` in the driver: return `clk_get_rate(priv->clk)` without the /4 | numerically equal to option 1 with a 50 MHz DT | not included in the patch: the function is shared with the Wi-Fi SDIO (`sdio1_clk` 50 MHz) — without the /4 Wi-Fi would get 50 MHz instead of 12.5; if desired it can be fenced off by the compatible `nikon,z50-wifi-sdio` `[HYP]` |
| 3 | raise `uhs1clk0` itself: an RMW of the CLKSEL1 field bits 7:3 with write-enable and a strobe (CLKSTOP/CLKSEL11) | a base of 400–800 MHz, SDR50/SDR104 become possible | a separate round: the address of the CLKSEL1 word is not localized on the Z50, `no-1-8-v` has to be removed, plus 1.8 V and tuning `[PLANNED]` |
| DT only | `max-frequency` without touching the reference | **does not work**: the property clamps `f_max` only downward; with `max_clk` = 12.5 MHz there is no way above 12.5 `[CODE]` | documented so that no one repeats it |

The safety of option 1: the real card clock is always ≤ the real base; if the base turns out to be
lower than expected, the divider will give less — the kernel will record the actual frequency, it
will just be slower `[CALC]`.

**What option 1 does not fix.** The divider is computed from the imaginary reference (200 MHz after
the patch), while what is actually divided is the real one (`sdhci.c:1954-1966, 1983`: when
`max_clk <= clock` the divider is 1); `actual_clock` is also computed from the imaginary one, so
`/sys/kernel/debug/mmc0/ios` always shows 12500000 `[CODE]`. What the patch will deliver depends on
the real reference `[CALC]`:

| Real reference | What the patch delivers (step 2) |
|---|---|
| 12.5 MHz | the clock rises to 50 MHz — the full gain, if the CPU or the DMA can keep up |
| 25 MHz | the clock rises to 25 MHz (divider 1), not to 50 |
| 50 MHz | the clock is already 50 MHz (Default Speed beyond the specification); the patch does not change the clock, the gain is ≈ 0 |

If the data is moved by the CPU (PIO), 15–22 MB/s is the upper bound, ≈ 8–12 MB/s is more
realistic, and the figure is strongly affected by someone else's load: in r102 both cores are busy
with polling loops (≈ 200 %), and the read thread is starved of time. A clock patch does not fix
this; the fixes are unloading the idle (the r103-ui kit — [ui-kit-r103](ui-kit-r103.md)) and,
further on, DMA `[CALC]`.

## 6. What the camera showed on 2026-12-07 02:41

A camera run, the same boot_id `ed3da380-ff44-4fac-a23b-038e2167a9c7` as the decoder runs
(`drain8`): the kernel with the decoder driver and the previous r102 init (the `desktop.image-verified`
line has no `layer=` field, which the r103-ui kit init prints), the desktop from the card. Logs:
`out/camera-runs/sd-ui-baseline-20261207-024150.txt`,
`out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt` `[CAM]`.

```
<5>[    7.735233] z50: sd: CR_SET 0x0 CAPS 0x21ea0000 CDR 0x1 WP_CD 0x6 -> core clock 50000000 Hz
<6>[    7.782312] mmc0: SDHCI controller on f_sdh30 [2a100000.mmc] using ADMA
<6>[    7.815083] mmc0: new high speed SDXC card at address aaaa
```

```
z50> peek 0x2a100028 2
2a100028: 00000f16 000b0007
z50> peek 0x2a100040 2
2a100040: 21ea0c83 00002003
z50> peek 0x2a100220 1
2a100220: 01030c00
z50> perf sd
direct SD read: 16777216 bytes in 1.484063519s, 11039 KiB/s
z50> perf sd
direct SD read: 16777216 bytes in 1.476653332s, 11095 KiB/s
```

| The SD report's claim | The 02:41 run | Verdict |
|---|---|---|
| "The 50 MHz reference is a guess" (CR_SET = 0, the CAPS field = 0) | `CR_SET 0x0 CAPS 0x21ea0000 … -> core clock 50000000 Hz` | confirmed to the letter `[CAM]` |
| "At probe the driver rewrites CR_SET: BCLKFREQ = 12, TOCLKFREQ = 3, TOCLKUNIT = 1" | `2a100220: 01030c00` (0x0c = 12, 0x03, 0x01) | confirmed `[CAM]` |
| "The host has no ADMA; PIO or SDMA not checked — the upper CAPS word was not read on the camera" | `using ADMA`; the upper CAPS word `0x00002003` | contradicts: the host works through ADMA `[CAM]` |
| "The card stays in Default Speed" | `new high speed SDXC card` | contradicts; the `ios` fields (clock, timing) were not captured `[CAM]` |
| CAPS reads zero in the reference field | the log: `0x21ea0000`; later in the same run: `0x21ea0c83` | two different reads of one register, no explanation `[CAM]` |
| "The camera reads 3.9–4.5 MB/s" | `perf sd`: 11 039 and 11 095 KiB/s (≈ 10.8 MiB/s) | above the theoretical ceiling of 12.5 MHz × 4 bits (6.25 MB/s = 5 960 KiB/s) `[CALC]` |

The desktop labels in the same run (`assembled=false`):

| Label | Elapsed from the start of the desktop stage | Step | r99/r100 budget `[CAM]` |
|---|---|---|---|
| `desktop.base-open` | 1.06 s | — | the card found +1.0 s |
| `desktop.image-verified` | 47.64 s | 46.58 s | SHA-256 of the 215.4 MiB base = 46.6 s (4.5 MB/s) |
| `desktop.media-ready` | 1 min 08.96 s | 21.32 s | assembling media 83.8 MiB into tmpfs + SHA = 21.5–21.6 s (3.9 MB/s) |
| `desktop.mount-ready` | 1 min 14.06 s | 5.10 s | mounts 3.9 s |
| `desktop.x11-ready` | 1 min 57.02 s | 42.97 s | the X phase 42.7 s |

The labels belong to the previous init: the image verification runs **before** the mounts, the media
layer is assembled in tmpfs. The stages matched the r99/r100 budget to tenths of a second, the ready
desktop at 133.7 s after the kernel start (the desktop stage began at 16.7 s; kernel log marks:
17.73 / 64.29 / 85.61 / 90.70 / 133.68 s). For the r103-ui kit this run is only a fresh "before"
point: the "mount before verification" path took no part in it, and the run neither confirms nor
refutes the "x11-ready ≈ 55 s" estimate `[CAM]`.

**What does not add up here.** One boot contains both a direct read at 10.8 MiB/s (≈ 11.3 MB/s) and
a base-layer verification at 4.5 MB/s; meanwhile the bus, according to the report, cannot give more
than 6.25 MB/s.

The `perf sd` read bypasses the page cache: the command opens the partition `/dev/mmcblk0p1` with the
`O_DIRECT` flag and reads 16 MiB starting 4 MiB into it — both in the r102 tree and in the r103 tree
(`measureCardRead`, `debugshell_linux.go`) `[CODE]`. Therefore the "warm cache" explanation of the
early reports does not fit: 16 MiB really did pass over the bus in 1.48 s, and on a four-bit bus that
needs a clock of at least ≈ 23 MHz `[CALC]`. Two conclusions, both with reservations `[HYP]`:

1. in this run the bus did run faster than 12.5 MHz — consistent with the `new high speed SDXC card`
   line; either the host's reference clock is higher than 50 MHz and the divider computed from the
   wrong reference yields a higher clock, or the card was switched to High Speed mode;
2. the slow verification phase is then limited not by the bus but by the software path of reading a
   file: single-threaded reading through the file system and the page cache, sequential SHA-256, the
   request size (128 KiB readahead).

If the second is true, the clock patch (section 8) will not speed up the image verification until
the file read path is fixed. What is not known: the real bus clock (the `ios` fields were not
captured), in which area of the card the layer files lie, and what requests the driver sends. "Step 0"
below tells the variants apart: a read of `/sys/kernel/debug/mmc0/ios` (the `clock`, `timing`
fields), a cold read of the layer **file** by an ordinary read (through the page cache, after
`drop_caches`) and the same amount directly from the block device. Until then one cannot rely on the
premise "the 12.5 MHz bus is the main bottleneck".


## 7. Step 0: console commands without a rebuild

The five commands of the test plan (`dmesg`, `perf sd`, three `peek`) plus two added cold reads:
directly from the device (with the CPU time counted) and of the layer file by an ordinary read. They answer the question "will the patch give ×4, ×2, or nothing". They work on
the r102 kit and on
r103-ui: the USB console (`bt_console.py` or any terminal on `/dev/ttyGS0`), read-only (one command
drops the page cache by writing to `/proc/sys/vm/drop_caches` — it does not touch the card or the
registers) `[PLANNED]`
(in the 02:41 run `peek` and `perf sd` were executed; `dmesg`, `ios` and the cold read were not).

| Console command | What we read | How to interpret |
|---|---|---|
| `dmesg 0` | all kernel lines | the line `mmc0: SDHCI controller on 2a100000.mmc [...] using ...`: PIO — the CPU hauls the data (the clock gain is limited, ≈ 8–12 MB/s); DMA — the CPU is free, the gain is closer to the theoretical one; `mmc0: new ... card at address ...` — the card mode |
| `perf sd` | a direct 16 MB read (present in r102) | the baseline speed |
| `peek 2a100044 1` | the upper CAPS word | bit 0 = 1 → SDMA is present; 0 → PIO only |
| `peek 2a10002c 1` | the clock divider register | the divider field (bits 21:8; for v3 the divider = 2 × the value) — what the driver actually wrote |
| `peek 2a100200 12` | the vendor registers `0x200–0x22C`, including CR_SET (`0x220`) | CR_SET: the BCLKFREQ field (bits 13:8) = reference/4 MHz as the driver believes (now 12) |
| `sh cat /proc/stat \| head -1; dd if=/dev/mmcblk0p1 of=/dev/null bs=1M count=16 iflag=direct 2>&1 \| tail -1; cat /proc/stat \| head -1` | the same read + CPU time (ticks of 1/100 s) | if during the read the `idle` column barely grows — the CPU is busy with the transfer, the clock is not the main thing |
| `sh echo 3 > /proc/sys/vm/drop_caches; cat /proc/uptime; dd if=/run/z50-log/DESK93.SFS of=/dev/null bs=1M count=64 2>&1 \| tail -1; cat /proc/uptime` | a cold read of the layer **file** by an ordinary read (file system, page cache), 64 MiB | ≈ 4.5 MB/s with a direct read of 11 MB/s — the bottleneck is in the file read path, not the bus; ≈ 11 MB/s — the bottleneck is the clock alone |

The console splits the line on spaces and glues it back together, so quotes around the `sh` command
must not be used. Nothing is written to the card or to the registers; `peek` runs as a child process
(a failed read kills only it). To these commands one should add a read of `ios`:

```
sh cat /sys/kernel/debug/mmc0/ios
```

(if debugfs is mounted; otherwise — mount it). The results go into the SD report, and only then
decide about the build.

The expected branches:

| Log | What to do |
|---|---|
| `using DMA` (SDMA/ADMA) | the patch makes sense in full: step 1 → step 2 |
| `using PIO`, the read hogged the CPU | first measure it on `linux-r103-ui` (the background load is removed there) — if it grew, part of the bottleneck is already gone; do step 1, step 2 — depending on the result of step 1; in parallel, file a DMA task |
| `perf sd` on r103 the same as on r102, PIO | the bottleneck is the CPU, the clock is secondary: step 1 at the most, the "DMA for SD" topic goes onto the plan |

## 8. The `sd-clock.patch` patch

File: `tools/sd-clock/sd-clock.patch`. The idea: we do not touch the vendor formula
`max_clk = core/4` (the driver file on the build machine is not available for inspection, and the
same code also serves the Wi-Fi SDIO). What is fixed is the "core" reference: 50 → 200 MHz gives
`max_clk` = 50 MHz — High Speed is reached whatever of the possible real bases applies. The side
fields of CR_SET remain within their limits: BCLKFREQ = 200/4 = 50 (< 255), TOCLKFREQ = 200/16 =
12 (< 63), TOCLKUNIT = 1.

```diff
--- a/линукс/kernel/src/arch/arm/mach-milbeaut/z50-stages.c   (строки 1626-1632 проверены чтением файла)
+++ b/линукс/kernel/src/arch/arm/mach-milbeaut/z50-stages.c
@@ -1626,7 +1626,9 @@
 	rate = ((cr >> 8) & 0x3f) * 4000000;
 	if (!rate)
 		rate = ((caps >> 8) & 0xff) * 1000000;
 	if (!rate)
-		rate = 50000000;
+		/* CR_SET=0/CAPS base=0 on Z50: the guess must satisfy
+		 * max_clk = rate/4 (vendor get_max_clock) = 50 MHz HS. */
+		rate = 200000000;
 	pr_notice("z50: sd: CR_SET %#x CAPS %#x CDR %#x WP_CD %#x -> core clock %u Hz\n",
 		  cr, caps, readl(sd + 0x230), readl(sd + 0x210), rate);
--- a/линукс/release.py   (строки 72-73 проверены чтением файла)
+++ b/линукс/release.py
@@ -70,8 +70,8 @@
                 'compatible = "socionext,milbeaut-m10v-sdhci-3.0"; reg = <0x2a100000 0x1000>; '
                 'interrupts = <0 198 4>; bus-width = <4>; non-removable; no-1-8-v; cap-sd-highspeed; '
-                'max-frequency = <25000000>; disable-wp; no-sdio; no-mmc; }; };')
+                'max-frequency = <50000000>; disable-wp; no-sdio; no-mmc; }; };')
```

Applying: (1) the first hunk goes to `z50-stages.c` (the edit lives in the kit's rNN.sh, like the
other r-edits); (2) the second one — to `release.py`, `board.dts` is regenerated by the build;
(3) build the release `sh buildenv/build-release.sh rNN "z50: rNN sd clock 50MHz HS"`; (4) in
`sapp/build_sapp_linux.py` and `sapp/test_sapp_linux.py` fix the `linux-rNN` name. If the second
hunk does not apply (the `release.py` lines have shifted) — replace in `release.py` the single
substring `max-frequency = <25000000>` with `max-frequency = <50000000>`.

**A two-step mode**, if 50 MHz gives read errors: step 1 — the first hunk only (a 25 MHz bus,
Default Speed); step 2 — plus the second hunk (a 50 MHz DT), the kernel will perform the HS switch
(`cap-sd-highspeed` is already in the DT, 3.3 V signaling).

## 9. Verification plan

| Step | Bus | Theoretical limit | Expected read |
|---|---|---|---|
| r102 (baseline) | 12.5 MHz, Default Speed | 6.25 MB/s | 3.9–4.5 MB/s (already measured) `[CAM]` |
| Step 1: the first hunk only (the reference 200 MHz) | 25 MHz, Default Speed | 12.5 MB/s | ~8–11 MB/s `[CALC]` |
| Step 2: + the second hunk (a 50 MHz DT) | 50 MHz, High Speed | 25 MB/s | ~15–22 MB/s `[CALC]` |

The measurement — a read of `DESK93.SFS` (it sits in the kit on the card) through the console
command `sh` with `drop_caches` before each measurement, three times, write down all three numbers:

```
sync; echo 3 > /proc/sys/vm/drop_caches
dd if=/DESK93.SFS of=/dev/null bs=1M          # substitute the actual path
```

(if there is no `dd` in the initramfs — `time sha256sum /DESK93.SFS`). Without `drop_caches` the
figure lies: it gives pages from the cache.

**Step 1.** Build the release with the first hunk, install it through `prepare-card.ps1`, boot the
camera (Playback + Menu + OK), pull the journal with `read_z50_card.py` → `KERNLOG.TXT`. What to
look for:

| Log line | Step 1 expectation |
|---|---|
| `z50: sd: CR_SET ... -> core clock ... Hz` | `200000000 Hz` (was `50000000`) |
| `z50: sd: hand-over: PIO card console stops...` | present, as in r102 |
| `z50: card log: mmcblk0 open, KERNLOG sectors now written...` | present (the block layer is alive) |
| `mmc0: error -110/-84`, `Timeout`, `CRC` | no errors |
| `/sys/kernel/debug/mmc0/ios` | `clock: 25000000 Hz`, `timing: sd` |

Success criterion: the read grew to ~8–11 MB/s and there are no mmc errors in the journal. If there
are errors or the number did not grow — a rollback and a stop: the problem is deeper.

**Step 2** — only after a clean step 1. The same measurements plus `ios` → `clock: 50000000 Hz`,
`timing: sd high-speed`. Success criterion: ~15–22 MB/s stable, 0 errors over 3 runs and 15 minutes
of operation (KERNLOG is written to the card continuously — this is already a write load). Check
the neighbors: Wi-Fi is not affected (its reference is the fixed `sdio1_clk` clock of 50 MHz from
the DT, the limit remains 50/4 = 12.5 MHz, as in r102) — run `smoke_wifi.py`; the early PIO logger
BOOTLOG/LNXSTG is written as before (it runs before the card hand-over); the time to the first
kernel message does not change (the ROM phase).

| Symptom | Diagnosis | Action |
|---|---|---|
| `mmcblk0` did not appear (`z50: card log: mmcblk0 never appeared`) | the host did not come up on the new reference | roll back the first hunk, the journal goes to runNN |
| the read did not grow, no errors | the clock grew, but the bottleneck is another one (the CPU, tuning) | capture `ios`, report |
| the read grew, then CRC errors/timeouts under load | 50 MHz at 3.3 V is at its limit | roll back to step 1 (25 MHz) as the permanent mode |
| the camera hung during boot | unlikely (the card is a block device) | power off/on; a rollback; the LNXSTG journal |

**Rollback.** Full — remove both hunks (restore `rate = 50000000;` and
`max-frequency = <25000000>`), this is exactly the r102 state. Partial — keep only the first hunk
(25 MHz), also a valid permanent mode. Nothing threatens the card: all the changes are in the
kernel RAM and in our kit; the firmware and the flash are not written.

**If step 2 does not take.** The real base of the host is unknown (`uhs1clk0` ∈ {100…800 MHz}); if
50 MHz does not work with a nominally sufficient base, the base may stand at the /16 code =
100 MHz, and then 50 MHz is a divider of 2, the fastest mode; the limit rises only by raising
`uhs1clk0`. UHS-I (SDR50, 1.8 V) requires removing `no-1-8-v` and adding the 1.8 V switching — a
separate task.

## 10. What cannot be checked in QEMU

- The emulator trace contains no writes to SDHCI `0x00–0xFF`, CR_SET or the CLKSEL words — the card
  is fed by the model at the vendor registers; the stock code sets the clocking before the trace
  begins `[QEMU]`.
- The real reference of the host, PIO/SDMA/ADMA, the upper CAPS word — only with the camera
  commands of Step 0.
- The behavior of a real card at 25/50 MHz (CRC errors, hangs) is not reproduced in the emulator.

## 11. Safety

- Step 0 writes nothing to the card or to the registers; `peek` runs as a child process.
- A bad DTB on the card = the camera does not boot until the old file is back (the flash is
  intact) — any edits of `board.dts` only with a spare old kit at hand.
- Writes into the CLKSEL words — read-modify-write only: the same words hold memory fields
  (MCLK200 bits 6:3, MCLK400 bits 9:7 in CLKSEL10); a blind write would divide or double the whole
  domain.
- `KLOG_SECTORS` is changed only in sync with the kernel (`z50-stages.c`).
- CRC read errors/timeouts at 50 MHz (3.3 V) are cured by a rollback to 25 MHz or by re-seating the
  card; no harm to the hardware.

## 12. Open questions

1. The real reference clock of the host: CR_SET and the CAPS field read as zero at boot, 50 MHz is
   the driver's guess; a cross-check against the vendor `get_max_clock` is impossible — the source
   is not in the tree.
2. Why `perf sd` gives 10.7–11 MiB/s while the layer verification gives 4.5 MB/s (hypothesis: a
   warm page cache, `Cached` 669 MiB at the moment of the r99 measurement); the `dmesg 250` from
   `r99-live-timing` has not been read.
3. Two CAPS reads in one and the same 02:41 run: `0x21ea0000` in the journal and `0x21ea0c83`
   later.
4. The card mode in the 02:41 run: the kernel prints `high speed`, the `ios` fields were not
   captured.
5. Whether the ROM FAT API caches the sector tail between the 128-byte requests — to be settled
   with loader markers, then by an experiment with 512-byte reads.
6. Whether the Z50 has a built-in storage device on the SD_11 channel (IRQ 201–203, presumably
   eMMC) — not checked.

## Provenance

workspace: [`linux2/sd`](../research-2026-12/linux2-r103/sd/) — REPORT-RU.md, [TEST-PLAN-RU.md](../research-2026-12/linux2-r103/sd/TEST-PLAN-RU.md), sd-clock.patch, sd1_filter.py, trace-summary.txt (2026-12-06 — 2026-12-07)
workspace: [`linux2/docs/01-BOOT-RU.md`](../research-2026-12/linux2-r103/docs/01-BOOT-RU.md) — the r99/r100 boot budget and open questions (2026-12-07)
workspace: [`линукс/out/camera-runs/sd-ui-baseline-20261207-024150.txt`](../out/camera-runs/sd-ui-baseline-20261207-024150.txt) и boot-ui-sd-ed3da380-1796600576808737400.txt — the camera run of 2026-12-07 02:41–02:42
workspace: Z:\proshivka\линукс\out\linux-r102\release\board.dts (local only), [`линукс/release.py`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/release.py), [`линукс/kernel/src/arch/arm/mach-milbeaut/z50-stages.c`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/kernel/src/arch/arm/mach-milbeaut/z50-stages.c) — the DT, the DT generator and the kernel glue
workspace: [Source index (`sources`)](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/docs/sources-mirror-index.md) — vendor sources (linux-mainline-milbeaut, hypoxic_GP2-linux-4.19.124, m10v_mono, m10v_ca7_rtos)
tmp: C:\tmp\z50-linux2-work\SD1\sdhci-6.1.c — a local copy of mainline sdhci.c 6.1.176
