# round2/interconnect — findings (2026-11-22)

[Русская версия](findings.ru.md)

> Archival document. Original: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\round2\interconnect\FINDINGS-RU.md.


Sources: m10v_mono/linux-bsp 4.4.15, hypoxic_GP2 4.19, stubby-1.60.1, HERO10 dts+dmesg,
stock dumps (sys-dump5/7, pg-dump6), run25 KERNLOG, dis_seq_on/dis_ram_pd, EG literal scan.

## Mechanisms of relatives (mechanism → registers → source)
1. SC2000/MLB01 (m10v_mono): EXS RAM_PD 0x1B110040, bit7=USB30/DWC3 SRAM, bit6=USB2, bit5=NETSEC, bit10=eMMC
   — dwc3-sn.c:240-244 (resume: clear bit7 @0x1b110040), reset-exstop.c:29-46,296-300 (RAM_PD, NSEC_CKSTP 0x70)
2. SC2000 EXS bus clocks: CLKSTOP registers in CCU 0x1D021000: EXSAX=CLKSTOP2(+0x58) bit18,
   EXSAH/EXSAP=CLKSTOP14(+0x88) bits14/16; writing 2<<bit=run, 3<<bit=stop — reset-exstop.c:91-93,211-213;
   sc2000-clk.h (the full map: bEXSAX/bEXSAH/bEXSAP/bHIFCK=CLKSTOP3 bit10 etc.); clk-mlb01.c:600-616
3. mb86s27 (stubby/GoPro GP2?): CLKSTOPC(0x228+)=writing a bit=RUN, CLKSTOPS(0x128+)=STOP, CLKSTOP(0x28+)=status;
   boot values CLKSTOPC_A=0x0C8C4C0A (PERIAP/PERIAH/RCK/SEN/GPIO RUN), CLKSTOPC_E=0x33370470 (SRAMAX! b10),
   CLKSTOPC_F=0x1; GPV 0x29000000=0xff, NIC 0xF8000000=1 (SRAM remap); EAXI/AXI/AHB/APB dividers CLKSEL_F+DCHREQ
   — m8m-clk-io.c:125-133,162-171; mb86s27-clk.h:81-173
4. mb86s7x/mb86s70 SC-RTOS: CMD_PERI_POWER_SET_REQ(2)/CMD_PERI_CLOCK_GATE_SET_REQ(3)/CMD_POWERDOMAIN_SET(0x1b)
   via MHU — clk-mb86s7x.c:52-90, scb_mhu_api.h:29-44 (stubby). In m10v_mono the BUILD DOES NOT INCLUDE it (obj-$(CONFIG_ARCH_MB86S7X));
   scb_mhu.h is absent; the vendor IPCU = SD card detect (ipcu_userland.h:99,166)
5. M20V (hypoxic): MISCTOP RAMSLP3 0x70C / RAMSD3 0x71C, WE-bits <<16, MISCTOP_RAM_FUNC_USB=0x1000
   — milbeaut_misctop.c:24-31,42-94; uapi milbeaut_misctop_com.h:12
6. Karine (HERO10): RAMBASE 0x0D150700 REG_RAMSLP 0x4 (USB3=0x8, USB2=0x4, INTMEM=0x100) REG_RAMSD 0x14;
   USB3 reset release = ram_shutdown(RAMSD_USB3,'l') → EXS 0x600 UL_RSTX (SSPHY|FMPHY|RSTX) → pinmux;
   dwc3 bus_early = KARINE_ACLK_USB (onecell #36) = the CLKSTOP(15) bit26 gate (BUS400MCLK); hclk_usb bit16;
   aclk/hclk/pclk_exs bit0 — reset-milbeaut-karine.c:27-60,168-190; clk-milbeaut-karine.c:330-333;
   ut-karine-evb.dts:540-560 (usb31@19880000: apb_bus=<CCU 0x24>, dwc3 ref/bus_early/suspend)
7. M10V mainline-style DTS (hypoxic): dwc3 clocks ref=M10V_USB3CLK_ID (fictitious div1/1), bus_early/suspend=dummy;
   resets <&reset 5>("reset") <&reset 6>("hif"); resetcon@1b110000 reg 0x1b110000 0x10 + 0x1b110040 0x240
   — milbeaut-m10v.dtsi:93-119; there is NO m10v-reset driver in the tree (a compatible without a driver)
8. Role of the DWC3 clocks: bus_early = "SoC Bus Clock (AHB/AXI/Native), needed for register access";
   suspend = 24MHz/32KHz for LPM/wakeup — kernel core.c comments (web)

## Z50 facts
- GIC @0x04301000 (board.dts) ≠ sc2000a 0x1D001000 → the sc2000a map (CCU 0x1D021000/EXS 0x1B110000) is not confirmed on the Z50
- EG boot trace (dump-1): NO writes to 0x19xxxxxx/0x1Bxxxxxx/0x1D021xxx; only 0x0400/0x0426/0x0428/0x2001-0x2007
- EG literal scan: 0x19000000 only in DATA (false positives), 0x2B100000 = 3 code refs 0x10330780/8E/94 (the reset helper FUN_10330770);
  0x1B110000/0x1B110040 — not a single ldr-literal → on the Z50 the EG does NOT touch the EXS-like block 0x1B11 / GPV 0x19
- 0x2B000000 = EXIU (irq): stock +0=0x1F,+4=0x34(SRCSEL),+8=0(REQSTA),+C=0xFF(RAW),+10=0x1D1D,+18=0xC1F;
  SAPP r25: +4=0x3C (our r12, bit3 is superfluous), +8=0x5A (pending), +10=0 (enable removed)
- 0x04281000-0x3F stock vs r25: +00 00100000→00000300, +08 00100000→0, +10 32000000→0, +14 00100001→0,
  +20 00010101→00000101 (bit16 lost; the EG boot writes 0x90000), +28 31004110→310041DE, +30 09032C00→3F001303,
  +34 20000000→0 (the EG helper 0x101d95a6 "GPIO_IRQ_mask" writes SET/CLEAR here), +38 00860B00→0, +3C 0F070052→0
- r25: RAM_PD 0x04281058/5C → 0 did not revive the RAM (0x2AA10040 dead, GEVNTADR does not hold) — RAM_PD is NOT the USB mechanism
- RAM_PD bit30 (0x04281058) = TG SRAM 0x04294000 (doc35; in r25 tgprobe was not run/no log)
- ARM926 IPCU command map: ONLY BT (CAM_* grp=1,7,10,13,15,25,28) — there are no power/clock/USB commands
- HERO10 (Karine) works: dwc3 bus_early = the ACLK_USB gate; suspend = 24MHz fictitious; the RTOS FJ commands do not touch USB

## Scripts
decode_clkstop.py, scan_stock_dumps.py, scan_eg_gpv.py, pool_dump.py, refs_1b11.py, dis_gpv.py
