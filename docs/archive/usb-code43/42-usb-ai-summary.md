# Z50 Linux USB "Code 43" — a summary for AI (the state as of 2026-11-23, after r43)

[Русская версия](42-usb-ai-summary.ru.md)

> Archival document. Original: Z:\proshivka\mv10\docs\42-USB-AI-SUMMARY-RU.md.


A document for the next assistant. The goal: to understand where we are, what is proven, what is excluded, and what to research next —
where possible statically, from the code of the EG firmware, without new firmware flashes of the camera.

---

## 0. The task and the environment (in brief)

- The camera Nikon Z50 (SoC Milbeaut/EXPEED 6, 2× Cortex-A7 400 MHz, secure world, DDR 0x80000000–0xFFFFFFFF).
- Linux 6.1.176 boots not from the firmware but via SAPP: at power-on hold Playback+Menu+OK; the boot ROM
  reads `SAPP.BIN` from the card → our bootloader `LNXSTG.BIN` → `ZIMAGE`/`Z50.DTB`/`INITRD.GZ`.
  The main EG (Nikon) firmware in this mode **is not executed at all**: all of its initial hardware state is absent.
- Working: boot, SMP, SD, /init, the kernel log to the card (`KERNLOG.BIN` → `read_z50_card.py` → `KERNLOG.TXT`).
- Not working: USB (DWC3, GSNPSID 0x5533290A). The PC sees the connection, SOF frames go, then the line drops into U3;
  Windows: "Code 43" (no answer to the first GET_DESCRIPTOR).
- The kernel build: an Alpine VM in QEMU (`линукс/buildenv`, `work/tools/vm.py run "…"`, the server `vm.py serve` on 127.0.0.1:8000).
  The release script `work/share/rNN.sh`; a bundle — `sapp/build_sapp_linux.py <bundle> out/linux-rNN --eg-stocknopd`.
  ATTENTION: release.py in the VM loses the r29c bootargs — copy the DTB from r40 into every bundle
  (`sapp/session-2026-11-23-r43/fix_bundle_dtb_r43.py`).
- The main bring-up file: [`линукс/kernel/src/arch/arm/mach-milbeaut/z50-stages.c`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/kernel/src/arch/arm/mach-milbeaut/z50-stages.c) (the copies `.r40 … .r42` next to it).
  The dwc3 patches: `buildenv/work/share/dwc3-z50.py` (the EP layout + the address write loop), `dwc3-z50-r43.py`.
- The camera firmware right now: EG1630XW (USBTRACE3, the log in RAM); the rollback — `E:\rollback-WI\EG1630WI.BIN`.
  Linux does not depend on the firmware.

## 1. The symptom exactly

In DWC3 it is exactly the bus-master part (BMU) that is "dead":

| Do not hold a write / read 0 | Hold a write / alive |
|---|---|
| GEVNTADR LO/HI (0xC400/0xC404) | DCTL, DCFG, DEVTEN, GEVNTSIZ (0xC408) |
| DEPCMDPAR0-2 (0xC800+) | GCTL, GUSB2PHYCFG, GUSB3PIPECTL |
| GTXTHRCFG (0xC108) — **not implemented in the stock firmware either** (do not use it as a probe) | DSTS (SOFFN changes), CSFTRST, ALL_FIFO_FLUSH complete |
| GDBGBMU 0xC16C = 0 (stock with USB: 0x20300000) | GHWPARAMS0..7 are read |
| the window 0x2AA10000 = 0 (stock with USB: live data) | glue 0x2AA20000, PHY 0x2AA31080 |

GEVNTCOUNT is always 0, 0 interrupts. Without the event address the driver does not see a single event; hence Code 43.

## 2. Proven facts

1. **The stock firmware without a cable looks like SAPP** (USBCLK 1, [`линукс/out/camera-runs/usbclk-20261122-191628`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/camera-runs/usbclk-20261122-191628)):
   GEVNTADR 0, the window 0, GDBGBMU 0, glue 0x408, PHY 0x2AA31080 = 0/0x74CD. The address write was not checked there.
