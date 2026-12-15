# 16. Linux on the Nikon Z50 via the NKA loader — a detailed plan

[Русская версия](16-linux.ru.md)

> Archival document. Original: [`Z:\proshivka\mv10\docs\16-LINUX-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/16-LINUX-RU.md), 2026-11-16.

Tags (the tags of the original are given in Latin form): Classes from the document: [CAM] — camera (HWPROBE); [STATIC] — static (disassembly/decompiled code); [CALC] — calculation; [HYP] — hypothesis; [U] is not in the document's legend and means execution in Unicorn (the project's dual-core harness). Qualifiers after the tag (HWPROBE-N, doc NN §N, irq table, L2CTLR) point to the source of the evidence.

Date: 2026-11-16 (an expansion of doc 13 §2; the assistant report — `../tmp/research-2026-11-16/AGENT-LINUX-FULL.txt`).
Classes: **[CAM]** camera (HWPROBE), **[STATIC]** static, **[CALC]** calculation, **[HYP]** hypothesis.

Base: [`docs/13-OC-LINUX-AUTOLOADER-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/13-OC-LINUX-AUTOLOADER-RU.md) §2.2-2.3; measured facts [`docs/08-HWPROBE-AND-LINUX-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/08-HWPROBE-AND-LINUX-RU.md)
§7-8 + `evidence/camera/HWPROBE-3-2026-11-14.TXT`; the mailbox `socionext-docs/CORES-2-OR-4-RU.md` §2;
the MMU-off template `sources/m10v_ca7_rtos/.../system/src/init.s`; the kernel `sources/linux-mainline-milbeaut/`
(platsmp.c, milbeaut_usio.c, timer-milbeaut.c, dtsi/evb.dts, sdhci-milbeaut.c, uniphier-sd.c);
the USB bridge [`docs/10-VDLAB-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/10-VDLAB-RU.md) + `apps/usb/z50_console.py`; the IRQ names `evidence/irq-name-table-z50-z6-z30.txt`.

---

## A. Kernel build

**Version:** all the needed drivers are in mainline since 5.1 (usio/clk/dtsi — 4.18, platsmp — 5.0,
sdhci-milbeaut — 5.1). Recommendation: **6.1.x LTS** (5.10 LTS is acceptable).

**The config** (on top of `multi_v7_defconfig`):

```
CONFIG_ARCH_MULTIPLATFORM=y
CONFIG_ARCH_MILBEAUT=y          # check the symbol name in the tree (in some versions SOC_MILBEAUT)
# CONFIG_ARM_LPAE is not set     # ordinary 32-bit MMU
CONFIG_VMSPLIT_2G=y              # KEY: the memory node 0xE0000000..0xF6FFFFFF must be lowmem
# CONFIG_HIGHMEM is not set      # with the default 3:1 split everything above 0xF0000000 goes to highmem
CONFIG_AUTO_ZRELADDR=y           # zreladdr = start of the memory node + 0x8000 = 0xE0008000
CONFIG_ARM_ATAG_DTB_COMPAT=y
CONFIG_ARM_ARCH_TIMER=y          # CNTFRQ=48 MHz already set by the ROM [CAM HWPROBE-1]
CONFIG_ARM_GIC=y
CONFIG_SERIAL_EARLYCON=y
CONFIG_SERIAL_MILBEAUT_USIO=y
CONFIG_SERIAL_MILBEAUT_USIO_CONSOLE=y
CONFIG_SERIAL_MILBEAUT_USIO_PORTS=2
# CONFIG_SMP is not set          # MVP; =y at step 6
CONFIG_BLK_DEV_INITRD=y
CONFIG_INITRAMFS_SOURCE="../rootfs.cpio.gz"
CONFIG_DEVTMPFS=y CONFIG_TMPFS=y CONFIG_PRINTK=y
CONFIG_MMC_SDHCI_MILBEAUT=y      # step 7 only
CONFIG_MMC_UNIPHIER=y            # an alternative for step 7; check the exact symbol
```

