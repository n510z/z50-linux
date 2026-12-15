# Drivers and the userland stack (Go)

> **Update to the early report.** The 2.1 fps figure comes from the early hardware test on December 6–7. After clock setup, submission-to-ready times in two eight-frame tests correspond to 42.1 fps without display. Under Linux on the camera, z50play4k presented 117 frames from a 4K MOV in 5.488 s (21.3 fps) in a short test and 404 in 22.795 s (17.7 fps) in a full pass of the same file. [Measurements and logs](dec2026/4K-PLAYBACK.md)

[Русская версия](drivers.ru.md)

The whole userland is one Go package (`module z50gui`), GOARM=7,softfloat, CGO
disabled. The "drivers" are user-space workers talking to the hardware through
`/dev/mem`, evdev and sysfs; there are no kernel modules (`CONFIG_MODULES=n`).
Layers: `main_linux.go` — init and the event loop, below it the specialized
files. The subsystem table with evidence classes is in [status.md](status.md).

## Display

| File | What it does | Key facts |
|---|---|---|
| [`lcd_linux.go`](../lcd_linux.go) | LCD bring-up: replays the sequence from [`lcd_sequence.txt`](../lcd_sequence.txt) (`//go:embed`), then scanout | 1082 poke records (captured from the stock firmware, see [`nka/`](../nka/), `out/logs/lcd-*`); scanout is an mmap of `/dev/mem` onto reserved DDR at **`0xDFC00000`** (2 MiB, no-map in the DT); 720x480; a 2 ms pause after every write (an optimization candidate); waits for the `0x04287000` domain and SPI TX |
| [`lcd_pixels.go`](../lcd_pixels.go) | RGBA→YYUV encoding | YYUV = packed YCbCr 4:2:2 `[Y0 Y1 Cb Cr]`, full-range BT.601, chroma shared per pixel pair; the stock GRIPO `0x02000301`; tests in [`lcd_pixels_pair_test.go`](../lcd_pixels_pair_test.go) |
| [`lcd_diagnostic_linux.go`](../lcd_diagnostic_linux.go) | Layer/format diagnostics over the USB console | the source of the `out/logs/lcd-r49-*` logs (byte order, neutral frames) |
| [`video_plane_linux.go`](../video_plane_linux.go), [`video_plane_pixels.go`](../video_plane_pixels.go) | The video plane (MAIN layer) | NV16 feed; on-camera check [`out/camera-runs/r102-nv16-camera.txt`](../out/camera-runs/r102-nv16-camera.txt) |
| [`menu_render_linux.go`](../menu_render_linux.go) | Menu renderer | an RGBA frame in RAM (`m.base` — the page cache), partial per-line updates, the cursor drawn as an overlay (22 lines of 24 bytes); `displayTiming()` counters (frames/cursor/max_cursor_us) |
| [`xdesktop_linux.go`](../xdesktop_linux.go) | The X desktop | Xvfb to a file → Go reads the frame and scales it to scanout; a 1/15 s scan (1/6 s idle), damage tracking (`frame.lastDamage`); in QEMU `x11-ready` at +45 s |
| [`desktop_hid_linux.go`](../desktop_hid_linux.go), [`pointer_motion.go`](../pointer_motion.go), [`gamepad_linux.go`](../gamepad_linux.go), [`gamepad_report.go`](../gamepad_report.go) | Desktop and menu input | evdev events through channels; motion integrated on the ticker (motion.step); gamepad HID reports routed to the cursor (r83); tests [`gamepad_linux_test.go`](../gamepad_linux_test.go) |

VSYNC is absent: one buffer, writes are not tied to the frame; the frame flag
`DCORE.INTF` (`0x20145214` bit 16) and the RPGEN shadow registers (`0x20145224`)
are unused — the main item of the smoothness plan ([roadmap.md](roadmap.md)).

## Camera input (EX MCU)

| File | What it does | Key facts |
|---|---|---|
| [`exmcu_linux.go`](../exmcu_linux.go) | The EX MCU (Cortex-M4) client over UART | family frames: `{3,1}` listener → `{1,1}` prepare (wait ≤1 s) → `{2,1}` power; handshake `{4,status}`→`{6,0}`/`{5,0}`, `{6,…}`→`{8,0}`; stop `{2,0}` +60 ms `{1,0}`; family `0x11` (BT module power) gets **no reply** under Linux — see [pitfalls.md](pitfalls.md); the log is `/run/exmcu.log` |
| [`exmcu_keys.go`](../exmcu_keys.go), [`classic_events.go`](../classic_events.go) | Camera keys → UI events | tests [`exmcu_keys_test.go`](../exmcu_keys_test.go), [`classic_events_test.go`](../classic_events_test.go) |

## Bluetooth (BCM43455 over HCI-UART)