2. **The stock firmware with USB up** (USBCLK 2, `usbclk3-20261122-193925`): GEVNTADR = 0xC95C8C00 holds, GDBGBMU 0x20300000,
   the window alive, glue 0x403, PHY 0x1026/1, 0x2AA31108 = 0x40.
3. **Between "no cable" and "USB up" not a single readable word 0x042xxxxx of the stock firmware changes** (the clocks 0x04281038–4C,
   the domains 0x04281020–30, RAM_PD 0x58/5C, CLKSTOP 0x04280024–88, the pins 0x04281000–1C, the mailbox 0x04287000, 0x0426A000,
   0x04264000, 0x04251000). Only the registers of the USB block change (DWC3, glue, PHY).
4. **USBTRACE2/3** (intercepts in the firmware, [`линукс/usbtrace/camera-runs/`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/usbtrace/camera-runs)): at the entry into the USB kernel initialization
   (hook 6 = 0x10369890) GEVNTADR reads as almost the same garbage across different power-ons (0x58e21678 / 0x58f21678),
   that is, the SRAM is already powered. Between the cable connection and hook 6 there is not a single new request via
   0x101d9250/9288 (clocks), 0x101d9444/94f8 (domains), 0x101d95d2 (RAM_PD). The initialization itself:
   0x103697ca (glue |= 3, the reset of 0x2B100000 0x100→0x101, PIPE &= ~0x58000, PHY 0x2AA31080 = 0x1026/1) →
   0x103698b4 (GEVNTADR) → 0x10369966 (DEVTEN). Linux repeats all of it.
5. **RAM_PD 0x04281058**: the stock firmware clears the bits one by one at boot; by the USB moment there is 0x20000000 there
   (bit 29 — the screen/menu). SAPP/Linux: 0x61C80040 (r41/r43: 0x61C80000). The bit owners have been traced in the code
   (`usbtrace/camera-runs/run2-*/ANALYSIS-RU.md`): 19 — the IRQ 127 module (0x2013/0x201A), 22/23 — 0x24072000/0x24073000,
   24 — 0x24060000, 30 — 0x2C040000 (+microcode),
   26/28 — neighboring blocks, 5C bit 0 — ARM926 (Wi-Fi), 6 — 0x104e1808 (unidentified). Not one of them belongs to USB per the code.
6. **0x2AA31108** is not written by the firmware. 0x50 — the line is idle; 0x40 — the controller runs and the line is active. This is **not** a sign
   of a cable: r42 waited 350 s with the cable connected, and the value stayed 0x50.
7. **r43**: with the line running (0x40, SOFs going), 20 overwrites of GEVNTADR with the driver's buffer address — 0 is read.
   Therefore the matter is not in the write timing.
8. At power-on the USB driver of the stock firmware takes the devices 0x142/0x143/0x144 — these are the screen drivers (0x2014xxxx, 0x2016xxxx,
   IRQ 132/133); they draw the "PC" screen. They are unrelated to the USB power. The USB driver: IRQ 236, the devices 0x145, 0x14D (0x2B100000),
   0xE8 (the power controller 0x04281000).
9. The TOP registers 0x2B200000 (+0…+0x23C) in Linux (the r43 pgdump) match the stock firmware (HWPROBE 4).

## 3. Excluded by the runs on the camera

