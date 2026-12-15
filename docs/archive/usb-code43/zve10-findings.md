# The notes of assistant zve10 (the r44 research, 2026-11-23)

[Русская версия](zve10-findings.ru.md)

> Archival document. Original: Z:\proshivka\mv10\tmp\usb43-2026-11-23\zve10\FINDINGS-RU.md.


The full report is in the final message of the assistant. Here — a digest for the next one.

## Sony ZV-E10 (CXD90045, GPL 2.02) — bringing up the USB f_usb30dr

Files: `sources/sony-zve10-gpl-2.02/src/linux-kernel/drivers/usb/f_usb/{usb_otg.c,usb_otg.h,usb_otg_reg.h}`.

The order in probe (usb_otg.c:304-328, the channel FUSB_CLKRST_3_CH) and a duplicate in resume (1398-1420):
1. REFCLK: OTG+0x100 bit 16 (REF_SSP_EN, SS only) — the OTG block 0xF2920000.
2. IPRESET2_SET bit 9 (PRST_USB30 = the link ARESETN) — CLKRST_3 0xF29000C4.
3. IPCLKEN1_SET bit 14 (USB30DRD_ACLK) — CLKRST_3 0xF2900034. ← THE ACLK GATE
4. TXVREFTUNE=3 (PCNTL1, additional+0x0 = 0xF0400000, an RMW of the upper bits).
5. IPRESET2_SET bit 10 (the PHY), a read, 1 ms (FUSB_IPRESET_MS_TIME).
6. GUSB3PIPECTL = 0x11080002 (global 0xC2C0).
7. ADPADDR=0x1026 / ADPDATA=1 (additional+0x11080/+0x11084 → 0xF0511080/84; RX_SCOPE_LFPS_EN).
8. The SUSPHY parking: GUSB3PIPECTL |= 1<<17, GUSB2PHYCFG |= 1<<6.

The dwc3 probe (core.c) does NOT touch the clocks: DCTL.CSFTRST → GCTL CORESOFTRESET → GCTL (scaledown). At resume
it calls fusb_otg_resume_initial_set() (= items 1-8). There is no DT (platform_device): DWC3 @0xF0200000 (1M) + IRQ.
The UDIF channels (udif/platform.c:387-440): otg=0xF2920000(3K), host=0xF0200000(32K), gadget=+0xC700,
global=+0xC100, add=+0x20000(128K), clkrst3=0xF2900000(4K), the VBUS/ID IRQ.
The bootloader sets everything before the kernel: in the kernel NOBODY else writes CLKRST_3 (grep: only usb_otg.c; PCIe —
IPCLKEN1 bits 20/22/24/28; UART — IPCLKEN4). There is NO NIC/QoS/GPV/MXIC/SRAM-PD in the GPL tree at all.

## M10V (m10v_ca7_rtos, the "Rosetta stone"+) — WHAT IS NEW

- **USB3_CKCTL (0x1B110280) bit 0 = ACLKEN** (_jmlexs.h:474-478) — the USB3 ACLK gate at m10v!
  USB3_RCTL +0x284 (SFTRST b0, PHY_RESET_N b8), RCV_SNS +0x288, FSEL +0x28C, RFC_CTL +0x290
  (REF_SSP_EN b0 / REF_USE_PAD b8), HO_IF +0x294, JT_ADJ +0x298, IDVBUSCTL +0x2A0.
- RAM_PD = EXSTOP+0x40 (RAMPD_USB2 b6, RAMPD_USB3 b7; 1=power-down).
- DEBRSTX = EXSTOP+0x10 (USB3VBUS b7, USB3ID b8). BUSCKSTP +0x60 — USB NO.
- **GPV (JMLEXS) @0x19000000 (__jmlexs.h:329-369)**: REMAP +0 (RM 8 bits; REMAP_USB3 = bit 4!);
  **M_Usb3_r_ib = 0x19003000**: FMIB fn_mod_iss_bm +0x8, FM2 fn_mod2 +0x24, FML fn_mod_lb +0x2C,
  FM fn_mod +0x108 (for some masters also WT wr_tidemark +0x40, AC ahb_cntl +0x44);
  EMMC 0x4000, UHS2 0x5000, Mxic1 0x6000, Mxic2 0x7000, XDMAC 0xB000, NF 0xC000, PCIe0/1 0xD000/0xE000,
  NicPeriAHB 0xF000, NicBmAHB1 0x10000, NicBmAHB2 0x13000; the S-masters 0x42000-0x53FFF (Usb2 EHCI 0x51000,
  OHCI 0x52000); IB8/13/12/9 0xC3000/0xC5000/0xC8000/0xC9000. The driver: MILB_API/include/dd_gpv.h +
  Project/DeviceDriver/Exs/src/dd_gpv.c + the test ct_dd_gpv.c (the commands m_usb3_r_ib fmib/fm2/fml/fm).