| File | What it does | Key facts |
|---|---|---|
| [`bt_uart_linux.go`](../bt_uart_linux.go) | USIO block UART_2, registers `0x2C090020` (SMR/SCR/ESCR/SSR/DR/BGR/FCR/FBYTE) | 100 MHz clocking (bit 16 in `0x04281020`), UART_2_RX/TX interrupts = SPI 158/159; the DT node `bt-uart@2c090020` with a fixed clock; the baud rate through CBAUD bits (the trimmed Go SDK); 115200 with RTS/CTS confirmed (r82) |
| [`bt_hci.go`](../bt_hci.go) (+ `_test.go`) | H4 framing, HCI commands | TCFLSH is passed as a value (an ioctl returning Errno(0) used to break `bt open` — r80) |
| [`bluetooth_linux.go`](../bluetooth_linux.go) | Module power/prepare | the stock order: prepare → +10 ms P8.13 latch → +539 ms clearing `0x44` in `0x04280088` → +541 ms power-on (via EX MCU family `0x11`) → +557 ms mux → +657 ms UART; P9.0 is the module-power indicator; P11.3 is set with the mask `0x00080008` (GPIO data writes without the mask in the upper 16 bits are silently ignored) |
| [`bt_shell_linux.go`](../bt_shell_linux.go) | The `bt …` console commands | `bt power on/off`, `bt open`, `bt speed`, `bt x HEX`, `bt patch`, `bt attach` (hci0), `bt scan`, `bt pins`, `bt mcu CODE ARG`, `bt frame FAMILY ROUTE HEX` |
| [`extract_bt_patch.py`](../extract_bt_patch.py) | The chip patch RAM | BCM4345C0_003.001.025.0187.0364, 328 records, extracted from the stock image (the `.hcd` file itself is not in the tree, see [firmware/README.md](../firmware/README.md)); loaded in userspace (`btPatchram`) before the kernel H4 line attaches |

Bottom line: `hci0` comes up, HID pairing of keyboard/mouse/gamepad is verified
(r83/r94 in QEMU); the module itself is currently not powered on the camera
(family `0x11` stays silent) — an open item.

## The radio domain and Wi-Fi

| File | What it does | Key facts |
|---|---|---|
| [`radio_boot_linux.go`](../radio_boot_linux.go) | Parking the ARM926, starting the radio domain | the ARM926 (the stock communication stack core) is held in reset; the A7 talks to the chips directly |
| [`radio_pins_linux.go`](../radio_pins_linux.go), [`radio_config_linux.go`](../radio_config_linux.go), [`radio_ipcu_linux.go`](../radio_ipcu_linux.go), [`radio_probe_linux.go`](../radio_probe_linux.go) | Radio pins/config/IPCU/probes | |
| [`wifi_linux.go`](../wifi_linux.go) | SDIO1 for the BCM43455 | DT: `mmc@2a200000`, IRQ 201, 50 MHz cap, `fujitsu,cmd-dat-delay-select` (delays from the stock WT03), 1.8 V signaling from first power-up (r87); the chip is `brcm,bcm4329-fmac` → brcmfmac; ID `02D0:A9BF` |
| [`wifi_client_linux.go`](../wifi_client_linux.go) | wpa_supplicant/wpa_cli | a private runtime dir for the sockets (r91); kuser helpers enabled for the armel tools (r90) |
| [`wifi_http_linux_test.go`](../wifi_http_linux_test.go) | The DNS/HTTP check with the Go client | the same check that passed on the camera in r92 (`out/camera-runs/r92-wifi-internet.txt`) |

## The H.264 decoder (a kernel platform driver)

The kernel now also carries the first own driver — the H.264 decoder bring-up driver `z50-h264`
(compatible `nikon,z50-h264`): `tools/kernel/z50_h264_platform.c` and the register layer
`z50_h264_regs.c`/`z50_h264_regs.h` from the decompilation of firmware C2.60 (building the
kernel with the driver — [build.md](build.md)). The device tree adds a `reserved-memory` pool of
320 MiB to the `video-codec@24070000` device (`no-map`: two input banks of 64 MiB each, thirteen
frame banks of 3840×2160, working areas) and `interrupts = <0 78 4>`. The driver enables the
resource lines, the clocks and the PD1 domain, resets the block, uploads the patch table (4096
bytes, read from the stock firmware data and not published), opens a session and feeds the
frames with the stock “handshake”. Completion is detected by polling: the status register is
read with a `usleep_range(50, 100)` pause; there is no `request_irq` yet. Control and
diagnostics are the sysfs nodes of the device: `dma_probe`, `test_4k`, `test_pd1`, `test_core`,
`frame_samples`, `sequence_samples`. On the camera, eight 3840×2160 frames came out in the
correct order with matching check pixels, but at about 2.14 fps against 29.97 fps of the stock
firmware; the speed is an open problem, the main candidate is the decoder clock. The
chronology, the driver design, the results and the reproduction are in a separate document:
[h264-decoder-on-camera.md](h264-decoder-on-camera.md). Still without drivers: GEVG, the display
controller (DRM/KMS), the V4L2 stateful decoder API, audio, JPEG, the sensor, HDMI.

