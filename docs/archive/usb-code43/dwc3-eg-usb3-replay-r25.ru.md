# EG 2.60 USB3 init — полный упорядоченный replay для SAPP r25

[English version](dwc3-eg-usb3-replay-r25.md)

> Архивный документ. Первоисточник: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\dwc3\eg-usb3-replay-r25.md.

# Источник: декомпил <workspace>/firewere/firmware/auto/services/ptp/
#   FUN_1036aed8 (USB init) -> FUN_10369890 (core init) -> FUN_103697ca (glue/PHY)
#   + boot-трейс dump-1/eg_boot_mmio_trace.txt (pc=1002bda4/bdac/c308)
# Формат: PA = значение | маска-операция. Сверка со стоком: pg-dump6, usb-dump2/3 (S70L, USB работает).

## A. Boot (до всего остального; pc из трейса)
0x04264000  = 0x21                      ; PLL-блок, SAPP уже 0x21 (совп.)
0x04264020  = 0x153b0803                ; !!! SAPP имеет 0x15080803 — биты 16,17,20,21 различаются
0x04281020  = 0x90000                   ; GPIO-блок +0x20; сток позже = 0x10101
# RAM_PD/CLKSTOP доменов: в boot-модуле через FUN_101d95d2: банк0=0x04281058, банк1=0x0428105C,
# бит 1<<(desc&0xFF). Дескриптор USB-домена — выводит параллельный агент; тест-свип в гипотезах.

## B. FUN_103697ca — glue/PHY (порядок строгий)
0x2AA20000  = (v & ~0xF) | 3            ; CKCTL -> 0x403 (сток 0x403)
0x2B100000 |= 0x100  ; FUN_10330770(h,0,1) assert; dly 1ms; затем &= ~0x100 (release) -> сток 0x101
0x2AA0C2C0 &= ~0x00058000               ; GUSB3PIPECTL0: сброс битов 15,16,18 -> 0x11080002 (сток 0x110a0002)
0x2AA31080  = 0x1026                    ; PHY
0x2AA31084  = 1                         ; PHY
0x2AA0C704  = (v & 0x5FFF1E00) | 0x40000000 ; DCTL.CSFTRST (bit30), поллинг до самоочистки (<=1000 итераций по 1ms)
                                         ; !!! наш лоадер ЭТО ШАГ ПРОПУСКАЕТ
0x2AA20008  = (v & ~0x3F) | 0x10 & ~0x80000040 ; RCV_SNS -> 0x10 (сток 0x10)

## C. FUN_10369890 — core init (после B)
DGCMDPAR 0x2AA0C710 = 0
DGCMD    0x2AA0C714 = 0x0A | 0x400 (CMDACT) ; DGCMD 10 param 0; поллинг CMDACT (сток: DGCMD=0xA)
0x2AA0C10C &= 0xCFF81FFF                ; GRXTHRCFG -> сток 0x08400000
0x2AA0C400  = <DDR addr event buffer>   ; у EG 0xC95C8C00 (его DDR); у Linux — dma-буфер ядра; RAM-домен должен быть жив!
0x2AA0C404  = 0
0x2AA0C408  = (v & 0x7FFF0000) | 0x400  ; GEVNTSIZ = 0x400 (1KB; у ядра 4KB — ок)
0x2AA0C40C  = 0                          ; GEVNTCOUNT
0x2AA0C110  = (v & 0x63DC7) | 0x2EE00000 ; GCTL -> 0x2EE02004: PRTCAP=dev, RAMCLKSEL=BUS(0), U2RSTECN(bit16)=0!
                                         ; SAPP сейчас 0x2EE12004 (U2RSTECN=1 от reset default)
0x2AA0C12C  = (v & 0x3FFFFF) + 0xA400000 & 0xFFE3FFFF ; GUCTL -> 0x0A404010 (SAPP уже так, reset default)
0x2AA0C11C  = (v & 0x3EFF81FF) | (cfg_bit24<<24) ; GUCTL1 -> 0x00040002 (SAPP 0x5040002: лишний bit26)
0x2AA0C700  = (v & 0xFFFFFFF8) [+4 если FULLSPD] & 0x1BFF007 ; DCFG -> init 0x00480x00 (SAPP 0x920800)
0x2AA0C704  = (v & 0xC0FF141E) | 0xF00000 ; DCTL (RUN/STOP=0 на этом этапе; RUN/STOP ставится по VBUS)
GUSB2PHYCFG 0x2AA0C200 = (v & 0xE1FEBECF) | 0 ; SUSPHY(bit6), ENBLSLPM(bit8) сброшены (FUN_1036941e(0))
DCFG 0x2AA0C700 = (v & 0x1BFF3FF) | 0   ; DCFG.LPM_CAP(bit22)=0 на init
0x2AA0C708  = 0x25F                     ; DEVTEN (главное отличие от ядра: +bit3 ULSTCNGEN; ядро 0x257)
DEPCMD EP0 0x2AA0C80C = 9 | 0x400       ; DEPSTARTCFG (FUN_103694da: вокруг команды снять/вернуть
                                        ;   GUSB2PHYCFG.SUSPHY/ENBLSLPM; поллинг CMDACT)
; FUN_103695de(0,0): SETEPCONFIG EP0-out (блок 0x2AA0C800: PAR2@800, PAR1@804, PAR0@808, CMD@80C)
; FUN_103695de(1,0): SETEPCONFIG EP1-in  (блок 0x2AA0C810)
; FUN_1036abea(0)/(1): DEPCMD=2|0x400 (ENDTRANSFER), DEPCMDPAR2=1, PAR1=PAR0=0, на EP0 и EP1
;   (Linux-драйвер делает SETEPCONFIG/STARTTRANSFER сам — правильная раскладка DEP_BASE=0xC800+0x10*n
;    подтверждена таблицами EG 0x1062A1FC..0x1062A2BC и mainline v6.1 core.h — совпадает)

## D. Connect (FUN_1036a4f8 по VBUS -> FUN_1036ab4a)
0x2AA0C704 |= 0x80000000                ; DCTL.RUN_STOP (ядро делает само на udc_start)

## Проверено по стоковым дампам (S70L, USB работает):
- GEVNTADRLO=0xC95C8C00, GEVNTSIZ=0x400, TRB-кольца 5 EP в DDR 0xC95C7420..0xC95C8460 (шаг 0x410)
- DALEPENA=0x9B (физ. EP 0,1,3,4,7), DEPCMD EP0..EP4: XferRscIdx 0..4
- EP-регистры 0xC800+0x10*n — RAM-backed, под SAPP не держат запись (r18/r19)

## Первоисточники

- `<workspace>` — рабочее пространство исследований [`Z:\proshivka`](https://github.com/n510z/z50-open-gate/blob/main/collection/README.ru.md) (в репозиторий не входит).
