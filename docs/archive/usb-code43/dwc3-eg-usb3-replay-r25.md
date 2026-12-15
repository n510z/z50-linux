# EG 2.60 USB3 init — the complete ordered replay for SAPP r25

[Русская версия](dwc3-eg-usb3-replay-r25.ru.md)

> Archival document. Original: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\dwc3\eg-usb3-replay-r25.md.

# Source: the decompiled code <workspace>/firewere/firmware/auto/services/ptp/
#   FUN_1036aed8 (USB init) -> FUN_10369890 (core init) -> FUN_103697ca (glue/PHY)
#   + the boot trace dump-1/eg_boot_mmio_trace.txt (pc=1002bda4/bdac/c308)
# Format: PA = value | a mask operation. Cross-checked against the stock firmware: pg-dump6, usb-dump2/3 (S70L, USB works).

## A. Boot (before everything else; the pc from the trace)
0x04264000  = 0x21                      ; the PLL block; SAPP already has 0x21 (a match)
0x04264020  = 0x153b0803                ; !!! SAPP has 0x15080803 — bits 16,17,20,21 differ
0x04281020  = 0x90000                   ; the GPIO block +0x20; the stock later = 0x10101
# The RAM_PD/CLKSTOP of the domains: in the boot module via FUN_101d95d2: bank0=0x04281058, bank1=0x0428105C,
# the bit 1<<(desc&0xFF). The descriptor of the USB domain — a parallel assistant derives it; a test sweep is in the hypotheses.

## B. FUN_103697ca — glue/PHY (the order is strict)
0x2AA20000  = (v & ~0xF) | 3            ; CKCTL -> 0x403 (stock 0x403)
0x2B100000 |= 0x100  ; FUN_10330770(h,0,1) assert; dly 1ms; then &= ~0x100 (release) -> stock 0x101
0x2AA0C2C0 &= ~0x00058000               ; GUSB3PIPECTL0: clearing bits 15,16,18 -> 0x11080002 (stock 0x110a0002)
0x2AA31080  = 0x1026                    ; PHY
0x2AA31084  = 1                         ; PHY
0x2AA0C704  = (v & 0x5FFF1E00) | 0x40000000 ; DCTL.CSFTRST (bit30), polling until it self-clears (<=1000 iterations of 1ms)
                                         ; !!! our loader SKIPS THIS STEP
0x2AA20008  = (v & ~0x3F) | 0x10 & ~0x80000040 ; RCV_SNS -> 0x10 (stock 0x10)

## C. FUN_10369890 — core init (after B)
DGCMDPAR 0x2AA0C710 = 0
DGCMD    0x2AA0C714 = 0x0A | 0x400 (CMDACT) ; DGCMD 10 param 0; polling CMDACT (stock: DGCMD=0xA)
0x2AA0C10C &= 0xCFF81FFF                ; GRXTHRCFG -> stock 0x08400000
0x2AA0C400  = <DDR addr event buffer>   ; in EG 0xC95C8C00 (its DDR); in Linux — the dma buffer of the kernel; the RAM domain must be alive!
0x2AA0C404  = 0
0x2AA0C408  = (v & 0x7FFF0000) | 0x400  ; GEVNTSIZ = 0x400 (1KB; the kernel has 4KB — fine)
0x2AA0C40C  = 0                          ; GEVNTCOUNT
0x2AA0C110  = (v & 0x63DC7) | 0x2EE00000 ; GCTL -> 0x2EE02004: PRTCAP=dev, RAMCLKSEL=BUS(0), U2RSTECN(bit16)=0!
                                         ; SAPP now has 0x2EE12004 (U2RSTECN=1 from the reset default)
0x2AA0C12C  = (v & 0x3FFFFF) + 0xA400000 & 0xFFE3FFFF ; GUCTL -> 0x0A404010 (SAPP is already like that, a reset default)
0x2AA0C11C  = (v & 0x3EFF81FF) | (cfg_bit24<<24) ; GUCTL1 -> 0x00040002 (SAPP 0x5040002: an extra bit26)
0x2AA0C700  = (v & 0xFFFFFFF8) [+4 if FULLSPD] & 0x1BFF007 ; DCFG -> init 0x00480x00 (SAPP 0x920800)
0x2AA0C704  = (v & 0xC0FF141E) | 0xF00000 ; DCTL (RUN/STOP=0 at this stage; RUN/STOP is set on VBUS)
GUSB2PHYCFG 0x2AA0C200 = (v & 0xE1FEBECF) | 0 ; SUSPHY(bit6), ENBLSLPM(bit8) cleared (FUN_1036941e(0))
DCFG 0x2AA0C700 = (v & 0x1BFF3FF) | 0   ; DCFG.LPM_CAP(bit22)=0 at init
0x2AA0C708  = 0x25F                     ; DEVTEN (the main difference from the kernel: +bit3 ULSTCNGEN; the kernel 0x257)
DEPCMD EP0 0x2AA0C80C = 9 | 0x400       ; DEPSTARTCFG (FUN_103694da: around the command clear/restore
                                        ;   GUSB2PHYCFG.SUSPHY/ENBLSLPM; polling CMDACT)
; FUN_103695de(0,0): SETEPCONFIG EP0-out (the block 0x2AA0C800: PAR2@800, PAR1@804, PAR0@808, CMD@80C)
; FUN_103695de(1,0): SETEPCONFIG EP1-in  (the block 0x2AA0C810)
; FUN_1036abea(0)/(1): DEPCMD=2|0x400 (ENDTRANSFER), DEPCMDPAR2=1, PAR1=PAR0=0, on EP0 and EP1
;   (the Linux driver does SETEPCONFIG/STARTTRANSFER itself — the correct layout DEP_BASE=0xC800+0x10*n
;    is confirmed by the EG tables 0x1062A1FC..0x1062A2BC and the mainline v6.1 core.h — it matches)

## D. Connect (FUN_1036a4f8 on VBUS -> FUN_1036ab4a)
0x2AA0C704 |= 0x80000000                ; DCTL.RUN_STOP (the kernel does it itself at udc_start)

## Verified against the stock dumps (S70L, USB works):
- GEVNTADRLO=0xC95C8C00, GEVNTSIZ=0x400, the TRB rings of the 5 EP in DDR 0xC95C7420..0xC95C8460 (a step of 0x410)
- DALEPENA=0x9B (the phys. EP 0,1,3,4,7), DEPCMD EP0..EP4: XferRscIdx 0..4
- The EP registers 0xC800+0x10*n — RAM-backed; under SAPP they do not hold a write (r18/r19)

## Provenance

- `<workspace>` — the working space of the research [`Z:\proshivka`](https://github.com/n510z/z50-open-gate/blob/main/collection/README.md) (not included in the repository).