- The usio driver **needs clocks** (`devm_clk_get`, `milbeaut_usio.c:499`) — we give a `fixed-clock` in the DTB (B).
- Do NOT enable the `socionext,milbeaut-timer` node: the arch-timer (PPI) is enough, and timer-milbeaut requires
  CCU clocks that do not exist.
- `clk-milbeaut.c` **is not used**: its CCU 0x1D021000 does not exist on EXPEED 6, the Z50 PLLs are unknown
  (08-HWPROBE §8.2) — Linux assumes the clocks are set by the loader.

**Size [CALC]:** Image ≈ 3.5-5 MB; zImage ≈ 2-2.8 MB; busybox-initramfs gzip 1.5-3 MB →
**zImage+initramfs ≈ 4-6 MB, DTB ≈ 3 KB**; upload at ~2 MB/s [CAM] ≈ 2-4 s.

**zImage, not Image**: position-independent; the entry conditions at the jump: SVC, **MMU off, the I/D-caches and
BP off, IRQ+FIQ masked**, `r0=0`, `r1=0xFFFFFFFF` (the "no machine type, use DTB" magic),
`r2=the physical address of the DTB`. Placement: zImage 0xF8000000, DTB 0xF7F00000, parking stub 0xF7F80000 — all in the
proven-free window 0xF7000000-0xFFE00000 (writing proven up to 0xFFED3000 [CAM HWPROBE-2]; live
areas — doc 13 §2.3, `12-MEMORY-POOLS`).

## B. The full DTB for Z50

```dts
// SPDX-License-Identifier: GPL-2.0
/dts-v1/;
/ {
    model = "Nikon Z50 (EXPEED 6)";
    compatible = "nikon,z50", "socionext,sc2000a";
    #address-cells = <1>;
    #size-cells = <1>;
    interrupt-parent = <&gic>;

    chosen {
        /* the console has no external pins [STATIC doc 01 §4] — console= left until the day the pad is found */
        bootargs = "earlycon console=ttyUSI0,115200 loglevel=8";
        stdout-path = "serial0:115200n8";
    };

    memory@e0000000 {
        device_type = "memory";
        /* [CAM HWPROBE-2]: RAM proven by writing 0x80000000..0xFFED3000;
           the MVP window of 368 MB keeps the staging area (0xF7F00000+) OUTSIDE the memory node;
           later: 0xE0000000 0x1E000000 (480 MB) — doc 13 §2.3 */
        reg = <0xe0000000 0x17000000>;
    };

    cpus {
        #address-cells = <1>;
        #size-cells = <0>;
        /* MVP: without enable-method — the secondary core stays in our parking loop forever.
           The SMP step: add  enable-method = "socionext,milbeaut-m10v-smp";  (see D) */
        cpu@0 { device_type = "cpu"; compatible = "arm,cortex-a7"; reg = <0x0>; };
        cpu@1 { device_type = "cpu"; compatible = "arm,cortex-a7";
                reg = <0x1>;   /* [STATIC]: the second core = MPIDR&0xF==1; Aff1 is unknown (EG masks
                                  0xF) — the parking stub writes the raw MPIDR, the application patches reg */ };
    };

    timer {
        compatible = "arm,armv7-timer";
        interrupts = <GIC_PPI 13 (GIC_CPU_MASK_SIMPLE(2) | IRQ_TYPE_LEVEL_LOW)>,
                     <GIC_PPI 14 (GIC_CPU_MASK_SIMPLE(2) | IRQ_TYPE_LEVEL_LOW)>;
        /* [CAM HWPROBE-1]: CNTFRQ=0x02DC6C00 = 48 MHz (in the mainline EVB 40 MHz — do NOT copy) */
        clock-frequency = <48000000>;
        always-on;
    };

    clocks {
        /* assumption: measure BEFORE the jump by reading the UART BGR via FEE2:
           uartclk = (BGR+1)*baud; the driver computes quot = uartclk/baud-1 (milbeaut_usio.c:337) */
        uart_pclk: uart_pclk { compatible = "fixed-clock"; #clock-cells = <0>;
                               clock-frequency = <50000000>; };
    };

    soc {
        compatible = "simple-bus";
        #address-cells = <1>; #size-cells = <1>; ranges;

        gic: interrupt-controller@04300000 {
            compatible = "arm,cortex-a7-gic";
            #interrupt-cells = <3>; interrupt-controller;
            /* [CAM]: CBAR=0x04300000; dist=+0x1000, cpu-if=+0x2000; GICD_TYPER=0xFC27:
               2 CPU interfaces, 256 lines, security extensions */
            reg = <0x04301000 0x1000>, <0x04302000 0x1000>;
        };

        uart0: serial@2c090000 {
            compatible = "socionext,milbeaut-usio-uart";
            /* [STATIC doc 01 §4]: the console block 0x2C090000; the port-0 base presumably */
            reg = <0x2c090000 0x10>;
            /* [STATIC irq table]: UART_0_RX/TX = SPI 154/155; enabled in GICD, core 0, level [CAM] */
            interrupts = <0 154 4>, <0 155 4>;
            interrupt-names = "rx", "tx";
            clocks = <&uart_pclk>;
            status = "okay";
        };

        /* only the SMP step (see D). The base is chosen so that the cpu1 slot lands exactly in the
           proven kernel-release mailbox 0x04008FFC [STATIC]. Writability is proven only
           for 0x04008FFC — the kernel patch M10V_MAX_CPU 4->2 is mandatory. */
        sram@04008f00 {
            compatible = "mmio-sram";
            reg = <0x04008f00 0x100>;
            #address-cells = <1>; #size-cells = <1>;
            ranges = <0 0x04008f00 0x100>;
            smp-sram@f8 { compatible = "socionext,milbeaut-smp-sram"; reg = <0xf8 0x8>; };
        };

        aliases { serial0 = &uart0; };
    };
};
```

