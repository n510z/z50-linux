# M10V RTOS/Linux-BSP: регистры доменов питания/клоков (находка для USB-RAM)

[English version](01-m10v-rtos-regs.md)

> Архивный документ. Первоисточник: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\round2\re-hw\01-m10v-rtos-regs.md.


## Источник 1: sources/m10v_ca7_rtos (Socionext "MILB" basefw для M10V, T-Kernel)
Полные регистровые хедеры Milbeaut M10V:
- `target/cpu_tkernel/basefw/MILB_API/MILB_Header/include/Top/_chiptop.h` (2046 строк) — CHIPTOP @ 1D02_xxxx:
  - CLKSEL1..12 (1D02_1000..102C), PLLCNT1..9 (1D02_1030..1050)
  - CLKSTOP1..14 (1D02_1054..1088) — останов клоков макросов, каждый бит :2 (напр. CLKSTOP2 @ 1D02_1058: RCK b0-1, UHS1CK0 b2-3, UHS1CK1 b4-5, UHS1CK2 b6-7, UHS2CK b8-9, NFCK b10-11, EMMCCK b12-13, NETSECCK b14-15, EXSAX b18-19, SPICK b20-21; CLKSTOP3: IIPCK/LCDCK/HIFCK/MIFCK/DISPAP..AX/JPGCK..; CLKSTOP14: STATAX/AH/AP, PERIAH, SENMSKCK, GYROCK, EXSAH/AP, PASCK, BMH0, RDMAAX)
  - CRSWR/CRRRS/CRRSM (1D02_108C..1094) — soft-reset control/status
  - PDR (1D02_200C) pull-down, DDR (1D02_210C), EPCR (1D02_220C), PUDER/PUDCR/PUDCNT, PERSEL1..4 (1D02_0000..000C), MSELC, DBCNT1..5, PLLFREQ1 (1D02_3000), ODIVCH0, CMDEN
- `MILB_Header/include/Exs/_jmlexs.h` — EXSTOP @ 1B11_0000 (virtual; phys. на живой плате проверять):
  - XDMACLPCTRL (0x0000), SOFTRESET (0x000C: NFRSTN/BCH/REG, NETSECRST b8, EMCRST b16, RELCRST b24), SOFTRESET2 (0x0010: DEBRSTX_SD3 b1, SD4 b2, PCIE0 b3, PCIE1 b4, USB2VBUS b5, USB2ID b6, USB3VBUS b7, USB3ID b8)
  - INTMSK (0x0014), SIGMON (0x0018 — сигнальный монитор!), DEBEN (0x001C), CDINSMDCTL (0x0020)
  - **RAM_PD (0x1B11_0040)**: RAMPD_SD2 b0(UHS1 WiFi), SD3 b1(UHS2), SD4 b2(UHS1 Card), NF b3, RELC b4, NETSEC b5, **USB2 b6**, **USB3 b7**, PCIE0 b8, PCIE1 b9, EMMC b10. 1 = power-down, 0 = enable.
  - BUSCKSTP (0x0060), NSEC_CKSTP (0x70), EMMC_CKSTP (0x74)
  - USB2 block: USB2_CKCTL 0x200 (HDC_HCLKEN b0 device, HO_HCLKEN b8 host), USB2_RCTL 0x204, **USB2_ANPD 0x208** (ANPD b0 — аналоговый power-down PHY), USB2_HFSEL 0x20C, USB2_FSEL 0x210, USB2_EHCI_SB 0x214, USB2_EHCI_STRAP 0x218, USB2_OHCI_IF 0x21C, USB2_AHB_SLVIF 0x220, USB2_LMODSET 0x224, USB2_PMODSET 0x228, USB2_HPT_CTL 0x22C, USB2_IDVBUSCTL 0x230, USB2_HDMAC1/2 0x238/23C, USB2_DMAFSM1/2 0x240/244
  - USB3 block: USB3_CKCTL 0x280, USB3_RCTL 0x284, USB3_RCV_SNS 0x288, USB3_FSEL 0x28C, USB3_RFC_CTL 0x290, USB3_HO_IF 0x294...
