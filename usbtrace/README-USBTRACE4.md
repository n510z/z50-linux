# USBTRACE4 — the moment the USB-controller memory comes alive in the stock (EG1630XX + SNAKE.NKA)

[Русская версия](README-USBTRACE4.ru.md)

> Archival document. Original: [`Z:\proshivka\линукс\usbtrace\README-USBTRACE4-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/usbtrace/README-USBTRACE4-RU.md), 2026-11-23.

2026-11-23. A continuation of USBTRACE3. Under SAPP/Linux the DWC3 event address register
(GEVNTADR 0x2AA0C400), the command parameters and the SRAM window of the USB block 0x2AA10000 do not
hold a write — hence "Code 43". On the stock without a cable (USBCLK 1) GEVNTADR reads 0, and at the
entry into the stock USB-core initialisation (hook 6 of USBTRACE2/3) it is already SRAM garbage
(0x58f21678). So between the boot and the cable something switches this memory on, and no readable
clock/domain/RAM_PD word changes at that moment. USBTRACE4 searches for that moment directly: on every
call of every hook it tries to write GEVNTADR.

## What is inside

| File | What it is |
|---|---|
| `out/EG1630XX.BIN` | S148 `EG1630WI.BIN` + the 10 USBTRACE3 hooks + 5 new ones + the journal. sha256 `f3fa66cf1d610b2e…`, +2652 bytes at the end of the image, 128 bytes at the hook sites |
| `out/EG1630XX.json` | manifest: SHA-256, every edit, the journal layout |
| `out/v4/SNAKE.NKA` | the collector: saves the journal into `A:\USBTR4A.BIN`, `B`, … (the Apps line in the video mode) |
| [`read_usbtrace4.py`](read_usbtrace4.py) | decoding: `python read_usbtrace4.py E:\USBTR4A.BIN` → `.txt` and `.json` |
| [`build_usbtrace4.py`](build_usbtrace4.py), [`usbtrace4.c`](usbtrace4.c) | the firmware builder (all the USBTRACE2/3 checks) and the journal code |
| [`build_collector4.py`](build_collector4.py), [`collector4.c`](collector4.c) | the NKA builder |
| [`test_usbtrace4.py`](test_usbtrace4.py), [`test_collector4.py`](test_collector4.py), [`qemu_usbtrace4_probe.py`](qemu_usbtrace4_probe.py) | the checks |

## The new hooks (all are function entries, windows of 8–12 bytes)

| id | Address | What |
|---|---|---|
| 11 | 0x103303c2 | the USB module start: `[0x28000000] = 0xF`, `[0x2B000004] = 0x3C` (before it DWC3 is unreachable) |
| 12 | 0x1033175e | USB enable: pin 0x0428101C, the reset block 0x2B100000 (0 → … → 0x101) |
| 13 | 0x10330308 | interrupt handler 237 (the external interrupt block 0x2B000000 — the cable) |
| 14 | 0x1036a164 | the USB event dispatcher |
| 15 | 0x1036aed8 | the "cable → USB core initialisation" path (calls 0x10369890) |

## The write test (usbtrace4.c `probe()`)

It runs on every call of hooks 2–15, only if:
- hooks 11 and 12 have already fired (and ≥ 8 calls passed after each — their records come after the
  hook);
- the reset block 0x2B100000 reads 0x101 (DWC3 is not in reset), otherwise the result is "in reset"
  and DWC3 is not touched;
- DCTL.RUN_STOP (bit 31 of 0x2AA0C704) = 0, otherwise the result is "running" — the event buffer is
  busy, we leave it alone.

The test: `old = GEVNTADR; GEVNTADR = 0x5AA55A40; got = GEVNTADR; GEVNTADR = old`. 0x5AA55A40 is
outside DDR, so an event written during those few cycles will not land in memory. The result:
dead / alive / running / in reset.

## The journal (RAM 0xd0387000, 20 KB, the same place as XV/XW)

- a header; a repeat table of 256 slots;
- RAM_PD: 32 records (24 forever + 8 in a ring), as in USBTRACE3;
- **BMU: 40 records (28 forever + 12 in a ring) — every change of the test result**: the hook, the
  arguments, the call site, the old and the read-back value, DCTL, 0x2B100000, glue, 0x2AA31100/08,
  GDBGBMU, GCTL, GEVNTSIZ, RAM_PD and the clock words, 0x2B000000/+8 and **the 4 last clock/domain
  requests**;
- the main records as in USBTRACE3, 28 of them (12 forever), stop 10 records after DEVTEN.
- counters: the number of probes, how many were "alive", the last result, the number of changes.

## Checks before the camera

- Build: the exact SHA of WI, CRC, no jumps (near and far) and pointers into the 15 windows, no
  ldrex/strex and no mrc in the added code, only the declared bytes differ.
- `test_usbtrace4.py` (Unicorn), 7 tests, all passed:
  - 135 comparisons of "the original bytes against the hooked window" with the test disabled (a random
    / zero / frozen journal): identical registers, flags, stack and hardware writes;
  - 84 comparisons with the test enabled: the only extra writes are `GEVNTADR ← 0x5AA55A40,
    GEVNTADR ← old`; they are absent in reset and with the controller running; the GEVNTADR value
    after the window is the same; only the listed addresses are read;
  - logic: the test starts only after hooks 11/12 + 8 calls; the sequence unknown→dead→alive→running→
    alive→in reset is recorded with the correct 4 preceding requests; a freeze and a fresh power-on
    reset everything; the overflow of the BMU area (28 + ring).
- `test_collector4.py`, 4 tests: the file = the journal, the next free name, a refusal on XW/foreign
  firmware and on an empty journal.
- `qemu_usbtrace4_probe.py` — real code in QEMU (the addresses replaced with QEMU-readable ones, the
  code is the same): the boot reaches the checkpoint without exceptions; hook 11 on call 9, hook 12 on
  call 87; in 60 s there were 32 151 calls and 32 056 probes;
  DWC3 is not modelled in QEMU, so the probe honestly reports "in reset" and does not touch DWC3.

## What we expect

- File A (no cable): either "dead" (as in USBCLK 1) — then file B will hold a "dead → alive" record
  with the exact site and the four preceding clock requests (that is the switch); or "alive" already
  at boot — then SAPP misses some early EG boot step, and an "unknown → alive" record will show after
  what.
- If the "dead → alive" transition happens between two calls without clocks — the switch is not in the
  clock/domain functions but in a direct MMIO write or in the hardware (VBUS); the call numbers and
  hooks 13–15 will narrow the place down.