## Services

| File | What it does |
|---|---|
| [`journal_linux.go`](../journal_linux.go) | The card journal: `KERNLOG.BIN` (ring, synchronous writes), `z50log` bootargs, `z50.logdev=/dev/mmcblk0p1` |
| [`debugshell_linux.go`](../debugshell_linux.go) | The USB CDC ACM console (ttyGS0, COM3 115200): `peek/poke/cat/ls/dmesg/reboot/sha256/upload`, `bt …`, `wifi …`, `mcu` |
| [`led_linux.go`](../led_linux.go) | LED labels (a spare diagnostics channel, `z50led=0x04282020`) |
| [`modules_linux.go`](../modules_linux.go) | Loading `/modules/order` (the kits carry no modules — `CONFIG_MODULES=n`) |
| `usb_recovery_linux.go` | **Not part of this repository** — lives in the sibling `z50-sapp` |
| [`ui.go`](../ui.go) | Shared UI/event types; [`acceptance_linux.go`](../acceptance_linux.go) — the acceptance workers (CPU selftest, the card exercise, soak) |
| [`main_linux.go`](../main_linux.go) | Init: mounts → LCD replay → LED → journal → (X desktop) → modules → BT → the 60 Hz GUI loop; `isZ50()` detection — on a PC the same code runs through `/dev/fb0` |

## PC-side helpers (Python)

| File | Purpose |
|---|---|
| [`bt_console.py`](../bt_console.py) | The console over USB (`cmd`, `log`, `install` — updating kit files without pulling the card) |
| [`bt_probe.py`](../bt_probe.py) | BT diagnostics from the PC: P9.0 before/after power, registers, the `rxd` mode (does the module drive its TX?) |
| [`btup_decode.py`](../btup_decode.py) | The decoder of the stock BT traces (the trace files themselves stay in the working tree) |
| [`extract_bt_patch.py`](../extract_bt_patch.py) | Extracts BCM4345C0.hcd from the stock image |
| [`extract_wifi.py`](../extract_wifi.py) | Extracts the Wi-Fi firmware from the stock firmware (the result stays in the working tree and is not published) |
| [`wifi_connect.py`](../wifi_connect.py), [`smoke_wifi.py`](../smoke_wifi.py), [`wifi-dhcp.sh`](../wifi-dhcp.sh) | The Wi-Fi check (DHCP/DNS/HTTP) |
| [`build_lcd_release.py`](../build_lcd_release.py) | The main kit builder (see [build.md](build.md)) |
| [`build_wifi_armel.py`](../build_wifi_armel.py), [`build-wifi-tools.sh`](../build-wifi-tools.sh) | The armel Wi-Fi tools |
| [`build-bluez.sh`](../build-bluez.sh) | The Buildroot profile with BlueZ |
| [`linux_stage.py`](../linux_stage.py), [`test_linux_stage.py`](../test_linux_stage.py) | Stage-layout generation/tests |
| [`pack.py`](../pack.py), [`pack_qemu.py`](../pack_qemu.py), [`release.py`](../release.py), [`verify_kit.py`](../verify_kit.py) | initramfs, the QEMU stand, manifests, offline verification |
| [`smoke.py`](../smoke.py), [`test_layout.py`](../test_layout.py), [`test_lcd_release.py`](../test_lcd_release.py), [`make_test_card.py`](../make_test_card.py) | Smoke tests and build tests |
| [`make_lcd_sequence.py`](../make_lcd_sequence.py) | The [`lcd_sequence.txt`](../lcd_sequence.txt) generator (its product is embedded in the binary) |
| [`sd_ddr_probe.py`](../sd_ddr_probe.py), [`test_sd_ddr_probe.py`](../test_sd_ddr_probe.py) | Probing DDR through the card (early research) |

## NKA tracers (`nka/`)

Applications run **inside the stock firmware** (the NKA format) that capture
hardware sequences; Linux later replays their dumps:

- `bt_start_trace.c` — the stock BT start order (the source of the
  power/mux sequence, decoded by `btup_decode.py`);
- `wifi_trace.c` / `wifi_snapshot.c` / `wifi_sample.h` — Wi-Fi start and
  snapshots (the source of the SDIO delays in r86);
- `power_trace.c` — power/gates;
- `lcdref.c` (`build_lcdref.py`) — the LCD reference frame (the photo dump
  `out/menu-yyuv.png`; the binary `font.bin`/`lcd_reference.bin` are not in the
  tree — see "Quick start" in the README);
- `input_capture.c`, `touch_capture.c`, `touch_radio.c` — input/touch/radio;
- `h264_trace.c` — a trace of the hardware codec at `0x24070000` (see the
  sibling `z50-h264-codec`);
- `card.c` (`build.py`) — the basic NKA card tool; tests `test_*.py`.

## Provenance

workspace: [`линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102) — the project working tree: the sources of the userland stack, the scripts and the journals, copied into the repository root (2026-11-20 — 2026-12-05)
