# Z50 PLAN-B: второй USB2 device-контроллер (f_usb20hdc) — технический справочник

[English version](planb-udc-reference.md)

> Архивный документ. Первоисточник: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\round2\planb\udc_reference.md, 2026-11-22.

Собрано 2026-11-22, round2/planb. Только чтение источников; камера не тронута.

## 1. Источники семантики (все локально, проверено чтением)
- <workspace>/mv10/sources/m10v_mono/linux-bsp/linux-4.4.15/drivers/usb/gadget/udc/sn_usb20_udc.c
  (автор Jassi Brar, Linaro; driver_name = "f_usb20hdc_drc"; 2064 строк)
- <workspace>/mv10/sources/m10v_mono/linux-bsp/linux-4.4.15/drivers/usb/socionext_drc/f_usb20hdc_phy.c (+ -hcd/-udc)
- <workspace>/mv10/sources/m10v_mono/linux-bsp/linux-4.4.15/include/linux/platform_data/f_usb20hdc.h (полная карта HDC_* + LAPREG_*)
- <workspace>/mv10/sources/m10v_mono/linux-bsp/linux-4.4.15/drivers/reset/reset-exstop.c (m10v exstop: RAM_PD/USB2-глюе init)
- <workspace>/mv10/sources/m10v_mono/linux-bsp/linux-4.4.15/arch/arm/boot/dts/sc2000.dtsi (usb20dev@0x1b050000! family M10V)
- <workspace>/mv10/sources/m10v_mono/linux-bsp/linux-4.4.15/arch/arm/boot/dts/mb86s27-linux.dtsi (usb2otg@0x34000000, reg 0x2b020000 0x31000 + 0x2b040000)
- <workspace>/mv10/sources/m10v_mono/linux-bsp/linux-4.4.15/arch/arm/configs/milbeaut_defconfig:253 CONFIG_USB_GADGET_SN_LAP=y (GR III реально использует UDC)
- <workspace>/mv10/sources/m10v_mono/linux-bsp/linux-4.4.15/drivers/usb/dwc3/dwc3-sn.c (RAM_PD glue+0x40, бит 0x80=USB30)
- mainline: torvalds/linux master + v4.9 drivers/usb/dwc3/core.h, debugfs.c (GDBGLSPMUX/GDBGLSP)

## 2. Карта регистров f_usb20hdc (HDC = ядро, LAP = «lap»-страница)
Регистры ядра (база UDC):
- 0x000 CONF: bit0 BYTE_ORDER, bit1 BURST_WAIT, bit2 SOFT_RESET (само-сброс, spin-wait)
- 0x004 MODE: bit0 HOST_EN, bit1 DEV_EN, bit2 DEV_INT_MODE, bit3 ADDR_LD_MODE
- 0x008 INTEN: bit0 HOST, bit1 DEV, bit2 OTG, bit3 PHY_ERR, bit4 CMD, bit(8+ch) DMA ch, bit(16+ep) DEV_EP
- 0x00C INTS (W1C): те же позиции
- 0x040..0x7C EPCMD(n)=0x40+4n (16 EP): START 0 / STOP 1 / INIT 2 / BUFWR 3 / BUFRD 4 / STALL_SET 5 / STALL_CLR 6 /
  TOGGLE_SET 7 / TOGGLE_CLR 8 / NULLRESP 9 / NACKRESP 10 / RDYI_INTEN 12 / RDYO_EMPTY_INTEN 13 / PING_INTEN 14 /
  STALLED_INTEN 15 / NACK_INTEN 16 / DIR_IN 25 / BNUM 26(2) / ET 23(2) / HIBAND 28(2); бит31 busy (hdc_cmd0_spin)
  volatile-маска при записи: ~(0x1f<<18 | 0x1ff<<0), ручное восстановление nacken/stallen/pingen/emptyen/readyen из EPCTRL
- 0x100 PORTSC: bit2 POWER_RHS (RO), bit21 POWER_CTL_REQ, bit22 POWER_REQ (vbus)
- 0x200 DEVC: bit2 REQRESUME, bit3 RMTWKUP, bit5 DISCONNECT (d+ pullup off), bit16 PHYSUSP, bit24 SUSPENDE_INTEN,
  bit25 SUSPENDB, 26 SOF, 27 SETUP, 28 USBRSTE, 29 USBRSTB, 30 STATUS_OK, 31 STATUS_NG INTEN
