# USBTRACE3 — the stock "clock → RAM_PD memory bit" order (EG1630XW + SNAKE.NKA)

[Русская версия](README-USBTRACE3.ru.md)

> Archival document. Original: [`Z:\proshivka\линукс\usbtrace\README-USBTRACE3-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/usbtrace/README-USBTRACE3-RU.md), 2026-11-22.

2026-11-22. A continuation of USBTRACE2 (run 1: `camera-runs/run1-*/ANALYSIS-RU.md`). The stock clears
the RAM_PD bits of 0x04281058 one by one, each after the clock of its block, while SAPP/Linux leave
0x61C80040, and GEVNTADR of DWC3 does not hold a write. In USBTRACE2 those clearing writes landed in
the overwritten part of the journal, and the repeat table overflowed. USBTRACE3 records every RAM_PD
request separately and does not lose it.

## What is inside

| File | What it is |
|---|---|
| `out/EG1630XW.BIN` | S148 `EG1630WI.BIN` + the 9 USBTRACE2 hooks + hook 10 (RAM_PD 0x101d95d2) + the journal. Differs from WI by 84 bytes at the hook sites and 1796 bytes at the end of the image |
| `out/EG1630XW.json` | manifest: SHA-256, every edit, the journal layout |
| `out/v3/SNAKE.NKA` | the collector: saves the journal into the first free name `A:\USBTR3A.BIN`, `B`, … `Z` (the Apps line in the video mode) |
| [`read_usbtrace3.py`](read_usbtrace3.py) | decoding: `python read_usbtrace3.py E:\USBTR3A.BIN` → `.txt` and `.json` next to it |
| [`build_usbtrace3.py`](build_usbtrace3.py), [`usbtrace3.c`](usbtrace3.c) | the firmware builder (all the USBTRACE2 checks) and the journal code |
| [`build_collector3.py`](build_collector3.py), [`collector3.c`](collector3.c) | the NKA builder |
| [`test_usbtrace3.py`](test_usbtrace3.py), [`test_collector3.py`](test_collector3.py), [`qemu_usbtrace3_probe.py`](qemu_usbtrace3_probe.py) | the checks |

Hook 10: `0x101d95d2(r0 = the bit number, r1 = 1 set / 0 clear)`. If (r0 >> 16) & 15 ≠ 0, 0x0428105C is
written, otherwise 0x58. Only the wrappers 0x101d9616 (set) and 0x101d961c (clear) arrive here. They
enter with a `b` instruction, so the return address is the real call site (28 sites). The window is
10 bytes: `push.w {r4-r8,lr}; mov r6,r0; mov r7,r1; lsrs r0,#16`. r12 is not used inside the function.

## The journal (RAM 0xd0387000, 20 KB, the same place as XV)

- a header, a repeat table of 256 slots (XV had 96, and it overflowed);
- **RAM_PD: 64 records**. The first 48 are kept forever, 16 are written in a ring; recording does not
  stop after USB. Each record holds:
  - the arguments and the call site;
  - 0x58, 0x5C, 0x60, the clock words 0x38–0x4C, 0x30;
  - **the 4 last clock/domain requests** with their call numbers, including the filtered repeats.
- the main records as in XV, 46 of them: the first 20 forever, the rest in a ring, stop 16 records
  after DEVTEN. Word 7 now holds a through call number, by which the RAM_PD records fall into the
  common order.
- the same call (hook + site + arguments) is recorded at most 3 times, afterwards only counted.

## Checks before the camera

- Build: the exact SHA of WI, CRC, no jumps (near and far) and pointers into the 10 windows, the ip
  register is not read after the hooks inside functions, no ldrex/strex in the added code, only the
  declared bytes differ.
- `test_usbtrace3.py` (Unicorn), 7 tests, all passed:
  - 120 comparisons of "the original WI bytes against the hooked window" on all 10 hooks (hook 10 with
    both set and clear): identical registers, flags, stack and hardware writes;
  - hook 10 was run through the whole stock function (the lock stubbed): an identical write to
    0x58/0x5C;
  - the logger reads only the listed addresses;
  - the journal logic is verified: order, repeats, ring, stop, freeze, clear on power-on, table
    overflow.
- `test_collector3.py`, 4 tests: the file matches the journal, the name is the next free one, every
  name check is closed, with the XV/foreign firmware or an empty journal nothing is written, with a
  busy card the journal is unfrozen.
- `qemu_usbtrace3_probe.py` — real firmware code in QEMU (the variant with an address table readable
  in QEMU, the code is the same):
  - the boot reached the checkpoint, no exceptions;
  - 60 s of run time: 32 113 calls, hook 10 fired 13 times, the journal without a single damaged
    record.

  The order at boot (`out/v3/qemu-ring-after_run.txt`):
  - CLR 19 (0x10056150), SET/CLR 0x5C bit 23 (0x10069a48/50);
  - CLR 23 and CLR 22 — after the 0x40 clock bits 0–3;
  - CLR 26 — after CLR 0x48 bit 28 and 0x38 bits 5/6;
  - CLR 24 — after 0x38 bit 4;
  - SET/CLR 0x58 bit 0 (0x10117522/a);
  - CLR 28 — after 0x40 bits 5/6;
  - CLR 30 → SET 30 (0x100da6fc);
  - CLR 6 (0x104e1840) — after SET 0x48 bit 29.

  The register values in QEMU are not real, and QEMU has no USB. A camera run is required.
- Not verified on the camera. Unicorn and QEMU do not model the exclusive-access monitor; the code has
  none anyway (plain writes).

## Procedure on the camera

1. A charged battery. The card root holds one firmware image `EG1630XW.BIN` and the new `SNAKE.NKA`.
2. Menu → Firmware version → update. Switch off, switch on, check: photos, video, the menu.
3. **File 1 (without USB):** switch the camera on, wait 10 s, video mode → menu → Apps. The screen
   shows `SAVED A:USBTR3A.BIN`, `NO USB INIT YET`, `RAM BITS nn`.
4. **File 2 (with USB):** without switching the camera off, connect USB to the PC, wait 10–20 s (until
   Windows sees the camera), unplug. Apps again → `SAVED A:USBTR3B.BIN`, `USB INIT RECORDED`.
5. Switch the camera off, hand over the card. The needed files are `USBTR3A.BIN` and `USBTR3B.BIN`.

The messages: `WRONG FIRMWARE: NEED EG1630XW` — the firmware is not the one; `NO JOURNAL IN RAM` — the
journal was not created; `SAVE FAILED` — the card is busy, run it again.

## Rollback

- Put `rollback-WI\EG1630WI.BIN` into the root (and remove `EG1630XW.BIN`), update from the menu.
- If the camera does not start after the update: pull and reinsert the battery. Beyond that the SAPP
  path (Playback + Menu + OK) works independently of the firmware, as in the WN rescue (resume-r12).
  The needed bytes are `changed_offsets` and `edits[].expected_hex` in `out/EG1630XW.json`. This kit
  has **not** been built in advance.

## What to do with the result

`python read_usbtrace3.py E:\USBTR3A.BIN` and `…B.BIN`. The `RAM_PD requests` section:
- every bit request;
- the 4 clocks before it;
- 0x58/0x5C before the write (the after-write state is on the next line).

Two things are needed: the DWC3 memory bit (what the stock does around 0x100e45d4/de with USB) and the
"clock → bit" order for bits 6/22/23/24/30. Linux r41 will repeat that: one bit at a time, after its
own clock.
