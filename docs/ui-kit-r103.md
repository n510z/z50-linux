# The linux-r103-ui kit: speeding up the desktop

[Русская версия](ui-kit-r103.ru.md)

`linux-r103-ui` — the build of the SD-card kit that follows r102. The kernel in it is the same
(r102 unchanged); the userland part has been reworked — what runs after `/init`: the image mount
order, input, the desktop session and the background preparation of programs. The goal is for
windows to open immediately and for the desktop not to waste the CPU while idle.

Status as of 2026-12-07: the latest build `kit-r103-ui-7` is built and hash-verified, **there are
no runs on it**; the numbers below were taken in QEMU on the previous build `kit-5`; as a separate
kit, r103-ui has not been accepted on the camera.

| Tag | Meaning |
|---|---|
| `[CAM]` | confirmed on the physical camera |
| `[QEMU]` | executed by real code in QEMU (TCG emulation) — not on the camera |
| `[STATIC]` | derived from sources, configs and build logs — not executed |
| `[CALC]` | a calculation or an estimate from recorded numbers |
| `[HYP]` | hypothesis, unverified |
| `[PLANNED]` | planned, not done |

## 1. Baseline camera numbers (r98–r100, before r103)

| What | On the camera |
|---|---|
| Power → ready desktop | ≈ 130–137 s; `x11-ready` ≈ +122 s after entering the kernel |
| What the boot consists of | kernel → `/init` 6.0 s; verification of the 215 MiB base layer — 46.6 s; assembling the media layer in RAM — 21.5 s; mounting 3.9 s; the X start — 42.7 s |
| A key press → "Settings" | 18.1 s cold start; 0.55–0.61 s for an already open window |
| First browser launch | 46.8 s; google.com — 119 s |
| Click | +77 ms of constant latency (12 ms press + 65 ms release) |
| CPU idle | ≈ 200 % of the two cores: the key polling loop 49 %, PID 1 41 %, python3 27 %, Xvfb 21 %, USB 11.5 %, touch 7 % |
| SD card | 3.9–4.5 MB/s during image verification |

All of this `[CAM]`. Five reasons for the slowness, as they were formulated in the working index:
our own polling loops; a program's cold start is CPU (GTK at 400 MHz without FPU or L2 plus reads
from the card); boot — 46.6 s of verification and 21.5 s of layer assembly happen before X starts;
input — +77 ms per click; frames — color conversion and writes to the screen memory on the CPU.

## 2. What was changed compared with r102

