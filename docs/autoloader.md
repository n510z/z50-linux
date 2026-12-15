# 13. Overclocking, Linux instead of T-Kernel, the SD autoloader, and 4:2:2/10-bit/HEVC — theory from the documentation

[Русская версия](autoloader.ru.md)

> Archival document. Original: [`Z:\proshivka\mv10\docs\13-OC-LINUX-AUTOLOADER-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/13-OC-LINUX-AUTOLOADER-RU.md), 2026-11-15.

Date: 2026-11-15. Evidence classes: **[CAM]** confirmed on the camera, **[UNI]** Unicorn, **[STATIC]** firmware bytes,
**[CALC]** calculation, **[HYP]** hypothesis, **[EXT]** a statement by the authors of third-party projects; the colon form
(`[STATIC: …]`, `[CAM: …]`, `[HYP: …]`) names the source or the fact, a compound tag is a combination of classes.
The overall guide for the classes is the [dev-guide](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/docs/guides/dev-guide.md).
Everything here is theory extracted from documentation and code; nothing was executed on the camera except
previously known facts.

Method: four research directions worked from documentation and code (four parallel sub-investigations; the full
reports live in the working tree, see "Provenance"); sources: the TRON forum (281 PDFs + text extracts in `txt/`),
the T-Kernel 2.0 sources and documentation, the Socionext basefw SDK for the CA7 (`m10v_ca7_rtos`,
`m10v_mono`), the mainline linux-milbeaut kernel (the clock driver, DTSI/EVB-DTS, SMP, timer, UART, SDHCI),
and Socionext datasheets (17 PDFs + extracts: MB86S27/M-8M, SC2000/M10V, MB86M30/31, MB86R11F).

## 1. Overclocking: 400 MHz and beyond

### 1.1 The clock scheme of the M10V/MB86S7x school [STATIC: from the mainline driver and the SDK]

| Fact | Source |
|---|---|
| The reference oscillator is **40 MHz** (`uclk40xi`), the Generic Timer also runs at 40 MHz | `linux-mainline-milbeaut/milbeaut-m10v-evb.dts:20-24`, `.dtsi:49` |
| The PLLs are fixed multipliers set by the **bootloader**, the driver only reads them: PLL1=40×(1600 MHz), PLL2=30×(1200), PLL6=35×(1400), PLL7=40×(1600), PLL9=33×(1320), PLL10=108/5×(864), PLL11=75/2×(1500) | `clk-milbeaut.c:215-224`, the `:642-644` comment "PLLs are set by bootloader" |
| The whole bus hangs off **PLL1DIV2 = 800 MHz**: ACLK400=800/2=400 (the "CPU, L2C, CPU Peripheral, EAXI, AXI, AHB, APB" domain), MCLK400/200 in the same place | `boot.c:296-310` (`CLKSEL9=0x00BBBBCF`, `CLKSEL10=0x000002DD`), `top.c:1849-1850` |
| The CPU-branch selector of ACLK400 offers **only 400 or 200 MHz** (a divider) | `clk-milbeaut.c:120-124` |
| CGU registers: CLKSEL1..12 = `0x1D021000..+2C`, **CLKSEL11 (0x1D021028) = DCHREQ** — a write commit polled until zero; PLLCNT1..9 = `0x1D021030..+50` (incl. PLLCNT6: P01RATE:10 bits, P01FREQ:2, P01MODE:1); CLKSTOP1..14 are gates | `_chiptop.h:12-401, 1979-2015` |
| Write protocol: every selector is written **with the write-enable bit set** (the MSB of the field); CLKSEL9/10 require the DCHREQ handshake | `dd_top.h:1404` (`0x04\|val`), `clk-milbeaut.c:431-439, 506-513` |
| The PMC CRG11 (power/reset, the PLL bypass `CRPLC`, soft reset `CRSWR`) = `0x1DFFE000..` | `__jctpmc_crg11.h:100-141` |

### 1.2 The SC2000 riddle = the key to overclocking [STATIC+CALC]

The SC2000 SDK at `boot.c:561` writes `PLLCNT6=0x10A410A4` → `P01RATE=P02RATE=164`, while ACLK400
stays 400 (`boot.c:308`), yet the SC2000 ships at **650–660 MHz** (4×A7,
`AD04-00113-3E:60`; the 660 press release). The arithmetic: 40 × 164 / 10 = **656 MHz** — right in the band.
Conclusion: **the CPU is fed by its own PLL (PL01/PL02) with a RATE encoding of ≈ MHz×10/40,
INDEPENDENT of ACLK400** [HYP: the exact RATE encoding is unresolved from mainline — needs a probe on the camera].

### 1.3 Where the frequency is set in the Z50 [STATIC]

The stock EG image (31.4 MB — see "Provenance") contains **no** CGU constants:
a byte scan for `0x10A410A4`, `0x000015A6/15C6`, the addresses `0x1D021000` — zero hits; the only
boot magics are the `0xBABEBABE` mailbox (VA 0x1002C030/0x1002D858 — same as in [CORES-2-OR-4-RU §2](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/docs/socionext-docs/analysis/CORES-2-OR-4.md)).
⇒ **400 MHz is set by the pre-EG stage** (ROM/DSC BootLoader) or **the ARM926 power manager** [HYP].
The MB86S7x school confirms the mediation: in the SDK the core never writes the PLL1 frequency — it
is requested through the IPCU mailbox (`E_FJ_IPCU_SET_PLL1_FRQ_BUF = 0x0B2`, `fj_arm.h:1669`,
`ipcu.c:1314-1326`); in the mainline DTS of the MB86S70 the clock controller is a message API
`fujitsu,mb86s7x_clk` with the ALW/DDR3/MAIN/CA15/HDMI/DPHY domains. Our IPCU command map
([arm926-ipcu-command-map.txt](https://github.com/n510z/z50-firmware-re/blob/main/evidence/arm926-ipcu-command-map.txt), the `evidence` folder of z50-firmware-re) so far contains only Bluetooth CAM_* — **the clock/PM
group is not marked up** [HYP: the frequency API probably lives there].

### 1.4 What breaks when the frequency changes [STATIC]

- The OS tick: RCLK = PLL10DIV2/{8,16,24,32} — **does not depend** on PLL1/2 ⇒ the tick survives [STATIC].
- The Z50 Generic Timer: 48 MHz, CNTFRQ [CAM: HWPROBE-1] — independent, survives.
- The UART baud (`uartclk/baud−1` in BGR) and the PCLK/HCLK periphery hang off PLL1DIV2 ⇒ a PLL1
  retune shifts the serial/SD timings [STATIC+HYP]. The USB ref = osc/2 — independent. eMMC — PLL11 — independent.
- DRAM: MCLK400/200 in CLKSEL10 next to ACLK400 — a PLL1 retune changes the memory domain too [HYP: risk].

### 1.5 The order of experiments (safe → risky)

1. **A read-only recon** through our bridge (FEE2): CNTFRQ, a dump of the CGU candidates (read the `0x1D021000` family;
   if abort/garbage — look for the Z50 base via the page-table gaps of HWPROBE-4).
2. **The IPCU/ARM926 command map**: dump the handlers, search for the clock/PM group by the `0x0B2` pattern — no writes.
3. **A write-protocol test on a downshift**: ACLK400 400→200 (a divider, the DCHREQ handshake) — validating the
   write-enable/DCHREQ model at a safe frequency; recovery — power off.
4. **The RATE encoding search**: read PLLCNT6 at rest and during camera mode changes; correlate with a
   benchmark loop against the always-on timer (we have the HWPROBE two-measurement method).
5. Only then: a CPU-PLL retune by one step (480/540/600/656) following the `boot.c:557-565` order
   (PLLCNT2 SEL → PLLCNT3-9 parameters → PLLCNT1 last), with an emergency reset path
   (`CRSWR` PMC, `__jctpmc_crg11.h:49-55`). A pre-EG-stage patch — last, after the runtime path is proven.

Risks: the voltage is unknown (the MB86S7x A7 asked for 900 mV even at 800 MHz; the SC2000 has "Adaptive Voltage
Control" [STATIC] — no voltage table for the Z50 was found in the EG ⇒ the ARM926 keeps it), temperature/DRAM timing,
660 is the press-release number (656 by arithmetic). Silicon plausibility: the same 28 nm school ships
650–660 as standard [STATIC].

## 2. Unloading T-Kernel and starting Linux through a loader

### 2.1 Precedents from the documentation [STATIC]

- The SC2000/M10V school officially: **T-Kernel + Linux 4.4 on one chip** (01-doc §1).
- T-Kernel **AMP TKSE** (TEF021-S003, 346 pp.): a copy of the kernel on each
  processor, app/OS mapped to a core one-to-one, MMU and shared memory mandatory; inter-core communication —
  messages/synchronization/**a shared file system** (another kernel's disk is mounted as a local FS,
  `TEF021-S003_en.txt:1334-1393`) — this is exactly the mechanism of "T-Kernel and Linux share the SD card".
- **A clean kernel shutdown is documented**: `shutdown_system(fin)` — fin=0 off, −1 reset,
  −2 quick restart, −3 normal (`sysinit_main.c:42-56`, `sysstartup.c:164-196`:
  `finish_subsystems→finish_device→_FinishLibtk→SystemManager(-1)→finish_memmgr/segmgr→restart_device→t_kernel_exit`).
- **T-Monitor loads from disk**: after a reset it looks for a bootable disk and loads from it (`TEF020-S002:141-146,
  749-766`) — "booting the OS from a card" is native to TRON platforms; at Nikon the ROM/DSC BootLoader plays this role.
- T2EX: `pm_load/pm_loadspg/pm_unload` — standard runtime program loading (`th_data_t2EX-t2_111214.txt`).

### 2.2 What Linux needs on the Z50 (DTB) [STATIC]

From the mainline M10V (`milbeaut-m10v.dtsi/evb.dts`) with our corrections [CAM]:

| Node | Mainline EVB | Z50 [CAM] |
|---|---|---|
| CPU | 4×A7, `enable-method socionext,milbeaut-m10v-smp` | **2×A7** (`L2CTLR` HWPROBE) — the node without the SMP method (MVP) |
| Generic Timer | PPI 13/14/11/10, 40 MHz | **48 MHz** [CAM: CNTFRQ=0x02DC6C00] |
| GIC | dist `0x1D001000` | **dist 0x04301000 / cpu 0x04302000** [CAM: CBAR=04300000, HWPROBE-3] |
| Memory | `0x40000000` 2 GB | **0x80000000**, 2 GB [CAM: write-probe up to 0xFFED3000] |
| Console | usio-uart `0x1E700010`, SPI 141/149 | the usio school at **0x2C090000** [STATIC: 01-doc], SPI 154/155 [STATIC: irq table] |
| SD | no node in the dtsi, drivers `milbeaut-m10v-sdhci-3.0`/`uniphier-sd` | the block **0x2A100000** [STATIC: hw_map_ext] — the register layout not yet verified |
| SMP-sram | 0xF100 | mailbox **0x04008FFC** — the same mechanism as the release of core 1 |

### 2.3 The replacement scheme: NKA application → Linux (chain-load)

The sequence (every step rests on proven ground):

1. Preparation: `ui_suspend()` [CAM: S138], stop recording/live view (PTP 920B/9202 [CAM]), `prm_off()`.
2. The payload is already in RAM (written over USB: ~8 MB of zImage+DTB at 2 MB/s ≈ 5–8 s [CAM: measurement, 04-doc]).
3. **Parking core 1**: a task sticks to core 1 (tasks walk both cores [CAM: SPIN_WORKER]),
   masks IRQs and spins `wfe; ldr [0x04008FFC]; if ≠BABEBABE — jump`. Point the DTB `smp-sram` at
   `0x04008FF8` (the core-1 slot = 0x04008FFC) — then Linux's `m10v_boot_secondary` (writes the address of
   `secondary_startup` into the slot + IPI) works **without kernel edits** [HYP; conflict: `m10v_smp_init` writes
   flags into 4 slots with the sram@0 base — the addresses 0x04009000/04 are unmarked, a risk].
4. CPSID if; `GICD_CTLR (0x04301000) = 0` — all IRQs go silent [CAM: the GIC state is known from HWPROBE-3].
5. `cache_clean_inval` of both cores [CAM: service 0x101db080], DSB; SCTLR M/C/I/Z=0 + TLBIALL/BPIALL —
   exactly what the RTOS does at its own start (`m10v_ca7_rtos/.../system/src/init.s:53-60, 100-128`).
6. Jump into the zImage: r0=0, r1=0xFFFFFFFF (the machine-id replaces the DTB), r2=the physical address of the DTB, SVC, MMU off.

Placement: the live areas — page table 0xC29A4000, code copy 0xCC400000–0xCD8FFFFF,
ARM926 0xC1000000, pools 0xC2A99810/0xC3A9A010, PRM1/bridge 0xD038C000/0xD0395EE0, video pools up to
0xF6E00000 (12-doc) ⇒ **the free window is 0xF7000000–0xFFE00000** (writes proven up to 0xFFED3000 [CAM]).
zImage at 0xF8000000, DTB 0xF7F00000; limit the DTB memory node to the upper bank (for example
0xE0000000+480 MB) so Linux does not touch the T-Kernel areas before they die.

Payload delivery paths: (1) **USB bridge prewrite** — the best one (everything already proven [CAM]); (2) from the card
through the application's file service (16 KB chunks [CAM]); (3) U-Boot — the worst (no M10V U-Boot locally,
contradicts a foreign RAM card).

What will not stop: the ARM926 (the reset bit in the 0x2B000000 block is unmarked [STATIC: 08-doc §8.4]) — it keeps its
SOFTUNE loop; display scanout — only reads RAM (harmless [HYP]); WDT: IRQ 12 is enabled in the GICD [CAM: HWPROBE-3] —
read the counter state before the jump.

The MVP checklist of the Linux demo: build an ARM32 kernel (A7, no LPAE, AUTO_ZRELADDR, arch timer + GIC +
usio-uart earlycon, builtin initramfs) → the DTB per §2.2 → the jumper application per §2.3 → an earlycon banner
in the UART = success. Every state is RAM-only; a failure = pull the battery.

### 2.4 Why "unload T-Kernel" is honestly called months of work [HYP]

`shutdown_system` is documented, but the Nikon build never returns from init_task; a full transition =
the AMP-TKSE model (the init_hdr handshake at the end of kernel initialization, `TEF071-W003:711-760` —
"init handler runs at the very end of kernel init, returns TINI_SYNC/TINI_NOSYNC", kernel-to-kernel
shared space, shared FS). The practical order: first the MVP jump (§2.3) into a self-contained demo, then
the AMP neighbourhood (T-Kernel on core 0, Linux on core 1 through our mailbox), and only then a full replacement.

## 3. The SD autoloader: one firmware edit, after that — only files

(A development of 11-doc §5 — the NKHOST resident architecture; document not included.)

### 3.1 What the TRON documentation says [STATIC]

- **Subsystems**: `tk_def_ssy(ssid, T_DSSY)` + `tk_sta_ssy` — the standard mechanism of resident extensions
  (startfn/cleanupfn/eventfn); they start in `start_subsystems()` inside the init task
  (`TEF020-S001_ja:7455-7628`, `sysstartup.c:147-153`). Our NKHOST is essentially a subsystem.
- **T-Monitor boot-from-disk** and the T2EX `pm_load` — the native TRON concept of "extend from the card".
- AMP: an application on a foreign core can mount the disk of the other OS as its FS (§2.1) — the autoloader
  is compatible with a future Linux neighbour.

### 3.2 How Nikon builds menu strings (the S138 recipe) [STATIC]

The S144 manifest (see "Provenance"): a menu string = a record in the rows table
(`0x11e17ea0`, step 0x1C — confirmed by the icon-record pairs `0x11e175f8/0x11e17614`),
label/text in the appended area (`0x11e17d40/d50`), the handler in events (`0x11e18060`),
a record in app_table (`0x11e17da0`, up to 0x100 B in the current implementation), slot 0x3F, row_id 0x2352,
the icon = the existing ids 0x817/0x818 with flags 0x1201. The open-gate strings follow the same scheme:
slot 0x3D/0x3E, row_id 0x2350/0x2351, stands_for 0x1846/0x1847, gate tables `0x11e17304/0x11e17354`.

**The hard limit**: the menu pages are mirrored into RAM (the copy at 0xC187BD58 [STATIC: 11-doc §2.2]) and
extend only **until the first opening of the page** [STATIC: 11-doc]. ⇒ the autoloader builds the pages
**lazily — at first opening**, not at start.

### 3.3 Minimal design: ONE edit

The only firmware edit is **a hook in the loader init stub `0x11e17d84`** (an S147-class build):
instead of "the Apps string only" — spawn a resident task **NKHOST** (priority 130):

```
power-on → … → init stub 0x11e17d84 → spawn NKHOST
NKHOST: waits for the card → fuse: no A:\NKA\ OR DELETE held at start → exit (the stock camera)
  registers the "Extensions" string (the tables of §3.2, lazily)
  A:\NKA\AUTO\*.NKA → load (NKA1, CRC-16@+34, relocations, bss, cache ci) → init(api2)
        the module itself registers pages/items through API v2: menu_add / hook_module /
        ram_patch(address,old,new with rollback) / task_spawn / key_inject / settings_load-save
  A:\NKA\APPS\*.NKA → names in the "Programs" page (loaded on selection)
  A:\LUT\*.NKC      → the "LUT" page (NKC1: three 206×u16 curves; applied by the LUTLAB hook 0x100e271e)
  OG module: registers the open-gate strings row_id 0x2353+/slot 0x40+/stands_for 0x1848+ BEFORE the first
        opening of the Frame size page (or in its own page through REQ 0xd0395ec0 — no limits)
```

| Decision | Ground |
|---|---|
| The hook in the init stub — one point, the task is created in context after the system is up | [CAM: S27/S138: task creation works] |
| The fuse (no card/folder/button) — the camera stays stock without a re-flash | [HYP: 11-doc; the S145-147 lesson of "long operations after the screen"] |
| Lazy menu build at first opening | [STATIC: the "until first opening" limit, 11-doc] |
| Strings/labels in malloc RAM (the LUTLAB object, 0x1500 B — a precedent) | [CAM: 11-doc §13] |
| Icons — reuse of 0x817/0x818 until the format is decoded | [STATIC: the menu_icons manifest] |
| Two-core cache after code writes: `dmb`+ICIALLUIS | [CAM: 07-doc] |
| The A:\NKHOST.TXT journal before every risky step | [CAM: 07-doc] |

Risks: autostart is the only place where a module error interferes with power-on (hence the fuse + loading
modules only after live view appears + a watchdog around each init); the EG appendage: S144 has ≈0xB14 B of
the appended area used, the `bl` range from the tail — through `ldr pc` trampolines [STATIC: 07-doc];
`tm_exit` is untested — there is no clean restart, a failure = battery [STATIC: 07-doc].

**The order of experiments**: (1) a build with fuse+registry, no card — stock behaviour; (2) a card with an empty
`AUTO\` — the "Extensions" page opens empty; (3) one harmless module (journal only) —
init called after live view; (4) a list from `APPS\`; (5) the LUT page + the "OFF: STOCK" rollback;
(6) the OG module last; (7) after debugging — the same build carries bridge/VDLAB as a regular module.

## 4. 4:2:2 / 10 bit / HEVC — a detailed re-analysis

### 4.1 What was found in the image (new, beyond 11-doc) [STATIC]

1. **The firmware builds the SPS byte by byte, and the template lies in writable RAM**: `67 64 00 33`
   (profile 100, level 5.1) found at `0x1063ED8C/0x1063EDA4/0x1063EDBD` — three neighbouring templates
   (PA 0xCCAxxxxx — the same writable area as the mode table). The structure is confirmed by comparison with
   **the real SPS of camera files** (the avcC box in the headers of the MOVs recorded on the camera in
   session S143 — see "Provenance"): the real SPS = `67 64 00 33 | ad 00 d2 00 c9 01 0f a6 e0 20 20 28 00 00 1f 48 00 07 53 04 20`,
   decoded bit by bit: after NAL/profile/constraint/level comes **seq_parameter_set_id** ue(v)=0,
   then **chroma_format_idc ue(v)=1 (4:2:0), bit_depth_luma_minus8=0, bit_depth_chroma_minus8=0**
   — 8-bit 4:2:0 confirmed by the file bytes [STATIC].
2. **The profile is a firmware constant in two places**: `mov r3,#0x64` in the encoder constructor
   (`0x102AA8B2`: `strb r3,[ctx+0x60]`) and register **0xE30** is filled with the same field
   (the serializer `0x102AAC10`). Both — in a writable area/structure in RAM [STATIC].
3. **Not a single hard "format" in the encoder's register interface**: all 27 registers
   `0xE00..0xE70` are filled from config-structure fields (the serializer reads ctx+offsets and writes
   through `0x102bf612`) — somewhere among them sits the input format too, but the field markup is not finished [STATIC].
4. **The vendor API school is parameterized by format**: Ribery (the H.264 stack of Socionext, the M10V generation,
   `m10v_ca7_rtos/.../movie/h264/`) keeps `INT32 chroma_format_idc` in the config structure
   (`h264_ribery.h:330`) and branches on it in the SPS reader (`h264_ribery.c:3599: ==3 → a separate path`) —
   so the vendor H.264 stack can handle formats ≠420 at least syntactically [STATIC].

### 4.2 The refined conclusion on 4:2:2 into the file

The earlier "impossible into the file" was **too strong**: it is true for the current configuration
(NV12 descriptors ×1.5 everywhere [CAM: 09-doc §3]), but the chain has three patchable layers, and the top one is already
found in writable RAM:

| Layer | Point | What to change | Status |
|---|---|---|---|
| SPS/profile in the stream | the templates `0x1063EDxx` (RAM), register 0xE30 | 0x64→0x7A (High 4:2:2) or 0x6E (High 10); chroma ue(1)→ue(2)/ue(3); bit_depth ue(0)→ue(2) for 10 bit | **patchable right now** (bridge/NKA) [STATIC] |
| Encoder configuration | the ctx structure → registers 0xE00..0xE70 | the input-format field — to find: dump the live structure + the 27 registers during recording | markup not finished [STATIC] |
| Plane geometry | the descriptor driver `0x102935DC`/`0x102AB3D6` | NV12 (×1.5) → NV16/422 (×2): stride/offset UV, reference buffers 0xBDD800 → ×2 | the format point not found [STATIC] |

### 4.3 The experiment plan (three stages, a safe order)

- **Stage A (read-only, through the bridge)**: during recording, dump the live encoder ctx
  (the address — from 09-doc §2/§3) and the register block 0xE00..0xE70 → match the fields against the Ribery structure
  (`RB_nonSlice.h`, `h264_if.h`) → find the format field.
- **Stage B (marking)**: patch the SPS template in RAM (122 + chroma ue(2)) before the start of recording;
  ffprobe the file. Outcomes: (a) the file is marked 4:2:2, the content is 420 geometry — "marking is patchable,
  the encoder is not switched"; (b) the encoder refused/the recording broke — roll back by power off, the marking is
  still incompatible with the encoder; (c) honest 4:2:2 — if the geometry input turns out format-agnostic
  (checked immediately by the content).
- **Stage C (geometry)**: only if B gave "a mark without a switch" — find the format field in the
  descriptors, switch the input/reference to ×2, repeat B. The target buffer sizes for
  3840×2160 4:2:2: luma 0x780000 + chroma 0x780000 (a flattened NV16) — reference 0xFD1A00 [CALC].

### 4.4 10 bit and HEVC — as before, with refinements

- **10 bit into the file**: the same three layers; additionally bit_depth ue(2) in the template. Silicon
  plausibility — from the Z6 precedent of 10-bit N-Log over HDMI [STATIC]; but all measured buffers are ×1.5 —
  the encoder generation M-8M is designed for 8×420. Rank: after 4:2:2, the same A→C ladder.
- **10 bit over HDMI/LCD**: the vendor school can do YCC422-10bit/RGB444-10bit (`im_hdmi.h` [STATIC]);
  the Z6 (the same die) outputs 10-bit N-Log [STATIC]. Needed: the Z6 firmware to compare the HDMI initialization.
- **There is no HEVC block in the Z50** — confirmed deeper: the IRQ table of Z50/Z30/Z6 (219 records) without HEVC
  while H264/MVD/BDEC/JPEG are present; the Z8/Expeed7 already has `HEVC_STL` [STATIC]. The GoPro GP1 writes H.265
  because it is the **next generation** of Socionext (M10V, 2017+ with in-house HEVC; the MB86M30/31 of the same
  period are separate transcoder dies with 4:2:2 10-bit) [STATIC]. The Z50 is the MB86S27/M-8M generation (2016):
  "H.264 Codec — FHD 120fps / 4K 30fps" and that is all (`AD04-00104`).
- **Soft HEVC on 2×A7@400 MHz**: without NEON (CPACR does not hold [CAM]) decode ≈ 480p@10–20 fps [EXT];
  encode — a few fps at QVGA — impractical. A NEON re-test in Secure mode with masked
  IRQs — in the queue (it will bonus the whole of our software, not only HEVC).

## 5. The consolidated order of work

1. Bridge recon of the CGU/IPCU (§1.5.1–2) and of the live encoder ctx (§4.3-A) — read-only, zero risk.
2. The NKHOST autoloader (§3.3) — one firmware edit; it also carries the SPS patches and the OG strings as modules.
3. The 400→200 divider test (§1.5.3) — validating the CGU write protocol.
4. Stage B of 4:2:2 (§4.3-B) through an autoloader module.
5. The Linux MVP (§2.3) — a jump from the application, the payload over USB.
6. The CPU-PLL retune (§1.5.5) — only after 1–3.

## Provenance

workspace: [`mv10/docs/13-OC-LINUX-AUTOLOADER-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/13-OC-LINUX-AUTOLOADER-RU.md) — the original of this document (2026-11-15)
workspace: Z:\proshivka\mv10\tmp\research-2026-11-15\AGENT- (local only){CLOCK,LINUX,TRON-AUTOLOADER,CODEC}.txt — the full reports of the four research directions
workspace: Z:\proshivka\firewere\third_party\tron_forum (local only) — the TRON forum: 281 PDFs + text extracts in txt/
workspace: Z:\proshivka\firewere\third_party\tkernel_2 (local only) — the T-Kernel 2.0 sources and documentation
workspace: [Source index (`m10v_ca7_rtos`)](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/docs/sources-mirror-index.md) and [Source index (`m10v_mono`)](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/docs/sources-mirror-index.md) — the Socionext basefw SDK for the CA7
workspace: [Source index (`linux-mainline-milbeaut`)](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/docs/sources-mirror-index.md) — the mainline kernel: clock driver, DTSI/EVB-DTS, SMP, timer, UART, SDHCI
workspace: [Socionext documentation index](https://github.com/n510z/z50-open-gate/tree/main/collection/nikon-research-landscape/docs/socionext-docs) — 17 datasheet PDFs + extracts (MB86S27/M-8M, SC2000/M10V, MB86M30/31, MB86R11F)
workspace: Z:\proshivka\emulator\firmware\extracted\z50-eg-stock.bin (local only) — the stock EG image (31.4 MB), the byte scan of §1.3 (not part of the repository)
workspace: Z:\proshivka\emulator\output\open-gate-s144\EG1630WE.json (local only) — the S144 manifest of §3.2 (not part of the repository)
workspace: Z:\proshivka\emulator\reports\s143\card\DSC_0198-0200.MOV.head (local only) — the headers of the S143-session MOVs, §4.1 (not part of the repository)

Document numbers in the text (the source-tree numbering; none of them is part of the repository collection):

| In the text | Source document |
|---|---|
| 01-doc | [`Z:\proshivka\mv10\docs\01-HARDWARE-LIMITS-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/01-HARDWARE-LIMITS-RU.md) |
| 04-doc | [`Z:\proshivka\mv10\docs\04-USB-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/04-USB-RU.md) |
| 07-doc | [`Z:\proshivka\mv10\docs\07-APPS-AND-FIRMWARE-DEV-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/07-APPS-AND-FIRMWARE-DEV-RU.md) |
| 08-doc | [`Z:\proshivka\mv10\docs\08-HWPROBE-AND-LINUX-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/08-HWPROBE-AND-LINUX-RU.md) |
| 09-doc | [`Z:\proshivka\mv10\docs\09-ENCODER-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/09-ENCODER-RU.md) |
| 11-doc | [`Z:\proshivka\mv10\docs\11-LUT-LOG-PLUGINS-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/11-LUT-LOG-PLUGINS-RU.md) |
| 12-doc | [`Z:\proshivka\mv10\docs\12-MEMORY-POOLS-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/12-MEMORY-POOLS-RU.md) |
