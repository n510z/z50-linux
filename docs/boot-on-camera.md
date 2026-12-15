# Boot on the camera: the card, flashing, timings, acceptance

[Русская версия](boot-on-camera.ru.md)

## 1. The card

Use a card formatted **in the camera** (exFAT included): the boot ROM reads
FAT12/16/32 and exFAT, and requires an **MBR with the first partition** (from
the stock-firmware analysis: `0x9a1c` MBR parsing, partition types
1/4/6/7/0xb/0xc/0xe/0x1b/0x1c/0x1e; `0xdf48` exFAT, `0xef40` NoFatChain).
The project's proven card: 64 GB exFAT labelled «NIKON Z 50» (`E:`, Removable,
63831015424 bytes, disk 1).

### Kit contents in the card root

| File | Size | What it is |
|---|---|---|
| `SAPP.BIN` | 448 B | loader stage 1 (the `SAPP*.BIN` ROM gate) |
| `LNXSTG.BIN` | ~8.4 KB | stage 2: image reading, `stocknopd` power-up, label service, ddr2g |
| `BOOTLOG.BIN` | 512 B | loader journal |
| `KERNLOG.BIN` | 256 KB | kernel ring journal (written by the kernel itself via PIO SDHCI) |
| `ZIMAGE` | ~6.6 MB | the **uncompressed kernel Image** (direct ARM entry, "Image" format, not gzip) |
| `Z50.DTB` | 3.1 KB | device tree (see [`out/kit-r102/release/board.dts`](../out/kit-r102/release/board.dts)) |
| `INITRD.GZ` | ~11 MB | initramfs with the Go /init (r9x: Debian armel userland) |
| `DESK93.SFS` | ~215 MB | the X-desktop squashfs (optional) |
| `YT101.ZIP` | ~9 MB | desktop applications (the yt-dlp/mpv layer) (optional) |
| `M22A9C5A.000-004` | ~84 MB | a split of the big desktop file (FAT-friendly slicing) (optional) |
| `manifest.json` | — | SHA-256 of all kit files + the memory-region description |

### Installing

- `prepare-card.ps1 -CardRoot E:\` — validates FS/MBR/partition (never
  formats!), backs up old boot files into `linux-backup-…`, writes the kit
  files verifying SHA-256 against the manifest.
- **Without pulling the card:** `python bt_console.py install KIT [NAMES]`
  over the USB console — per-file `sha256sum`; ~5 min for a 4.4 MB kernel,
  ~2 min for INITRD.GZ. **The new kit boots only after a full camera power
  cycle.** Evidence: `out/camera-runs/r102-usb-install.txt`.

## 2. What happens at power-on

1. ROM → DSC BootLoader (NOR `0x10000000-0x1003FFFF`): with `SAPP*.BIN` present
   it loads it at the address from the 16-byte service record and jumps;
   otherwise the stock firmware runs.
2. `SAPP.BIN` → `LNXSTG.BIN`: reads the images through the ROM FAT API
   (128-byte requests) with CRC32; EG power-up with the `stocknopd` set
   (PLL `0x04264000`, domain `0x04281028`, CLKSTOP `0x04280078-88`); strokes
   the display clock domain (`0x04281030 ← 0x09032C00`, selector 9 = LCD);
   sends boot commands to the `0x04287000` mailbox (they do NOT enable the
   sensor-capture power island — status `0x34` versus the stock `0x3C`); with
   `--ddr2g` switches DDR to 2 GiB from boot SRAM with IRQs masked, moves the
   kernel to its final address and verifies 32 sample addresses.
3. The early-label service in DDR (mailbox `0xA0001000`, code/VBAR
   `0xA0002000`): the loader, `head.S` and early C write records into the last
   sector of `KERNLOG.BIN` (exceptions included).
4. The kernel (ARM SVC, MMU off, r2 = DTB): the `kernel.enter` label →
   `start_kernel` → initcalls → `/init`. Interrupts and the timer work; CPU1 is
   released from the ROM park `0x04008FF0/0x04008FF8` (BABEBABE marker). The
   kernel journal goes to the card through PIO SDHCI until the handover
   (~24.5 s after kernel.enter in run43), then the normal sdhci-milbeaut
   driver takes over.
5. `/init` (Go): devtmpfs/proc/sys → the LCD replay (1082 writes from
   `lcd_sequence.txt`, embedded via `//go:embed`) → LED labels → the card
   journal → (optionally) the X desktop from `DESK93.SFS` → modules →
   Bluetooth core → the 60 Hz GUI loop.