| Change | Where | What it gives | Where it is visible |
|---|---|---|---|
| **Polling loops with pauses.** The exchange with the EX MCU/SPI — 250 us while the exchange is going on; in silence — 4 ms. Touch: polled every 32 ms for a second after the last touch, then every 64 ms. The USB watchdog checks the state every 3 s instead of 1 s | [`poll_pause.go`](../poll_pause.go), [`exmcu_linux.go`](../exmcu_linux.go), [`panel_touch_linux.go`](../panel_touch_linux.go), `usb_recovery_linux.go` (in z50-sapp) | should remove 60–70 % of one core's idle load `[CALC]` | camera only |
| **Damage rectangles instead of the whole frame.** `input.py` publishes a ring of 255 XDamage records (the DeltaRectangles level); Go reads the ring and compares with the screen only the stripes of lines that changed | [`desktop/input.py`](../desktop/input.py), [`damage_ring.go`](../damage_ring.go), [`xdesktop_linux.go`](../xdesktop_linux.go) | PID 1 idle: from 41 % down to single-digit percents `[CALC]` | QEMU and camera |
| **Mounting before verification.** The base layer and the media layer are mounted straight from the card, the hashes are computed in the background with a 4 ms pause after each 1 MiB block; a bad block no longer stops the boot — the `/run/z50-x/verify-failed` marker is written | [`xdesktop_linux.go`](../xdesktop_linux.go), [`desktop/mount.sh`](../desktop/mount.sh) | `x11-ready` on the camera: estimate ≈ 122 → 52–58 s `[CALC]` | camera only |
| **The media layer as one file.** The five `M22A9C5A.00x` parts are glued into `MEDIA93.SFS` and mounted from the card; assembling 83.8 MiB into tmpfs is off the critical path; the tmpfs upper layer is reduced from 192 to 32 MiB | [`build_linux2.py`](../build_linux2.py) (`--media-single`), `mount.sh` | −21.5 s before the X start `[CALC]` | QEMU and camera |
| **The card is handed to the kernel earlier.** `z50_stages.sd_handover_ms` = 1000 (was 3000) | [`build_linux2.py`](../build_linux2.py), `board.dts` | up to −2 s of boot `[CALC]` | camera only |
| **"Settings" started in advance and minimized.** A tap on the tray only raises the window; the Settings menu has direct Display, Keyboard, Mouse entries | [`desktop/session.sh`](../desktop/session.sh), [`desktop/launch.sh`](../desktop/launch.sh), `desktop/jwmrc` | a key press → window ≈ 0.24 s instead of the 18.1 s cold start `[CAM]`/`[QEMU]` | QEMU and camera |
| **A shorter click.** Press 5 ms + release 15 ms (was 12 + 65) | [`desktop/input.py`](../desktop/input.py) | −57 ms per click `[CALC]` | QEMU and camera |
| **One input process** instead of two python3 helpers; xfsettingsd and xfconf — only if present in the image; `launch.sh` looks for the window every 0.2 s instead of 1 s | [`desktop/session.sh`](../desktop/session.sh), [`desktop/launch.sh`](../desktop/launch.sh) | a shorter X phase | QEMU and camera |
| **Background cache prewarm.** Reads about 125 MiB into the page cache (fonts, icons, GTK, Xfce, python, the JavaScript engine, WebKit) in 1 MiB chunks — and only in idle windows: 1.5 s without pointer commands and without noticeable redraws, 45 s after a program launch; a budget of 150 MiB, giving up after 600 s of waiting | [`desktop/prewarm.py`](../desktop/prewarm.py) | cold starts −25–35 % `[CALC]` | camera only |
| **A zombie reaper under PID 1.** Every 10 s it reaps the orphans that stayed zombies | [`reaper_linux.go`](../reaper_linux.go), [`main_linux.go`](../main_linux.go) | zombies do not pile up while idle | QEMU and camera |
| **Window frames are drawn by JWM** (`GTK_CSD=0`), a window can be dragged by its title bar | [`desktop/session.sh`](../desktop/session.sh), `desktop/jwmrc` | a uniform look of windows; dragging with the mouse | QEMU and camera |
| **Console: `sh` and `user`.** One shell line as root in the initramfs and one — inside the desktop as the user | [`debugshell_linux.go`](../debugshell_linux.go) | the measurement tool on the camera | camera only |
| **Installation over USB with manifest verification** and a read-back of every file | [`bt_console.py`](../bt_console.py) | no file that does not match the manifest can end up on the card | — |
| **A memory monitor** in the journal (`stage=mem`) | [`xdesktop_linux.go`](../xdesktop_linux.go) | measurements on the camera | camera only |

The kit builder — `build_linux2.py` in the repository root (for r102 it was `build_lcd_release.py`).

## 3. Bugs found during the build and integration

Each one cost a kit rebuild; all are fixed in the r103 sources.

1. **`input.py` crashed on its very first line** (`'str' object has no attribute 'decode'`) — the
   desktop did not start. The handler had been written for bytes but was called with strings.
2. **The damage counter never grew.** The watcher waited for events on a separate X connection;
   after `XSync` the events stayed in the internal Xlib queue, and `select` never woke up. The
   watcher was moved to the same connection as the pointer injector.
3. **The damage ring produced the whole screen.** The `XDamageReportNonEmpty` level (3), inherited
   from the old r102 counter, sends the whole window as a whole per the X server 21.1.7 sources.
   Replaced with level 1 — a separate event per rectangle; over 15 window moves there were now
   204 records from 1×1 to 2×411 instead of 720×480. The Go test suite was run as PID 1 in QEMU on
   the r102 kernel: 38 PASS, 1 SKIP (a firmware image is needed), 1 did not run (the Wi-Fi test
   needs a loopback, which PID 1 does not have).
4. **Background prewarm — three reworks.** The first version read the WebKit library (79.7 MiB) in
   one call and never yielded to the user. The second treated any redraw as being busy, and on an
   empty desktop it waited forever: JWM redraws a 54×52 px square three times a second. The third
   counted every chunk as a whole MiB, 150 small icons "ate up" the budget, and the journal lied,
   writing `150 MiB, budget reached`. The outcome: a "≥ 4 % of the screen" threshold, real byte
   counting, shared files before WebKit, 24 checks in `tools/ui-bench/prewarm_test.py`.
