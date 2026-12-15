# USBTRACE2 — a journal of the stock USB bring-up (EG1630XV + SNAKE.NKA)

[Русская версия](README.ru.md)

> Archival document. Original: [`Z:\proshivka\линукс\usbtrace\README-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/usbtrace/README-RU.md), 2026-11-22.

2026-11-22. The goal was to see what the stock firmware does to the clocks, resets, power domains and
DWC3 when a USB cable is plugged in. This is the missing link for Linux, which gets "code 43": in r40
the GEVNTADR register did not accept a single address, including the stock C95C8C00 (see
[`mv10/docs/41-USB-HANDOFF-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/41-USB-HANDOFF-RU.md), E:\R40-RESULT.md).

## What is inside

| File | What it is |
|---|---|
| `out/EG1630XV.BIN` | S148 `EG1630WI.BIN` + 9 hooks + the journal. Differs from WI by 74 bytes at the hook sites and 1284 bytes at the end of the image |
| `out/EG1630XV.json` | manifest: SHA-256, every edit, hook addresses |
| `out/SNAKE.NKA` | the collector: saves the journal from RAM into `A:\USBTRC2.BIN` (the Apps line in the video mode) |
| [`read_usbtrace.py`](read_usbtrace.py) | decoding: `python read_usbtrace.py E:\USBTRC2.BIN` → `.txt` and `.json` next to it |
| [`build_usbtrace.py`](build_usbtrace.py), [`usbtrace2.c`](usbtrace2.c) | the firmware builder and the journal code |
| [`build_collector.py`](build_collector.py), [`collector.c`](collector.c) | the NKA builder |
| [`test_usbtrace.py`](test_usbtrace.py), [`test_collector.py`](test_collector.py), [`qemu_usbtrace_probe.py`](qemu_usbtrace_probe.py) | the checks (below) |
| [`v1/`](v1/), `out/REJECTED-usbtrace1-ldrex/` | the first version USBTRACE1 (EG1630XU) — **REJECTED, do not flash it**: ldrex/strex, the very reason the WN camera was bricked on 18.11 |

The hooks (the S155/S156 trampoline scheme, proven on the camera by the WO firmware):

| id | address | what |
|---|---|---|
| 1 | 0x10053884 | the boot clock setup (the startup task, once per power-on; clears the journal) |
| 2 / 3 | 0x101d9250 / 0x101d9288 | a request to clear / set the clock-reset bit (r1 = word<<16 \| bit; words 0..5 = 0x04281038..4C, aliases +0x200 / +0x100) |
| 4 / 5 | 0x101d9444 / 0x101d94f8 | enable / disable a power domain (r1 = the domain number) |
| 6 | 0x10369890 | entry into the USB core initialisation |
| 7 | 0x103697ca | DWC3 reset / PHY setup |
| 8 | 0x103698b4 | before the GEVNTADR write |
| 9 | 0x10369966 | before DEVTEN (the event buffer is already written) |

Every record holds the call arguments, the return address and 27 words of 0x0428xxxx/0x0426A000/0x04287000:
power, clocks, CLKSTOP, RAM_PD, the "mailbox" and the pins. On hooks 6–9 twelve DWC3 registers are added:
GCTL, GEVNTADR/SIZ/COUNT, DCFG/DCTL/DSTS, PHY, GDBGBMU. DWC3 is read only inside the stock DWC3
initialisation, when the firmware itself accesses it. All the addresses were found on the stock image by
the USBCLK 2/3 program.

The journal: RAM 0xd0387000, 20 KB. It holds 99 records:
- the first 40 after power-on are kept forever;
- the rest are written in a ring;
- 24 records after hook 9 the journal stops, so that the USB initialisation is not overwritten.

Repeats of the same call (hook + call site + arguments) are recorded at most 3 times, afterwards they are
only counted. This is needed because in QEMU the firmware toggles two clocks roughly 230 times a second.

## Checks before the camera

- Build: the exact SHA of WI, CRC, no jumps (near and far) and pointers into the hook windows, the ip
  register is not read after the hooks inside a function, no ldrex/strex in the added code.
- `test_usbtrace.py` (Unicorn), 5 tests. 108 comparisons of "the original WI bytes against the hooked
  window" on all 9 hooks: identical registers r0–r11, sp, lr, flags, stack and hardware writes. The
  logger reads only the listed addresses, and DWC3 only in hooks 6–9. The journal logic is verified
  (first 40, ring, repeats, stop, freeze, clear on power-on, the checksum), and the decoder too.
- `test_collector.py`: the file matches the journal; the camera picture is restored after the exit;
  with a foreign firmware or an empty journal nothing is written; with a busy card the save fails and
  the journal is unfrozen.
- `qemu_usbtrace_probe.py` — real firmware code in QEMU. The boot reaches the startup-task checkpoint,
  no exceptions, hooks 1–5 fire, the journal is correct. Limitation: QEMU stops on registers that are
  missing from its model (0x04281038…), so QEMU boots a variant with the same code but a different
  address table (`build_usbtrace.qemu_logger`). Hooks 6–9 do not fire in QEMU: there is no cable there.
- Not verified on the camera. Unicorn and QEMU let every memory access through and do not model the
  exclusive-access monitor — exactly how the WN brick slipped through.

## Procedure on the camera

1. A charged battery. The card root holds exactly one firmware image: `EG1630XV.BIN`. WI sits in the
   `rollback-WI\` folder.
2. Update the firmware from the menu, as usual. Switch off and on, make sure the camera works: photos,
   video, the menu.
3. Switch the camera on in the normal mode (not Linux), wait 5 s and connect USB to the PC. Wait until
   Windows sees the camera (10–20 s), then unplug the cable. **Do not switch the camera off**: the
   journal lives in RAM.
4. Video mode → menu → the Apps line → run (SNAKE.NKA). For about 3 s the screen shows one of:
   - `SAVED A:USBTRC2.BIN` and `USB INIT RECORDED` — done;
   - `NO USB INIT YET` — the file is saved, but there was no USB initialisation. Repeat step 3 and run
     the application again;
   - `NO JOURNAL IN RAM` or `WRONG FIRMWARE` — the firmware is not the one or the journal was not
     created; no file is written.
5. Switch the camera off and hand over the card. The needed file is `USBTRC2.BIN`.

## Rollback

- Put `rollback-WI\EG1630WI.BIN` back into the root (and remove `EG1630XV.BIN`), update from the menu.
- If the camera does not start after the update: pull the battery, insert it again. If that does not
  help — the SAPP path (Playback + Menu + OK) works independently of the firmware. Following the WN
  pattern (resume-r12, [`mv10/apps/fwpatch/build_sapp_recovery.py`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/apps/fwpatch/build_sapp_recovery.py), the WM←WN patch list) a RAM copy with
  the restored WI bytes can be built. The 74 needed bytes are `changed_offsets` and `edits[].expected_hex`
  in `out/EG1630XV.json`. This kit has **not** been built in advance.

## What to do with the result

`python read_usbtrace.py E:\USBTRC2.BIN` → line by line: which clock/domain requests went before hook 6
and in what order, which words of 0x0428xxxx changed (the `sys` lines), what DWC3 held at hooks 7–9
(the `dwc` lines, GEVNTADR after the write at hook 9). Compare with the SAPP/r40 snapshot: everything
the stock does before hook 6 that is missing in the Linux loader/kernel is a candidate for the missing
step.