| Run | What was done | Result |
|---|---|---|
| r15–r17 | g_serial, the EP layout, waiting | GEVNTADR does not hold a write |
| r18 | PLL 0x04264020 = the EG value 0x153B0803 | no effect |
| r19 | a write matrix of the DWC3 registers | the BMU registers are dead; **GCTL.CORESOFTRESET breaks the kernel** |
| r20/r21/r23 | the window 0x2AA10000, the 0x042x scans, a full-page diff | the window is dead; 0x04290000 hangs |
| r22 | the stock values of 0x0426A000, 0x04287000, 0x04280024/34, 0x04251000 one by one | no effect |
| r25/r26 | RAM_PD 0x58/5C = 0 from the kernel (with the SAPP clocks), DSBLCLKGTNG, RAMCLKSEL, resets | the RAM is dead |
| r27 | the full EG boot clock initialization 0x10053884 in the bootloader | died at step A2 |
| r28–r30 | the domains 2/3, 6/7 (0x04281028) | no effect; r29: the kernel hung on a write of RAM_PD=0 |
| r31 | CLKSTOP 0x04280078–88 = the EG values | no effect |
| r32 | the boot bits 0x04281038–4C | the words accepted, SOFs present, the BMU dead |
| r33 | the working bits 0x3C 1/4/6 | **killed the SD** |
| r34 | the mailbox commands 0x04287000 0/1/3 | it answered, the BMU dead |
| r35 | domain 8 (0x04281030 = 0x09032C00) as in stock | no effect |
| r36 | all the stock words, including RAM_PD 0x20000000 as one word from the bootloader | **the kernel decompressor died** |
| r37/r38 | a DWC3 probe from the bootloader | it hung (do not touch DWC3 from the bootloader) |
| r39/r40 | r36 without RAM_PD + an address check in the kernel | GEVNTADR = 0 |
| r41 | RAM_PD bit 6 cleared (after 0x04280024 = 1) | no effect, no hang |
| r42 | waiting for bit 4 of 0x2AA31108 before the initialization | the bit does not change without a running controller |
| r43 | an overwrite of GEVNTADR with the line running | no effect |

## 4. What is NOT checked (the blind spots)

1. **Write-only registers.** Any diff of snapshots does not see them.
   - 0x28000000 (GPV NIC-400, the "gates", bit 3 = USB; reads 0). Linux writes |= 0xF (the gate_keep shadow).
   - **The NIC-400 GPV table**, which an EG function near **0x103314b8** writes (the offsets +0x8/+0x24/+0x28/+0x2C/+0x40/+0x44/+0x108
     in the blocks 0x28002000, 0x28003000, 0x28005000–0x28009000, 0x28042000–0x28047000, 0x280C2000–0x280C5000).
     These are the interconnect settings (QoS/fn_mod/issuing; possibly, the security of the interfaces). Under SAPP the main firmware
     does not run, therefore this table was **never applied** in Linux. It is unknown whether the USB-master port is there.
2. **The remaining RAM_PD bits** (19, 22, 23, 24, 30, 5C bit 0) together with the stock clocks, one by one, from the kernel.
   Per the code they are not USB, but that is an inference via the owners, not a check. The risk: r29 hung on a write of all the bits at once.
3. **The pins 0x04281000–0x14**: stock 0x00100000 / 0 / 0x00100000 / 0x00040000 / 0x32000000 / 0x00100001, SAPP 0x300 / 0 / 0 / 0 / 0 / 0.
   They were never replicated (r36 "everything except the pins"). These may be GPIO outputs (for example, the power keys).
4. **0x28 bits 6/7** (stock 0x31004110, Linux 0x310041D0) with the stock clocks; **0x3C bits 1/4/6** (they kill the SD
   from the bootloader; not tried from the kernel after the SD).
5. **What the stock firmware does between the cable connection and hook 6** at the MMIO level: only the functions of the clocks,
   the domains and RAM_PD were intercepted. Direct writes to other blocks (0x2B000000 EXIU, 0x2B100000, 0x2B200000, 0x28xxxxxx, GPIO 0x2001xxxx,
   the MCU) were not recorded.
6. **Not checked whether the stock firmware holds a GEVNTADR write without a cable** (only the read = 0).

## 5. The plan of study from the code (without the camera)

Tools: the image `линукс/usbtrace/reference/EG1630WI.BIN` (base 0x10020000, Thumb);
`линукс/usbtrace/tools/dis_ut.py lo:hi` (disassembly with the literals), `tools/callers_ut.py` (BL/B.W and pointers);
`tools/lit_users.py lo hi` (who loads a literal in a range),
`tools/irq_regs.py` (the IRQ registrations via 0x101aeea6), `tools/dev_ids.py id…` (the device ids 0x101bbfb4/0x101bbf9e). Ghidra export: `firewere` (see the memory firewere-tree-and-verify).

By priority:

1. **The NIC-400 table (0x103314b8…0x1033160c).** Find the callers and the source of the table (r1). Establish whether it
   executes at the EG boot. Recover the values for each block 0x2800x000/0x2804x000/0x280Cx000 and understand which block is the
   USB master (via the adjacent drivers, via the addresses, via the M10V SDK `mv10/sources/m10v_*`, which has the NIC/QoS map).
   If the table is applied only by the main firmware — repeat it in the kernel (it is written without a read — write-only registers).
