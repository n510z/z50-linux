# sedirk_nikon-z-astro-firmware + A2Sumie NijiN: Z6 ISP reconstruction, RAW decoder, Z8 AF architecture

[Русская версия](05-sedirk-a2sumie.ru.md)

> Archival document. Original: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\round2\re-hw\05-sedirk-a2sumie.md.


## sedirk_nikon-z-astro-firmware (Z6 C3.80, ARM926 EG1620, 23 releases, 105 patch spans)
### Methodology (the main points)
1. **Starting from external prior art**: Mark Shelley's research (markshelley.co.uk) already described the artifacts (concentric rings = periodic digital correction; the flat/ratio diagnostic method). The SOURCES.md document records the links + snapshots. → LOOK FOR AN EXTERNAL REVERSE-ENGINEERING BASE BEFORE READING FIRMWARE.
2. **Container**: XOR masks (column/row/block, 3×256B) are recovered DYNAMICALLY from structural zero padding (spanning-tree differential recovery, tools/fw/z6_c380_container.py + z6_c380_zero_samples.json) — without table propagation.
3. **ISP reconstruction** (README + docs/01): the ISP frontend injects a periodic gain (4.39 DN) and 2D shading (54 polynomial coefficients) + Q12 channel multipliers (0x10122CBC) → diagnosis via the FFT comb of the RAW histogram (0.2276 cyc/DN) + flat frames; patch: routing full-size RAW past the backend buffers, zeroing the 54 coefficients, Q12→4096 (1.0x), lossless hardware bit-packer mode.
4. **RTOS property system**: ROM property table slots are checked before patching; the menu switch = a real PID 0x0526 (RAM 0xC24CDEA0) + lock PID 0x130A=0 @ 0x1014BB28. → SEARCHING FOR "PID HOOKS" IN OUR EG 2.60 — a way to add menu options through the stock property system.
5. **Verification**: Unicorn-native runs on a clean clone (437-case RAW pipeline matrix, 28-case register/NZCV preservation, 24.5MP packing round-trip, negative gates), updater prober (7 firmware-file checks, 5 runs of the flash scheduler with an erase-failure injection); LibRaw 0.22.2 as an independent pixel-by-pixel oracle (130 NEFs); --rebuild-from-source: Capstone re-emit of the Thumb patches and byte-by-byte comparison against the JSON recipe.
6. **Star Eater**: a 3×3 same-color neighborhood clamp (max8+8k) was found → bypassed; verified on 112 frozen hot-pixel entries (0/112 clamp hits) + bias-noise metrics.
7. **Shutter table**: extending the 1/3-EV shutter-speed table + UI labels + timer dividers (docs/04). Intervalometer: a hook on the exposure-finish callback 0x101FF392 + injection of an end-time predictor 0x1049C26C→0x1002E000 (code cave).
8. QEMU for UI previews; the build is deterministic (stdlib-only builder), verify.py checks the 105 patch invariants offline.

## A2Sumie_NijiN.WaveletRawDec (clean-room TicoRAW/Sony ARW6 decoder)
- Reverse engineering of the format FROM FILE SAMPLES (not firmware!): ISOBMFF/TIFF parsing, entropy models (Golomb-Rice 4-coef quad, GCLI unary), IDWT LeGall 5/3, Star-Tetrix RCT, NLT LUT recovered from bitstreams; the reference = bit-exact comparison against the camera's reference decoder (0 mismatched pixels over the 132-frame Z8 corpus).
- Method: "bit-exact reconstruction": unknown format elements (NLT, sign-expansion) are derived as consteval tables and validated on a corpus of hundreds of files.

## A2Sumie_NijiN.converters (SE-NZ: Sony E→Nikon Z adapter on an HC32F460; docs/ez-reference — Z8 AF study)
- **Z8_SONY_AF_ARCHITECTURE_STUDY.md**: the AF architecture of Z8 3.12 reconstructed from AArch64 machine-code mathematics (eg2070 section, baddr 0x40160000): PDAF core 0x40DB76B0 (rational formula D1=256+q(c0,d_q8), Q16 saturating division [-32768,32767] @ 0x40DB7864), CMD 0xC0/E2/E4/E6 dispatch, F#-dependent search speeds; COMPARISON with a third-party commercial adapter (Megadap ETZ21 Pro Plus, Cortex-M4 disassembly) and with our own implementation (BORYOZA V2.17) → 4 mathematical defects found in our own firmware (double division (1+β)², pole c0=-5 @ 51.2mm, tolerance 40 SE swallowing commands, E4 delta_cz bypass) → V2.18 fix + closed-loop benchmark (real lenses, green-lock criterion).
- Technique: "reference mathematics from disassembly" + "a closed-loop test stand with metrics (overshoot µm, err SE, frames to green)" + comparison with a third-party product = extraction of an undocumented protocol.
- Protocols: Z-mount SPI3 slave + SPI1 hotline 1kHz, E-mount USART1 750kbps→1.5Mbps, VSync 60/120Hz scheduler; lens DB of 275 lenses with Huffman/sparse CMD 0x24 decompression (spectral curves).
- Internal checks: pack_pub.py — 0 VFP in .ramfunc/IRQ, flash section boundaries, blackbox ring 256×32B tear-safe, journal CRC32+COMMIT.