## C. The jumper application (LINUX.NKA) — C level

It uses `app_api_t` v1 (doc 07 §2.3) and the S147-USBW bridge (FEE3 ≤32 KB per request, ~2 MB/s).

```c
// ---- staging validation (the payload was written in advance by z50_console.py write/bwrite) ----
struct payhdr { u32 magic; u32 size; u32 crc32; u32 entry; };   // magic 'LNX1'
volatile struct payhdr *h = (void*)0xF8000000;                  // zImage
u32 *dtb = (u32*)0xF7F00000;
chk(h->magic=='LNX1' && h->size<0x00800000 && be32(dtb[0])==0xD00DFEED
    && be32(dtb[1])<0x10000);            // the dtb magic + a sane totalsize
readback_cmp(h, h->size, 64);            // a spot check every 64 KB -> A:\LINUX.TXT

// ---- parking core 1 ----
// 1. copy park_stub (below) to 0xF7F80000 (there VA==PA — the RAM page is identical [CAM HWPROBE-4]);
//    cache_clean_inval; ICIALLUIS + BPIALLIS (the two-core rule, doc 07 §3).
// 2. tk_cre_tsk(park_task, prio 120, a 4KB stack) with the binding field T_CTSK.assprc [STATIC doc 01 §2,
//    not verified on the camera]. park_task: mrc MPIDR; if aff0!=1 — tk_dly_tsk(1) and again
//    (the binding fallback); otherwise its own cache_clean_inval and ((void(*)(void))0xF7F80000)(); no return.
// 3. core-0 polls 0x04008FF8 for the 'PRK1' handshake + raw-MPIDR (a timeout of 1 s);
//    on failure: ABORT, ui_resume, the log "PARK_FAIL".
// 4. patch /cpus/cpu@1/reg in the DTB with the recorded MPIDR (libfdt).

// ---- parking stub (ARM, absolute, VA==PA) ----
park_stub:                       @ 0xF7F80000
    cpsid   if
    mrc     p15,0,r0,c1,c0,0     @ SCTLR
    bic     r0,r0,#0x1           @ M=0  \ exactly the disable_mem macro
    bic     r0,r0,#0x4           @ C=0  |  (init.s:53-60)
    bic     r0,r0,#0x800         @ Z=0  |
    bic     r0,r0,#0x1000        @ I=0 /
    mcr     p15,0,r0,c1,c0,0
    dsb     ; isb
    mov     r0,#0
    mcr     p15,0,r0,c8,c7,0     @ TLBIALL    (init.s:100)
    mcr     p15,0,r0,c7,c5,6     @ BPIALL     (init.s:101)
    mcr     p15,0,r0,c7,c5,0     @ ICIALLU    (init.s:102)
    ldr     r1,=0x04008FF8       @ handshake: report to core-0 + the raw MPIDR
    mrc     p15,0,r2,c0,c0,5
    str     r2,[r1,#4]
    movw    r3,#0x5052 ; movt r3,#0x314B   @ 'PRK1'
    str     r3,[r1]
park_loop:
    wfe                          @ SEV and ANY interrupts wake it, even masked ones (ARMv7)
    ldr     r0,=0x04008FFC       @ the Nikon release mailbox [STATIC]
    ldr     r1,[r0]
    ldr     r2,=0xBABEBABE
    cmp     r1,r2
    beq     park_loop            @ the stock magic — stay
    ldr     r2,=0x12345678       @ KERNEL_UNBOOT_FLAG (platsmp.c:19)
    cmp     r1,r2
    beq     park_loop            @ the kernel magic — stay
    ldr     r2,=0xE0000000       @ accept only entry addresses from the kernel window
    cmp     r1,r2 ; blo park_loop
    ldr     r2,=0xF7000000
    cmp     r1,r2 ; bhs park_loop
    bx      r1                   @ -> secondary_startup PA, the MMU is already off

// ---- stop on core-0 ----
log("STAGE OK ..."); file_sync();      // A:\LINUX.TXT flushed BEFORE the jump (the card is written in advance)
ui_suspend();                          // doc 07 §2.8; the PC sent PTP 920B (stop capture) in advance
                                       // and 9202 (end of live view) [CAM doc 04 §2]
wdt = read_via_FEE2(...); log(...);    // see E: the WDT address is unknown — a dump of the candidates
*(u32*)0x04301000 = 0;                 // GICD_CTLR=0 [CAM HWPROBE-3]
*(u32*)0x04302000 = 0;                 // GICC_CTLR=0 (banked per core)
asm("cpsid if");
api->cache_clean_inval(0xE0000000, 0x1F00000);   // the payload+window on core-0
asm volatile("dsb; mcr p15,0,r0,c7,c5,6");       // BPIALL
disable_mem();                         // the same macro as in the stub (M/C/Z/I off)
asm("mcr p15,0,r0,c8,c7,0; mcr p15,0,r0,c7,c5,0"); // TLBIALL, ICIALLU
asm("mcr p15,0,r0,c12,c0,0");          // VBAR=0
asm("mcr p15,0,r0,c2,c0,0; mcr p15,0,r0,c2,c0,2; dsb; isb"); // TTBR0=0, TTBCR=0
// ---- jump ----
asm volatile("mov r0,#0; ldr r1,=0xFFFFFFFF; ldr r2,=0xF7F00000; ldr pc,=0xF8000000");
// no return; the emergency rollback is the battery (everything was in RAM only [CAM doc 07 §1])
```

