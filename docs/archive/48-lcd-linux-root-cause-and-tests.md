# 48. The Nikon Z50 LCD under Linux — what is proven, what is refuted, where the real gap is, and what to run (2026-11-24)

[Русская версия](48-lcd-linux-root-cause-and-tests.ru.md)

> Archival document. Original: [`Z:\proshivka\mv10\docs\48-LCD-LINUX-ROOT-CAUSE-AND-TESTS-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/48-LCD-LINUX-ROOT-CAUSE-AND-TESTS-RU.md), 2026-11-24.

Continuation of [`docs/46-LCD-LINUX-HANDOFF-RU.md`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/docs/46-LCD-LINUX-HANDOFF-RU.md). The previous document stopped at "all registers match stock, no picture is coming out, the main candidate — panel power from the EX MCU". This document is the result of the research series of 24.11 (7 assistants + the consolidated check): the conclusion changes.

Tags: **[CAM]** verified on the camera (third-party logs read and cross-checked), **[STATIC]** statics of the EG C2.60 firmware (`eg1630_026000.bi`, base 0x10020000), **[SDK]** vendor SDK/GPL source for the same IP (not Z50 hardware), **[QEMU]** QEMU model, **[HYP]** hypothesis.

Research series folder: `<workspace>\isledovania\2026-11-24-socionext-lcd\`. Nothing was deleted or edited outside it; the firmware and the camera were not touched (the camera is not connected to the PC, there are no ports).

---

## 1. The main points (short)

1. **[CAM] Objective symptom: the display timing generator does not count under Linux.** After replay-10 `DCORE.TRG` (0x20145200) reads 0x13 "start accepted", but the flag register `DCORE.INTF` (0x20145214) is always 0 (logs 59, 61, 62: `20145210: 0011f1f1 00000000 …`). In stock, with the same `INTE` = 0x0011F1F1, the frame flag **VF (bit 16)** is permanently set (`INTF` = 0x00110000), and after each start it sets within 6–24 ms. So the problem is earlier than the panel: **the clock/reset sequence of the display block**, not only the panel power. This gives a numeric success criterion for any experiment: `peek 0x20145214` → `00010000` or more.
2. **[STATIC]+[CAM] All previous replays repeated static values, while stock performs dynamic actions that never happened in Linux even once.** Two of them — at **every** start/screen switch, the third — at the start of the video path:
   - the display clock-domain "strobe" `0x04281030`: `→ …03 → …02 → selector` (9 = LCD) — at every start;
   - the engine clocks `0x20070000` for ~4 ms: `0x04281044` bits 1,3 → 0 and `0x04280080` **bit 14** → 0, then back — 80–280 ms before the display blocks stop [STATIC, A3: no paths from the display service lead to it; A5: driver `services\capture` 0x1008f5b4–0x1008f8a6, IRQ 122]. Not related to the screen;
   - enabling the "group 3" island (sensor capture) via block `0x04287000`: stock does this **before** the strobe at the first LCD start (`FUN_1024e022` → `FUN_100e4498(4)` → `FUN_1024d00c(0)`); in Linux the island is off.
   The final values of these registers in Linux match stock (except `0x04287000`) — that is why the diff lists against the statics were "almost clean". Which of the three actions is the decisive one is not established; the order of checks is in section 4.
3. **[STATIC] `FUN_10117b5a(res 0x156, 0x40001)` — a NO-OP** (`cmp r1>>16, 4 → return`). Module 0x10117xxx is not the EX MCU channel but an interface to the hardware block **0x04287000**. In the LCD enable functions stock **does not send a single MCU command**. The "MCU powers the panel" hypothesis is neither confirmed nor refuted, but it is no longer the main candidate.
4. **[SDK] 0x2014C000 is not a "panel link" but MIPI DSI TX (Synopsys)**: +0 = VERSION, +0xB0 = PHY_STATUS. In LCD mode DSI is switched off both in stock and in Linux (`2014D000 = 1, 2`). It has nothing to do with the parallel LCD.
5. **[CAM] SPI channel 8 (0x2C0A0800) is the sensor port** (`firewere\firmware\include\hw\hw_map.h:16` `SENSOR_CH8_DATA`), not a display bridge. It is configured in stock because the sensor is streaming.
6. **Refutation of my own hypothesis (a lesson).** I considered the difference to be the stopped DISPAH/DISPAX clocks (CLKSTOP3) — it turned out to be a comparison against a dump of the **PC mode**. In the real live-view snapshot `stock-lcdsnap\LCDSNAP.TXT` the CLKSTOP2/3 words = `FFFFFFFF`/`01FFC1FF` — exactly as in Linux. **The reference for the LCD is LCDSNAP only (BEFORE + TRACE), not 52-diff.txt.**
7. **[SDK] The complete register map of the display IP JDSDISP3A has been obtained** (0x20140000–0x2014FFFF) with field names — a ready basis for a driver (section 3).

8. **[STATIC+CAM] The strobe at boot is already executed by our SAPP loader** (`DOM8_ASM` in [`линукс\sapp\build_sapp_linux.py`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/sapp/build_sapp_linux.py) — the same sequence as `FUN_1024d00c`: domain 8 on and isolation → config 0x2C/3 → on → selector 9), and it also sends boot commands 0, 1, 3 to block `0x04287000` (`MBOX_ASM`; on the camera "answered 0/1/3, status 0x3F → 0x34" was recorded). That is, the strobe was there, but with the capture island off — therefore the first experiment now is "island 3 → strobe" (B), and only then the clean strobe (A).
9. **[STATIC] The EX MCU is not involved by the code:** the command table of channel 1 contains exactly 8 status commands, not one of them writes GPIO; there is no "SoC went silent" session timeout in the MCU; the rails are set at POWER-ON before the SoC boots. The "breathing" inputs (p9 b5–b7, p1 b12/b13, p7 b9) are not read at all by the EG firmware — there is no "panel ready" signal among them.
10. **[STATIC] The signatures are settled:** `FUN_102666ae` = ON, `FUN_1026671c` = OFF (both assistants agree). "Power bits" are IP clock-stop bits (1 = stopped), not power and not GPIO.

---

## 2. What the IP is and how stock starts it

### 2.1 Blocks (SDK `MILB_Header\include\Image\{_jdsdisp_top.h, __jdsdisp_dcore.h, __jdsdisp_lch.h, __jdsdisp_grch.h, __jdsdisp_dsi.h}`)

The IP is called **JDSDISP3A**. Two MAIN instances of 0x4000 each: LCH (video layer) +0x0000, DCORE (timing generator, composer, output) +0x1000, GRCH[0]/GRCH[1] (OSD graphics layers) +0x2000/+0x3000. On top: +0xB000 DBG, +0xC000 MIPI DSI TX, +0xD000 MDSCTL, +0xE000 HDMI-control.

| Z50 | SDK | Meaning | Stock (LCD) |
|---|---|---|---|
| 0x20144000 / 0x20144100 | LCH.LRST / LCH.LTRG | video layer reset / start(1)-stop(2) | 3 |
| 0x20144200 / 0x20144204 | LCH.LIDT0 / LIDT1 | input format | 0x00300000 / 0x01E002D0 |
| 0x20144208 | LCH.LISIZE | IHSIZE, IVSIZE | 0x01E002D0 (720×480) |
| 0x20144210 / 20, 0x20144240 / 50 | LYSA, LCSA, LYHGA, LCHGA | Y/C addresses and strides | stock buffers |
| 0x20144260 | LCH.LIBCTL | IBEN, bank number | 0 |
| 0x20144500 | LCH.LALP.ALP | video layer alpha (0 = transparent) | 0xFF |
| 0x20145000 | DCORE.RESET.SR | reset | 0 |
| 0x20145100 | DCORE.IFS | 0 none, 1 LCD(DPI), 2 HDMI, 3 MIPI; change only in reset | 1 |
| 0x20145200 | DCORE.TRG | start(1)/stop(2); reads 3 while running | 0x13 |
| 0x20145204 / 08 | TGKST / TOCTL | CON; CKOEN b7, CKICEN b8, WBEN b16 | 0 / 0x100 |
| 0x2014520C / 10 | INTC.VFTMG / INTE | masks: GR0EE b4, GR1EE b5, LREE b8, GR0REE b12, **VE b16**, VE2 b20 | 3 / 0x0011F1F1 |
| **0x20145214** | **DCORE.INTF** | the same bits, W1C; **b16 = VF (frame flag)** | **0x00110000** |
| 0x20145218 | AXISTS | AXI error codes | 0 |
| 0x20145220 / 24 | RPGCTL / RPGEN | shadow at VSYNC / enable shadow loading | 1 |
| 0x20145300 | POLSEL | VDPS b0, HDPS b4, VEPS b8, HEPS b12, CKEG b16 | 0x11 (Hsync and DE are active low) |
| 0x20145308 / 0C | VCYC / HCYC | total rows / total pixels | 0x020D020D / 0x35A (525 × 858 → 59.9 Hz at 27.0 MHz) |
| 0x20145310 … 0x2014532C | OVPW, HPW, VBLK, HBLK, VDLY, HDLY, OVSIZE, OHSIZE | timings | 0x10001, 1, 0x1515, 0x51, 0, 0, 0x1E0, 0x2D0 |
| 0x20145400 | DOMD | MODE[7:0], OBPSL, OBUSL | 0x41 |
| 0x20145480 | BLDCTL | layer blending order | 0x2310 |
| 0x201454D0 … | DOCTL0–2 | component order at the output | 0x2310 / 0x26001300 / 0x0700 / 0xEB00F500 |
| 0x20145410 / 14, 0x20145420 … 0x20145447 | FDOEN / FODATA, BLANKDT, CLBHSIZE, CLBDT | forced output, color bars | 0 |
| 0x20146000 / 0x20146100 | GRCH0.GRRST / GRTRG | reset / start of OSD0 | 0 / 3 |
| 0x20146200 | GRIDT | IFMT[2:0] (Z50 = 6), CACHE | 0x00030006 |
| 0x20146204 / 08 | GRTISIZE / GRTDSTA | transfer size / position | 0x01E002D0 / 0 |
| 0x20146210 | GRIPO | component order in a pixel | 0x02000301 |
| 0x20146218 | GRERCV | recovery after an AXI error | 1 |
| 0x20146400 | GRISIZE[0] | size of area 0 | 0x01E002D0 |
| 0x20146440 / 0x201464C0 | GRSA0[0] / **GRASA[0]** | color address / **alpha plane address** | stock buffers |
| 0x20146500 / 0x20146540 | GRHGA[0] / GRAHGA[0] | color stride (bytes) / alpha stride | 0x5A0 / 0x2D0 |
| 0x201465C0 | GRAREN | bit 0 = area 0 is shown | 1 |
| 0x20146810 … 48 | GRRSZ0–3, GRY2R | resizer, YCbCr→RGB | 0 / 0x0101 / 0x0101 / … |
| 0x20146880 | GRALP.ALP | OSD alpha (0 = transparent, 0xFF = opaque) | **0 in replay-10** |
| 0x20147000 | GRCH1 | the second OSD layer | — |

The column "Stock (LCD)" is the values of LCDSNAP and of the stock trace in the emulator (the same values are reproduced in replay-10); `INTF` in running stock = 0x00110000, and right after a stop/clear = 0.
Two places worth checking when the generator comes alive and the screen stays black: `LCH.LALP` is already 0xFF (replay-10 writes `0x20144500 ← 0xFF`), but **`GRCH0.GRALP` (0x20146880) in replay-10 = 0**; the vendor driver `disp8m-fb.c` sets `GRALP = 0xff`. [HYP] If this is the global alpha level of the OSD layer, the layer would be invisible; for the format with a separate alpha plane (0x30006, buffer 0xDFD00000 = 0xFF) the role of the register is not established. The register was not read in LCDSNAP — `peek 0x20146880 1` cannot be verified on stock; an experiment remains.

### 2.2 The reference start sequence (GPL Linux `drivers/video/fbdev/socionext/disp8m-fb.c`, the older generation of the same IP)

reset of all three blocks → `LTBLASET=0x333` → `IFS` (in reset) → `LRST=0` → `LIDT/LISIZE`/strides → OSD:
`GRRPGCTL=1, GRIDT, GRTISIZE, GRISIZE, GRHGA, GRIPO=0x03000102, GRAREN=1, GRERCV=1, GRALP=0xff` →
`RESET=0` → `RPGCTL=1` → `DOMD` → `TOCTL` → `INTE` → `INTC=3` → `HRFCTL=1` → timings → **clock (clk_set_rate
lcdclk)** → `RPGEN=1` → `GRTRG=start` → `TRG(start DCORE)`.
SDK RTOS (`basefw\fj\disp\src\disp.c`, `fj_disp_lcd_config`): `CLKSTOP3_LCDCK(stop)` → programming
**PLL04** → `CLKSTOP3_LCDCK(start)` → DCORE reset → interface selection → `Im_DISP_Init()` → parameters →
DCORE start, then MAIN. That is, **the LCD clock is reconfigured and run through a stop/start at every
configuration**, and this block was absent from our replays.

### 2.3 What stock Z50 does at every screen start/switch [CAM, LCDSNAP trace]

The full "viewfinder → LCD" cycle (t = 3990…4022 ms):

```
3990  stop: LCH.TRG=2, DCORE.TRG=2, TGKST=0, INTC=0, INTE=0, INTF=0, RPGCTL=0, GRCH0.TRG=2, GRIDT=0, GRERCV=0
      XGA timings → neutral, DOMD=0
3994  DCORE: TGKST=0x100, INTC=3, RPGCTL=1; VCYC=0x020D020D, HCYC=0x35A, OVPW=0x10001, HPW=1,
      VBLK=0x1515, HBLK=0x51, OHSIZE=0x2D0, DOMD=0x41; SPI ch9 for the LCD (DIV=0x31, CTRL=0x3F, +0x34=0x9F60)
3994  0x04281030: 04032C00 → 04032C03          ← clock-domain strobe: "refresh"
3996  0x04281030: 04032C03 → 04032C02
3998  0x04281030: 04032C02 → 09032C00          ← selector 9 = LCD   and immediately DCORE.TRG = 0x13 (start)
4006  INTF = 0x00010000                        ← VF: the frame is running (after 8 ms)
4010… panel words over SPI ch9 (CS = GPIO p4 b8)
```

The "LCD → viewfinder" cycle, and additionally every ~2 s the trace contains a switch of the block clocks (in the first version of the document it was called a "reset pulse"; per A3 — the engine clocks `0x20070000` around its stop, not related to the display):

```
0x04281044: B03DB08A → B03DB080   (bits 1,3 → 0)
0x04280080: 01FFC1FF → 01FF81FF   (bit 14 → 0)
… 4 ms …
0x04281044 → B03DB08A ; 0x04280080 → 01FFC1FF
```

⚠ The pair of trace lines `C 3994 20145328 000001E0>000002D0` / `2014532C 00000280>00000400` in LCDSNAP is corrupted
(the true LCD values are OVSIZE 0x1E0, OHSIZE 0x2D0, as in BEFORE and at 7546 ms); do not build a replay from it.

Decoding of register `0x04281030` [STATIC, A5]: bits 0–1 = "domain 8" (`FUN_101d94f8(res,8)` sets it,
`FUN_101d9444(res,8)` clears it); bit 2, bits 8–15 (config, 0x2C on the Z50) and bits 16–18 (3) are written
by `FUN_101d93d2` **only while bit 1 = 1**; bits 24–29 = the selector (`FUN_101d9418`), written **only when
bits 0–1 = 0**; 9 = LCD, 4 = viewfinder. The wrapper `FUN_1024d00c(0)` = "domain ON → config → OFF → selector 9",
called at every LCD start; `FUN_1024a8b0(1)` (PC mode) = display stop + domain ON without clearing
(in the trace: `09032C03` at 9462 ms).

---

## 3. What is proven, what is refuted, what is unknown

### 3.1 Proven

- **[CAM] The statics are reproduced completely.** Registers 0x2014xxxx, GPIO func/dir/pulls, SPI ch9, CHIPTOP
  `0x04280078–0x04280088`, `0x04281030` — in Linux after replay-10 they equal the snapshot of stock with a live picture.
- **[CAM] The generator does not run** (item 1.1). The QEMU model (`nikon-z50-display.c`) does not model the clocks and for the same state it will draw a frame — so the emulator is no helper here.
- **[STATIC] There are no MCU commands in the display block functions** — only unit reset/start (`0x20141100`), "power bits" and
  controller calls. The signatures are settled [A3, A5]: `FUN_102666ae` = **ON** (calls 0x1024cbbc, 0x1036e35e; window
  `0x042812xx` = enable), `FUN_1026671c` = **OFF** (0x1024c6ca, 0x1024d7e4, 0x1036e484; window `0x042811xx` =
  park, CLKSTOP := 1).
- **[STATIC] "gpio_power_bits" — not GPIO.** `FUN_101d9250` writes `1 << (desc & 0xFF)` into the write window
  `0x04281238 + 4·port` (clearing a bit → 0 = **enable**) or `0x04281138 + 4·port` (setting a bit → 1 = **park**); ports 0–5 =
  readable images `0x04281038 … 0x0428104C`. Verified by logs 19–21 (`poke 0x04281240 0xF` cleared bits 0–3
  in `0x04281040`). `FUN_102666ae` as a whole = enable (clear) bits 13, 14 in `0x04281040` and bit 10 in `0x04281048` —
  in Linux they are already enabled. Polarity of the words `0x04281038–4C` [STATIC, A5]: 0 = block enabled / clock running,
  1 = parked / stopped (`FUN_1008f768` = "clear bit → initialization → set bit").
- **[STATIC] Block `0x04287000` — the power-island controller** (A3, v4). In EG there are exactly 6 references: boot polling `FUN_1005392e`,
  ISR of IRQ 0xFA (`0x10117aa8`), `FUN_10117b02` (request), `FUN_10117bfc` (status).
  `FUN_10117b02`: `[+0] |= 0x100` (ON) → `[+0]` bit 4 = 1 → bits 14:12 = group → `[+8] = 1` → `[+0x10] = 0xA1`
  → wait for the flag (ISR: `[+4] = 1`). Boot path: `[+0] = cmd << 12; [+0x10] = 0xA1`; wait for `[+4]`; `[+4] = 1`.
  Words: `+0x00` [14:12] = group 0..7, bit 8 = 1 enable the island / 0 disable it, bit 4 — only in the request path
  ([HYP] enabling the completion interrupt); `+0x04` bit 0 = "done", writing 1 = acknowledge; `+0x0C` bit n =
  island n is enabled (`+0x14`, `+0x18` the code does not touch); `+0x10` = trigger 0xA1. There is no analogue in the SDK.

  | group | who asks | subsystem |
  |---|---|---|
  | 0 | 0x101109c0 (descriptor 0x00001) | SD/eMMC path 0x10110xxx |
  | 1 | 0x104d646e (0x10001) | driver 0x104d63xx |
  | **3** | 0x10117504/5e — `FUN_101174e2` (0x30001, 0x30002) | **sensor capture**; along the way RAM_PD bit 0, EXSTOP of bank 3 bits 24–26, of bank 4 bit 14, CLKSTOP1 |
  | 4 | display (`FUN_102666ae`), `FUN_10528xxx` (0x40001/2/4) | **no-op**: `cmp req>>16, 4 → return` |
  | 2, 5 | nobody in EG | always enabled |

  By the code the display does not depend on the islands; the link "LCD clock ↔ capture island" is not visible statically — experiment B checks it. On the camera [CAM]: the boot commands 0/1/3 of the loader produced status 0x3F → 0x34; in stock with a live picture
  (per the PC-mode dump) 0x3C — island 3 is enabled. In Linux only the loader writes to the block (`z50-stages.c` does not
  touch it). The writer of `0x04281030 = 0x09032C00` in the kernel is also the loader (`DOM8_ASM`).
- **[STATIC] 0x104d64xx — not the LCD chain** (the second owner of resource 0x156: group 1, CLKSTOP3 bits 6–8).

### 3.2 Refuted

| Hypothesis | Why it is not the one |
|---|---|
| The DISPAH/DISPAX display clocks are stopped (CLKSTOP3) | [CAM] LCDSNAP: `0x04280080 = 01FFC1FF` in stock with a picture = Linux. 52-diff was compared with a PC-mode dump. Polarity of helper 0x1020681a: `r2=0 → bics` (clear = running), `r2≠0 → orrs` (stop) — on the Z50 this is a 1-bit protocol, not the 2-bit fields of the SDK |
| SPI ch8 — the display bridge/PMIC | [CAM] `hw_map.h:16`: `SENSOR_CH8_DATA 0x2c0a0800` — the sensor port |
| 0x2014C000 — the panel link | [SDK] MIPI DSI TX; DSI is off (`2014D000 = 1,2`) both in stock and in Linux |
| "The EX MCU enables the panel by command" as the main candidate | [STATIC] there are no MCU commands in the LCD chain; `FUN_10117b5a(0x156, 0x40001)` — a no-op. [STATIC, A3] and on the MCU side: the command table of channel 1 has exactly 8 status commands, none of them writes GPIO; there is no session timeout; the rails are set at POWER-ON before the SoC boots — in SAPP-Linux they are the same as in stock |
| "Panel power via GPIO" | [STATIC] the power bits are bits of CHIPTOP-like registers, they are already in the stock state |

### 3.3 The real differences "stock with a live picture ↔ Linux" (per LCDSNAP BEFORE and the Linux logs)

| Register | Stock | Linux | Status |
|---|---|---|---|
| `0x04281030` | 09032C00 | 09032C00 | the values are equal; **the strobe was not executed** |
| `0x04281044` bits 1,3, `0x04280080` bit 14 | a pulse at every switch | always 1 | the engine clocks `0x20070000` around its stop — not related to the display [STATIC, A3] |
| `0x04287000…18` | island 3 enabled (status 0x3C) | island 3 disabled (status 0x34); loader boot commands 0/1/3 | group 3 = sensor capture; stock enables it before the strobe — experiment B |
| `0x04280074` | 0xC8 | 0xA4 | on stock A4 → the picture stays (PANELTEST2) |
| `0x04281040` bits 0–3,16,17,19 | parked (`DD9B090F`) | until replay-10 `DD9B090F`; replay-10 enables them (`poke 0x04281240 0x000b000f` → `DD900900` as in the PC-mode dump) | the row was removed from t2; no harm proven |
| `0x04281028` | 31004110 | 310041D0 | on stock `\|=0xC0` → it stays |
| `0x04281000/08/10` | 00100000 / 00100000 / 32000000 | 0 / 0 / 0 | brought to the stock readings in log 63, but without a display restart |
| `0x0428100C` | 00040000 | 0 | not checked |
| `0x0428103C` | 0F0F0052 | 0F0F0000 | bits 1,4,6 cleared on stock → it stays; bit 9 not checked; ⚠ bits 1/4/6 are dangerous in Linux (bit 4 killed the system in r44) |
| `0x04281054` | 20000000 (only in live view) | 0 | not checked |
| `0x04281058/5C` RAM_PD | 0 / 0 | 61C80000 / 1 | bits 19,22,23,30 were enabled on stock → it stays; 24, 5C.b0 not checked; ⚠ bit 29 in Linux kills the system |
| PWM: `0x2C011000`, `0x2C01100C`, `0x2C011124`, `0x2C011130` | 0x35, 0xCC2, 1, 0x378 | 0x1, 0xFFF, 0, 0x78 (init `FUN_1005b786` gives exactly the Linux state) | the counter is dead — section 5; CLKSTOP 0x04280088 identical (0xEE) |
| "Breathing" inputs p9 b5–b7, p1 b12/b13, p7 b9 | — | — | EG does not use these pins at all [STATIC, A3]; p5 b6 — a button with debouncing, p6 b12 — the "SoC reads a frame" output, p5 b9/b10 — MCU readiness |

### 3.4 Unknown

- The link "LCD clock ↔ capture island (group 3)" and the CLKSEL3/4 fields — only experiments A–D.
- Which PLL bit 4 of the word `0x0426A000` corresponds to: after the domain-8 strobe (r35) it read 0x0F, and 0x1F appeared
  only after the set of r36 (CLKSTOP, `0x04280024 |= 1`, `0x04280034 |= 0x50000000`, `0x04281020 = 0x90000`,
  `0x04281034 |= 0x20000000`, EXSTOP); EG does not read this word and nowhere waits for a PLL capture.
- The meaning of `+0x08` and of bit 4 of block `0x04287000`; what the engine `0x20070000` and the block `0x20205000` are.
- Why the counter of PWM channel 0 is dead with the same clock selector 0x00 as in stock.
- `GRALP` (0x20146880) in stock — it was not read in LCDSNAP.

---

## 4. Camera experiments (in order; all of them — a Linux session after `replay-10-noise-start.txt`)

The command files are in `…\isledovania\2026-11-24-socionext-lcd\main\lcd\`. The format is the same as that of replay-10
(one command per line), fed the same way as the previous replays. **The success criterion is `0x20145214`**:
after the DCORE start bit 16 must appear there (`00010000` or more). Then — look at the screen.

**T** — the isolating test (inside each file): stop of LCH/OSD0/DCORE → clearing INTF → strobe of `0x04281030`
(`…02 → …03 → …03 → …02 → …00`) → DCORE start → reading INTF. One variable per step, after each one — T.

| Step | File | What it does | What to expect | Risk |
|---|---|---|---|---|
| 0 | `u0-state-before.txt` | read-only: CLKSEL, `0x04281030`, `0x04287000`, CHIPTOP, `0x0426A000`, DCORE, INTF, bank 2, timers | the "before" snapshot | none |
| A | `t1-lcdclk-strobe.txt` | only T (the first reading of `0x04281030` must give `09032c00`) | INTF ≠ 0 → the cause is "the strobe was not executed at start" | low: display only; IRQ 111/132/250 are masked in the Linux GIC |
| B | `b-island3-then-strobe.txt` | **enable island 3** with the boot variant (`0x04287000 ← 0x3100`, `+0x10 ← 0xA1`, wait, acknowledge `+4 ← 1`) → T | status `+0x0C/+0x14/+0x18` = 0x3C; INTF ≠ 0 → the cause is "the capture island is disabled" | low: it will enable only the capture island, and our loader already sent commands to this block |
| C | `c-restore-bank2-then-strobe.txt` | return bank 2 to the boot state: `poke 0x04281140 0x000b000f` (park bits 0–3, 16, 17, 19 → `0xDD9B090F`) → T | `0x04281040` = DD9B090F; INTF ≠ 0 → replay-10 was enabling someone else's IP | low: this is the state before replay-10 |
| D | `d-clksel-then-strobe.txt` | CLKSEL as in stock (`0x04281000 ← 0x00508880`, `0x04281008 ← 0x80300000`, `0x04281010 ← 0xBA000000`) → T; then `0x0428100C ← 0x00040000` → T | readings 00100000 / 00100000 / 32000000; INTF ≠ 0 → the clocks | the first part was executed in log 63; `0x0428100C` **was never executed on the camera** — the risk is unknown |
| — | `u1-powergroup3-on.txt` | the same enabling of island 3, but via the stock request path (`0x3110`, `+8 ← 1`) | `0x0428700C` bit 3 = 1 | medium: nobody services IRQ 250 in Linux — an immediate confirmation |
| — | `t4-pwm-backlight.txt` | the 12 timer channels (which ones count) + the stock values of channel 0 (`+0x24 ← 1`, `+0x30 ← 0x378`); if the counter is stuck — the clock hypothesis (byte `0x31`, reset pulse) | the counter **`0x2C01110C`** changes | low |
| — | `q3-restart-only.txt` | a restart of the display blocks without panel words | — | low |
| — | `t3-evf-xga.txt` | **XGA timing on the LCD pins**, selector 4 (not output to the viewfinder) | INTF ≠ 0 — the generator is alive on another clock | low; after the test return the selector to `09032c00` |

If INTF came alive and the screen is black — next `LIDT0` (`0x20144200 ← 0x00300004`) and a restart of the layers; do not touch `GRALP`
(0x20146880): 0 is the stock value, with format 0x30006 the layer does not go dark [STATIC, A5];
restart the layers (`q3`). If INTF stayed 0 in all steps — the generator lacks a clock outside these registers;
the LINUXAPP path remains (section 6).

The file version is the third (the isolating scheme of A3 + the corrections of A5, `main\lcd\make_replay14.py`); the previous ones are
`main\lcd\_v1-superseded-24-11\`, `_v2-superseded-24-11\` (there too is the withdrawn `t2-wake-strobe-restart.txt`: "waking
the block" is not related to the display). Every line was checked against the console syntax (peek/poke/cat).

Do not run: `..\clkstop\p1-clkstop-probe.txt`, `replay-11a/11b` (the hypothesis is refuted), `replay-13-spi8.txt`
(SPI ch8 — the sensor), `q1/q2`. `replay-12-exstop.txt` — the spare one: CLKSEL requests + `0x04280074 ← 0xC8` before the full replay.

---

## 5. Backlight: why there is no PWM and how to bring it back (corrected per the A5 review)

Block `0x2C011000` is not "a PWM with a global counter" but a 12-channel timer (per the QEMU model `z50_channel_access`,
lines 1682–1798, and the stock trace):

| Register | Meaning | Stock | Linux |
|---|---|---|---|
| `0x2C011000` | the channel enable mask (12 bits) | `0x35` = channels 0,2,4,5; `35 ↔ 34` at backlight on/off | `0x1` = channel 0 |
| `0x2C011004`, `0x2C011008` | writing of the counter preset (value + bit of the selected channel), **write-only** | — | — |
| `0x2C01100C` | the interrupt mask (unrelated to the clocking) | `0xCC2` | `0xFFF` |
| channel n: `0x2C011100 + n·0x100`, `+0x04` | the clock-select byte (`0x31` = 1 µs per the model); stock channel 0 has `0x00`, a different source | | |
| `+0x08` / **`+0x0C`** | the period (reload) / **the counter — read** | `0x712` / changes 14 222 times in 30 s | `0x712` / **always 0** |
| `+0x24`, `+0x2C`, `+0x30`, `+0x38`, `+0x3C` | start/repeat, `0x378`, terminal count, repeat limit | **1**, `0x378`, `0x78`, … | **0**, 0, `0x78`, … |
| bank 0: `0x2C010100 + (n+1)·0x100`, `+0x10` | flags (W1C) | | |

That is, in Linux the backlight channel is enabled but **does not count** — there is no tick. Where stock changes the brightness is unknown
(`0x2C01112C` does not change in the trace; in the first version of the document this register was mistakenly called the "duty cycle").
The differences of channel 0 from stock [STATIC, A3]: `0x2C011000` = 0x35 against 0x1 (in stock channels 2, 4, 5 are also enabled),
`0x2C011124` (stock 1, in Linux 0), `0x2C011130` (stock 0x378; replay-10 writes 0x378 to the wrong address
`0x2C01112C`). `0xCC2` is the interrupt mask, it does not affect the counting; CLKSTOP `0x04280088` is identical (0xEE).
Experiment `t4`: first the stock `+0x24 ← 1` and `+0x30 ← 0x378`, reading the counter `0x2C01110C`; if it is stuck —
the clock hypothesis of A5 (byte `0x31` + reset pulse `+0x00`). If the counter starts running — pin p9 b1 into the timer function
(`poke 0x04282224 0x12`). Why the counter is dead with the same clock selector 0x00 as in stock was not found.

---

## 6. LINUXAPP and AMP (if nothing brings the clocks alive)

### 6.1 What has been established [STATIC/CODE, A4]

- **The EX MCU is not a threat to LINUXAPP [STATIC, A3]:** the MCU image has no "SoC went silent" session timeout (the countdown
  counter is written only during initialization), there is no panel power command in the channel 1 table (8 status commands), the rails
  are set at POWER-ON before the SoC boots. Consistent with [CAM] "SAPP-Linux lives > 20 min without keep-alive".
- Entry into Linux: ARM state, SVC, A/I/F masked, **MMU off, D-cache off**, `r0=0, r1=~0, r2=DTB`,
  `pc=zImage` (`линукс\sapp\build_sapp_linux.py:15-16, 1098-1136`). The r48 layout: zImage `0xA2000000`
  (1 632 728 B), kernel `0xA0008000`, DTB `0xA8000000` (2281 B), initramfs `0xA8100000` (908 240 B).
- SMP r48: core-1 is released from the ROM park `0x04008FF0` / `0x04008FF8 = 0xBABEBABE` + `sev`
  (`kernel\src\arch\arm\mach-milbeaut\z50-stages.c:434-467`) — LINUXAPP must leave core-1 there.
- The state in which the NKA application will find itself: MMU **on** (TTBR0 = 0x10030000, DACR 0x55555555,
  SCTLR M=1,C=1,I=1), VBAR 0x10034140 ([`mv10\evidence\z50-boot-sequence.txt`](https://github.com/n510z/z50-firmware-re/blob/main/mv10-workspace/evidence/z50-boot-sequence.txt)); GICD `0x04301000`,
  GICC `0x04302000` (CBAR 0x04300000); MPIDR `0x80000F00/01`, ACTLR 0x6040, NSACR 0, CPACR 0 [CAM].
- In T-Kernel 2.0/SMP there are **no** `tk_loc_cpu/tk_unl_cpu`; `tk_dis_dsp` acts only on its own core. The second
  core can be stopped only by an interrupt handler (`tk_def_int` + an SGI to core-1) — **not verified**.
- Reading the card — into the heap only, in chunks of ≤ 16 KB, with `cache_clean_inval`; the NKAAPP task without `TA_ASSPRC`
  (it may end up on any core).
- The reference on the same silicon is `sources\stubby-1.60.1\src\` (GP1/GP2): `CONFIG_RTOS_OWNS_IPS` (the loader does not
  touch resets/RAM_PD/GPIO/GPV), entry into Secure, `kernel_entry(0, 0xFFFFFFFF, dtb)` without
  `cleanup_before_linux` — they have no "MMU on → off" transition out of a running system at all.

### 6.2 A production AMP precedent on the same silicon [CODE, research-series finding]

`sources\m10v_mono\linux-bsp\linux-4.4.15\drivers\video\fbdev\mlb_ipcu_fb.c` (Pentax K-3 III Mono, SC2000A,
Linux 4.4.15 ARM32 next to T-Kernel): **Linux does not touch GR/DCORE itself.** The framebuffer "sni-gr" (lcd-gr0,
lcd-gr1, hdmi-gr0, hdmi-gr1; nodes in `arch\arm\boot\dts\sc2000.dtsi:1023-1120`, parameters
`fb_common { ipcu_unit = <1>; ipcu_ch = <3 2>; }` in `mlb01-evb-rtos-*.dts`) collects a list of register
records and sends it via IPCU to the RTOS ("Use IPCU to send a request to RTOS"); the RTOS owns the clocks,
resets and the panel. In the same file under `#ifdef TEST_DISP` there is a direct MMIO variant with the full GR
initialization order and a reset handshake: `GRTRG=0 → wait for readback 2 → GRRST=1 → 0 → GRIDT, GRTISIZE,
GRTDSTA, GRIPO=0x03020100, GRISIZE, GRSA/GRASA, GRHGA, GRDSTA, GRRSZ0=1, GRRSZ1, GRRSZ2, GRAREN, GRTRG`.
The offset addresses match the Z50 (format +0x200 = 0x30006, color +0x440, alpha +0x4C0; DCORE VCYC +0x308,
HCYC +0x30C). GoPro GP1 — the same scheme: in the DTB of the Linux side there is not a single display node (verified in
`sources\hypoxic_gopro-HERO7\fdt`: there are no lcd/panel/dsi lines), the display and ISP tasks are on the RTOS
(`rtos_tasks`: CACHE0-2, PMU0-2, H265SRCN, CAP_CTRL, LTM_*, R2Y_INT, CNR_OTF …).

### 6.3 Three paths

| Path | Essence | Complexity | Status |
|---|---|---|---|
| I. LINUXAPP | an NKA application on stock: the screen is already on; reads ZIMAGE/DTB/INITRD from the card, shuts down MMCU/caches, parks core-1, enters Linux | high (MMU→off transition, core parking, MCU session) | design exists, no code |
| II. Auto-handover from the resume loader | a hook in the RAM copy of stock at "the panel is initialized" (the end of `FUN_1026c744(1)`), then the same deinitialization | high + a stock edit | sketch |
| III. AMP | stock on core-0 (panel, MCU, clocks), Linux on core-1 draws and asks the RTOS to output (as on the Pentax Mono) | very high: T-Kernel Z50 is SMP, handing over a core = an edit of SYSCONF/IRQ routing | justification only |

LINUXAPP risks: the EX MCU session (in SAPP Linux it lives > 20 min without keep-alive — the timeout condition is unknown),
the SD driver stopping in the middle of a transaction, core-1 parking not verified. Plus: LINUXAPP automatically
inherits the strobe `0x04281030`, the reset pulses and group 3 — that is, it masks any of the three causes of section 1.

---

## 7. Workarounds for the picture (if the LCD does not yield)

1. **The viewfinder.** The same DCORE, selector 4, XGA timings — the configuration is taken entirely from the stock trace
   (`t3-evf-xga.txt`). The OLED is powered by a separate bus; the chance that it comes alive where the LCD does not is non-zero.
2. **HDMI** — blocks `0x2016C000 / 0x2017F800 / 0x20160600`; ⚠ reading without a clock hung the system. By the stock code
   the power domains are `0x04281038` bit 17 and `0x04281040` bit 13, both parked in Linux [STATIC, A5]. Enablement plan:
   `poke 0x04281238 0x00020000` → control read `0x20160414`/`0x20160600` → `poke 0x04281240 0x00002000` →
   configuration per the stock values; IFS→2 only in DCORE reset ([`a5-lcd-controller\INTERIM-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-11-24-socionext-lcd/a5-lcd-controller/INTERIM-RU.md) §19).
3. **Frames over USB** (the picture on a PC): the USB console CDC ACM (COM3) already works on r48. The next step —
   a second gadget config CDC ECM/g_ether and delivering frames from a `/dev/fb0`-like buffer, or UVC
   (the descriptors are in the FX3 SDK examples). Not started; the estimated USB3 throughput is sufficient for 720×480.

---

## 8. The driver skeleton (what to write in Linux after it comes alive)

`nikon-z50-fb.c` (platform, simplefb-like): `probe` = ioremap `0x20140000–0x2014FFFF` +
`0x04281000/0x04280000/0x04287000`; `enable` = [group 3 ON] → [reset pulse] → stop of the three blocks →
reset → `IFS=1` → LCH/GRCH0: `GRIDT=0x30006`, `GRTISIZE=720×480`, `GRHGA=0x5A0`, `GRAHGA=0x2D0`,
`GRIPO=0x02000301`, `GRSA0/GRASA0` = CMA buffers, `GRAREN=1`, `GRERCV=1`, **`GRALP=0xFF`** → DCORE:
timings (858×525, 720×480), `POLSEL=0x11`, `DOMD=0x41`, `TOCTL=0x100`, `INTC=3`, `INTE=0x11F1F1`,
`RPGCTL/RPGEN=1`, `BLDCTL=0x2310`, `DOCTL*` → **strobe `0x04281030`** → `GRTRG=1`, `LTRG=1`, `DCORE.TRG=1`
→ polled `INTF.VF` as the vsync source (in stock, for IFS=1, this is IRQ 111, in Linux 143); the panel — SPI ch9 (`0x2C0A0900`, clock `0x04281014 ← 0x00980009`,
CS p4 b8, reset p1 b6, 169 words); the backlight — PWM `0x2C011000`. Format `0x30006` = packed YUV422
[Y0 Y1 U V] + a separate 8-bit alpha — in fbdev this is `DRM_FORMAT_YUYV`+alpha or a conversion
in userspace; for menus/text the OSD layer with a constant alpha of 0xFF is enough.

---

## 9. Safety rules (all of those from docs/46 §9 apply)

- Only the user flashes the firmware; NKA applications — files on the card.
- In Linux **never**: clear `RAM_PD 0x04281058` bit 29, set `0x0428103C` bits 1/4/6, read
  unclocked blocks (`0x2016C000` hung the system), touch I2C2 `0x38` with our own driver.
- Do not touch DWC3 from the SAPP loader; in firmware-flashing code — without `ldrex/strex`.
- `0x04287000` — an unidentified block: only the stock protocol, only the ON direction, immediate acknowledgement.
- The camera is not connected to the PC right now: all experiments of section 4 are prepared, but **not a single one was executed**.

## 10. Research series files

- Assistant reports: [`a3-lcd-power\INTERIM-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-11-24-socionext-lcd/a3-lcd-power/INTERIM-RU.md) (v4: the island controller `0x04287000`, the enable graph of the display,
  EXIU, the EX MCU side, the "breathing" inputs, PWM, the MCU frame hook points), [`a5-lcd-controller\REVIEW-OF-COORDINATOR-FILES-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-11-24-socionext-lcd/a5-lcd-controller/REVIEW-OF-COORDINATOR-FILES-RU.md)
  (the review of the commands) and `INTERIM-RU.md` (the register map, MIPI DSI, PWM), [`a4-linuxapp\INTERIM-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-11-24-socionext-lcd/a4-linuxapp/INTERIM-RU.md) (entry conditions,
  T-Kernel, stubby, AMP), `a2b-opengate
otes\OPEN-GATE-PLAN-RU.md`, `a2-emulator
otes\FINAL-RU.md`.
- Commands (version 3): `main\lcd\` — the generator `make_replay14.py`: `u0-state-before.txt`, `t1-lcdclk-strobe.txt` (A),
  `b-island3-then-strobe.txt` (B), `c-restore-bank2-then-strobe.txt` (C), `d-clksel-then-strobe.txt` (D),
  `u1-powergroup3-on.txt`, `t4-pwm-backlight.txt`, `t3-evf-xga.txt`, `q3-restart-only.txt`; the previous versions —
  `main\lcd\_v1-superseded-24-11\`, `_v2-superseded-24-11\`. `main\clkstop\` (the hypothesis is refuted, the
  field-name decoder remains), `main\spi8\` (the USIO table), `main\emu-video\` (`emurec.py` v3), the scripts that patched this
  report `main\patch_doc48_v*.py`. Similar processors — `docs/49`.
- Nothing outside the research series folder was changed.

## Provenance

- `<workspace>` — the research workspace [`Z:\proshivka`](https://github.com/n510z/z50-open-gate/blob/main/collection/README.md) (not included in the repository).