- 0x204 DEVS (RO): bit0 SUSPEND, bit1 BUSRESET, bit16 PHYRESET, bit17 CRTSPEED (1=FULL)
- 0x208 FADDR: bit0..6 FUNC_ADDR, bit8 DEV_CONFIGURED
- 0x300 OTGC: bit7 DM_PULL_DOWN, bit8 DP_PULL_DOWN
- 0x310 OTGSTS: bit10 VBUS_VLD (SMOKING GUN при воткнутом кабеле)
- 0x314 OTGSTSC: bit6 ID_C, bit0 TMROUT_C, bit10 VBUS_VLD_C (W1C)
- 0x318 OTGSTSFALL bit10 VBUS_VLD_FEN; 0x31C OTGSTSRISE bit10 VBUS_VLD_REN; 0x320 OTGTC bit0 START_TMR; 0x324 OTGT 16-бит таймер
- 0x400+0x20n SN_UDC_DMA(n): 0x0 DMA_C (bit0 START, 1 BUSY, 2 MODE, 3 SEND_NULL, 4 DMAINT, 5 SPR, 8-11 DMAEP, 16-26 BLKSIZE),
  0x4 DMA_S (bit1 SHORT_P), 0x8 DMATCI, 0xC DMATC
- 0x500 TESTC: bit0 TESTP, 1 TESTJ, 2 TESTK, 3 TESTSE0NAK
- 0x8000+4n EPCTRL(n): bit0 EP_EN, 6-7 APPPTR, 8-9 PHYPTR, 10 EMPTY, 11 FULL, 12 STALL, 17 NACKRESP, 18 READY_INTEN,
  19 EMPTY_INTEN, 21 STALL_INTEN, 22 NACK_INTEN, 26 RDYI_RDY_INT, 27 EMPTY_INT, 30 NACK_INT
- 0x8040+4n EPCONF(n): bit0..12 BASE, 13..23 SIZE, 24..28 COUNTIDX
- 0x8080+4n EPCOUNT(n): bit0..10 APPCNT, 16..26 PHYCNT
- 0x8100 EP_SRAM_LOC: EP SRAM 8KB (EP_SRAM_SZ 0x2000); EP0 = 128 B at 0x8100, EPn = (0x2000-128)/2
- вариант LAP (f_usb20hdc_drc_lap, GR III/mb86s27): +0x10000 CLKCTRL (bit0 HCKEN, bit1 PCKEN), +0x10004 RSTCTL (bit0 SFTRST),
  +0x10008 ANPDCTL (bit0 = PHY powerdown), +0x11000 IDVBUSSEL (bit0: 0=macro drives, 1=usb core), +0x11004 IDVBUSCTL
  (bit1 ID_PULLUP, bit0 VBUS_CLIP), +0x11008 IDVBUSDET (bit1 ID_DET_STATE, bit0 VBUS_DET_STATE)

## 3. Глюе m10v-стиля (exstop-блок; на GR III база 0x1B110000)
+0x00C SOFTRESET; +0x040 RAM_PD (bit5 NETSEC, bit6 USB2(D_RAMPD_USB2), bit7 USB30, bit10 EMMC); +0x070 NSEC_CKSTP
USB2-глюе +0x200..+0x247 (48 байт, sc2000.dtsi "glue"):
+0x200 CKCTL, +0x204 RCTL, +0x208 ANPD, +0x20C HFSEL (1=host, 0=device), +0x210 FSEL, +0x214 EHCI_SB, +0x218 EHCI_STRAP,
+0x21C OHCI_IF, +0x220 AHB_SLVIF, +0x224 LMODSET, +0x228 PMODSET, +0x22C HPT_CTL, +0x230 IDVBUSCTL,
+0x238 HDMAC1, +0x23C HDMAC2, +0x240 DMAFSM1, +0x244 DMAFSM2
USB3-глюе +0x280 (dwc3-sn.c): +0x280 CKCTL, +0x284 RCTL, +0x288 RCV_SNS, +0x28C FSEL, +0x290 RFC_CTL, +0x294 HO_IF,
+0x298 JT_ADJ (bit16 USB3_OVRCUR_EN), +0x2A0 IDVBUSCTL
Init UDC device-mode (reset-exstop.c: mlb01_udc2_reset, цитаты):
  ANPD=0; CKCTL=1; RCTL=1; HDMAC1=0x300; HDMAC2=0x300;
  [CCU 0x1d021000] +0x88 = 2<<16 (EXSAP), 2<<14 (EXSAH); +0x58 = 2<<18 (EXSAX); udelay(1);
  HFSEL=0 (device); IDVBUSCTL=0x01000000; (pinmux PUDCR/PUDER/EPCR/DDR @0x1d022000 0x42c/0x32c/0x22c/0x12c)
  RAM_PD &= ~BIT6; udelay(1); ANPD=0; CKCTL|=0x100; udelay(1); LMODSET=4; RCTL|=0x100;