The `A:\LINUX.TXT` log before the jump: validation of the payload+DTB, the parking handshake and the raw MPIDR,
a snapshot of the GIC/WDT, the stock ACTLR/SCTLR, sizes/checksums. A "soft" T-Kernel
shutdown `shutdown_system(fin)` exists (`tkernel_2/kernel/sysinit/src/sysstartup.c:164-196`), but the Nikon build
does not return from init_task — hence the hard jump; shutdown_system remains for a future AMP variant.

## D. One core (MVP) versus SMP — a precise analysis of platsmp.c

- `m10v_smp_init` (platsmp.c:46-66) writes `0x12345678` into **4 slots**: `base+cpu*4` = 0x04008FF8,
  **0x04008FFC**, 0x04009000, 0x04009004 at our base. Conflicts: (1) slots 3-4 are **outside the proven
  writable mailbox** (the top of the boot-SRAM 0x04009000 is ARM926 territory/not mapped) → an abort in `smp_prepare_cpus` is possible. **The fix: a one-line kernel patch `#define M10V_MAX_CPU 2`** (which is also
  the correct limit for our 2-core die [CAM L2CTLR]). (2) The write of `0x12345678` into slot 1 —
  that is why the parking stub must filter it (done).
- `m10v_boot_secondary` (platsmp.c:23-44) writes `__pa(secondary_startup)` into the slot **0x04008FFC — our
  mailbox** — and sends `arch_send_wakeup_ipi_mask` (a GIC SGI). The wakeup is an IPI, not SEV; but that is not
  needed either: the GIC is off only **at the moment of the jump** — Linux itself enables the distributor+CPU interface in
  `irqchip_init` (long before `smp_init`), the SGI will be delivered normally. And before the delivery: the very fact of a pending
  interrupt is a WFE event on ARMv7 (masked interrupts wake WFE), any SEV from core-0 does too.
  The parked core needs nothing more than `wfe; ldr; filter; bx`.