5. **The minimization of the pre-started "Settings" got lost.** The window was found before its
   first showing, and the command went to a window the manager did not yet own; the repeated
   minimization swallowed the user's tap. Now only a visible window is looked for, and the repeated
   minimization is done only if there were no pointer commands after the first one.
6. **The stand lies if you take it at its word.** `xdotool getwindowgeometry` for a reparented
   window returns the client position together with the frame; in a narrow test window the center
   of the title bar is the "minimize" button; a "click under video" counted by the damage counter
   catches a video frame, not the click; `/proc/<pid>/io` is absent in the r102 kernel. Because of
   this, the first series of runs showed a drag slowdown in r103 that does not exist: after the
   methodology was reworked, no difference remained.

## 4. QEMU numbers: r102 vs r103

The stand — `tools/ui-bench/` (QEMU `virt`, two Cortex-A7, 1450 MiB, TCG; the r102 kernel). Two
runs of each kit and one "card" run of r103 (an exFAT image, the layers are read from the "card").
All numbers `[QEMU]`: absolute seconds of emulation — not the camera; the relative changes are a
guide.

r102 — a kit rebuilt from the untouched base, byte-for-byte equal to the original r102; r103 — the
`kit-5` build (see section 5).

| Metric | r102 | r103 | r103, card mode |
|---|---|---|---|
| Image mounted (`mount-ready`) | 9.69 / 10.04 s | 1.28 / 1.13 s | 2.24 s |
| Image verified (`image-verified`) | 3.00 / 3.08 s | 5.10 / 5.14 s | 6.13 s |
| Layer assembled (`media-ready`) | 4.72 / 5.02 s | — (no stage) | — |
| To the ready desktop (`x11-ready`) | 26.58 / 26.75 s | 20.62 / 19.95 s | 19.21 s |
| Input ready (`input-ready`) | 29.28 / 29.39 s | 23.30 / 22.76 s | 20.59 s |
| The window follows the pointer | yes, 15 of 15 positions | yes, 15 of 15 | yes, 15 of 15 |
| Window move, 20 ms polling: median / maximum | 8.9 / 30.8 and 30.8 / 32.2 ms | 10.2 / 33.6 and 28.9 / 37.9 ms | 11.5 / 26.5 ms |
| Window move, 5 ms polling: median | 12.4 and 12.3 ms | 20.8 and 13.9 ms | 17.7 ms |
| Damage records over 15 moves | 42 / 45 generations | 209 / 207 generations, 202 rectangles | 209 generations, 204 rectangles |
| Click → button reaction, median | 115.6 / 117.7 ms | 50.7 / 52.6 ms | 47.9 ms |
| Click → first redraw, median | 59.1 / 55.7 ms | 40.5 / 39.8 ms | 33.4 ms |
| Click → end of the redraws, median | 384 / 398 ms | 369 / 383 ms | 370 ms |
| Click under video → button reaction | 108.8 / 103.6 ms | 59.6 / 55.0 ms | 40.9 ms |
| "Settings" on a tap (the window started in advance) | — | 0.23 / 0.25 s | 0.24 s |
| "Settings" from scratch | 2.29 / 2.40 s | 1.93 / 1.90 s | 1.85 s |
| Browser to window / the whole stand section | 3.88 / 3.86 s; 82.7 / 83.6 s | 4.01 / 3.98 s; 44.8 / 45.2 s | 3.76 s; 43.3 s |
| CPU idle, total | 6.09 / 5.54 % | 6.34 / 6.09 % | 5.89 % |
| Free memory | 1.12 GB | 1.23 GB | 1.32 GB |
| Zombie processes | 1 | 0 | 0 |
| Player (software decoder, a 360p clip in a loop) | first frame 3.13 s; 76/12/0 | 3.37 / 2.99 s; 76/12/0 | 3.04 s; 76/12/0 |

What got better: the desktop is ready 6–7 s earlier (the card mode — 7.5 s earlier); input is ready
6–9 s earlier; a click is twice as fast; "Settings" on a tap — 0.24 s; free memory is up by
115–210 MB.

What did **not** change or got worse — honestly:

- **The CPU idle is the same**, about 6 %. The gain from the polling pauses is not visible in the
  emulator: there is no EX MCU, no touch panel and no USB bus for these loops to poll. It
  is possible only on the camera.
- **Image verification finishes later** (5.1–6.1 s vs 3.0 s) — it moved into the background, which
  is expected.
