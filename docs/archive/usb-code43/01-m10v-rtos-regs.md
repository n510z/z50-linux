# M10V RTOS/Linux-BSP: power/clock domain registers (a find for USB-RAM)

[Русская версия](01-m10v-rtos-regs.ru.md)

> Archival document. Original: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\round2\re-hw\01-m10v-rtos-regs.md.


## Source 1: sources/m10v_ca7_rtos (the Socionext "MILB" basefw for M10V, T-Kernel)
The full register headers of the Milbeaut M10V:
- `target/cpu_tkernel/basefw/MILB_API/MILB_Header/include/Top/_chiptop.h` (2046 lines) — CHIPTOP @ 1D02_xxxx:
  - CLKSEL1..12 (1D02_1000..102C), PLLCNT1..9 (1D02_1030..1050)
  - CLKSTOP1..14 (1D02_1054..1088) — stopping the clocks of the macros, each bit :2 (e.g. CLKSTOP2 @ 1D02_1058: RCK b0-1, UHS1CK0 b2-3, UHS1CK1 b4-5, UHS1CK2 b6-7, UHS2CK b8-9, NFCK b10-11, EMMCCK b12-13, NETSECCK b14-15, EXSAX b18-19, SPICK b20-21; CLKSTOP3: IIPCK/LCDCK/HIFCK/MIFCK/DISPAP..AX/JPGCK..; CLKSTOP14: STATAX/AH/AP, PERIAH, SENMSKCK, GYROCK, EXSAH/AP, PASCK, BMH0, RDMAAX)
  - CRSWR/CRRRS/CRRSM (1D02_108C..1094) — soft-reset control/status
  - PDR (1D02_200C) pull-down, DDR (1D02_210C), EPCR (1D02_220C), PUDER/PUDCR/PUDCNT, PERSEL1..4 (1D02_0000..000C), MSELC, DBCNT1..5, PLLFREQ1 (1D02_3000), ODIVCH0, CMDEN
- `MILB_Header/include/Exs/_jmlexs.h` — EXSTOP @ 1B11_0000 (virtual; check the phys. on a live board):
  - XDMACLPCTRL (0x0000), SOFTRESET (0x000C: NFRSTN/BCH/REG, NETSECRST b8, EMCRST b16, RELCRST b24), SOFTRESET2 (0x0010: DEBRSTX_SD3 b1, SD4 b2, PCIE0 b3, PCIE1 b4, USB2VBUS b5, USB2ID b6, USB3VBUS b7, USB3ID b8)
  - INTMSK (0x0014), SIGMON (0x0018 — a signal monitor!), DEBEN (0x001C), CDINSMDCTL (0x0020)
  - **RAM_PD (0x1B11_0040)**: RAMPD_SD2 b0(UHS1 WiFi), SD3 b1(UHS2), SD4 b2(UHS1 Card), NF b3, RELC b4, NETSEC b5, **USB2 b6**, **USB3 b7**, PCIE0 b8, PCIE1 b9, EMMC b10. 1 = power-down, 0 = enable.
  - BUSCKSTP (0x0060), NSEC_CKSTP (0x70), EMMC_CKSTP (0x74)
  - USB2 block: USB2_CKCTL 0x200 (HDC_HCLKEN b0 device, HO_HCLKEN b8 host), USB2_RCTL 0x204, **USB2_ANPD 0x208** (ANPD b0 — the analog power-down of the PHY), USB2_HFSEL 0x20C, USB2_FSEL 0x210, USB2_EHCI_SB 0x214, USB2_EHCI_STRAP 0x218, USB2_OHCI_IF 0x21C, USB2_AHB_SLVIF 0x220, USB2_LMODSET 0x224, USB2_PMODSET 0x228, USB2_HPT_CTL 0x22C, USB2_IDVBUSCTL 0x230, USB2_HDMAC1/2 0x238/23C, USB2_DMAFSM1/2 0x240/244
  - USB3 block: USB3_CKCTL 0x280, USB3_RCTL 0x284, USB3_RCV_SNS 0x288, USB3_FSEL 0x28C, USB3_RFC_CTL 0x290, USB3_HO_IF 0x294...
