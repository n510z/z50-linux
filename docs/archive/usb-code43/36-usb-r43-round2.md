# 36. USB "code 43" — series 2: why r25 did not work, the M10V Rosetta stone and the r27/r28 plan

[Русская версия](36-usb-r43-round2.ru.md)

> Archival document. Original: [`Z:\proshivka\mv10\docs\36-USB-R43-ROUND2-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/36-USB-R43-ROUND2-RU.md), 2026-11-22.


Date: 2026-11-22/23. Research after the failure of r25 (resetting RAM_PD 0x04281058/5C to 0 did not revive the DWC3 RAM slice).
4 assistants: the full EG trace (`round2/trace`), the mechanisms of related devices (`round2/interconnect`), the Hasselblad/SJCAM repos
(`round2/repos`, report `sources/GITHUB-HASSELBLAD-SJCAM-2026-11-22-RU.md`), plan B (`round2/planb`, technical reference
`planb/udc_reference.md`). The reverse-engineering toolbox is a separate doc 37. The previous dossier is doc 35.
Tags: [STATIC] static/disassembly, [CAM] camera/dumps, [EXT] external, [HYP] hypothesis, **[NEW]** — series 2.

## 0. Summary (6 points)

1. **r25 cleared the WRONG words.** Full dump 0x04281000-0xFF: **+0x40=0xDD900900, +0x44=0xB03DB08A (bit7=1!),
   +0x48=0x00000080 (= exactly the USB30_RAM_PD 0x80 of the vendor dwc3-sn.c!), +0x4C=0x300BBBBB** — while 0x04281058/5C
   were already 0 [CAM]. The Z50 RAM_PD candidates = **0x04281044 (USB30 bit7, USB2 bit6) and 0x04281048 (0x80)**.
   Vendor order: glue CKCTL → RFC_CTL → RCTL → **RAM_PD &= ~0x80** [STATIC/EXT].
2. **The PLL fix was NEVER applied on hardware**: all runs r22-r25 show «pll_fix 0» [CAM]; bit 4 of the status 0x0426A000 is a
   read-only indicator (0x1F with the stock PLL 0x153B0803, 0xF with the HWBOOT PLL 0x15080803), there are no writers (sweep
   EG/HWBOOT/ARM926/EX MCU) — **a sensor, not a switch** [STATIC].
3. **The missed EG clock initialization has been found in full**: the function **0x10053074** (init table 0x10020378;
   it was never executed in our runs): GPIO shadows 0x04281138-4C, clearing bits 1,2,3,16,17 in 0x04281028 (SAPP
   0x310041DE vs stock 0x31004110), **a spin on the counter 0x04266008 (4800 ticks)**, the series 0x04281000-14,
   CLKSTOP 0x04280078-88, mailbox 0x04287000 arg 0/1/3 [STATIC, Unicorn emulation].
4. **ROSETTA STONE: `sources/m10v_ca7_rtos/.../MILB_API/MILB_Header/`** — the complete M10V register header:
   EXSTOP (RAM_PD +0x40: USB2=b6/USB3=b7, the USB2 sub-block +0x200: CKCTL/RCTL/ANPD/HFSEL/FSEL/IDVBUSCTL,
   the USB3 sub-block +0x280, DEBRSTX +0x10: the USB VBUS/ID bits, SIGMON/DEBEN) + CHIPTOP (CLKSEL/PLLCNT/CLKSTOP1-14/
   PERSEL/PDR) + **disp (osd_*, mipi.h) and the ISP jds* macros** = the missing LCD headers [NEW].
5. **A second USB2 controller (UDC) exists**: its glue logic is proven in EG (resource 0xE8 = the table of the register pairs
   0x04281138-14C / 0x04281238-24C = USB2_HDMAC1/2, DMAFSM1/2 per the m10v map); the core candidate is **0x2AA31000**
   (pg-dump6: MODE +0x4=0x2A device configuration, INTEN +0x8=0x08030300); in the GR III the same block actually works
   (CONFIG_USB_GADGET_SN_LAP=y, sn_usb20_udc.c) [STATIC/EXT]. The fallback path is B2.
6. **The DWC3 RAM slice = the BMU domain**: GHWPARAMS7=0x0485054E → RAM1=1358+RAM2=1157 words ≈10 KB — the RAM
   of the AXI Bus-Master Unit; all the DMA addresses/thresholds are dead. **The debug port is readable**: GDBGBMU 0xC16C=0x20300000,
   GDBGLSPMUX 0xC170, GDBGLSP 0xC174=0x30000001 → an "index→data" test will distinguish "the RAM is dead" from "the RAM is alive,
   but the bridge is closed" [STATIC/EXT].

## 1. Why r25 did not work — a revision

1. **The RAM_PD words are the wrong ones** (see §0.1): r25 wrote 0 into 0x04281058/5C, which were already 0; the real
   RAM_PD-like words are 0x04281040-0x4C [CAM, dump-1/gpio_04281_full.bin].
2. **The PLL remained the HWBOOT one** (0x15080803) in all the runs — r26 step A is the first real test [CAM].
3. **The full EG-USB3 replay was NOT executed in r25** (only r12+RAM_PD+reset-release) [CAM, run25 KERNLOG].
4. **The clock init 0x10053074 was never executed** (39 entries; under SAPP the extra bits
   1,2,3,16,17 hang in 0x04281028) [STATIC].
5. The EG domains: a table of 9 domains in the static code at VA **0x11D14298** → RAM 0xC1806C84 (0x04281028 bits 2/5/4/6/8/10;
   0x0428102C bits 0/4-6; 0x04281030 bit0; the bridge **0x04281048 bits 20/24**); USB = the domain id=2 via
   resource_get(0xE8) → FUN_101d91da(res,7,0x11) [STATIC]. "Clocks via an RTOS mailbox" — REJECTED for this family
   (mb86s7x-only; the IPCU ARM926 = BT commands only; stubby gates CLKSTOPC/CLKSTOPS directly) [STATIC/EXT].

## 2. Rosetta stone: the Z50 blocks ↔ the M10V header (m10v_ca7_rtos MILB_API)

| Z50 | M10V header | Semantics |
|---|---|---|
| the 0x04281000 page | EXSTOP 0x1B110000 (_jmlexs.h) | RAM_PD +0x40: **USB2=b6, USB3=b7** (1=power-down; the Z50 analogues: +0x44/+0x48!), the USB2 sub-block +0x200 (CKCTL b0 HDC/b8 HO_HCLKEN, RCTL, **ANPD 0x208**, HFSEL, FSEL, IDVBUSCTL 0x230), the USB3 sub-block +0x280, SOFTRESET2=**DEBRSTX** +0x10 (USB2VBUS b5/USB2ID b6/USB3VBUS b7/USB3ID b8), SIGMON 0x18, DEBEN 0x1C |
| the 0x04280000 block | CHIPTOP 0x1D020000 (_chiptop.h) | CLKSTOP1-14 (0x54-0x88; on the Z50 0x78-0x88), the CLKSEL dividers, **PERSEL pinmux + PDR/DDR** (Z50 0x04280030/34/38/3C/40/44), CRSWR/CRRRS/CRRSM |
| the 0x2AA31000 candidate | usb2m9m UDC (sc2000.dtsi 0x1b050000) | MODE +0x4 (0x2A=DEV_EN|ADDR_LD_MODE), INTEN +0x8, CONF, EPCMD, DEVC, OTGC, EPCTRL, EPCONF, EPCOUNT (the map in planb/udc_reference.md) |
| the LCD block | disp (osd_*, mipi.h) + **the jds* ISP macros (jdspro/r2y/shdr/ltm/iip/jp7/disp3a/cnr)** | the missing "jdsdisp" headers for the LCD task have been found |

⚠️ USB bit discrepancy: the m8m Linux code b5 vs the M10V header b6/b7 — **verify against an S70L dump of the stock firmware before/after enabling
USB** (this will settle both the layout question and the bits).

## 3. The r27 recipe (combined)

In z50_usb_bringup before of_platform_populate (the points: z50-stages.c:945-1064):
```
1. PLL: [0x04264000]=0x21; [0x04264020]=0x153B0803; pause 100 ms; read back (probe 0x0426A000 → expect 0x1F)
2. Probes: the counter 0x04266008 twice with 100 ms in between (the delta); 0x04268000+0 (stock 1); 0x04266000+0/+C (stock 3/1)
3. Clock init 0x10053074 (the Unicorn emulation order):
   GPIO shadows 0x04281138-4C (6 words from the resource table 0xE8)
   [0x04281028] &= 0xFFFCFFFD; &= ~4; SPIN-WAIT on the counter 0x04266008 (4800 ticks → in Linux: a read
   with a timeout and a printed delta, do not hang the kernel); &= ~8
   [0x04281000]=0x00508880; [+0x04]=0x80808888; [+0x08]=0x80300000; [+0x0C]=0x00008008; [+0x10]=0xB0100010;
   [+0x14]=0x00980009; [+0x24]=1
   CLKSTOP: [+0x04280078]=0x73FFFFFF; [+0x7C]=0xFFFFFFFF; [+0x80]=0x01FFC1FF; [+0x84]=0x31FFFFFF; [+0x88]=0x000004EE
   mailbox 0x04287000: arg 0, 1, 3 (the protocol [+0x10]=0xA1; wait for [+0x04]&1; [+0x04]=1)
4. RAM_PD in the vendor order of dwc3-sn (B1, THE MAIN ONE):
   glue CKCTL: [0x2AA20000] = (v&~0xF)|3 (=0x403); RFC_CTL [+0x10]=1; RCTL [+0x04]=0x101
   [0x04281044] &= ~0xC0   // USB30 bit7 + USB2 bit6
   [0x04281048] &= ~0x80   // the second USB30 candidate
   (variant: [+0x4C] &= ~0x80; extend the map according to the result)
   udelay(1..1000)
5. [0x04281020]=0x90000; PRTCAPDIR=DEVICE ([0x2AA0C110]=(v&~0x3000)|0x2000); DCTL.CSFTRST + poll
6. EG-USB3 replay (tmp/usb43-fix-2026-11-21/dwc3/eg-usb3-replay-r25.md) + the r26 steps (the GCTL/DCTL resets,
   the RAMCLKSEL=1/2 test) — depending on the r26 results
7. Diagnostics: RAM test 0x2AA10040←0x5A5AA5A5; GEVNTADR 0xC400←0xA0001000;
   NEW: the GDB port — GDBGLSPMUX 0xC170 ← indices 0..15, read GDBGLSP 0xC174 (it changes = the RAM is alive);
   dumps 0x2AA20000-3FFFF (cable in/out — OTGSTS +0x310 bit10 VBUS_VLD), the 0x2AA10000 page,
   0x19000000-FFFF (GPV), 0x1D021000 (a CCU probe with a single read), 0x04266000/8000, 0x2B100040-FF
```
Success criteria: (1) 0x2AA10040 holds; (2) GEVNTADR holds; (3) GEVNTCOUNT>0; (4) the descriptor goes out (the COM port).
Every step — with a RAM test in the log (bisection over the steps 3-5 on success/failure).

## 4. Plans B/C (if r27 does not revive it)

| # | Path | What to do | Assessment |
|---|---|---|---|
| B2 | **The second UDC 0x2AA31000** | r28 probes: a full dump 0x2AA20000-3FFFF (cable in/out; OTGSTS bit10 VBUS_VLD = smoking gun); an SRAM test base+0x8100 (an 8K EP SRAM holds its values only in a live UDC); CONF bit2 SOFT_RESET is self-clearing; then the driver: port sn_usb20_udc.c (a bulk minimum: EP0 + 1 bulk EP), init = mlb01_udc2_reset (reset-exstop.c): ANPD=0, CKCTL=1, RCTL=1, HDMAC1/2=0x300, IDVBUSCTL=0x01000000, RAM_PD&=~bit6, LMODSET=4, RCTL|=0x100 + the EXS clocks | medium; the glue logic is already proven in EG |
| C1 | EG-resume + a bridge | SAPP starts an EG resume, EG brings up USB the stock way, Linux as a co-processor | high chance of working, a compromise of the architecture |
| C2 | The stock PTP/MTP + a co-processor | PTP already works in stock; an MTP bridge into our Linux via a RAM/DMA partition | 1-2 weeks |
| — | The RIb/GPV aliases | zero traces in EG (the "usb30regs" strings come from the WiFi/BT module); an empirical check only by a dump of 0x19xxxxxx in r27 | dismissed on the strength of the static evidence |
| — | The FX3 path (Hasselblad X1D) | an external USB chip — the architectural answer to the "dead" RAM; not an option for the Z50 without hardware | for reference |

## 5. The decision tree based on the r26/r27 results

- **r26 (already on the map)**: the TG probe 0x04294000 is read+written over 190 s → the RAM_PD mechanism works, there is no USB bit
  in 0x58/5C → r27 step 4 (0x04281044/48) becomes the main one. The log broke off at the TG → RAM_PD does not work
  at all → the trail moves to the clock init 0x10053074 + the EXS clocks of the related devices.
- **r27**: PLL+clock init+RAM_PD 0x44/48+EG-USB3-replay. If the RAM test is alive → proceed by bisection (which step
  revived it). If it is dead → the GDB port will show "the RAM is dead vs the bridge is closed"; then B2 (the UDC) or C1/C2.
- 0x0426A000 after the correct PLL = 0x1F is expected; if 0xF with the correct PLL — the sub-clock domain has not been
  revived (is the counter 0x04266008 dead too?) → the trail points to the PLL channels (bits 16/17/20/21) or the clock init.

## 6. Hasselblad/SJCAM (the details in sources/GITHUB-HASSELBLAD-SJCAM-2026-11-22-RU.md)

13 repos downloaded. X1D-50c = NXP i.MX6Q + Yocto, USB via an **external Cypress FX3** (fx3_wedge-*.bin in the container)
— the architectural answer to the "dead" RAM of the controller; X1DII/X2D/X2DII = **ARM64 Android (the DJI platform, kernel
5.4-rt)**; the UVC gadget on the X2DII works, its quirks are fixed with **kprobe modules** (uvc_ssp_guard, uvc_iso_recover,
kheaders from the camera, CONFIG_MODVERSIONS off); ADB is enabled without flashing: RNDIS→TCP:30303→cmd65 root-shell→
setprop sys.usb.config; the CIM container has been cracked completely (AES-128-CBC with a static key, IV=MD5(salt‖date),
a CBC reset of 4096 B, no asymmetric signature). SJCAM: the new ones = Allwinner V3 + Android 4.4, the old ones = Novatek RTOS.

## 7. Gaps

1. The base of the Z50 UDC core is not proven (the candidate 0x2AA31000 — or is that its HDMAC): a hardware test is needed (§4 B2).
2. The bit map of the RAM_PD-like words 0x04281040-0x4C is a hypothesis based on the m10v bits (USB2 b6/USB30 b7); the bits 20/24
   of the word +0x48 (the bridges) have not been scouted.
3. The role of the pair of glue pages +0x138-14C vs +0x238-24C (two controllers? a shadow?) — it does not follow from the EG tables.
4. The GDBGLSPMUX semantics of v2.90a (which bits select RAM1/RAM2) — iterating over the indices on the camera.
5. The values that EG writes into 0x04281138-4C (the clock init) — take them from the r26/r27 trace (the resource table 0xE8).
6. Unresolved: the meaningful link between bit 4 of the status 0x0426A000 ↔ the PLL channel (a 100 % correlation; as for causality —
   there has been no run with the correct PLL).

## 8. Sources

Assistant artifacts: `tmp/usb43-fix-2026-11-21/round2/{trace,interconnect,planb,repos}` (sweep_literals_report,
callers2, FINDINGS-RU, udc_reference.md, decode_clkstop.py, scan_stock_dumps.py, eg-usb3-replay-r25.md).
Docs 35 (the map of series 1), 37 (the reverse-engineering toolbox), 22/23 (Linux), 32 (SAPP). Dumps: [`линукс/out/debug-s70l/`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/debug-s70l)
(pg-dump6, dump-1/gpio_04281_full.bin), `линукс/out/camera-runs/run22-r25`, release-sapp2-r24.
Vendor sources: `sources/m10v_ca7_rtos/.../MILB_API/MILB_Header/` (the Rosetta stone), `sources/m10v_mono/linux-bsp/`
(dwc3-sn.c, reset-exstop.c, sn_usb20_udc.c, sc2000.dtsi), `sources/hypoxic_GP2-linux-4.19.124/`, stubby-1.60.1.
Web: mainline dwc3 core.h/debugfs.c, docs.kernel.org dwc3, the ARM NIC-400 TRM.
