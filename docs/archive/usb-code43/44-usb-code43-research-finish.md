# 44. USB "code 43" — the finish of series 3: how others do reverse engineering, what we applied, and the full r44 plan

[Русская версия](44-usb-code43-research-finish.ru.md)

> Archival document. Original: [`Z:\proshivka\mv10\docs\44-USB-CODE43-RESEARCH-FINISH-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/44-USB-CODE43-RESEARCH-FINISH-RU.md), 2026-11-23.


Date: 2026-11-23. The task: to apply the reverse-engineering methods of others (from [`mv10/sources/`](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/docs/sources-mirror-index.md)) to our USB problem, using
all the code base, the datasheets and the firmware; to find the maximum number of repositories with Linux on similar chips (Sigma/Hasselblad/
GoPro/Sony) and their drivers; to study "code 43" on the internet. Basis: doc 42 (the summary r1-r43), doc 36 (the Rosetta stone),
doc 37 (the toolbox). 3 assistants + own sweeps: `tmp/usb43-2026-11-23/{nic400,zve10,mxic}` (+ `tmp/nic400/juno_trm.pdf`).
The previous leads were re-examined — **two were taken off the agenda, one new one was found in HWBOOT**. The camera was not touched.

## 0. Summary

1. **The lead "the NIC-400 table 0x103314b8" is DISMISSED**: the function `nic_apply` (0x103314b4, 45 writes) is **dead code**:
   not a single call in the entire 31-MB image (a BL scan, a dword search, a movw/movt scan) and in the container; the config structure
   of 0x154 B does not exist in the image; **the stock firmware does not apply it either** — a revision of the conclusion of doc 42 §4.1. Moreover, per
   the NIC-400 TRM (DDI0475C + Juno DDI0515A, the PDF locally) all the FN_MOD/wr_tidemark are RW with a reset default of 0, and their
   absence only WIDENS the issuing: **the NIC-400 default cannot forbid traffic**. The only "gate"
   registers of the GPV are securityN (write-only, "Secure access only"); a read of 0 at 0x28000000 is the norm for WO.
2. **The "cable → USB init" path of the stock firmware is mapped IN FULL** (the IRQ 237 EXIU aggregate 0x2B000008 → the callback table
   RAM 0xC1D36CE8 → the event 0x05000002/06 → the dispatcher 0x1036a164 → 0x1036aed8 → 0x10369890): **there is not
   a single new MMIO register on the path** — everything the stock firmware writes (0x0428101C←0x11, 0x2B100000, glue, PIPE, PHY), the kernel already
   repeats. Hence: the BMU in the stock firmware is revived BEFORE the cable is connected, by something from the early boot.
3. **The pins 0x04281000-0x14 are not USB**: the API 0x101d91da (the address table 0x1062b070, the defaults 0x1062b098), 8
   calls; USB touches only idx7 = 0x0428101C←0x11 (the kernel repeats it). Replicating the pins is hygiene, not a fix.
4. **The Z50 = the "Sony-style" integration of f_usb30dr** (the PHY tuning inside the DWC3 window: 0x2AA20000/0x2AA31080, as with the Sony
   CXD90045), and at Sony this lives on a single clock, **USB30DRD_ACLK = CLKRST3 IPCLKEN1 bit 14** + IPRESET2 bits 9
   (the link ARESETN)/10 (the PHY). The twin precedent to our symptom is **the Qualcomm usb30_master_clk**: "MMIO alive, DMA/BMU
   dead" = a separate AXI clock of the master is disabled. At Sony/m10v/GP2 there is NO NIC/QoS code for USB at all (their
   interconnect works on the reset defaults).
5. **A new lead from HWBOOT-4**: a table of 32+ words **0x28400432, 0x28500432, … 0x2A300432** (a stride of 0x01000000,
   two copies @0x10014A10 and 0x10030A10 — the A/B banks of the ROM) + the address checks 0x28C00000/0x28C1D040/0x28E1D07D
   @0x1000EDA8-B0 + the literal 0x28800000 @0x10011654. This is a TREGION-like pattern (in the stubby m8m: MXIC = per-port
   DRAM filters TSTAD/TSIZE + the trigger TSMTRG). **If the Z50 has a per-port DRAM filter for the USB-BMU and it is not
   configured under SAPP — the DDR accesses of the BMU are silently discarded** (the sign: write-only, invisible in the snapshots).
6. **The r44 plan** — see §4: a matrix of 7 cheap probes (RAM_PD bit by bit with an inversion hypothesis, the 0x28/0x3C bits from
   the kernel, the ACLK gates 0x04281280/0x2B100000+0x280, the GDB port, reads of 0x2B100000+0x40/+0x280, the HWBOOT table,
   a GEVNTADR write test in the stock firmware without a cable via NKA).

## 1. What is DISMISSED (a revision of doc 42 §4)

| Lead | Verdict | Evidence |
|---|---|---|
| The NIC-400 table 0x103314b8 | **dead code, the stock firmware does not apply it** | the BL/dword/movw-movt scans 0 references; the config of 0x154 B does not exist; the Unicorn emulation: exactly 45 writes, the values — from the missing structure; 0 references in the container |
| The FN_MOD/QoS GPV as a "forbidder" | **cannot, by the specification** | the TRM DDI0475C: fn_mod/fn_mod_bm_iss/fn_mod2/wr_tidemark — RW, reset 0, absence = "the issuing is not limited"; traffic cannot be forbidden by a default |
| The pins 0x04281000-0x14 | **not USB** | the writers via the API 0x101d91da have been traced (8 sites); USB = only 0x0428101C←0x11 |
| The IPL/HWBOOT prepares the interconnect | **no** | HWPROBE-4: 0x28000000-0x2800001C = 0 at the IPL moment; the EXIU is already 0x1F/0x3C |
| "Linux writes GEVNTADR at the wrong moment" | **dismissed (r43)** | 20 overwrites with the line live — 0 is read |

## 2. The new instrumental baggage (from this series)

- **The Socionext GPV driver locally**: `sources/m10v_ca7_rtos/.../MILB_API/include/dd_gpv.h` +
  `Project/DeviceDriver/Exs/src/dd_gpv.c` + `ct_dd_gpv.c`: the m10v GPV = 0x19000000; **M_Usb3_r_ib = +0x3000**;
  the offsets FMIB +0x8 / FM2 +0x24 / FML +0x2C / FM +0x108 / WT +0x40 / AC +0x44; the REMAP bit 4 = USB3 (m10v;
  on the Z50 the "gates" bit 3 = USB). The Z50 GPV base = **0x28000000**, the layout = m10v: 0x28003000 = the Z50 analogue of
  M_Usb3_r_ib; 0x28042000-0x28047000 = ASIB (the master ports); 0x280C2000-C5000 = IB.
- **The NIC-400 TRM**: DDI0475C (developer.arm.com, HTML); **the Juno SoC TRM DDI0515A — a 386-page PDF saved locally**
  `tmp/nic400/juno_trm.pdf` (§3.13 the NIC-400 registers, §2.10-11 security): the block types ASIB (the master entry)/AMIB
  (the exit to a slave)/IB; the offsets of the Z50 table decoded per the TRM: +0x28 ⇒ an AHB master, +0x44 ⇒ an AHB bridge to a slave,
  +0x108 = an issuing-override (b0=read/b1=write, the revisions disagree — to be established empirically), securityN @page 0
  (a packed registry "bit→master", 0=Secure/1=NS, WO, "Secure access only").
- **The Sony ZV-E10 GPL — the complete reference sequence** (the same IP): `sources/sony-zve10-gpl-2.02/src/
  linux-kernel/drivers/usb/f_usb/usb_otg.c:304-328`: REF_SSP_EN → IPRESET2 b9 (the link ARESETN) → **IPCLKEN1 b14
  (USB30DRD_ACLK, 0xF2900034 SET)** → TXVREFTUNE 400 mV (PCNTL1 +0x20000) → IPRESET2 b10 (the PHY) + 1 ms →
  GUSB3PIPECTL=0x11080002 → ADPADDR=0x1026/ADPDATA=1 (the port RX_SCOPE_LFPS_EN) → the SUSPHY parking. The bare-metal
  confirmation (it enumerates on the PC): `sources/cokeenet_zve10-qemu/fastboot/stage1/src/usb_phy.c`.
- **A comparative table of 4 vendors** (f_usb30dr): Sony — IPCLKEN1 b14/IPRESET2 9-10; mlb01 (the GR III) —
  USB3_CKCTL (EXSTOP+0x280) **ACLKEN b0**, RCTL 0x101, RAM_PD&=~0x80; GoPro m10v — bus_early=dummy (the karine branch:
  aclk_usb=CLKSTOP15 b26); mainline m10v — no USB3 at all. **None of them has NIC/QoS code** — the interconnect is on the defaults.
- **MXIC decoded** (stubby `configs/config-sc2000*.h`, `src/m8m-init.S`): a Socionext interconnect wrapper with
  **per-port DRAM filters of the regions (a TSTAD start + a TSIZE on SlaveN) + an apply trigger TSMTRG=1**; the registers
  TMIRST/TSMTRG/TREGION; in m8m-init.S the DRAM regions are configured: Slave1 0x40000000/512M, Slave2 0x60000000/1G,
  Slave3 0xA0000000/512M. **If the TREGION for the USB-BMU port is not configured — the DDR accesses are silently discarded**.

## 3. The sweeps of the MXIC range (my offline research, the cqkking method)

`tmp/usb43-2026-11-23/mxic/{sweep_mxic.py, sweep_filtered.txt, mxic_ctx.txt}` — over EG (31 MB) and HWBOOT-4:

- **EG**: Thumb movw/movt pairs in 0x28100000-0x29FFFFFF — **0**; ARM movw/movt — 2 (0x286A282A, 0x292E0CA2 —
  float garbage); the literal pages 0x281-0x288 — data, except the **range checks**: 0x28400000@0x102D02CC with
  an upper bound of **0x2841D002** and 0x28810000@0x102629B8 — this is address validation (a range-check), not a config.
- **HWBOOT-4**: **the region table 0x28400432…0x2A300432** (32+ words, a stride of 0x01000000, a constant offset
  +0x432; the copies @0x10014A10 and 0x10030A10) — the only TREGION-like pattern; the cluster 0x28C00000/
  0x28C1D040/0x28E1D07D @0x1000EDA8-B0 (range checks); the literal 0x28800000 @0x10011654; 0x28A05018/
  0x28B15018 @0x1001246C/70. There are no direct u32 references to the tables inside HWBOOT (ADR-relative addressing).
- Conclusion: EG does not configure the interconnect (except the gates 0x28000000=0xF from 0x103303c2) — in the stock firmware
  the BMU lives on the ROM/boot defaults, as with all the vendors. The HWBOOT region table is the main unanalyzed artifact: its
  purpose (and where the regions 0x284-0x2A3 point) to be checked with a stock dump (§4-E).

## 4. The r44 plan (a matrix of probes, each = a cheap step with a log entry)

The safety rules — doc 42 §6 (do not touch DWC3 from the bootloader; RAM_PD not as one word and not from the bootloader;
do not touch GCTL.CORESOFTRESET; Z50_USB_STEP with msleep(700) before a dangerous step).

**A. The RAM_PD bits one by one FROM THE KERNEL with the stock clocks** (the "not USB" ownership is an inference from the code, not a check):
the 0x04281058 bits **19, 22, 23, 24, 30** one by one (the r41 style); the 0x0428105C bit 0. The criterion: GEVNTADR holds.
**B. The RAM_PD inversion hypothesis**: the stock firmware holds 0x04281044=0xB03DB08A (bit7=1) and 0x04281048=0x80 with a LIVE USB
⇒ check "1=enabled": from the kernel **[0x04281048] |= 0x80** (and/or 0x04281044 bit7) with the stock clocks →
the RAM test 0x2AA10040←0x5A5AA5A5 + GEVNTADR + GDBGBMU 0xC16C (0→0x20300000).
**C. The 0x28 bits 6/7** (stock 0x31004110, Linux 0x310041D0) with the stock clocks; **the 0x3C bits 1/4/6** (stock
0x0F0F0052) from the kernel (not from the bootloader — there they killed the SD).
**D. The ACLK/CKCTL gates by the vendor analogy**: (1) if the page 0x04281000 is an EXSTOP analogue — the USB3 sub-block
**0x04281280 (CKCTL, ACLKEN b0)**: read it; if 0/does not hold — write 1 → a RAM test; the same for
0x04281208 (ANPD) if needed; (2) **0x2B100000+0x40** (a RAM_PD analogue per the EXSTOP layout — NEVER
dumped) and **0x2B100000+0x280/+0x284** (the second EXSTOP-analogue candidate) — read in the stock firmware, compare,
write from the kernel; (3) break down the EG writes into 0x2B100000+4/+8/+C (0x10330770/86/94) per the trace — these are bus
resets (the RCTL family).
**E. Cheap reads by the stock firmware via an NKA application** (the template [`линукс/sapp/session-2026-11-22/usbclk.c`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/sapp/session-2026-11-22/usbclk.c)):
0x2B001000+0x8/0xC/0x10/0x14/0x114; 0x2A100000+0x200/0x208/0x20C; 0x04281018/0x04281024 (they did not get into
the snapshots); **the HWBOOT table 0x28400432/0x28500432/…/0x28800432 (the first 5-8 words of both copies)** — if they read:
the stock values will give the region map; if they hang the bus/0 — that is an answer too.
**F. A write test in the stock firmware without a cable**: an NKA application writes GEVNTADR=a marker and reads it back (the stock firmware without a cable).
If the stock firmware WITHOUT a cable also does not hold — the BMU is switched on by something at the USB bring-up that we have not seen (but USBTRACE
says "the garbage is already at hook 6" — then the test will distinguish power from clock). If it holds — our SAPP boot does not do
some early step of the EG boot.
**G. The GDB port (diagnostics)**: GDBGLSPMUX 0xC170 ← indices 0..15, read GDBGLSP 0xC174: the words change with the
index ⇒ RAM1/RAM2 are readable (the bridge is closed, not the RAM dead); a constant ⇒ the RAM path is dead. The control: GDBGBMU.
**H. The Windows side (in parallel, without the camera)**: USBPcap + Wireshark (`usb.transfer_type==0x02`): a series of
URB_CONTROL SUBMIT without COMPLETE = "no EP0 answer" (our case per the logs); USBTreeView: the node 0x0000/0x0000
"Device failed enumeration" = no answer; disable USB selective suspend. U3 after ~11 s — the Windows norm
(a 5 s timeout for GET_DESCRIPTOR per USB 2.0 §9.2.6.3), not the cause.

## 5. How the methods of others were applied to our task (a factual report)

| Method (doc 37) | From where | Where applied here | Result |
|---|---|---|---|
| Unicorn-recording emulation of config code | Findefor `analyze_ex_peripherals.py` | `nic_apply` (0x103314b4) — a run with a marker config | exactly 45 writes proven; the address←offset layout; the config is absent in the image ⇒ dead code |
| A movw/movt pair scan (the mask 0x0FFF0FFF) | cqkking `rtos_analyzer.py` | the entire range 0x281-0x29 in EG and HWBOOT | EG: 0 pairs; ARM: 2 float garbage; ⇒ there is no MXIC config in EG |
| A literal-sweep + a range-check recognition | our boot_scan + a capstone | 0x28400000/0x28810000 in EG | this is address validation, not a config |
| The Rosetta stone of the vendor headers | m10v_ca7_rtos MILB_API (dd_gpv.h/_jmlexs.h) | the semantics of the Z50 GPV offsets; the EXSTOP USB3 sub-block (CKCTL ACLKEN b0 @+0x280) | the GPV = 0x28000000; 0x28003000 = the Z50 M_Usb3_r_ib |
| A comparative table of the vendors of one IP | Sony ZVE10 GPL + mlb01 + GP2 + mainline | where each has the ACLK/resets/power | the Z50 = the Sony style; all have the interconnect on the defaults; the ACLK candidates are listed |
| A TRM map (NIC-400/Juno) | developer.arm.com + the Juno PDF (locally) | the decoding of the EG table offsets; the verdict "a default does not forbid" | the NIC hypothesis is closed with grounds |
| The TREGION/TSMTRG pattern from a bootloader | stubby m8m-init.S | a search for "start address + size + trigger" in EG/HWBOOT | EG — none; **HWBOOT — the table 0x28400432…0x2A300432** |
| The precedent "MMIO alive, DMA dead" | the Qualcomm usb30_master_clk (msm/chromiumos) | the interpretation of the symptom | dead = a separate AXI clock of the master (the ACLK domain), not the bus |
| USBPcap/USBView diagnostics | the web | to distinguish "no EP0 answer" from "garbage" | the checklist §4-H |

## 6. The probabilistic assessment of the r44 candidates

| # | Candidate | Chance | Why |
|---|---|---|---|
| 1 | The ACLK/CKCTL gate (D: 0x04281280 / 0x2B100000+0x280/+0x40) | **high** | an exact match with the Qualcomm precedent and the Sony IPCLKEN1 b14; never written under SAPP; the write-only semantics explain the blind spot |
| 2 | The RAM_PD bits one by one + inversion (A/B) | medium | "not USB per the code" — an inference, not a check; the inversion explains "the stock holds 1 with a live USB" |
| 3 | 0x28 b6/7 + 0x3C b1/4/6 from the kernel (C) | medium | the stock differences of the readable words; not tried from the kernel |
| 4 | The HWBOOT region table (E) | medium-low | a per-port DRAM filter would explain the "silence"; but the ROM origin means "both the stock and SAPP see the same" — the fix would be in the ACTIVATION, not in the values |
| 5 | The GDB test (G) | not a fix, but it will distinguish "the RAM is dead" vs "the bridge is closed" — it changes the direction of the search | — |

## 7. Gaps

1. The purpose of the HWBOOT table 0x28400432…0x2A300432 (regions of what?) — an analysis of the ROM consumer code (ADR-relative,
   without u32 references) + a stock dump of the values.
2. The exact semantics of the "gate" word 0x28000000 (a securityN packing vs a plain gate) and of the other security words
   +0x8..+0x1C — per the Juno security5 this is a packed registry "bit→master"; to verify the bit map against the EG callbacks.
3. Who and when in the EG boot switches on the BMU domain (USBTRACE records "already alive" at hook 6, but the switch has not been found) —
   candidates: the clock-init words 0x10053884/0x10053074 (r32/r36/r40 replicated the values, but perhaps not all the words
   of the write-only family 0x04281038-4C accept values only via the SET/CLR aliases +0x100/+0x200!).
4. A GitHub code search for "f_usb30dr" was not performed verbatim (a login is needed) — the probability of a find is low.
5. The discrepancy of the fn_mod_bm_iss bits between the TRM revisions (the read/write order) — to be established empirically.

## 8. Sources

Locally: docs 41/42 (the handoff), 36, 37, 40 (the Sony repo); `sources/sony-zve10-gpl-2.02/` (usb_otg.c, platform.h,
udif/platform.c); `sources/cokeenet_zve10-qemu/fastboot/stage1/src/usb_phy.c`; `sources/m10v_ca7_rtos/`
(dd_gpv.h/c, ct_dd_gpv.c, _jmlexs.h, _chiptop.h); `sources/m10v_mono/linux-bsp/` (dwc3-sn.c, reset-exstop.c,
sc2000.dtsi); `sources/stubby-1.60.1/` (m8m-clk-io.c, m8m-init.S, config-sc2000*.h); `sources/hypoxic_GP2-linux-4.19.124/`;
`линукс/usbtrace/{reference/EG1630WI.BIN, tools/*}`; `линукс/usbtrace/camera-runs/run1-*/run2-usbtrace3-*`;
`линукс/out/camera-runs/{run43-20261123-003209, usbclk*, usbclk3*}`; `evidence/camera/{HWBOOT-4, HWPROBE-4}`;
`emulator/firmware/extracted/{eg1630_026000.bi, Z_50_0260.decrypted}`; `tmp/nic400/juno_trm.pdf`;
my sweeps `tmp/usb43-2026-11-23/mxic/`; assistant artifacts `tmp/usb43-2026-11-23/{nic400,zve10}`.
Web: DDI0475C (developer.arm.com/documentation/ddi0475/c — the register block types); the Juno DDI0515A PDF
(community.arm.com); the Qualcomm dwc3-msm usb30_master_clk (android.googlesource.com/kernel/msm);
the chromiumos dwc3-qcom binding; dwc3 gadget.c/mainline; Microsoft Learn "Device Descriptor Request Failed";
USBPcap (github.com/desowin/usbpcap, the issues #42/#63); Hackaday GR III + gr3x-fw-hack (CONFIG_USB_GADGET_SN_LAP);
Sony Source Code Distribution (sony.com/electronics/source-code); AMD PG347 AXI-DECERR; exynos9810/9820 itmon
(the "USB30DRD" string — a different SoC).