- Driver implementation: `MILB_API/Project/DeviceDriver/Exs/src/dd_exs.c`: Dd_Exs_Set_RAM_PD_Ctrl_USB2/USB3/SDx/NF/NETSEC/PCIE (a spinlock + writing the bit), the header `MILB_API/include/dd_exs.h` lines 1374-1455.
- Other MILB_Header/include headers: pmc.h, sdramc.h, peripheral.h, uart_csio.h, spi.h, jds* (ISP macros: jdspro, jdsr2y, jdsshdr, jdsltm, jdsiip, jdsjp7=the codec, jdsdisp3a, jdscnr, jdsxch, jdsrdma, jdsfpt, jdsme, jdsraw...), exstop.h, arm.h.
- basefw/fj/usb/mwusb4 — the USB stack (device/host), storagelib = MSC; fj/device_driver/include: udc.h, i2c.h, spi.h, uart.h, wdog.h, timer32.h, pwm.h, pmu.h, sio.h, pcie_ep/rc.h, slimbus.h, gyroif.h, ipcu.h (inter-core), l1l2cache.h, linux.h.
- basefw/fj: audio (with the full set of headers incl. buzzer, pdm), disp (osd_*, mipi.h, hdmi.h, fb_disp.h), movie (h265 SR), imgproc, iq, camera (board/camera), bridge, audio_codec.

## Source 2: sources/m10v_mono/linux-bsp/linux-4.4.15 (the Socionext Linux BSP, an m8m-era kernel + mb86s27 dts)
- `arch/arm/mach-milbeaut/pm_domains.c` — the genpd "socionext,m8m-pd". The USB domain power-on SEQUENCE (lines 128-133):
  1. clk_prepare_enable of all the clocks of the domain
  2. `EXS_SRAM_PD b5 = 0` (EXS base + 0x40, clear BIT(5)) — enable USB SRAM
  3. udelay(1)
  Power-off (213-217): set BIT(5), udelay(1).
  SD0: SOFRESET b8 out of reset → RAMPD b0=0 → udelay(1) → JTSCR+0x20 drive strength. NETSEC: PTP clk enable → RAMPD b4=0 → udelay(1) → SOFRESET b2=0. NF: XDMAC mode → RAMPD b2=0 → udelay(1) (sect 5.2 of EXS pdf!) → NFBOOT → SOFRESETtoggle udelay(2000).
- IMPORTANT: in the Linux-BSP the RAM_PD bit map is SHIFTED relative to the RTOS header of the M10V (Linux: USB=b5; RTOS M10V: USB2=b6, USB3=b7). mb86s27/m8m is a different generation chip. For the Z50 (M10V) the priority is the RTOS header, but verify on the live camera by an S70L read before/after enabling USB in stock.
- `arch/arm/boot/dts/mb86s27-SDwrite.dtsi`: pd-ctrl reg = top jtscr 0x18000000, gpv 0x29000000, nic 0xf8000000, **exs 0x2B110000**; usb2otg @ 0x2b020000 (0x30000) + 0x2b040000 (0x10000), compatible "socionext,f_usb20hdc_drc_lap" (F_USB20HDC — USB2 OTG core), hdmac "USB-related" @ 0x2b050000, power-domains = <&power 4>.
- `drivers/clocksource/milbeaut-timer.c`, `drivers/dma/milbeaut-xdmac.c`, `drivers/pinctrl/pinctrl-milbeaut.c`, `drivers/pci/mlb_m10v_pci_customer.c` — ready-made Linux drivers of the M10V-family peripherals.

## Source 3: sources/linux-mainline-milbeaut (mainline fragments: clk-milbeaut.c etc.)
- clk-milbeaut.c: the M10V CLKSEL tables: emmc=CLKSEL1 b28:3, uhs1clk0=CLKSEL1 b3:5 (PLL7), uhs2clk=CLKSEL1 b18:4 (PLL6DIV3), mclk200/mclk400/aclk400=CLKSEL10, aclk300=CLKSEL12, aclk/hclk/pclk=CLKSEL9 (pclk b0:7, hclk b7:5, hclkbmh b12:4, aclk b20:4, aclkexs b16:4); CLKSEL9/10 require an additional write sequence (lines 507-510).
- milbeaut-m10v.dtsi: "socionext,sc2000a", 4x Cortex-A7 @ reg 0xf00-0xf03, the SMP enable-method "socionext,milbeaut-m10v-smp" (see platsmp.c —_auxiliary_core_boot addr of the second core), timer clock-frequency 40MHz.

## Significance for the Z50
- The USB-RAM "switch" is found at the name level: the EXS RAM_PD (0x1B11_0040) USB2 bit (b6 per the RTOS header of the M10V; b5 in the m8m Linux code — verify) + USB2_ANPD (0x1B11_0208) + USB2_CKCTL (0x1B11_0200) + CLKSTOP2 UHS1/UHS2 (0x1D02_1058).
- The bring-up sequence: enable the clocks (CLKSEL/UHS*) → RAM_PD bit=0 → udelay(1) → SOFTRESET2 DEBRSTX (VBUS/ID) → the controller (0x2B02_0000 f_usb20hdc).
- SIGMON @ 0x1B11_0018 — signal monitoring via the EXS (will be useful for debugging).
