# 45. USB "Code 43", series 4: verifying doc 44 against the code, USBTRACE4 and r44

[Русская версия](45-usb-r44-usbtrace4.ru.md)

> Archival document. Original: [`Z:\proshivka\mv10\docs\45-USB-R44-USBTRACE4-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/45-USB-R44-USBTRACE4-RU.md), 2026-11-23.


Date: 2026-11-23. Basis: doc 42 (a summary of r1–r43), doc 44 (the methods of others, the r44 plan). The camera was not touched in this
series; everything below is code, stock dumps, tests in Unicorn/QEMU/on the host. Two checks for the camera have been prepared.

## 1. The main conclusion of the series: what can produce the symptom at all

- GEVNTADR (0x2AA0C400), DEPCMDPAR and the SRAM window of the USB block 0x2AA10000 **do not hold a write at all**: write —
  and 0 is read right back. This is register/SRAM storage, not the controller's access to DDR.
- Therefore the interconnect (NIC-400 GPV, remap, QoS, MXIC/TREGION, DDR filters, the HWBOOT table 0x28400432…) **cannot**
  be the cause of this particular symptom: such blocks cut off or redirect the master's transactions to memory, but they do
  not zero out a register written by the processor. (They could break the DMA only after the memory comes alive — that is
  the next stage, if we ever get there.)
- In the stock firmware at power-on without a cable GEVNTADR is also 0 (USBCLK 1), the window 0x2AA10000 is also 0, but at the entry into the stock
  USB initialization (hook 6) GEVNTADR already contains SRAM garbage, almost identical across different power-ons (0x58e21678 /
  0x58f21678) — this is the SRAM power-on pattern. In total: **the SRAM of the USB block in the stock firmware is switched on between boot and
  USB initialization**; the switch is the power/clock/reset of this SRAM.

## 2. Checking the claims of doc 44 against the code

| Claim of doc 44 | Check in this series | Result |
|---|---|---|
| The NIC table 0x103314b4 — dead code | consistent; and per item 1 it could not produce the symptom | dismissed |
| The pins 0x04281000–14 are not USB | 0x101d91da = `str r2, [table[r1]]` (the address table 0x1062b070, 10 words); the read at 0x101d91e4 = `[hw] \| default` (the defaults 0x1062b098). USB writes only idx 7 = 0x0428101C ← 0x11; the kernel repeats it, 0x07030101 is read in the stock firmware too | confirmed |
| "0x2A100000 +0x200/208/20C — read with the stock firmware" (item E) | 0x2A100000 and 0x2A200000 — the **SD host** (the DTS r43: `mmc@2a100000`, sdhci-milbeaut); the functions 0x103306b4…0x1033076e are the vendor SDHCI registers, unrelated to USB | struck out |
| 0x2B100000+0x40 (a RAM_PD analogue) was not dumped | it was dumped: `z50_usb_dumpw("rst", 0x2b100000, 0x100)` prints only the non-zero lines — +0x20…+0xFF = 0 in all the runs r25–r43; the stock full dump of the page (S70L pg-dump6) equals Linux | dismissed |
| The ACLK gate 0x04281280 | 0x04281080–0x04281FFF read 0 under SAPP (the r11 full dump); in the stock firmware the page was not dumped in full | in r44 (step 9) |
| The "cable → init" path without new MMIO | 0x1033175e (enabling USB) is called at boot from 0x1030b998, 0x103303c2 (the gateway) — from the module start callback 0x10528b7c; both before the cable. The writes of 0x1033175e: 0x0428101C←0x11, 0x2B100000: 0 / +8,+C ← 0 / +4 ← 0 / +8 ← 1 / +0 ← 0x101 — the kernel repeats them verbatim | confirmed, but see item 1: nobody saw the moment the SRAM came alive |

## 3. The stock pages of the USB block against Linux (S70L pg-dump6 with a live USB vs the r43 pgdump)

Script: [`линукс/usbtrace/tools/cmp_stock_pages.py`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/usbtrace/tools/cmp_stock_pages.py) (also there `egdis.py`, `egcallers.py`, `egwords.py` — the disassembly,
the callers, the words of the EG1630WI image). The USB block matches almost completely:
- 0x2AA20000 (glue) — one difference: **0x2AA20800 = 0 in stock, 2 in Linux** (at the beginning of r43 it is also 0, then it becomes 2;
  the kernel does not write there);
- 0x2AA0C2C0 GUSB3PIPECTL 0x110A0002 vs 0x11080002 (bit 17 SUSPENDENABLE);
- 0x2B000004 0x34 vs 0x3C, 0x2B000010 0x1D1D vs 0x1C1C (the interrupt block);
- 0x2AA21000/22000/30000/31000, 0x2B100000, 0x2B200000 — equal.
Outside USB, the DDR ports 0x0426F000 differ (12 identical ports: stock 0x82/0x800/0x800/0x3DFF/0xC27D, Linux
0xFFFF/0/0xC804/0xFFFF/0) and 0x04230000 — they have no relation to the DWC3 register storage (item 1).

## 4. USBTRACE4 (EG1630XX) — a direct search for the moment of revival in the stock firmware

The folder [`линукс/usbtrace`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/usbtrace) ([`README-USBTRACE4-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/usbtrace/README-USBTRACE4-RU.md), `CURRENT-USBTRACE4.txt`). In brief:
- USBTRACE3 + 5 intercepts: 11 module start/gateway 0x103303c2, 12 USB enabling 0x1033175e, 13 the IRQ 237 handler
  0x10330308 (cable), 14 the event dispatcher 0x1036a164, 15 the path to init 0x1036aed8;