Placement addresses (r102): zImage `0x80008000`, DTB `0xA8000000`, initramfs
`0xA8100000`; DT reserves: boot-service `0xA0000000`, radio `0xC1000000`,
bt-config `0xC509D000`, the display window `0xDFC00000` (no-map).

## 3. Timings

The last full labelled report is **run43 (2026-11-23)**,
`out/camera-runs/run43-Z50REPORT.TXT` (included in this repo):

| Stage | Time |
|---|---|
| decompressor: first instruction → cache on | +7814 ms (eliminated by the direct Image) |
| kernel gzip unpack | 199.6 ms (eliminated) |
| kernel.enter → exec /init | 4.50 s (the same kernel in QEMU: 1.15 s — the difference ≈ console-to-card) |
| exec /init → Run /init | 4.66 s (an unexplained gap without journal lines) |
| Run /init → /init ready | 5.57 s |
| first UI frame | 15.57 s from kernel.enter |
| journal PIO → sdhci handover | ~24.5 s |

The current flow (r75, `out/camera-runs/r75-boot.log` + `r75-kernel.log`):
`init.enter` at +5 s from kernel start, `lcd.scanout-ready` right after, the
2-CPU selftest passes, the USB console comes up. The X desktop in QEMU r94:
`x11-ready` at **+45 s** from kernel start. No full on-camera r9x timing exists
yet (the December logs are post-boot console transcripts without printk times).

## 4. Acceptance and checks

- **The /init self-test** (`acceptance_linux.go`): workers pinned to both CPUs
  pass a counter to each other (128 exchanges of 8 MiB) and verify the contents
  of kernel-allocated pages; the `full` profile verifies reaching the upper
  gigabyte by PFN from pagemap. Reference: `stage=selftest.pass cpus=2`.
- **Card exercise:** after the card is connected the initramfs SHA-256 is
  verified under Z50LINUX, the journal gets synchronised records, a snapshot of
  the kernel ring buffer goes to a separate file. Pre-/init messages are
  recoverable if Linux reached the SD; after an earlier stop you need an
  external channel (the USB console, the LED).
- **QEMU smoke:** `python3 smoke.py … --profile single|smp|full --card`; the
  exFAT scenarios `normal|full|absent` via FATtools; the one-hour acceptance
  `full`+`soak 3600` (reading and hashing a card file overlapped with loaded
  cores; the result is `stage=soak.pass`).
- **Ten cold starts:** ten journals with different boot IDs, a real power
  cycle between runs — the stored acceptance procedure.
- PC-side diagnostics: `python bt_probe.py NAME [rxd] [nouart]` (BT
  pins/registers), `bt_console.py cmd "bt status"` etc. (see
  [drivers.md](drivers.md)).

## 5. Run history (short)

- **r1–r2** (Nov 21): the loader reached the kernel; the kernel wrote nothing →
  the DDR label service (`z50_service.py`).
- **r3** (Nov 21): Linux 6.1.176 reached `/init`; 1 GiB RAM, arch timer 48 MHz.
- **r40–r48** (Nov 22–23): the USB console (the EXIU EISRCSEL bit-3 fix in
  `0x2B000004`), backlight (GPIO p9 b1), panel words accepted (169 words,
  PANELTEST), SMP, the direct Image (−8 s), the run43 timing.
- **r49–r75** (Nov 25–29): the LCD picture (YYUV 720x480 after the byte-order
  diagnostics and neutral frames — `out/logs/lcd-*`), 2 GiB DDR, the journal,
  keys via the EX MCU.
- **r77–r84** (Nov 30): Bluetooth HCI-UART straight from the A7 (ARM926 held in
  reset): patchram from the stock image, the GPIO write mask, TCFLSH, the
  `{3,1}` listener before prepare, the gamepad through HID, the cached YYUV menu.
- **r85–r92** (Dec 1–4): Wi-Fi SDIO BCM43455 (CMD/DAT delays, 1.8 V signaling,
  kuser helpers for the armel tools, the wpa_cli runtime dir, the Go HTTP
  check) — DNS+HTTP on the camera (r92).
- **r93–r102** (Dec 4–5): the X desktop (WebKit, HID, VLC, video) — verified in
  QEMU; internet and local video on the camera (`out/camera-runs/r100-*`); the
  NV16 scan on the camera (`r102-nv16-camera.txt`).