- **The window-move latency at 5 ms polling is higher in one run** (20.8 ms vs 12.4 ms); in the
  three other runs there is no difference. The cause was not found; it lands on the screen in one
  and the same frame (a 25 fps ceiling), but this is a measured negative.
- **Browser to window** — unchanged (about 4 s); only the whole stand section with the browser
  became twice as fast.
- **The cold start of "Settings" in QEMU** — 1.9 s vs 2.3 s: a small gain.

The raw data: `out/ui-bench/` — `result.json` and `serial.log` of each run, the summary table
`series2-summary.txt`.

## 5. State of the checks

| Build | Time | INITRD.GZ | State |
|---|---|---|---|
| `kit-r103-ui-2` | 01:06 | `82921427…` | the first series of runs (stand v2); the prewarm never yielded to the user — scrapped |
| `kit-r103-ui-3` | 02:00 | `01102817…` | the prewarm yielded to any redraw — it waited forever |
| `kit-r103-ui-4` | 02:09 | `e94df7f9…` | the yielding works, the budget counter lies |
| `kit-r103-ui-5` | 02:14 | `61b37c2b…` | **the section 4 series was taken on it** (02:14–02:27); the budget counter lies |
| `kit-r103-ui-6` | 02:29 | `651f92ef…` | the counter is fixed; repeat runs 02:30–02:36: one lasted 307 s (the host was loaded by a build), the other broke off (`rc=1`); the result folders were not preserved |
| `kit-r103-ui-7` | 02:37 | `4f669e68…` | **the latest**: 10 of 10 files verified against the manifest; no runs |

Between the measured kit-5 build and the final kit-7, the Go code and `input.py` did not change —
the differences are only in `prewarm.py` (the budget counter), `launch.sh` (the launch label for
the prewarm) and `session.sh` (protection against a repeated minimization). Therefore the numbers
of section 4 refer to the kit-7 boot, input and dragging code; the prewarm and the pre-started
"Settings" behavior of kit-7 is not covered by runs.

**On the camera.** As a separate kit, r103-ui was never run (`hardware_validation: pending` in
the manifest). What exists as of 2026-12-07 02:41–02:42 — one run on a card that held the kernel
with the decoder driver and **the previous r102 init** (the same `boot_id ed3da380…` as in the `drain8`
runs; the `desktop.image-verified` line has no `layer=` field, which the r103 init prints): the ready
desktop at 133.7 s after the kernel start (1 min 57 s from the beginning of the desktop stage), and a
direct read of the card gave about 11 MiB/s. For r103 this is only a fresh "before" point: the "mount
before verification" path took no part in it; the details — in [sd-card-speed](sd-card-speed.md),
section 6 `[CAM]`. The camera acceptance of r103-ui (waiting for the ready desktop, a tap on "Settings", a
measurement, then the decoder test) was being prepared at that moment; its results are not in the
repository.

## 6. Screenshots of the QEMU stand

The stand is an emulator on a PC, not the camera: the screenshots were taken from the Xvfb
framebuffer of the `r103-1` run.

![The r103-ui desktop on the QEMU stand, 720×480: the kit wallpaper, three buttons in the bottom row — Browser, Files, Settings, at the top the "Apps / Home" panel and the clock. A capture from the r103-1 run of series 2 (the kit-5 build), taken at the moment the desktop became ready.](../out/ui-bench/r103-1/1-desktop-ready.png)

![The Settings window on the QEMU stand right after opening in r103: the list of categories is already drawn — Personal (Appearance, File Manager Settings), Hardware (Bluetooth, Color Profiles, Display, Keyboard, Mouse and Touchpad, Wi-Fi), System (Accessibility, Default Applications). In r103 the window is started in advance and hidden; a tap on the tray only raises it.](../out/ui-bench/r103-1/2-settings-open.png)

![Dragging the Settings window by its title bar on the QEMU stand: the window has moved toward the bottom-left corner, and the "(28, 48)" pointer dot of the stand run is shown on it. The window follows the pointer in all 15 positions.](../out/ui-bench/r103-1/3-during-drag.png)

![The same window after the drag: the position is held, the frame and the title are drawn by the JWM manager (in r103, JWM draws the frames of all GTK windows).](../out/ui-bench/r103-1/4-after-drag.png)

For comparison — the same "the Settings window is open" moment in the r102 run: the frame and the
title are there, the content is not drawn yet.