## 4. Что нашлось на Z50 (доказательства)
- EG (eg1630_026000.bi): литералы 0x04281138-0x0428114C И 0x04281238-0x0428124C (пары через 0x100),
  принадлежат USB-домену (ресурс 0xE8 — таблица 0x11C2BCB8: [0xE8][6 пар regs][0x152...], и 0x11D14328).
  Это m10v-глюе USB2 (HDMAC1/2/DMAFSM1/2 и +0x248/24C).
- UDC-core в EG НЕ упоминается (нет литералов/строк f_usb20*, udc, usb20) — EG/DWC3-only.
- Кандидаты ядра UDC из pg-dump6 (<workspace>/линукс/out/debug-s70l/pg-dump6):
  * 0x2AA31000: +0x4=0x2A (MODE: DEV_EN|DEV_INT_MODE|ADDR_LD_MODE!), +0x8=0x08030300 (INTEN: DMA ch0/1 + EP0/1 + EP15),
    +0xC=0x0900 (INTS), +0x10=0x2A729040, +0x14=0x4100F000 (или HDMAC: DMACA/DMACB ch1), +0x80=0x1026/+0x84=1 (ch8),
    +0x100=0x1000 (PORTSC bit12?), +0x104=0xAA, +0x108=0x40; CONF=0; OTGC(+0x300)=0; OTGSTS(+0x310)=0 (кабель был вынут)
  * 0x2AA30000: +0x0=0x1 (CONF BYTE_ORDER?); 0x2AA20000: +0x0=0x403, +0x4=0x1C1C7F05, +0x8=0x10 (смысла HDC не даёт)
  * 0x2AA21000/0x2AA22000/0x2AA32000 — разреженные страницы.
- RAM_PD-подобные слова (pg-дамп 0x04280000?? НЕТ — dump-1/gpio_04281_full.bin = 0x04281000-0x042810FF):
  +0x40=0xDD900900, +0x44=0xB03DB08A (bit7=1), +0x48=0x00000080 (ровно USB30_RAM_PD 0x80!), +0x4C=0x300BBBBB.
  r25 чистил 0x04281058/5C — в дампе +0x58/+0x5C = 0 (и так нули!) → «RAM_PD=0 не помог» объяснимо.

## 5. План пробы UDC на камере (r28-предложение)
1) Дамп 0x2AA20000-0x2AA3FFFF целиком (64К, слова), с кабелем и без: OTGSTS bit10 (VBUS) на базах 0x2AA30000/0x2AA31000/0x2AA20000.
2) Тест SRAM: write-pattern в base+0x8100..base+0x82FF (EP SRAM 8K у f_usb20hdc; UDC существует => SRAM держит).
   Кандидаты base: 0x2AA30000, 0x2AA31000 (SRAM тогда 0x2AA38100/0x2AA39100), 0x2AA20000 (0x2AA28100).
3) Тест CONF SOFT_RESET (bit2 self-clearing): W(base+0)=0x4, spin-read → 0 = живое ядро.
4) Тест MODE: W(base+4)=0x2 (DEV_EN) → readback.
5) Если ядро найдено: полный init = reset-exstop mlb01_udc2_reset (глюе) + sn_usb20_udc (ядро).

## 6. DWC3 RAM-слайс (задача 3)
- GHWPARAMS7 (0xC15C) = 0x0485054E: RAM1_DEPTH=0x054E=1358 слов (5432 Б), RAM2_DEPTH=0x0485=1157 слов (4628 Б) ≈ 10 КБ.
  Окно 0x2AA10000-0x2AA1FFFF (64К) >> размеров RAM → это «просмотр» RAM через шину, читает нули = RAM-клок-домен мёртв.
- Дебаг-порт RAM: GDBGBMU (0xC16C)=0x20300000, GDBGLSPMUX (0xC170)=0x003F0000, GDBGLSP (0xC174)=0x30000001 — читаются
  НЕ-нулями → LSP-порт частично жив. Тест живости RAM-слайса: запись GDBGLSPMUX индексов + чтение GDBGLSP: если
  слова меняются от индекса — RAM читается; если константа — RAM-путь мёртв.
