# Заметки агента zve10 (r44-исследование, 2026-11-23)

[English version](zve10-findings.md)

> Архивный документ. Первоисточник: Z:\proshivka\mv10\tmp\usb43-2026-11-23\zve10\FINDINGS-RU.md.


Полный отчёт — в финальном сообщении агента. Здесь — выжимка для следующего.

## Sony ZV-E10 (CXD90045, GPL 2.02) — bring-up USB f_usb30dr

Файлы: `sources/sony-zve10-gpl-2.02/src/linux-kernel/drivers/usb/f_usb/{usb_otg.c,usb_otg.h,usb_otg_reg.h}`.

Порядок в probe (usb_otg.c:304-328, канал FUSB_CLKRST_3_CH) и дубль в resume (1398-1420):
1. REFCLK: OTG+0x100 бит 16 (REF_SSP_EN, только SS) — OTG-блок 0xF2920000.
2. IPRESET2_SET бит 9 (PRST_USB30 = ARESETN линка) — CLKRST_3 0xF29000C4.
3. IPCLKEN1_SET бит 14 (USB30DRD_ACLK) — CLKRST_3 0xF2900034. ← ГЕЙТ ACLK
4. TXVREFTUNE=3 (PCNTL1, additional+0x0 = 0xF0400000, RMW верхних бит).
5. IPRESET2_SET бит 10 (PHY), чтение, 1 мс (FUSB_IPRESET_MS_TIME).
6. GUSB3PIPECTL = 0x11080002 (global 0xC2C0).
7. ADPADDR=0x1026 / ADPDATA=1 (additional+0x11080/+0x11084 → 0xF0511080/84; RX_SCOPE_LFPS_EN).
8. SUSPHY-парковка: GUSB3PIPECTL |= 1<<17, GUSB2PHYCFG |= 1<<6.

dwc3 probe (core.c) клоков НЕ трогает: DCTL.CSFTRST → GCTL CORESOFTRESET → GCTL (scaledown). При resume
звонит fusb_otg_resume_initial_set() (= пп.1-8). DT нет (platform_device): DWC3 @0xF0200000 (1M) + IRQ.
Каналы UDIF (udif/platform.c:387-440): otg=0xF2920000(3K), host=0xF0200000(32K), gadget=+0xC700,
global=+0xC100, add=+0x20000(128K), clkrst3=0xF2900000(4K), VBUS/ID IRQ.
До ядра всё ставит bootloader: в ядре больше НИКТО не пишет CLKRST_3 (grep: только usb_otg.c; PCIe —
IPCLKEN1 биты 20/22/24/28; UART — IPCLKEN4). NIC/QoS/GPV/MXIC/SRAM-PD в GPL-дереве НЕТ вообще.

## M10V (m10v_ca7_rtos, «розетт-камень»+) — ЧТО НОВОГО

- **USB3_CKCTL (0x1B110280) бит 0 = ACLKEN** (_jmlexs.h:474-478) — гейт ACLK USB3 у m10v!
  USB3_RCTL +0x284 (SFTRST b0, PHY_RESET_N b8), RCV_SNS +0x288, FSEL +0x28C, RFC_CTL +0x290
  (REF_SSP_EN b0 / REF_USE_PAD b8), HO_IF +0x294, JT_ADJ +0x298, IDVBUSCTL +0x2A0.
- RAM_PD = EXSTOP+0x40 (RAMPD_USB2 b6, RAMPD_USB3 b7; 1=power-down).
- DEBRSTX = EXSTOP+0x10 (USB3VBUS b7, USB3ID b8). BUSCKSTP +0x60 — USB НЕТ.
- **GPV (JMLEXS) @0x19000000 (__jmlexs.h:329-369)**: REMAP +0 (RM 8 бит; REMAP_USB3 = бит 4!);
  **M_Usb3_r_ib = 0x19003000**: FMIB fn_mod_iss_bm +0x8, FM2 fn_mod2 +0x24, FML fn_mod_lb +0x2C,
  FM fn_mod +0x108 (у части мастеров ещё WT wr_tidemark +0x40, AC ahb_cntl +0x44);
  EMMC 0x4000, UHS2 0x5000, Mxic1 0x6000, Mxic2 0x7000, XDMAC 0xB000, NF 0xC000, PCIe0/1 0xD000/0xE000,
  NicPeriAHB 0xF000, NicBmAHB1 0x10000, NicBmAHB2 0x13000; S-мастера 0x42000-0x53FFF (Usb2 EHCI 0x51000,
  OHCI 0x52000); IB8/13/12/9 0xC3000/0xC5000/0xC8000/0xC9000. Драйвер: MILB_API/include/dd_gpv.h +
  Project/DeviceDriver/Exs/src/dd_gpv.c + тест ct_dd_gpv.c (команды m_usb3_r_ib fmib/fm2/fml/fm).