![The Settings window on the QEMU stand in the r102-1 run: a gray field, the content is not drawn yet. The capture is tied to the moment the window opened; in r102 "Settings" are started from scratch, in r103 they are already ready.](../out/ui-bench/r102-1/2-settings-open.png)

## 7. The kit: files, build, installation

### 7.1. Files on the card (kit-7, `out/kit-r103-ui/manifest.json`)

| File | Bytes | sha256 |
|---|---|---|
| `INITRD.GZ` | 11 101 659 | `4f669e68fdf63f923a8b6c2376c3acebb67d738c9b72bb37b72f87d2e43907c1` |
| `DESK93.SFS` | 215 404 544 | `84b57676d3575027e2ba3a18fcbf232053308df5596a7e60c765ef37fa486a50` |
| `MEDIA93.SFS` | 83 763 200 | `22a9c5acdf5781ad63e87c64ee2962f81ec4572e35344f155387dfc5fa622b72` |
| `YT101.ZIP` | 9 268 563 | `7b19e9d09de7718dc9d169b81f440f30d6022001258339a7b0a8c8821f629ec2` |
| `ZIMAGE` | 6 618 036 | `3a66bcbb72b408c61150dd9f1f840ed26bbb6faa3fed0fad0013b86171237fd4` |
| `KERNLOG.BIN` | 262 144 | `a6628301217c636fd5e8eca4cf5fc7f97626bc4c73a6de3423423ee3c160f2a0` |
| `LNXSTG.BIN` | 8 408 | `991c1f41738238626f341c58e67a34d634348336ca1155853c000b610973b050` |
| `Z50.DTB` | 3 145 | `679f80a4fc72621a4db9d961cb16870e721836cad82da77ce30c48c9a583ce0c` |
| `SAPP.BIN` | 448 | `dbe36e4244dd29542fff0f9c3098fb97e22d5c11ff60b920b9b2d9d5992ac94b` |
| `BOOTLOG.BIN` | 512 | `56b576ac31e6192738e52ebc8fbfffae2e1deff438325646df58bc73fc4369ee` |