- **MVP (without enable-method):** `m10v_smp_ops` is not registered, core 1 stays in WFE forever —
  harmless.
- The residual unknown: the Aff1 of the MPIDR of core 1 — the stub writes the raw MPIDR, the application patches the DTB.

## E. What breaks and how to fix it

| Failure | Basis | Fix |
|---|---|---|
| The ARM926 is alive (the SOFTUNE loop, BT/WiFi, IPCU) | doc 13 §2.3; the reset bit at 0x2B000000 is not identified [STATIC 08 §8.4] | (1) the memory node from 0xE0000000 — above all of its working areas (the code 0xC1000000-0xC1246EC0, IPCU 0x04250000) — it will not touch the Linux RAM; (2) later — a stop by an IPCU command once the clock/PM group is identified (a sample `E_FJ_IPCU_SET_PLL1_FRQ_BUF=0x0B2`, doc 13 §1.3); (3) do NOT touch its reset before the jump — it may be holding the DDR initialization |
| WDT: IRQ 12 is enabled in GICD (prio F8, core 0) | [CAM HWPROBE-3]; the name `WATCH_DOG_TIMER`; doc 01 §2 "WDT off" [STATIC] — a contradiction | GICD_CTLR=0 silences the delivery; before the jump a dump of the WDT candidates via FEE2 (the address is unknown — search by the irq table + the Ghidra DSC BootLoader, `HWBOOT-3`); the risk is medium-low |
| The LCD-scanout DMA keeps reading | doc 01 §6 | read-only — harmless; and even useful as a "did it boot" channel |
| The USB session dies on GIC=0 | the PTP task on the A7 | the payload is uploaded IN ADVANCE; the console is only the UART, which has no external pins on the Z50 [STATIC doc 01 §4] |
| Console observability | ↑ | The "did it boot" ladder: (1) a status on the LCD/OSD before the jump; (2) a test jump into a 200-byte "kernel" blinking with the color of an OSD plane (F-3); (3) `/init` from the initramfs draws a heartbeat on the already-scanned OSD plane (the controller 0x20144000: size +0x204, address +0x210 [STATIC]); (4) then earlycon to the same place; (5) GPIO/LED — the pin block 0x2001xxxx [STATIC 08 §8.2]; (6) a USB gadget by the kernel — the USB SoC IP is not identified [HYP]; (7) an earlycon RAM buffer + a warm extraction — **impossible** (the RAM is lost) |
| No NEON, no L2, 400 MHz | [CAM HWPROBE-1/2] | no crypto/NEON modules; the expectations are lowered |