- **⇒ Z50-таблица EG 0x103314b8 (блоки 0x28002000-0x280C5000, смещения 0x8/0x24/0x28/0x2C/0x40/0x44/0x108)
  = РОВНО этот GPV-набор ⇒ Z50 GPV база = 0x28000000, layout как m10v ⇒ 0x28003000 = M_Usb3_r_ib!**

## dwc3-sn.c (m10v_mono, mlb01/SC2000=GR III)

glue = EXSTOP+0x280 (DT: reg 0x1b110280 0x24 «reg-glue»; compatible socionext,usb3mlb01,f_usb30dr_fp):
CKCTL=1 → пауза → RFC_CTL=1 → RCTL=0x101; PM resume: 0x1b110040 &= ~0x80 (RAM_PD USB3).
DWC3 @0x19C00000. Ни clocks, ни resets в DT. При remove/suspend: RCTL=0, RFC_CTL=0, CKCTL=0.

## hypoxic_GP2 (4.19)

- m10v.dtsi: usb30 compatible socionext,f_usb30dr_fp_m10v; resets = <&reset 5>, <&reset 6>
  («reset», «hif») → reset-exstop.c (EXSTOP 0x1b110000+0x1b110040): USB_RESET = mlb01_usb3_reset
  = CKCTL 1 → пауза → RFC_CTL 1 → RCTL 0x101 → RAM_PD(0x1b110000+0?⚠) &= ~BIT(7); USB_HIF = JT_ADJ &= ~BIT(16).
  ⚠ в 4.19 rc->base = res0 = 0x1b110000 ⇒ RAM_PD пишет в 0x1b110000+0x0 (расхождение с dwc3-sn 0x1b110040).
- dwc3: clocks = <&clk M10V_USB3CLK_ID(=11)>, dummy, dummy («ref», «bus_early», «suspend»); в clk-milbeaut.c
  «usb3» = fixed factor 1/1, гейтов у m10v НЕТ (m10v_gate_factor_data отсутствует; CLKSTOP1=0x54 задан, но не используется).
- **Karine (в том же дереве)**: clk-milbeaut-karine.c:330 **aclk_usb = CLKSTOP(15) бит 26** (KARINE_CLKSTOP1=0x200),
  hclk_usb = CLKSTOP(15) бит 16; гейт = 2 бита (стоп+триггер, CLK_GATE_SET_TO_DISABLE, writing reg |= BIT(n+1)).
  reset-milbeaut-karine.c: RAMBASE 0x0D150700 RAMSLP +0x4 / RAMSD +0x14, бит 3 = USB3 (ram_shutdown);
  EXS 0x1BA00000: UL_RSTX +0x600 (SSPHY b2/FMPHY b1/RSTX b0), UL_IOCNT +0x604 (VBD/VB биты);
  USB2GRU 0x19893000 (CKCTL b0 HDC/b8 HO, RCTL b0/b8, ANPD, LMODSET, HDMAC1/2=0x300).
  Гейт-семантика CLKSTOP (clk-milbeaut.c:840-864): enable = clear bit N, set bit N+1.

## mainline m10v (linux-mainline-milbeaut)

USB3 НЕТ вообще (dwc3-milbeaut.c не апстримнут, в milbeaut-m10v.dtsi узла usb30 нет).

## Веб

- f_usb30dr / USB30DRD_ACLK / IPRESET2 / usb3mlb01 / M10V_USB3CLK в открытом вебе НЕ найдены
  (кроме уже имеющихся Sony GPL и vendor-деревьев). «USB30DRD» встречается только в Samsung Exynos
  itmon (github.com/ianmacd/d2s) — другой SoC, не наш IP.
- Sony GPL для A6400/6100/6600 (тот же CXD90045) доступны через sony.com/electronics/source-code —
  то же дерево, нового не даст. Sigma fp/fpL — GPL-выгрузки нет (Snapdragon, не наш IP).
- grep.app закрыт Vercel-checkpoint; gh CLI отсутствует.

## ТОП-кандидаты r44 (обоснование в финальном отчёте)

1. GPV-таблица EG 0x103314b8: применить в ядре записи в 0x28003000 (M_Usb3_r_ib: +0x8 FMIB, +0x24 FM2,
   +0x2C FML, +0x108 FM) и остальные блоки таблицы. Приоритет №1 — «выключатель» issuing мастера.
2. REMAP 0x28000000: EG-значение (boot 7 → EG 0xF; бит 3 = USB) — сверить запись EG (слово vs RMW).
3. ACLKEN-аналог: m10v = EXSTOP+0x280 b0. Z50-кандидаты: 0x04281280 (если EXSTOP=0x04281000) или
   слово в блоке 0x2B100000 (там RCTL=0x101 в стоке; EG пишет +8/+C/+4 до 0x101 — см. трассу).
   Плюс повтор RAM_PD-проб: 0x04281048 &= ~0x80 с проверкой GDBGBMU/GEVNTADR (r27-шаг 4 не дошёл).
