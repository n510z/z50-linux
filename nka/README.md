# nka — tracer applications for the stock firmware

[Русская версия](README.ru.md)


NKA is the native application format of the stock EXPEED 6 firmware (a card
application dispatched by the stock OS). These small C programs run **inside
the stock firmware** (not under Linux) and record hardware sequences to the SD
card; the recorded sequences are what the Linux side later replays
(`lcd_sequence.txt`, the BT power order in `bluetooth_linux.go`, the Wi-Fi SDIO
delays, the H.264 register trace).

| File | Purpose |
|---|---|
| [`build.py`](build.py) | NKA builder (checksums/headers); see the sibling `z50-sapp` repo for the full machinery |
| [`card.c`](card.c), [`test_card.py`](test_card.py) | the base card tool |
| [`bt_start_trace.c`](bt_start_trace.c) | the stock Bluetooth start sequence (power, mux, UART open) |
| [`test_bt_trace_ui.py`](test_bt_trace_ui.py) | checks the trace against the UI expectations |
| [`power_trace.c`](power_trace.c) | power domains / clock gates |
| [`lcdref.c`](lcdref.c), [`build_lcdref.py`](build_lcdref.py) | the LCD reference frame (the source of [`out/menu-yyuv.png`](../out/menu-yyuv.png) and the workspace `lcd_reference.bin`/`font.bin` dumps) |
| [`input_capture.c`](input_capture.c) / [`input_capture.py`](input_capture.py), [`touch_capture.c`](touch_capture.c), [`touch_radio.c`](touch_radio.c) | input/touch/radio inventory |
| [`wifi_trace.c`](wifi_trace.c), [`wifi_snapshot.c`](wifi_snapshot.c), [`wifi_sample.h`](wifi_sample.h), [`wifi_snapshot.py`](wifi_snapshot.py) | the Wi-Fi start sequence and SDIO snapshots (the source of the r86/r87 delays) |
| [`h264_trace.c`](h264_trace.c), [`h264_trace.py`](h264_trace.py) | a register trace of the hardware codec at `0x24070000` |

The resulting dumps stay in the research workspace (see "Provenance"); the
decoders are in the repository root (`btup_decode.py`, `extract_wifi.py`,
`extract_bt_patch.py`). See [docs/drivers.md](../docs/drivers.md) for how the
recordings map onto the Linux drivers.

## Provenance

workspace: [`линукс/nka`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/nka) — the original tracer folder, copied into the repository (2026-11-20 — 2026-12-05)
workspace: [`линукс/out`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out) — the run-result dumps: `out\stock-*-trace*`, `out\camera-runs\stock-*.bin` (not part of the repository)