- on every call of hooks 2–15 (≈30 thousand per session) — a GEVNTADR write test (the old value is returned right away;
  only after hooks 11/12, only when 0x2B100000 = 0x101, never with DCTL.RUN_STOP);
- every change of the result (dead / alive / running / in reset) is written with the registers and the 4 previous clock/domain requests.
- Checks: the build (windows, branches, pointers, without ldrex/strex), Unicorn 7 tests (135 + 84 window comparisons), the assembler
  4 tests, QEMU — boot without exceptions, 32 thousand probes.
- sha256: the firmware `f3fa66cf1d610b2ee73a31bead9aa6253641c2591006dfcb42e31f32ef145295`, the SNAKE.NKA assembler
  `4718a4a77c70170e7a27c7f6b8558b44ed611472b250711f2c1668c7819c4383`.

What it will give: the exact place (hook, call address, the previous 4 clock requests) where the stock firmware flips the SRAM from "dead" to "alive".
If the transition turns out to be between calls without clocks — the switch is a direct MMIO write/hardware, and hooks 13–15 will narrow down the place.

## 5. r44 (Linux) — the matrix of the remaining candidates in a single run

[`линукс/out/linux-r44`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/linux-r44) (README-RU.txt). z50-stages.c sha256 `4f02e492443b11b0a5860abe44bda1627be61541e7b7cf8478087fcf3d3a0395`
(the r43 copy next to it: `z50-stages.c.r43`). Before handing the controller to the driver, one step at a time; after each — two
independent tests (GEVNTADR and SRAM 0x2AA10040), a stop at the first success with the state preserved:
the GDB port + page dumps → RAM_PD 0x58 bits 19/22/23/24/30, 0x5C bit 0 → the domain 0x04281028 bits 6/7 (as in EG
0x101d9444) → 0x2AA20800 = 0 → 0x04281280 = 1 (left set only if it reads back) → a read of 0x2B110000 (EXS M8M) →
the NIC remap bits 4–7 → last, 0x0428103C bits 1/4/6 via the SET alias.
Checks: a host test of the real matrix code (`session-2026-11-23-r44/test_r44_matrix.c`, 7 scenarios), a regression
of the bootloader on the real rig (`sapp/test_r44_stocknopd.py`, 2 tests).

## 6. The order of the checks on the camera

1. r44 (Linux, does not change the firmware): as r43, cable after a minute, 4–5 minutes, restore BOOTLOG/KERNLOG.
2. USBTRACE4: flash EG1630XX from the menu, file A without a cable, file B after connecting/disconnecting the cable.
Both are independent; USBTRACE4 is more informative (it will show the switch), r44 may fix it right away if the switch is among
the listed candidates.