- GDBGLTSSM (0xC164)=0x00000000 при живом линке → LTSSM-дебай тоже в мёртвом домене (косвенное подтверждение).
- GCTL (0xC110) = 0x2EE02004: bits[31:19] PWRDNSCALE=1500; bit16 U2RSTECN=0 (сток) / 1 (SAPP 0x2EE12004); bits[13:12]
  PRTCAPDIR=2 (DEVICE); bits[7:6] RAMCLKSEL=0 (BUS); bit11 CORESOFTRESET=0; bit10 SOFITPSYNC=0; bits[5:4] SCALEDOWN=0;
  bit3 DISSCRAMBLE=0; bit2 U2EXIT_LFPS=1; bits1/0=0. Биты 17,15,14,9,8,18 не определены в mainline/xlnx (0 в обоих).
  РАМ-битов в GCTL НЕТ (никаких «RAM access enable»/CSOSTNPWR в mainline core.h/v4.9/xlnx-фрагменте).
- GUCTL (0xC12C)=0x0A404010 → REFCLKPER[31:22]=0x29=41 (≈24МГц ref clk) — валидно.
- GUCTL1 (0xC11C)=0x00040002 → bit17 PARKMODE_DISABLE_SS + bit1 (в mainline не определён).
- Известные мертвенные регистры = ВСЕ адреса/пороги DMA-стороны (GEVNTADR*, DEPCMDPAR*, DEPCMD, GTXTHRCFG/GRXTHRCFG,
  GCTL.U2RSTECN) → мёртв именно AXI-master/BMU-домен (Bus Master Unit + его RAM1/RAM2), не линк/UTMI.
- Вендорские действия, которых нет в mainline: dwc3-sn.c warp_resume: RAM_PD(glue+0x40) &= ~0x80 (USB30) после
  sn_dwc3_reset (CKCTL=1, RFC_CTL=1, RCTL=0x101). = КАЛИБРОВОЧНАЯ ПОСЛЕДОВАТЕЛЬНОСТЬ ДЛЯ Z50-глюе.

## 7. RIb/GPV (задача 2)
- В EG нет ни строк, ни драйверов GPV/RIb; USB-драйвер EG (0x10369xxx) трогает ТОЛЬКО 0x2AA0Cxxx.
- 0x2AA0A000-0x2AA0BFFF (страница «моста перед 0xC000») — НОЛЬ литералов в EG.
- 0x1900xxxx — шум (float-мантиссы, audio/BT-регионы); GP1-стиль IoGpvMUsb3RIb 0x19003000 на Z50 не наблюдается.
- Вердикт: «второго окна» через GPV-мост на Z50 EG не использует; проверка возможна только эмпирически (r27 дамп 0x19000000-FFFF).

## 8. Карта USB-блоков Z50 (задача 4)
- 0x2AA00000 DWC3 (GSNPSID 0x5533290A v2.90a), окно ≥64К, globals +0xC100-0xC8FF, RAM-окно +0x10000.
- 0x2AA30000-0x2AA32FFF: ЖИВОЙ блок (кандидат UDC-ядра f_usb20hdc или его HDMAC; см. §4-5).
- 0x2AA20000-0x2AA22FFF: слабые страницы (не идентифицированы).
- 0x2A810000/0x2A811000: generic bus-window модуля 0x1052 (копир 8/16/32, attr 0x80000002/3) — НЕ USB.
- 0x04281000: системный блок exstop-стиля: гейты доменов +0x20-0x30, RAM_PD-подобные +0x40-0x4C, ПАРЫ USB2-глюе
  +0x138..+0x14C ↔ +0x238..+0x24C (ресурс 0xE8).
- 0x04280000: CCU-подобный (CLKSTOP +0x78-0x88; pg-дамп живой: +0x34=0x50000000 и т.д.).
- 0x04282000-0x0428243C: USART/GPIO внешнего MCU (ExMcuDriver, hw_map_ext.h) — НЕ USB.
- 0x04287000: mailbox (протокол 0xA1).
- 0x04264000: PLL (сток 0x153B0803 @+0x20).
- 0x0426F000: EXMCU GPIO (4 порта по 0x100).
- 0x2B000000: EXIU (pg: +0x4=0x34, +0x10=0x1D1D); 0x2B100000: +0x0=0x101/+0x8=1 (разреженный, ресурсный?); 0x2B200000:
  плотный блок 33 слова (0x7F7F0000-паттерны — audio/codec? не USB).
- EHCI/OHCI-литералов в EG нет — хост-стека в EG нет (USB-хост камере не нужен).

## Первоисточники

- `<workspace>` — рабочее пространство исследований [`Z:\proshivka`](https://github.com/n510z/z50-open-gate/blob/main/collection/README.ru.md) (в репозиторий не входит).