2. **The full path "VBUS → 0x1036aed8 → 0x10369890".** Who calls 0x1036aed8 (the state machine of the USB module), which
   interrupt reports the cable (EXIU 0x2B000000? GPIO? the MCU?). Write out **all** the MMIO writes on this path, including
   the calls via the devices 0x145/0x14D/0xE8 (the module functions 0x1033xxxx: 0x10330770/86/94 — 0x2B100000, 0x103303c2 —
   0x28000000/0x2B000004, 0x1033175e — the USB enabling) and via 0x101d91da (the pin 0x0428101C).
3. **The device registry.** For all the ids registered via 0x101bbf9e(id, struct), recover the base addresses and the
   drivers (especially 0x145, 0x14D, 0xE8, 0x152). This will give the "id → block" map for all the rest of the analysis.
4. **The pins 0x04281000–0x14.** Find the writers (0x101d91da and the neighbors in 0x101d9xxx, the resource table of 0xE8 at VA 0x11D14298),
   understand which bits enable what. Especially 0x04281010 = 0x32000000 and 0x04281014 = 0x00100001.
5. **The IPL "DSC BootLoader"** (the first 128 KB, `mv10/evidence/camera/HWBOOT-4-2026-11-14.BIN`): what it leaves to
   the main firmware and what is absent under SAPP (SAPP starts from the same ROM, but the IPL possibly does not reach some of the steps).
6. **A cross-check with the Sony ZV-E10** (the same USB block, `mv10/sources/sony-zve10-gpl-2.02/.../usb_otg.c` pp. 304–327,
   [`mv10/docs/40-SONY-ZVE10-USB-REPOS-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/40-SONY-ZVE10-USB-REPOS-RU.md)): USB30DRD_ACLK, IPRESET2 bits 9/10, TXVREFTUNE, ADPADDR/ADPDATA.
   Find on the Z50 the exact equivalents of exactly the bus ACLK (do not confuse with the core clocks), including in NIC/GPV.
7. A cheap check on the camera, if needed: an NKA application in the stock firmware without a cable writes GEVNTADR and reads it back
   (it will show, "is the BMU dead in the stock firmware before the cable", by a write, not by a read). The template — [`линукс/sapp/session-2026-11-22/usbclk.c`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/sapp/session-2026-11-22/usbclk.c)
   (irq_off, ticks, a log to the card, verified on the camera).

## 6. The rules and the traps

- Do not touch DWC3 from the bootloader (r37/r38 hung). Do not touch GCTL.CORESOFTRESET.
- Do not write RAM_PD as one word and not from the bootloader (r29, r36). Only one bit at a time, with a log entry before each step.
- 0x3C bits 1/4/6 from the bootloader kill the SD. The window 0x20016000 kills the bus. Reading 0x04294000/0x04009000/0x2013xxxx/
  0x2021xxxx in the stock firmware hangs the camera.
- Code in the firmware: no ldrex/strex at all (it bricks the WN). Only the user flashes the firmware, from the menu.
- Edits on Z: via a temporary folder + Copy-Item; Remove-Item in the root of E: is forbidden (Move-Item is allowed).
- `Z50_USB_STEP` does msleep(700), so that the line has time to reach the card before a dangerous step.
- Answer the user in Russian.

## 7. Where things are

| What | Path |
|---|---|
| The log of the USB work progress | [`mv10/docs/41-USB-HANDOFF-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/41-USB-HANDOFF-RU.md) (§10–10.9) |
| The build environment, the timeline r1–r26 | `линукс/buildenv/README-RU.md` |
| The runs from the camera | `линукс/out/camera-runs/runNN-*`, `usbclk*` |
| USBTRACE2/3 (the stock logs) | [`линукс/usbtrace/`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/usbtrace), `camera-runs/run1-*`, `run2-usbtrace3-*` |
| The r39–r43 bundles | `линукс/out/linux-rNN`, `out/release-sapp2-rNN` |
| The session scripts | `линукс/sapp/session-2026-11-22*`, `session-2026-11-23-r42`, `-r43` |