## 7. In passing: the emulator

`emulator/emulator/run_evidence.py: qemu_path` looked for the MinGW DLL only in `emulator/.toolchain/msys64` (the folder is empty) and
`C:/msys64`, so any probe with `Session` failed with "QEMU exited before opening its debugger" and an empty log
(the Windows code 0xC0000135). Now only the folders with `libglib-2.0-0.dll` are taken: `Z50_MINGW_BIN`, the built-in one,
`~/Desktop/emulator/.toolchain/msys64/mingw64/bin`, `C:/msys64`.

With `--calibration-nor --paired-tg --sd-image` (the new flag `boot_health.py --paired-tg`) the power for the first time reaches
state 4; all the boot stages are passed. The write-protection mask (0x1034fb54 = PTP 0xD0A4) became 0x4000 — exactly like the
live reading on the camera in video mode. The REC button ([`emulator/rec_ui_probe.py`](https://github.com/n510z/z50-qemu-emulator/blob/main/workspace-2026-12-16/emulator/rec_ui_probe.py)) does not start recording yet: the REC icon
is crossed out, the time is "--m--s", "Err" is blinking. In detail: [`emulator/S167-STATUS-RU.md`](https://github.com/n510z/z50-qemu-emulator/blob/main/workspace-2026-12-16/S167-STATUS-RU.md).

## 8. The results on the camera (23.11.2026) and r45

Logs: `линукс/usbtrace/runs/usbtrace4-r44-20261123/` (the r44 KERNLOG/BOOTLOG, USBTR4A/B + the decodings).

**r44.** Windows did not see anything, the LED was blinking. The matrix passed all the steps up to and including `0x3C bit 1`; after each
GEVNTADR and SRAM 0x2AA10040 — dead. The log broke off at `0x0428103c bit 4 on via SET alias` (the writing to the card
stopped; what happened next is unknown). Result: RAM_PD (all the bits down to the stock 0x20000000/0), the domain 0x28 bits 6/7, glue
+0x800 = 0, 0x04281280 (reads 0 — not implemented), the NIC remap bits 4–7, 0x3C bit 1 — not the cause.

**USBTRACE4.** A (no cable): 9282 probes, DEAD all the time. B (cable for 10–20 s): DEAD from the first probe (call 124) up to
call 12520 inclusive, ALIVE at the entry into 0x1036aed8 (call 12521, before the kernel initialization), RUNNING from call 12540.
The registers 0x04281028–0x5C on IRQ 237 (call 12290, still DEAD) and at ALIVE are the same and match Linux
(0x58 0x20000000, 0x5C 0, 0x38 0x00860b00, 0x40 0xdd9b090f, 0x48 0x80, 0x28 0x31004110), except 0x3C: stock 0x0f0f0052,
Linux 0x0f0f0002. Therefore the switch is not a clock register. In passing: in 0x04281038–0x4C a one = the clock is **stopped**
(0x10268e30 grabs a clock via CLEAR, 0x10268dxx releases it via SET).

What the stock firmware does between IRQ 237 and 0x1036aed8 (code, not hooks): the USB start 0x1030ba42 → 0x10331b42(h, 0, 0, 0, 0) →
0x10330786(h, 1): 0x2B100004 = 0; 0x103318c2(1) → 0x10330794: 0x2B100008 = 1, +0xC = 0; **0x10332850(0) →
0x10330444(h, 2, 0): 0x2B000004 bit 3 = 0**; then the event 0x04000001 to the USB task (handler 0x1036a740, case 0:
0x103693fe writes the address/value pairs from the message, zeros here) and later 0x04000004 → 0x1036aed8. The address whitelist of
0x10331b42: 0x2AA20000/04/08, 0x2AA32008, 0x2AA31008 (a call with all zeros — no write). The writes of 0x2B1000xx in Linux
are already the same; 0x2B000004 in Linux is 0x3C since r12 (the module start 0x103303c2), bit 3 was never cleared — that is exactly
the stock/Linux page difference (0x34 against 0x3C) noted in §2. The USB stop (0x10331c2a) does the reverse: 0x2B100004 = 1,
0x10332850(1).

**r45** ([`линукс/out/linux-r45`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/linux-r45), ZIMAGE f009e278…, z50-stages.c 98163ccd…, session `sapp/session-2026-11-23-r45`,
the bootloader test `sapp/test_r45_stocknopd.py` 2/2): r44 with the r44 matrix off by default + after the power writes
`0x2B000004 &= ~BIT(3)` and the test "r45 result: GEVNTADR …, SRAM 0x2aa10040 …".

## 9. r45 on the camera (23.11.2026): USB STARTED WORKING

Log: `линукс/usbtrace/runs/linux-r45-20261123/`. `r45: 0x2b000004 0x3c -> 0x34`, then for the first time
`r45 result: GEVNTADR HOLDS, SRAM 0x2aa10040 HOLDS` (all the addrtest values before and after CSFTRST hold a write). The dwc3 driver brought up
the event buffer 0xa0a5e000, g_serial ready (58.5 s), init opened /dev/ttyGS0 (58.8 s). An HS connection (the DSTS speed 0), PHY
0x2AA31108 = 0x40, the first events in the buffer 0x30601 0x101 0x201 0xc040, interrupts 119 → 177 (the installation of the
Windows driver). DALEPENA 0x2f, DEPCMD: ep0 StartTransfer 0xa0a60000, ep1out UpdateTransfer 0xa0a62000, ep1in 0xa0a63000.
**Windows (4:45:44): `USB\VID_0525&PID_A4A7`, "Gadget Serial v2.4" (the string read from the camera), COM3, status OK, no
"Code 43".** Result: the cause of Code 43 is bit 3 in 0x2B000004.

The data transfer does not work: when opening COM3, a write from the PC was not accepted for 1.5 s (a semaphore timeout), a reopening —
"device not functioning". In the log at 180.9 s `request was not queued to ep1in`, init reopened ttyGS0, at 183 s the PHY
0x50 (the connection dropped), the alive marks stopped — the kernel froze. Where exactly (IN, OUT, the buffer address, an interrupt storm) —
not established.

**r46** ([`линукс/out/linux-r46`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/linux-r46), ZIMAGE f7957b7d…, z50-stages.c 67cfc030…, session `sapp/session-2026-11-23-r46`):
r45 + the patch `dwc3-z50-r46.py` to drivers/usb/dwc3/gadget.c (the lines `z50: r46 event/queue/done`: every event, the queuing
of a request with the physical buffer address, completion with a status; the first 600, then every 50th) + a monitor up to 600 s with
DALEPENA/DEPCMD ep0–ep1 (a print on a change of the IRQ/PHY counter or once in 10 s, so that the KERNLOG ring does not overwrite the beginning).
The check from the PC — `z50-usb-console-test.ps1` (step 1 reading only the greeting, step 2 one command, the PC time in the log).
## 10. r46 on the camera: the data flows, the port does not open because of a STALL on SEND_BREAK

Log `линукс/usbtrace/runs/linux-r46-20261123/` (+ usb-console-r46-1/2.log from the PC). Enumeration (58.6 and 65.3 s): all
the control requests with data pass. SET_CONFIGURATION (65.49): 16 receive buffers of ep1out of 512 bytes
(0xa0a24000…, lower memory — the addresses are in order), an ep2in notification of 10 bytes, the console greeting in ep1in (1+2+48+2+5).
Opening COM3 from the PC (05:22:26 = 89.86 s of the camera): **the greeting reached the PC** (`done ep1in … actual = len, status 0`),
then SET_LINE_CODING / GET_LINE_CODING / SET_CONTROL_LINE_STATE worked. The last request — without data; after it
only `0x20c2` (XferNotReady, the status phase of ep0) and silence. The host waited 68 s, the opening failed. The second opening (223.6 s)
gave the same. On reconnection — a normal reset and a re-enumeration, the kernel is alive.

The cause: in f_acm of kernel 6.1 (and in the mainline) the `USB_CDC_REQ_SEND_BREAK` branch calls `acm_send_break()`, but
leaves `value = -EOPNOTSUPP`, so SEND_BREAK always gets a STALL. Windows usbser sends it when opening the port.
On this controller after a STALL (dwc3_ep0_stall_and_restart) ep0 does not recover. Why the STALL does not take effect
is not yet established (r47 prints the SetStall result).

**r47** ([`линукс/out/linux-r47`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/linux-r47), ZIMAGE bbfcf93c…, session `sapp/session-2026-11-23-r47`, patch `usb-z50-r47.py`):
r46 + `value = 0` for SEND_BREAK (an ACK answer) + the logs `z50: r47 setup <type> <req> <value> <index> <len> -> ret` and
`z50: r47 ep0 STALL, SetStall <ret>, DEPCMD0 …`.

## 11. r47 on the camera: End Transfer without a completion event

Log `линукс/usbtrace/runs/linux-r47-20261123/`. The .NET opening of COM3 again 68 s. `mode COM3` passes right away; the bare
WinAPI (CreateFile/SetCommTimeouts/ReadFile/WriteFile, `out/linux-r48/z50-raw-com.ps1`) opens the port, but WriteFile
gives error 121 (the port is already spoiled by the previous opening). STALL works (`SetStall 0`; after a detach, the -22 answers
get a STALL right away). The last SETUP of the opening: `02 01 0000 0082` = CLEAR_FEATURE(ENDPOINT_HALT) on ep 0x82 (ep2in,
the CDC notifications; the 10-byte SERIAL_STATE hangs on it) → `-> 32767` = USB_GADGET_DELAYED_STATUS: dwc3 issued an End Transfer
with CmdIOC and waits for EPCMDCMPLT to answer with the status phase. Not a single event after that. On detach the DEPCMD of
ep1out/ep1in = 0x808 (End Transfer + CmdIOC, CmdAct cleared, status 0) — no events either. **Result: the Z50 controller
executes End Transfer but does not generate EPCMDCMPLT.** (A note: the SETUP print in r47 for requests with data shows
garbage — the ep0_trb up to the out label is already overwritten by the data TRB; the requests without data are printed correctly.)

**r48** ([`линукс/out/linux-r48`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/linux-r48), ZIMAGE 523a4b14…, session `sapp/session-2026-11-23-r48`, patch `dwc3-z50-r48.py`):
after each End Transfer with CmdIOC, after 2 ms a work item under `dwc->lock` calls the stock
`dwc3_gadget_endpoint_command_complete()` with a synthesized EPCMDCMPLT (the line `z50: r48 End Transfer complete
(synthesized)`).

## 12. r48 on the camera (23.11.2026 05:53): the Linux USB console WORKS

`linux-r48` on the Z50, USB to the PC: Windows — COM3 (`USB\VID_0525&PID_A4A7`, Gadget Serial v2.4). A normal .NET opening of the port
passes right away (`линукс/usbtrace/runs/usb-console-r48-1.log`): the camera itself sends "Z50 Linux debug console. RAM 26 /
1007 MiB used", `z50>`; the `help` command from the PC is accepted, the answer came. Then via USB, executed: `cat /proc/version`
(Linux 6.1.176+ #1 SMP), `cat /proc/uptime`, `ls /`, `peek 0x2b000004` = 0x34, `peek 0x2aa0c120` = 0x5533290a, `dmesg`.
The transfer in both directions (bulk IN and bulk OUT) works.

The USB result (what was needed, in order):
1. **r45** — `0x2B000004` bit 3 = 0 (the stock USB start 0x10330444(h, 2, 0)): the USB memory comes alive, "Code 43" goes away.
2. **r48** — a synthesized End Transfer completion event (the Z50 controller does not send it): otherwise CLEAR_FEATURE(HALT)
   on the notification endpoint hangs ep0 when opening the COM port.
3. r47 (an ACK for SEND_BREAK) — harmless, but was not the cause.
To connect from any terminal: COM3 (the number may differ), 115200 8N1.
The debug logs of r46/r47 (every event, SETUP) need to be removed in the clean version.