## F. The ladder of experiments (safe → bold)

| # | Step | Observable / pass criterion | Failure diagnostics | Rollback |
|---|---|---|---|---|
| 1 | A kernel+DTB build on the PC; `dtc`; a run of the same zImage under `qemu-system-arm -M virt` (the usio-earlycon will not match — this proves the image integrity); a unit test of the parking stub and the stop sequence in the project's dual-core Unicorn harness (`apps/test_hwprobe.py` models the GIC, the page, both cores [UNI]) | the kernel up to the prompt in QEMU; the stub passes Unicorn | config/dts errors on the PC | not needed |
| 2 | A payload upload via the bridge (`z50_console.py write`, 32 KB chunks), validation+verification, WITHOUT a jump, reboot | readback == the file; `A:\LINUX.TXT` — hdr ok | the bridge transport (the defect table of doc 10 §0) | switch off |
| 3 | A jump into the 200-byte "kernel" at 0xF8000000, cycling the color of an OSD plane (direct writes to 0x20144000) — without Linux | the screen blinks with colors → the transfer with the MMU off is alive and the LCD is alive | no changes: the MMU/SCTLR sequence or the jump arguments are wrong; a hang among the stop steps: GIC/cache | battery |
| 4 | The same + a "UART" bit-bang on a GPIO pad or hex codes with the plane color | a readable pattern | — | battery |
| 5 | A real zImage+DTB, `/init` from the initramfs draws the stages on the plane | the pattern advances beyond the transfer; its own one for each early stage | pattern 0: the decompressor/DTB (check r1/r2, the memory node); stuck: the earlycon path, the timer (CNTFRQ), the GIC initialization | battery |
| 6 | Enabling SMP: the patch `M10V_MAX_CPU 2`, enable-method + an smp-sram node, the DTB reg from the recorded MPIDR | the pattern passes the secondary start; two different indicators | a hang after smp_init: the slot/MPIDR filter; an abort in smp_prepare: the write to 0x04009000 — a rollback to No. 5 | battery |
| 7 | SD: the node 0x2A100000 (IRQ 198/199 SD_0 [STATIC]), first `sdhci-milbeaut`, then `uniphier-sd`; the register layout is not verified | the initramfs mounts the card; LINUX.TXT is read after a run | an abort in probe → another compatible; a bus hang → stop, blacklist | battery |

## G. Effort and unknowns

| Item | Effort [CALC] | Risk |
|---|---|---|
| Kernel config+build, DTB | 1-2 days | low |
| The jumper application (park/stop/jump) | 3-5 days with a harness | medium (the stop sequence on a live system) |
| Steps 2-5 (a single-core boot demo, observable) | 1-2 weeks of camera time | medium; the worst case is the battery (everything in RAM only) |
| Enabling SMP | 2-4 days | medium-high (slots/MPIDR) |
| The SD driver | 1-3 weeks | high (the layout is unknown) |
| "Useful" Linux (input, USB, power) | months [HYP] | high |

**Open unknowns → how to close them:** the SD 0x2A100000 layout (an FEE2 dump during card I/O +
Ghidra `SdDriver.c` from the dump of the DSC BootLoader `HWBOOT-3`); the WDT block (an FEE2 scan of 0x04xx/0x2Bxx +
BootLoader strings); the UART clocks (derive from the live BGR before the jump); the MPIDR Aff1 of core 1 (the stub writes it);
the writability of 0x04009000 (worked around by the 2-slot patch).
