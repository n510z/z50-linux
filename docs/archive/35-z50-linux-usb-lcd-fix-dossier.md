# 35. Linux on the Z50 via SAPP: why USB "code 43", the LCD, VFP/NEON, the buttons — a dossier and a fix specification

[Русская версия](35-z50-linux-usb-lcd-fix-dossier.ru.md)

> Archival document. Original: [`Z:\proshivka\mv10\docs\35-Z50-LINUX-USB-LCD-FIX-DOSSIER-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/35-Z50-LINUX-USB-LCD-FIX-DOSSIER-RU.md), 2026-11-22.

Date: 2026-11-22. Prepared for the task "study all the documentation (T-Kernel, the chips, emulator/firewere, the GitHubs), understand the USB code 43 and how to bring USB/screen/buttons/VFP to life in Linux on the Z50; write a fix specification".
Method: 7 parallel assistants (EG reverse engineering, DWC3 dumps ×2, the LCD, the vendor clock map, VFP/buttons, the user's web+GitHub links). The assistants' working scripts/dumps: `tmp/usb43-fix-2026-11-21/{eg-re,dwc3,clkmap,lcd,input-power,links}`.
Report on the user's downloaded repositories: `sources/GITHUB-M10V-ARMV7-2026-11-22-RU.md`.
Tags: [STATIC] statics/disassembly, [CAM] camera/dumps, [EXT] external source, [HYP] hypothesis, **[NEW]** — obtained in this run.

## 0. Summary (the 5 main conclusions)

1. **Code 43 = the USB SRAM-domain power being switched off (RAM_PD), not an "unknown register"** [NEW, strong].
   The system itself has been found: **RAM_PD — the registers 0x04281058/0x0428105C** (bit=1 → the SRAM domain is DE-ENERGIZED; clearing the bit = enabling it). Under SAPP: `0x04281058=0x61C80040`, `0x0428105C=0x00000001`. **In stock both = 0** (EG enables
   all domains at start). The dead DWC3 slice (GEVNTADR/DEPCMDPAR/the internal SRAM 0x2AA10000 do not hold writes) — exactly the manifestation
   of a de-energized domain. The r25 fix: write 0 into both (or bit by bit) BEFORE the dwc3 probe + a pause + a RAM test.
2. **The Z50 clock/power system has been uncovered [NEW]**: the CLKSTOP gates `[0x04280078+(desc>>5)*4]`, bit `desc&0x1F`
   (a 1-bit protocol on the Z50, UNLIKE the 2-bit fields 2=run/3=stop of the GR III [EXT]; bit=1 → the clock is STOPPED; under SAPP all
   bits are 0 — the clocks run, CLKSTOP is NOT the cause). The EG RAM_PD helper 0x101D95D2 (ON=0x101D9616 — SET bit = power OFF;
   OFF=0x101D961C — CLEAR = ON; the polarity in the old notes was mixed up — established by disassembling the TG code).
   The EG domain dispatcher takes its table from RAM 0xC1806C84 (built at runtime) — the static descriptor of the USB bit has not
   been extracted (gap No. 1), but the candidates are known and brute-forcing is cheap.
3. **"The kernel is built without an FPU" — REFUTED [NEW]**: in all builds r1–r24 `CONFIG_VFP/VFPv3/NEON=y`
   (kernel.config r24 + System.map with do_vfp + a unicorn run of the zImage prints `VFP support v0.3: implementor 41
   architecture 2 part 30`). The userland is currently Go soft-float — VFP is not engaged, nothing breaks.
   All that remains is to check it on hardware (`/proc/cpuinfo` Features), and when moving to Debian armmp gnueabihf the VFP
   is already ready. `KERNEL_MODE_NEON` is deliberately off — the decision is postponed.
4. **LCD: the map has been taken, the enabling lacks three small things [NEW]**: the r15 probe already writes 397 stock registers
   (the `z50_lcd_regs` table in z50-stages.c:1222-1617), the writes STICK — but the main enables
   `0x2014D100=1`, `0x2014E000=1` have not been returned (the probe zeroed them at "reset"), the unit-enable +0x110 and the UI descriptor
   have not been filled in (0x20146200=0x30006 format, 0x20146440 address, 0x201464C0 alpha, 0x20146500/540 strides), and the panel
   power order GPIO port2 b13→b14, port4 b10 has not been applied. There is NO LCD clock switch in the numbered pages 0x0420-0428
   (the stock/SAPP diff is identical) — the LCD domain is powered by the EG resource system (candidate FUN_10117b5a —
   not decompiled, gap No. 2).
5. **The full vendor Linux-4.4.15 SC2000/MLB01 kernel pack has been downloaded** (from the local full .git repo m10v_mono →
   `sources/m10v_mono/linux-bsp/`, 18 MB): it contains `dwc3-sn.c`, `reset-exstop.c`, `clk-m8m.c`, `pm_domains.c`,
   `sc2000.dtsi`+`sc2000-clk.h` (the COMPLETE map of the CLKSTOP fields), the milbeaut defconfigs — the best public reference
   of the family [NEW]. Plus a QEMU model of the DWC3 v2.90a from Sony (bionz-x-research, the same GSNPSID 0x5533290A).

## 1. Context: what works / what does not (updated)

| Subsystem | State | Note |
|---|---|---|
| SAPP boot → Linux 6.1, SMP, 1007 MiB, SD, init/GUI, KERNLOG | ✅ | r23/r24; the build takes ~30 min (Alpine VM) |
| **VFP/NEON** | ✅ **enabled** (previously "❓") | the verdict in §6; the userland is still soft-float |
| USB DWC3 device | ⚠️ partially | the link/UTMI are alive; the event DMA+commands are dead → code 43 (§2-4) |
| LCD 720×480 | ⚠️ partially | the registers hold, scan-out not started — 3 small things (§5) |
| Buttons/dials/battery/shutdown | ❌ not started | the protocol captured completely, the design ready (§7) |
| Touch | ❌ not started | the attribution of 0x04251000 in question (§8) |
| Sound/BT/RTC/ISP | ❌ | priorities in §8 |

## 2. Why "code 43": the evidence chain

### 2.1 What exactly is dead under SAPP [CAM]

The stock S70L dumps ([`линукс/out/debug-s70l/`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/debug-s70l): usb-dump2/3, pg-dump6) vs the r17-23 KERNLOG (the wtests of r19/r20/r22):

| Group | Stock | SAPP | Conclusion |
|---|---|---|---|
| GEVNTADRLO/HI (0x2AA0C400/404, 0xC410..C430) | **0xC95C8C00 = DDR**, read back | does not hold (200 kernel retries) | the event DMA is dead |
| DEPCMDPAR2/1/0 EP0-4 (0xC800+ep*0x10) | PAR1=0xC95C7420..8460 (TRB rings in DDR), DEPCMD=0x106..0x40106 | zeros, the write does not hold | the command interface is dead |
| Window 0x2AA10000-0x2AA1FFFF | live data; the first 0x40 B are **identical on every 4 KB page** → the internal SRAM of the IP with aliasing (FIFO data), NOT a register store | zeros, the write does not hold | the internal SRAM is dead |
| GCTL (0xC110) | 0x2EE02004 (PRTCAP=DEVICE) | 0x2EE12004 (**PRTCAP=OTG**, the bit12 write did not survive) | see H2 |
| GTXTHRCFG (0xC108) | — | does not hold | the same slice |
| DCTL/DEVTEN/DALEPENA/DCFG/DSTS | alive | alive; DSTS counts frames | the link/UTMI are alive |
| GSNPSID/GUSB2PHYCFG/GPIPECTL/GSBUSCFG/FIFOSIZ/GHWPARAMS/glue 0x2AA20000/PHY 0x2AA31000 | — | **match stock** | already written correctly — "writing stock into glue/PHY" is not enough |

**Symptom mechanics**: the PC sees the connection (the line works), but nobody answers the SETUP: the DEPCMD at 0xC80C
"completes successfully", because reading a dead register returns 0 (CMDACT cleared) — the driver sees no
timeouts, so the KERNLOG is clean. Without GEVNTADR the kernel receives no events; without DEPCMDPAR EP0 does not answer.

### 2.2 What is NOT the cause (excluded with evidence)

- GCTL.RAMCLKSEL (bits 7:6) = 0 (BUS) in both states; in 4.19/6.1 RAMCLKSEL after the USB reset is not
  deliberately reprogrammed (`gadget.c:2732-2739`, "always use the reset value") — no need to change it.
- CLKSTOP: under SAPP all bits are 0 ("the clocks run"), and stock even STOPS some of the clocks (0x04280078-0x90 live words).
- glue 0x2AA20000 (CKCTL 0x403 / RCTL 0x1C1C7F05 / RCV_SNS 0x10) and PHY 0x2AA31000(+80/84=0x1026/1) — already equal
  to stock without our writes.
- Resets 0x2B100000 (+0=0x101, +8=1) — match.
- "Moving the event buffer into DDR" — NOT needed: the stock GEVNTADR is in DDR anyway (0xC95C8C00), Linux does the same.
- In EG there is NOT A SINGLE reference to 0x2AA1xxxx — the window comes alive only from the domain power, a direct write does not enable it.

## 3. The Z50 clock/power system (a consolidated map) [STATIC]

| Mechanism | EG code | Format | Facts |
|---|---|---|---|
| **RAM_PD (SRAM domain power)** | helper 0x101D95D2, wrappers 0x101D9616(SET)/0x101D961C(CLEAR) | bank: `(desc>>16&0xF)==0 → 0x04281058`, otherwise `0x0428105C`; bit = `1<<(desc&0xFF)`; **SET bit = power OFF, CLEAR = ON** | stock: both regs = 0; SAPP: 0x61C80040 / 0x1. The TG code proves it: CLEAR(0x1E)=bit30 → pause → memcpy of 16 KB of microcode into SRAM 0x04294000 |
| **CLKSTOP (clock gates)** | helper 0x1020681A (50+ callers) | reg `[0x04280078+(desc>>5&7)*4]`, bit `desc&0x1F`; SET=STOP, CLEAR=RUNS; a 1-bit protocol (≠ the GR III 2-bit "2=run/3=stop") | stock 0x0428007C=0xB1C1F8, +80=0xF0C1C0, +84=0x11F7FFC3, +88=0xEE; under SAPP all 0 |
| **Domain power/clock (sequencer)** | 0x101D9444 (OFF)/0x101D94F8 (ON): statuses 0x04281028 bits 6-7/10-11/12-13, 0x0428102C bits 0-1/4-6, 0x04281048 bits 20/24 + `tk_dly_tsk(1)` | — | a domain = a RAM_PD bit + a CLKSTOP bit + a delay |
| **The early EG path** | reset 0x1002BC88 → prologue 0x1002BD9C ([0x04264000]=0x21, [0x04264020]=0x153B0803) → 0x1002D700 (clock quenching 0x04281028/2C) → DDR-init 0x10020394 → DDR windows → **0x1002C300: [0x04281020]=0x90000** → 0x1002C228 (block 0x20070000) → kernel start 0x10248C44 | — | the resume loader repeats everything EXCEPT the [0x04281020]=0x90000 step (the replay breaks off at be40) |
| **The EG domain dispatcher** | 0x10370aa0 → SEQ_ON(_,2); the table **in RAM 0xC1806C84+id*16** | — | cannot be extracted statically — gap No. 1; but the desc table has been assembled from the callers |

**The desc→domain table (per the EG callers, `clkmap/callers2.txt`)**: RAM_PD 0x04281058: bits 0,1,2 (app-a),
**6** (generic service, it additionally sets [0x04280020] bit0 + a delay), **19** (kernel-a, at the EG start), 22,23 (app-b),
24,26,28,30 (TG). 0x0428105C: bit0 (app-c), bit23 (kernel-b). CLKSTOP: TG=desc 0x8A → [0x04280088] bit10.
**The USB descriptor has not been found statically** (FUN_1033175e USB power-up and FUN_103697ca do NOT call RAM_PD/CLKSTOP
directly — they go through the dispatcher). Candidates for the USB bit: {6, 19, 22, 23, 24, 29, 30} and 5C:bit0.

**The relatives (vendor kernels)** [EXT]: GR III/SC2000a: CLKSTOP(n)=0x1D021000+0x54+(n-1)*4, 2-bit fields
(2=run, 3=stop), the full map in `sc2000-clk.h` (bHIFCK=CLKSTOP3 b10 = USB HIF, bLCDCK=CLKSTOP3 b8,
bDISPAP/AH/AX=b14/16/18); EXS RAM_PD=0x1B110040: **bit7=USB30/DWC3 SRAM**, bit6=USB2, bit0/1=SD0/SD1, bit2=NF,
bit5=NETSEC, bit10=eMMC; USB3 glue 0x1B110280 (CKCTL/RCTL/RCV_SNS/FSEL/RFC_CTL/HO_IF/JT_ADJ/IDVBUSCTL);
`dwc3-sn.c` PM-resume: "RAM PowerDown release" bit7 + udelay(1). The Z50 — the same architecture with different bases.
The vendor Linux-4.4.15 pack is now LOCAL: `sources/m10v_mono/linux-bsp/` (dwc3-sn.c, reset-exstop.c,
clk-m8m.c, pm_domains.c, sc2000.dtsi, sc2000-clk.h, the milbeaut defconfigs).

## 4. The USB FIX — the r25 recipe (the order and the criteria)

In `z50_usb_bringup` (z50-stages.c:945) AFTER the release of the 0x2B100000 resets and BEFORE `of_platform_populate` (line ~1064):

```
A. [0x04264020] = 0x153B0803        // return the stock bits 16,17,20,21 (our stages spoil them → 0x15080803)  [H3]
B. [0x04281020] = 0x90000           // the early EG write (0x1002C300) that the loader skipped
C. [0x04281058] = 0x00000000        // power of ALL the SRAM domains (stock = 0)                              [H1]
   [0x0428105C] = 0x00000000
   udelay(10..1000)                 // the H3 pause: TG does clear→delay→access; GR III udelay(1)
D. g=[0x2AA0C110]; [0x2AA0C110]=(g&~0x3000)|0x2000   // PRTCAPDIR=DEVICE (stock 0x2EE02004)             [H2]
E. DCTL.CSFTRST: [0x2AA0C704] |= 1<<30, poll for the self-clear (+ the rest of the EG-USB3 replay — see item F)
F. Full EG-USB3 replay: tmp/usb43-fix-2026-11-21/dwc3/eg-usb3-replay-r25.md
   (GRXTHRCFG&=0xCFF81FFF; GEVNTADR/SIZ(0x400)/COUNT; GCTL=(v&0x63DC7)|0x2EE00000; GUCTL1=0x00040002;
    DCFG=(v&0xFFFFFFF8)&0x1BFF007; GUSB2PHYCFG SUSPHY/ENBLSLPM=0; DEVTEN=0x25F; DGCMD 0x0A; DEPSTARTCFG;
    SETEPCONFIG EP0/EP1; ENDTRANSFER EP0/EP1) — do not replay the gadget part (the kernel does it itself)
G. Diagnostics in the KERNLOG after each step:
   write 0x5A5AA5A5 into 0x2AA10040 → read (is the RAM alive/dead);
   write 0xA0001000 into 0x2AA0C400 → read (does GEVNTADR hold?);
   dump of the undumped windows: 0x2AA31100-108 (stock 0x1000/0xAA/0x40), 0x2AA32000+108/10C (stock 0x05B0CE42/0x0007C040),
   0x2B100040-0xFF (NOBODY has dumped it! the GR III has EXS RAM_PD bit7=USB30 there — read it and, if 1, clear it),
   0x04266000 (+0=3,+8=0x7AB6F17F,+C=1), 0x04268000 (+0=1)
```

**The soft variant of C** (insurance against enabling someone else's domains): bit by bit per run, starting with bit6 (0x40), then
bit19 (0x80000), bit22, bit23, bit24, bit29, bit30, 5C:bit0 — one bit per run + a RAM test.

**Success criteria**: (1) 0x2AA10040 holds 0x5A5AA5A5; (2) GEVNTADR holds 0xA0001000 (the "GEVNTADR reads
0x0:0x0" disappears from the KERNLOG); (3) GEVNTCOUNT>0 with the PC connected; (4) the PC handles GET_DESCRIPTOR — g_serial
enumerates (VID 0525, PID A4A7); (5) z50_console.py gives a shell.

**The bisection order**: A → C(all bits) → test; if alive — narrow it down bit by bit; then D/E/F for the cleanliness of the protocol.

## 5. The LCD FIX — the recipe (map + bringup)

Controller: block 0x20140000, 8 units ×0x1000; unit-4 = video 0x20144200 (format NV12 0x300004 / 0x300000 NV16),
+0x204 size (0x019402D0=720×404 the video mode; the UI reference 720×480), +0x210/14/18 Y addresses (stock 0xF1FE2C00),
+0x220/24/28 UV (0xF2110000), +0x240/250 stride 768. Unit-6 = the UI layer: 0x20146200=0x00030006 (the format,
the QEMU hypothesis "YYUV422A", 4 B per pixel pair), +0x204=0x01E002D0 (720×480), +0x440 the color plane,
+0x4C0 the alpha plane (720×480 B, 0xFF=opaque), +0x500=1440/+0x540=720 strides, +0x5C0|=1 enable.
Panel link: page 0x2014C000 ("*031"), +0xA0=enable, +0xAC=status (poll it). The main enables: **0x2014D100=1,
0x2014E000=1** (written by FUN_10266928). Unit-enable +0x110 of units 1,4,5,6. Gamma: 0x20145900/5A00 (33 points,
0x00080008 packing) and the 0x24042000 series. Frame: IRQ132/133, status-bit16 @0x20145214; subsystem 0x2016
(DISP_SUB_STATUS 0x20160414, the command to the channel DISP_CMD1 0x2017F810 — hw_map.h:73-81: "do not touch outside the whitelist").
QEMU model of the registers: `emulator/emulator/qemu/nikon-z50-display.c:3379-3530`.

**r15 already does** (z50-stages.c:1634-1719): framebuffer strips @0xDFC00000 (+alpha +0x100000, Y/UV +0x200000/
+0x280000), the unit resets, 397 stock registers, GPIO. **The distances hold** (0x20145300=0x11 reads back),
but: 0x2014C0AC=0 (no frame), the UI descriptors read 0, 0x2014C000=0.

**What is missing (in the EG order)**:
1. Panel power in the correct order: FUN_102666ae = port2 b13 SET → (pause) → port2 b14 → port4 b10
   (+ the 4th pin from the config); r15 does it in the reverse order and touches b13 twice. GPIO encoding 0xPppe
   (the port in bits 16-19, the pin), writes via 0x04281000+0x140/+0x240/+0x248.
2. Return 0x2014D100=1 and 0x2014E000=1 AFTER the config (r15 zeroed them and did not return them) + unit-enable 0x20144110/
   45110/46110/47110=1.
3. The full UI descriptor: 0x20146200=0x30006 (also try 0x30016), 0x20146204=0x01E002D0, 0x20146440=0xDFC00000,
   0x201464C0=0xDFD00000 (alpha 0xFF), 0x20146500=1440, 0x20146540=720, 0x201465C0|=1, 0x20145210/220/224.
4. Panel link: 0x2014C0A0=1, poll 0x2014C0AC / bit16 @0x20145214.
5. There is NO LCD block clock in 0x0420-0428 (the diff is identical) — the LCD domain is enabled by the EG resource system
   (FUN_10528BFE → resource_get(0x149/0x14D/…) → 0x101AF0D4: `[reg]|=1<<(bit+16)`); candidate FUN_10117b5a
   (resource 0x156, 0x40001) — the body has not been decompiled (gap No. 2). If items 1-4 do not bring 0x2014C000 to life —
   reverse FUN_10117b5a/0x10117afe (in firewere the file is not in auto — import it from the Hydra).

**Criterion**: 0x2014C0AC≠0 or a flutter of bit16 @0x20145214 → a picture on the panel. Intermediately: 0x20146200
reads back = 0x30006 (currently it resets to 0). For a Linux UI: a simple-framebuffer does not fit onto this controller
(the YUV422A+alpha format) — a minimal fbdev `video/fbdev/nikon-z50-osd.c` (an RGB→UI-plane+alpha conversion),
the idea is already in doc 23:91; try the scan format 0x30016 as an RGB565 variant.

## 6. VFP/NEON — the verdict and the remaining steps

- The fact: `kernel.config` of all releases r1-r24 (sapp1+sapp2): `CONFIG_VFP=y CONFIG_VFPv3=y CONFIG_NEON=y
  CONFIG_AEABI=y`, `# CONFIG_KERNEL_MODE_NEON is not set`. System.map r24 contains do_vfp/vfp_support_entry/;
  a unicorn run of the r24 zImage prints `VFP support v0.3: implementor 41 architecture 2 part 30 variant 7 rev 5`
  (= Cortex-A7, VFPv4+NEON). Our `z50_vfp_unlock` (z50-stages.c:492-548) writes NSACR/CPACR on the boot-CPU and
  the secondary ("cp10/cp11 stay off" in the log — an artifact of the Unicorn emulation, not of the hardware).
- The colleague's "kernel without an FPU" — probably from (a) the unicorn line, (b) GOARM=7,softfloat in the Go initialization,
  (c) KERNEL_MODE_NEON off. A hardware VFP run has not been done yet (hardware_validation: pending).
- The remaining steps: (1) on the camera: `dmesg|grep "VFP support"`, `/proc/cpuinfo` Features (vfpv3 vfpv4 neon
  neon-vfpv4), the log line "cp10/cp11 on" instead of "stay off"; (2) a run of a hard-float binary (busybox gnueabihf) —
  no SIGILL; (3) build-kernel.sh: an insurance `scripts/config -e VFP -e VFPv3 -e NEON -e AEABI`;
  (4) `CONFIG_KERNEL_MODE_NEON=y` — only if in-kernel NEON is needed (crypto/memcpy) — postpone;
  (5) the current userland (Go soft-float, EABI5 without a hard-float tag, verified with readelf) is compatible — nothing breaks.

## 7. Buttons/dials/battery/shutdown — the protocol captured, the design ready

### 7.1 The transport

SoC side: synchronous serial channels **0x2C0A0000 (ch0)/0x2C0A0100 (ch1)**, a step of 0x100: +0x00 the TX word 16 bits,
+0x04 RX, +0x14 status (bit2 TX idle, bit4 TX full, bit5 RX empty), +0x28 ack, +0x3C mode, +0x64 start.
EG initialization: `+0x0C=0x2B, +0x10=0xF00, +0x08=2, +0x34=0x990, +0x4C=0x808, +0x64=1`. GPIO shadow:
0x04282014 bit9=tx_ready, bit10=rx_avail; 0x04282018 bit15=tx_ack (the line is idle HIGH). IRQ: SIO_0_RX/TX =
GIC INTID 160/161 (SIO_1=162/163) — verify on the camera. An additional command bridge: 0x04287000 (EG 0x1005392E:
`[+0]=arg<<12; [+0x10]=0xA1; wait for [+4]&1; [+4]=1`) — the hypothesis "command mailbox" (r22 already tried it).
EX MCU side: an SPI-slave DMA of 256 B, the validator "the sum of the bytes [0..FE] is 0xFF-compatible, the length ≤0xF0·[0xFC]".

The 256 B frame: `[0]=channel (1 system, 2 keys, 4 battery/statuses, 0x0D lens, 0x10 settings, background 7/0xA/0x11)`;
`[1]=routing (a push from the MCU=2)`; `[2:4]=len LE16`; `[8..]=body`; `[0xFC]/[0xFD]=page counters`;
`[0xFF]=0xFF-sum(bytes[0..254])`. Transmission in 16-bit words (128 words per frame).

### 7.2 Who initiates

The SoC initiates the handshake cmd 1 (version, body 0x18: [0]=1 [1]=1, +4 the version, +0x10 the model "Z 50") → cmd 8 →
0xA → 0xC; the MCU answers with id 2 ("02.10.00", "Z 50"); **without an answer to cmd 1 the MCU does not continue** (doc 33 §7.4).
After that the MCU sends pushes by itself: ch4 (type 0x13, +200 ms, a period of 1 s), ch0x10 (settings, +500 ms), ch2 (a key frame,
+1300 ms and on presses). There are no ACK frames; reception = a queue of 8 frames (the QEMU model); EG polls the GPIO rx_avail.

### 7.3 The keys (channel 2, body 121 B, "01=pressed")

+0x0F shutter half-press, +0x10 shutter full, +0x11 REC, +0x13 auxiliary dial (int8: ff=right/01=left),
+0x14 main dial (int8 per event), +0x1D exposure comp., +0x1E ISO, +0x24 AE-L/AF-L, +0x2A ▶, +0x2B ◀,
+0x2C ▲, +0x2D ▼, +0x43 Fn1, +0x44 Fn2, +0x4B MENU, +0x4D trash, +0x50 i, +0x52 OK, +0x5F the event flag
(blinks, not a button). The parsed state: 0xC25565E8 (word0: 0x10▼/0x20▲/0x40◀/0x80▶/0x200 idle;
word1: 0x1 OK, 0x8000 MENU). Decoder 0x10245FD6 (the reference frames were captured in doc 21).

**The driver**: a platform "nikon-z50-exmcu": ioremap 0x2C0A0000 + the GPIO shadow; channel init; the cmd 1 handshake
(3-5 retries, without an ACK — listen-only); kthread polling 1-5 ms (or IRQ160+a fallback) → sum validation → parsing;
an in-kernel input_dev (not uinput): +0x0F KEY_CAMERA_FOCUS, +0x10 KEY_CAMERA_SNAPSHOT, +0x11 KEY_RECORD,
the dials → REL_* (invert ff=-1), the arrows KEY_*, MENU KEY_MENU, OK KEY_ENTER, trash KEY_DELETE,
i KEY_INFO, ISO/AE/Fn → KEY_F13-F16. Channel 4 → power_supply (in r24 there is no CONFIG_POWER_SUPPLY — add it).
Criterion: evtest sees MENU/the dials; 10 minutes of background pushes without overflows.

### 7.4 Shutdown/reboot (without removing the battery)

- There is NO direct SoC→MCU "shut down" command in the captured table (all 8 commands are status ones). The proven mechanism:
  **the EX MCU session timeout** — "the SoC goes silent" → PowMg cycles the SoC power → the shutdown/reboot will work by itself.
- `pm_power_off`: send the boot sequence 1→8→0xA→0xC (the session alive), then a clean stop: stopping the cores, a WFI loop —
  the EX MCU will run the countdown (value 0x40 → shutdown; the hard one is 0x80). On the screen a warning "do not remove
  the battery until the LED goes out" (the card LED 0x04282020 bit9 — the indicator "the power is still held").
- `arm_pm_restart`: the same procedure — the EX MCU will do a power-cycle = a cold reset → stock/NOR.
- The experimental branch: the 0x04287000 bridge with a brute-force of arg (2-3 values, retries) — mark it as a hypothesis.
- Dangerous: do not touch the SoC watchdog/reset registers (the PMU has not been reversed).

## 8. Touch and the other subsystems

- **Touch**: the EG top has been captured (the TPIS service: events of 0x3C B: +0x08 a press, +0x09 a gesture 1..8/10, +0x12/+0x14 x,y
  0..719×0..479, +0x24 the time in ms; 2 fingers). The bottom has not been decompiled (gap No. 3). The attribution **0x04251000 = touch
  is in question**: in the docs 0x04250000 = IPCU (the ARM926 addresses), r22 wrote 0x04251000=0x11000000 among the system ones —
  rather a system block next to the CCU. Plan: (1) a static trace of the writers of 0xC1F968A0 and of the TPIS tasks → the port
  of the controller; (2) an FEE2 dump during a touch (I2C_0..3 IRQ182-185, EXT_INT 33-48); (3) Linux: i2c-gpio
  (bitbang via the GPIO encoding) → the chip ID → hid-over-i2c; criterion: x/y events 720×480 in evtest.
- **The priorities of the rest**: (2) SD/rootfs ext4 (SDI 0x2A100000, IRQ 198/199/200), (2) fbdev OSD (§5),
  (3) sound (the tone generator; the PCM stream: messages 0x42040105/109/107, parameters 0xC1D497DC; IRQ 135/136),
  (3-4) Wi-Fi/BT BCM43455 via the ARM926 stack (an IPCU driver, BT CAM_* grp=1; Wdc_BtPowerOn/Off — INDEX.csv),
  (4) RTC (RtcMgCyc in the MCU), (5) ISP/sensor/codecs — stage 3 (doc 23).

## 9. The resources downloaded from the user's links (details: sources/GITHUB-M10V-ARMV7-2026-11-22-RU.md)

| Path | What | Value for the Z50 |
|---|---|---|
| `sources/m10v_mono/linux-bsp/` | **the vendor Linux 4.4.15 SC2000/MLB01** (deployed from the local .git, without downloading) | dwc3-sn.c (glue+RAM_PD bit7), reset-exstop.c, clk-m8m.c, pm_domains.c, sc2000.dtsi + sc2000-clk.h (the full CLKSTOP map), the milbeaut defconfigs — the best reference of the family |
| `sources/killsmm_m10v_multimedia_server/` | the M10V server: IPCU555→RTSP/JPEG/DCF | the map of the Linux↔RTOS junction (our ARM926 stack) |
| `sources/killsmm_m10v_qt_host_controller/` | a Qt host, the camera HTTP API | a sample of the control protocol |
| `sources/bionz-x-research/` | QEMU Sony a6400 | **cxd90045_dwc3.c — a model of the DWC3 v2.90a (the same GSNPSID 0x5533290A)**: the GEVNT ring, DEPCMD, the TRB engine, a virtual host via a socket → a template for the Z50-QEMU + offline tests |
| `sources/zynqmp-regs-trm-md-usb3-fragments/` | the ZynqMP USB3 register docs | GSNPSID 0xC120=0x5533290A, the glue model |
| `sources/dwc3-reference-fragments/xlnx-...core.h` | core.h | `DWC3_REVISION_290A 0x5533290a`; **GHWPARAMS7 = RAM1_DEPTH|RAM2_DEPTH<<16** — the size of the DWC3 internal RAM |
| HERO10 dmesg (was already in GoPro-Research) | a live log of the M10V family | "Socionext KARINE EVB", dwc3-milbeaut Peripheral, root=/dev/ipcublk |

Garbage from the list (not downloaded): M10Volledig/M10Versi1/M10vsCR7/n10v-dotfiles (a substring match), the ARMv7-A and
SC2000 searches — docker/RPi/SimCity; ~25 file links — other people's SoCs/copies of core.h (line by line in the report).

## 10. The run plan (each step = one SAPP run with KERNLOG)

| Run | Content | Criterion |
|---|---|---|
| r24 (already on the card, not run) | a scan of 0x04000000-0x041FFFFF (512 pages) | a map of the hanging pages → a confirmation of the "domain with a clock" |
| **r25** | §4 items A,B,C(all bits)+udelay+the RAM test; the G dumps (0x2AA31100+, 0x2AA32000+108, 0x2B100040+, 0x04266000/8000) | the RAM ALIVE or not → a narrow verdict on H1 |
| r26 | if r25 is alive: + PRTCAPDIR=DEVICE (D), CSFTRST (E), the EG-USB3 replay (F) | GEVNTADR holds, GEVNTCOUNT>0 |
| r27 | a clean initialization (without the diagnostic junk of r17-r24), g_serial | PC: a COM port, a shell via z50_console.py |
| r28 | LCD: §5 items 1-4 (the GPIO order, D100/E000, the UI descriptor, the panel link) | 0x2014C0AC≠0 / bit16 / a picture |
| r29 | the EX MCU driver (§7) + power_supply + pm_power_off | evtest buttons; a shutdown without the battery |
| r30 | a hardware VFP check + a hard-float binary | /proc/cpuinfo Features; no SIGILL |
| later | i2c-gpio touch, sound, BT/IPCU | per §8 |

## 11. The gaps (honestly)

1. The exact RAM_PD bit of the USB3 domain has not been derived statically (the domain table is in the EG RAM 0xC1806C84) — it is closed
   by the r25 sweep/bisection; candidates {6,19,22,23,24,29,30}+5C:0.
2. The body of FUN_10117b5a/0x10117afe (the LCD clock candidate) and the display service 0x1024xxxx have not been decompiled.
3. The low-level touch driver has not been decompiled; the attribution of 0x04251000 is not confirmed.
4. The windows 0x2B100040+ and 0x2AA31100+ have never been dumped — add them to r25 (cheap).
5. The semantics of the 0x2AA10000 window (FIFO data with an aliasing of ≤4 KB) has not been identified exactly.
6. "0x2B000004: stock 0x34 vs our 0x3C (is bit 3 USB extra?)" — not analyzed; EG writes 0x3C from
   FUN_103303C2, but at runtime it is 0x34. Verify in r25 (read and compare).
7. A hardware VFP run has not been done; the IRQs SIO_0 160/161 — a conclusion from QEMU+tables, verify with the first driver.
8. A full stock dump of the 0x2AA10000 page (not the 0x40 header) — to understand the content of the mirror.

## 12. Sources

- Assistant reports and scripts: `tmp/usb43-fix-2026-11-21/{eg-re,dwc3,clkmap,lcd,input-power,links}`
  (eg-usb3-replay-r25.md — the ready replay; callers2.txt — the desc table; dis_ram_pd.txt/dis_clkstop.txt — the disassembly).
- Docs: 04 (USB/touch events), 13/16/22/23 (Linux), 17-21 (SAPP/EX MCU), 33 (EXMCU-COSIM), 01/08 (HWPROBE).
- Dumps: [`линукс/out/debug-s70l/`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/debug-s70l) (stock), `линукс/out/camera-runs/run17-23` (SAPP), [`линукс/out/release-sapp2-r24/`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/release-sapp2-r24)
  (kernel.config/System.map/z50-stage-led.patch), [`линукс/kernel/src/arch/arm/mach-milbeaut/z50-stages.c`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/kernel/src/arch/arm/mach-milbeaut/z50-stages.c)
  (insertion points: 909-918 the r22 experiments, 945 z50_usb_bringup, 1064 of_platform_populate, 1222-1617
  z50_lcd_regs, 1634-1719 the r15 LCD probe, 492-548 the vfp unlock).
- Vendor: `sources/m10v_mono/linux-bsp/` (SC2000 4.4.15), `sources/hypoxic_GP2-linux-4.19.124/`
  (dwc3-milbeaut.c, clk/dts), GR III GRIII_221.tar.gz (ricoh-imaging.co.jp OSS), `sources/bionz-x-research/`.
- Firmware: `emulator/firmware/extracted/eg1630_026000.bi` (base 0x10020000), HWBOOT-4, firewere/auto+INDEX.csv.