- Драйвер-реализация: `MILB_API/Project/DeviceDriver/Exs/src/dd_exs.c`: Dd_Exs_Set_RAM_PD_Ctrl_USB2/USB3/SDx/NF/NETSEC/PCIE (спинлок + запись бита), заголовок `MILB_API/include/dd_exs.h` строки 1374-1455.
- Прочие хедеры MILB_Header/include: pmc.h, sdramc.h, peripheral.h, uart_csio.h, spi.h, jds* (ISP-макросы: jdspro, jdsr2y, jdsshdr, jdsltm, jdsiip, jdsjp7=кодек, jdsdisp3a, jdscnr, jdsxch, jdsrdma, jdsfpt, jdsme, jdsraw...), exstop.h, arm.h.
- basefw/fj/usb/mwusb4 — стек USB (device/host), storagelib = MSC; fj/device_driver/include: udc.h, i2c.h, spi.h, uart.h, wdog.h, timer32.h, pwm.h, pmu.h, sio.h, pcie_ep/rc.h, slimbus.h, gyroif.h, ipcu.h (меж-ядерный), l1l2cache.h, linux.h.
- basefw/fj: audio (с полным набором хедеров incl. buzzer, pdm), disp (osd_*, mipi.h, hdmi.h, fb_disp.h), movie (h265 SR), imgproc, iq, camera (board/camera), bridge, audio_codec.

## Источник 2: sources/m10v_mono/linux-bsp/linux-4.4.15 (Socionext Linux BSP, ядро m8m-era + mb86s27 dts)
- `arch/arm/mach-milbeaut/pm_domains.c` — genpd "socionext,m8m-pd". СЕКВЕНЦИЯ включения домена USB (строки 128-133):
  1. clk_prepare_enable всех клоков домена
  2. `EXS_SRAM_PD b5 = 0` (EXS base + 0x40, clear BIT(5)) — enable USB SRAM
  3. udelay(1)
  Выключение (213-217): set BIT(5), udelay(1).
  SD0: SOFRESET b8 out of reset → RAMPD b0=0 → udelay(1) → JTSCR+0x20 drive strength. NETSEC: PTP clk enable → RAMPD b4=0 → udelay(1) → SOFRESET b2=0. NF: XDMAC mode → RAMPD b2=0 → udelay(1) (sect 5.2 of EXS pdf!) → NFBOOT → SOFRESETtoggle udelay(2000).
- ВАЖНО: в Linux-BSP битовая карта RAM_PD СДВИНУТА относительно RTOS-хедера M10V (Linux: USB=b5; RTOS M10V: USB2=b6, USB3=b7). mb86s27/m8m — другой чип поколения. Для Z50 (M10V) приоритет — RTOS-хедер, но проверить на живой камере S70L-чтением до/после включения USB в стоке.
- `arch/arm/boot/dts/mb86s27-SDwrite.dtsi`: pd-ctrl reg = top jtscr 0x18000000, gpv 0x29000000, nic 0xf8000000, **exs 0x2B110000**; usb2otg @ 0x2b020000 (0x30000) + 0x2b040000 (0x10000), compatible "socionext,f_usb20hdc_drc_lap" (F_USB20HDC — USB2 OTG core), hdmac "USB-related" @ 0x2b050000, power-domains = <&power 4>.
- `drivers/clocksource/milbeaut-timer.c`, `drivers/dma/milbeaut-xdmac.c`, `drivers/pinctrl/pinctrl-milbeaut.c`, `drivers/pci/mlb_m10v_pci_customer.c` — готовые Linux-драйверы периферии M10V-семейства.

## Источник 3: sources/linux-mainline-milbeaut (mainline-фрагменты: clk-milbeaut.c и пр.)
- clk-milbeaut.c: CLKSEL-таблицы M10V: emmc=CLKSEL1 b28:3, uhs1clk0=CLKSEL1 b3:5 (PLL7), uhs2clk=CLKSEL1 b18:4 (PLL6DIV3), mclk200/mclk400/aclk400=CLKSEL10, aclk300=CLKSEL12, aclk/hclk/pclk=CLKSEL9 (pclk b0:7, hclk b7:5, hclkbmh b12:4, aclk b20:4, aclkexs b16:4); CLKSEL9/10 требуют доп. последовательность записи (строки 507-510).
- milbeaut-m10v.dtsi: "socionext,sc2000a", 4x Cortex-A7 @ reg 0xf00-0xf03, SMP enable-method "socionext,milbeaut-m10v-smp" (см. platsmp.c —_auxiliary_core_boot addr для второго ядра), timer clock-frequency 40MHz.

## Значение для Z50
- «Выключатель» USB-RAM найден на уровне имен: EXS RAM_PD (0x1B11_0040) бит USB2 (b6 по RTOS-хедеру M10V; b5 в m8m-коде Linux — проверить) + USB2_ANPD (0x1B11_0208) + USB2_CKCTL (0x1B11_0200) + CLKSTOP2 UHS1/UHS2 (0x1D02_1058).
- Последовательность оживления: enable клоки (CLKSEL/UHS*) → RAM_PD бит=0 → udelay(1) → SOFTRESET2 DEBRSTX (VBUS/ID) → контроллер (0x2B02_0000 f_usb20hdc).
- SIGMON @ 0x1B11_0018 — мониторинг сигналов через EXS (пригодится для отладки).