326 430 659 B in total. The kit itself is not stored in the git tree — like r102, it is published
as a Release (the "Releases" section in [PUBLISHING](https://github.com/n510z/z50-open-gate/blob/main/collection/PUBLISHING.md)).

- `INITRD.GZ` — a new build of the Go init and the desktop files.
- `DESK93.SFS`, `YT101.ZIP`, `ZIMAGE`, `KERNLOG.BIN`, `BOOTLOG.BIN` — the same bytes as in r102.
- `MEDIA93.SFS` — the media layer as one file (a glue of the five r102 parts, the name = the hash
  of the glue); only the new init understands it, the old one waits for the five `M22A9C5A.00x`
  parts; the new init understands both variants.
- `Z50.DTB` — r102 with `z50_stages.sd_handover_ms=1000` (was 3000) and a new initramfs end.
- `SAPP.BIN` and `LNXSTG.BIN` are rebuilt for the new initramfs and DTB; the boot scheme is the
  same.

In the `release\` of the kit, exactly four files differ from r102: `initramfs.cpio.gz`,
`board.dtb`, `board.dts`, `manifest.json`. The `zImage` kernel (3 275 888 B, `15621d6b…`),
`System.map`, `kernel.config` and the patches are byte-for-byte as in r102.

### 7.2. Build

```
python -I -X utf8 -u build_linux2.py --src <source tree> --ddr2g --bluetoothd <bluetoothd> ^
    --media-single --sd-handover-ms 1000 --kit-name linux-r103-ui <new directory>
```

About 2.5 minutes; the output directory must not exist. The builder assembles the Go init from a
copy of the tree by itself, generates `lcd_sequence.txt`, rebuilds the loaders and writes
`manifest.json` with the hashes and the list of inputs. It recognizes a trimmed Go SDK by the
absence of `go/src/net/http/client.go` and unpacks `go.zip`.

**Inputs that are absent from the public repositories.** The r102 kit as a whole (the `zImage`
kernel and the card `ZIMAGE`, `System.map`, `kernel.config`, `DESK93.SFS`, the five media-layer
parts, `YT101.ZIP`), `bluetoothd` from Debian bookworm armel (extracted from the r102 INITRD.GZ),
the Wi-Fi utilities (soft-float armel), the `WLANID.BIN` report, the `BCM4345C0.hcd` firmware
(proprietary), the fwpatch build helpers, an EG module dump for the loader builder, the Go SDK and
`dtc`. The full list with hashes — `inputs` in the kit's `manifest.json`. A build from the
repositories alone is not reproducible yet.

### 7.3. Installation and rollback

- Install only `prepare-card.ps1 -CardRoot <card letter>:\` from the kit directory: it copies all
  ten files, including `MEDIA93.SFS`, and saves the previous boot files on the card into
  `linux-backup-<timestamp>`.
- `bt_console.py install` does not fit: it only knows the `M……` parts and `DESK93.SFS`, it knows
  nothing about `MEDIA93.SFS` — with it r103 will not boot.
- Rollback: copy the files from the `linux-backup-*` folder back to the card root. `DESK93.SFS` and
  `YT101.ZIP` are byte-for-byte identical in r102 and r103, and the installer does not touch the
  five media-layer parts of r102.
- The new kit starts only after the camera is powered off and powered on.

## 8. What remains open

| # | Item | What to do |
|---|---|---|
| N-1 | **Dragging a window with a finger is not implemented**: the window moves only with a USB mouse. This does not affect the speed | if desired: a hold with a shift of more than ~10 px can be sent as `button 1 1` + `move` + `button 1 0`; the gesture is the owner's decision |
| N-2 | **The JWM title bar with a gradient**: a tap on the title → the first redraw 160–190 ms in QEMU, on the task bar 32 ms | a flat single-color title; a matter of taste |
| N-3 | **The memory cost of the resident "Settings"** — never measured on the camera | compare `stage=mem` with the resident process and without it (`resident_settings=0` in `session.sh`) |
| N-4 | **JWM redraws a 54×52 px square three times a second on an empty desktop** — the suspect is the clock in the tray | remove `<Clock>` and compare; the source is not confirmed |
| — | **There is no banner for a bad image block** — only the marker and a journal entry | a decision on what the message should look like |
| — | **The X phase grew from 29.3 to 42.7 s** between the revisions before r103; the per-process breakdown was never captured | a per-process measurement on the camera |
| — | **The cache prewarm was never measured on the camera**: the whole set is 35–60 s of card reads stretched over the user's pauses | a measurement of cold starts with the prewarm and without it |
| — | **kit-7 without runs**: an r103 ×2 run and a card-mode run on a quiet host are needed | about 10 minutes |
| — | **Acceptance on the camera**: idle, `x11-ready`, "Settings" on a tap, a click, the card speed | the owner's decision |

## 9. What has been checked and what has not

- **In QEMU**: the boots of r103, r102 and the card mode; dragging by the title bar (15 of 15); a
  click and its response; a click under the decoder load; the zombie reaper (a trial "orphan" was
  reaped); 38 Go tests as PID 1; 24 checks of `prewarm_test.py` on the host.
- **On the camera only, and not checked**: the CPU idle after the polling pauses, the real speed of
  the mount-to-verify path and of the cache prewarm, touch, writes to the screen, the card speed.
- **Estimates, not measurements**: "the core idle −60…70 %", "`x11-ready` ≈ 55 s", "cold starts
  −25…35 %" — all `[CALC]`.

## Provenance

workspace: [`linux2/src`](../research-2026-12/linux2-r103/src/) — the r103 source tree (Go, desktop, kernel, sapp); its copies went into the kit-5 … kit-7 kits
workspace: [`linux2/tests`](../research-2026-12/linux2-r103/tests/) — [INTEGRATION-RU.md](../research-2026-12/linux2-r103/tests/INTEGRATION-RU.md), [STAND-RU.md](../research-2026-12/linux2-r103/tests/STAND-RU.md), [COMPARE-RU.md](../research-2026-12/linux2-r103/tests/COMPARE-RU.md), [KIT-FILES-RU.md](../research-2026-12/linux2-r103/tests/KIT-FILES-RU.md), ui_bench.py, guest\ui_bench_guest.py, prewarm_test.py
workspace: [`linux2/build`](../research-2026-12/linux2-r103/build/) — build_linux2.py, INPUTS-RU.md
tmp: C:\tmp\z50-linux2-work\LC — the kit-r103-ui … kit-r103-ui-7 kits, the runs\final and runs\final-kit5 runs, the final-series2-summary.txt summary (copied to out/ui-bench/series2-summary.txt)
workspace: [`линукс/out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt`](../out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt) и sd-ui-baseline-20261207-024150.txt — the camera run of 2026-12-07 02:41–02:42