- **⇒ the EG Z50 table 0x103314b8 (the blocks 0x28002000-0x280C5000, the offsets 0x8/0x24/0x28/0x2C/0x40/0x44/0x108)
  = EXACTLY this GPV set ⇒ the Z50 GPV base = 0x28000000, the layout as at m10v ⇒ 0x28003000 = M_Usb3_r_ib!**

## dwc3-sn.c (m10v_mono, mlb01/SC2000=GR III)

glue = EXSTOP+0x280 (the DT: reg 0x1b110280 0x24 "reg-glue"; the compatible socionext,usb3mlb01,f_usb30dr_fp):
CKCTL=1 → a pause → RFC_CTL=1 → RCTL=0x101; the PM resume: 0x1b110040 &= ~0x80 (the USB3 RAM_PD).
DWC3 @0x19C00000. Neither clocks nor resets in the DT. At remove/suspend: RCTL=0, RFC_CTL=0, CKCTL=0.

## hypoxic_GP2 (4.19)

- m10v.dtsi: the usb30 compatible socionext,f_usb30dr_fp_m10v; resets = <&reset 5>, <&reset 6>
  ("reset", "hif") → reset-exstop.c (EXSTOP 0x1b110000+0x1b110040): USB_RESET = mlb01_usb3_reset
  = CKCTL 1 → a pause → RFC_CTL 1 → RCTL 0x101 → RAM_PD(0x1b110000+0?⚠) &= ~BIT(7); USB_HIF = JT_ADJ &= ~BIT(16).
  ⚠ in 4.19 rc->base = res0 = 0x1b110000 ⇒ RAM_PD writes into 0x1b110000+0x0 (a discrepancy with dwc3-sn 0x1b110040).
- dwc3: clocks = <&clk M10V_USB3CLK_ID(=11)>, dummy, dummy ("ref", "bus_early", "suspend"); in clk-milbeaut.c
  "usb3" = a fixed factor 1/1; m10v has NO gates (m10v_gate_factor_data is absent; CLKSTOP1=0x54 is defined but not used).
- **Karine (in the same tree)**: clk-milbeaut-karine.c:330 **aclk_usb = CLKSTOP(15) bit 26** (KARINE_CLKSTOP1=0x200),
  hclk_usb = CLKSTOP(15) bit 16; a gate = 2 bits (stop+trigger, CLK_GATE_SET_TO_DISABLE, writing reg |= BIT(n+1)).
  reset-milbeaut-karine.c: RAMBASE 0x0D150700 RAMSLP +0x4 / RAMSD +0x14, bit 3 = USB3 (ram_shutdown);
  EXS 0x1BA00000: UL_RSTX +0x600 (SSPHY b2/FMPHY b1/RSTX b0), UL_IOCNT +0x604 (the VBD/VB bits);
  USB2GRU 0x19893000 (CKCTL b0 HDC/b8 HO, RCTL b0/b8, ANPD, LMODSET, HDMAC1/2=0x300).
  The CLKSTOP gate semantics (clk-milbeaut.c:840-864): enable = clear bit N, set bit N+1.

## mainline m10v (linux-mainline-milbeaut)

There is NO USB3 at all (dwc3-milbeaut.c was not upstreamed; there is no usb30 node in milbeaut-m10v.dtsi).

## Web

- f_usb30dr / USB30DRD_ACLK / IPRESET2 / usb3mlb01 / M10V_USB3CLK were NOT found in the open web
  (apart from the already available Sony GPL and the vendor trees). "USB30DRD" occurs only in the Samsung Exynos
  itmon (github.com/ianmacd/d2s) — a different SoC, not our IP.
- The Sony GPL for the A6400/6100/6600 (the same CXD90045) is available via sony.com/electronics/source-code —
  the same tree; it will give nothing new. Sigma fp/fpL — there is no GPL dump (a Snapdragon, not our IP).
- grep.app is blocked by a Vercel checkpoint; the gh CLI is absent.

## The top r44 candidates (the justification in the final report)

1. The EG GPV table 0x103314b8: apply in the kernel the writes into 0x28003000 (M_Usb3_r_ib: +0x8 FMIB, +0x24 FM2,
   +0x2C FML, +0x108 FM) and the other blocks of the table. Priority No. 1 — the "switch" of the master's issuing.
2. REMAP 0x28000000: the EG value (boot 7 → EG 0xF; bit 3 = USB) — to verify the EG write (a word vs an RMW).
3. The ACLKEN analogue: m10v = EXSTOP+0x280 b0. The Z50 candidates: 0x04281280 (if EXSTOP=0x04281000) or
   a word in the block 0x2B100000 (there RCTL=0x101 in stock; EG writes +8/+C/+4 up to 0x101 — see the trace).
   Plus a repeat of the RAM_PD probes: 0x04281048 &= ~0x80 with a check of GDBGBMU/GEVNTADR (the r27 step 4 was not reached).
