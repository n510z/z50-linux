# Round2: overview of firmware reverse-engineering tools (researcher's notes)

[Русская версия](notes-round2-re-tools.ru.md)

> Archival document. Original: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\round2\re-tools\NOTES-round2-re-tools.md, 2026-11-22.

Tags (the tags of the original are given in Latin form): [STATIC] — static evidence (disassembly/decompiled code); single occurrence in the gen_type_seed.py description, the document has no legend of its own.

Date: 2026-11-22. Repositories in <workspace>/mv10/sources/, our tools in
<workspace>/firewere/tools, <workspace>/линукс/sapp, <workspace>/mv10/tools,
<workspace>/mv10/tmp/*.py, <workspace>/mv10/tmp/exemu2, <workspace>/emulator/emulator.
Nothing was changed or deleted; read-only.

## 1. keowu/sjcam — AllWinner/Novatek parsers

- Reversing Scripts/AllWinner EGON - Firmware Parser/egon_parser/ (core.py, checksum.py, models.py, subparsers.py, actions.py)
  eGON header: b_instructions(4) magic(8, "eGON.BT0") checksum@0x0C length@0x10, SPL fields; checksum = sum of BE/LE u32 words with STAMP_VALUE, fieldfield 0x0C.
  update_egon_checksum(): write STAMP into 0x0C, compute, write back. Section parsing: boot0 @0, android boot @0x40000/0x20000/0x8000 (magic ANDR), squashfs scan from 0x100000 to 0x800000 step 0x1000, JFFS2 from 0x700000, JPEG-splash from 0x780000; gaps report.
- IMAGEWTY parser (allwinner_imgtwy): config file [IMAGE_CFG]/[FILELIST] — saving and loading of the header metadata and the file table for repack; checksum: sum of u32 words over 64KB blocks; virtual files V*.fex store the CRC of the first word, check_virtual_files_checksum(update=True) can repair them.
- Novatek BCL1 (novatek_bcl1): LZ decompression (escape-byte, var-size LEB128-like: 7 bits/shift), then carve: JPEG (FFD8FFE0..FFD9), RIFF/AVI; gaps are saved as N_firmCode.bin.
- PoC lessons (README): an unauth HTTP endpoint writes full_img.fex to the card → the camera itself installs it as OTA → arbitrary firmware (CVE-2026-52656). Technique: "a firmware file as the payload of another channel".
- AVIOCTRL Script/Ута.py — a client of the TCP:6666 proprietary protocol (login, keepalive, IOCTRL frames) in pure stdlib.

## 2. Hasselblad CIM (Soptik1290 toolkit, scanfsec cim-diffs, WeiCheng97)

The .cim format (docs/02):
- The public header 0x00..0x7F is textual: VHABCIM\r\n, part number, version, date YYYY-MM-DD, time HH:MM:SS, 0x1A, 0x3F=format=3, 0x40 isEncrypted magic 41 88 6a 34, 0x44 BE32 total size.
- AES-128-CBC, static key 93F82CA244AB29E0366934D56713EEA2; IV = MD5(IV_SALT || time_buf), time_buf = [yy/100, yy%100, mo, da, hh, mm, ss, 0*9]; CBC reset every 4096 bytes AND at the start of each ItemHeader (0x200,0x300,...).
- ItemHeader 0x100 B each: +0x24 BE32 offset, +0x28 BE32 length, +0x2C MD5(content+MAGIC_HASH_SALT), +0x60 ASCII name, +0x7E \r\n.
- PrivateHeader checksum (two-stage): MD5(enc[0x200:EOF] || HASH_SALT) -> hash1; MD5(hash1 || priv_plain[0x20:0x180]). Verified 100% on 6 official releases.
- No asymmetric signature → the repack passes all checks.
- Key recovery method: the base — YuHaoyua/hasselblad-cim-firmware-extractor; the structures were recovered by reversing /usr/bin/upgrade-daemon (Cim::PublicHeader/PrivateHeader/ItemHeader/EncryptedFileReader), addresses verifyChecksumFormat3 @0x2d6ac, read @0x30170.

Soptik1290 tools:
- hasselblad_extract.py (244) — decryption + scan of the file table with a regex (16+ zeros, an ASCII name, 24 bytes of meta before it).
- hasselblad_pack.py (196) — repack: a template from the original, offset recomputation with 0x200 alignment, the 2-stage checksum.
- patch_victory_qrc_file.py — an in-place Qt Resource patch: TREE_BASE 14-byte BE nodes, flags 0x02 dir / 0x01 zlib; DATA_BASE block [len BE32][size BE32][zlib]; slot = the difference of the data_offsets; zlib level 9 frees tens-hundreds of bytes; removing comments in QML frees more.
- verify_firmware_safety.py (887) — an offline validator.
- build_custom_firmware.py (644) — a custom firmware builder (modules: lite, boot speed, battery, AFC...).
- cim_emulator_loader.py (435) — direct boot of a .cim: decryption, U-Boot A/B imitation, auto-search of the Qt resource tables (DATA_BASE by the signature "...\x1aimport QtQuick", NAMES_BASE by UTF-16BE "controlscreen"+hash) in ANY version of victory-gui, a QML cache, boot of the UI emulator.
- arm_emulator/ — Docker+qemu-armhf: rootfs.tar.bz2 from the rootfs-item is unpacked into a chroot, victory-gui is replaced, patch_libm.py fixes GLIBC for Mesa swrast; mock_hardware_dbus.py replaces the hardware D-Bus.

scanfsec/cim-diffs-public: ready-made diffs of 100+ version pairs; the generator cim-diffs.py (autodiff/scan/products/versions via api.hasselblad.com); each pair: [README.md](README.md) (a human report: CIM items +0/-0/~, the file tree by top-dir, ELF symbols +funcs/-objs, new strings, scripts, lens firmware hex regions) + result.json.gz. Diff layers: CIM items / OTA images / filesystem tree / ELF symbols / strings / scripts&configs / lens firmware.

WeiCheng97 (X2D 5g-unlock): firmware/tools/extract_cim.py, repack_cim_adb.py, repack_cim_region.py, verify_cim.py.
- Inject: a shell block is inserted at the start of hbl-post-upgrade (after the first line): setprop sys.usb.config none / rndis,mass_storage,bulk,acm,adb; sed -i setup_usb.sh for persistence; log in /data/adb_enable.log.
- repack: assert of the hashes of all files, the offsets are shifted (ALIGN 0x200), hash1 (in entry +0x00) is left old for unchanged items, hash2 (+0x2C) is recomputed.
- Without reflashing: TCP 30303 → msg2dbus(signal 0x05, origin=9, dest=5, type=252) → testd (root factory daemon) → cmd 49 ProdConfig field 13 wifiRegion (EU=0 US=1 CN=6 JP=8 KR=9); cmd 52 OsSystemCommand func=1 +0x14 = "/system/bin/reboot". The frame is 257 bytes, CRC16-XMODEM over body[0x10:0xFC], cookie echo. The replies come as 1024-byte zero-padded records or as 257-byte frames.

derrickyau9 (X2DII ADB Enable): x2dii_protocol.py — CRC16-XMODEM, cmd 65 (HBLSHELL) func=1 payload=command\0 → a root shell over 30303; the limit is 232 bytes per command. x2dii_adb_enable.py — a wizard: probe → shell id (read-only) → getprop ro.product.device (eagle2_hb722) → append the pubkey to /blackbox/system/adb/misc/adb/adb_keys (staging + preserving the existing ones) → setprop sys.usb.config none; sleep 1; setprop sys.usb.config rndis,mass_storage,bulk,acm,adb → waiting for the ADB device with an identity check (up to 90 s). It never reports success based on a single send.

scanfsec/hasselblad-x-unleashed: hasselblad_monitor/kernel_runtime/uvc_ssp_guard.c and uvc_iso_recover.c — kprobe modules for the Android kernel 5.4.123-rt59-ab316:
- kheaders.ko from the camera (system_decrypted/lib/modules/kheaders.ko) contains embedded headers — they are extracted OFFLINE, without loading on the device; CONFIG_MODVERSIONS is disabled; they verify sizeof(struct module)=704, usb_function SS=32 SSP=40, the arm64 module.lds PLT placeholders.
- uvc_ssp_guard: a kprobe on config_ep_by_speed_and_alt+0x50; the pre_handler reads regs->regs[4] (the cursor of the descriptor array); if it is 0 and the speed is SSP and set_alt matches the address of the vendor function — it replaces x4 with f->ss_descriptors (SS fallback). A second kprobe usb_add_function+0xe8 (x19=f, x20=c) repairs the missing SSP array. "Armed" is false by default; on activation the exact instruction signatures and addresses are verified — a mismatch, a refusal.
- uvc_iso_recover: an ISO IN completion with -EXDEV(-18) → the status in the request is changed to 0 so that the ordinary callback reuses the requests; the gadget-callback address is taken by an exported anchor (the kernel has another callback with the same name — the signatures/offsets are verified).
- The uvc_ssp_trial.sh supervisor: loads the guards BEFORE the SBPC USB setup, unloads them after the timed restore; if the restore fails the guard stays loaded; no boot/init files are changed; evidence artifacts in /blackbox (result.json).

## 3. WonderLantern nikon-fw-key-tool (the reference recovery of the XOR tables and K8)

[README.md](README.md) describes the method in full. Format: a 32-byte plaintext header [20B SHA1 digest][12B unknown], body: 32 spaces, BE32 count, BE32 dirsize=48+32*count, a directory of 32B records [name16][off BE32][len BE32][8 zeros], the modules back to back, each ends with a BE16 CRC, the packet CRC BE16, 14 zeros. CRC-16/CCITT poly 0x1021 init 0; CRC(payload||CRC)==0 → the packet CRC does not catch a modification of a module with a recomputed module CRC (both levels must be checked).
XOR: plain[i] = cipher[i] ^ T1[i&0xFF] ^ T2[(i>>8)&0xFF] ^ T3[(i>>16)&0xFF], period 2^24.
extract_key.py 5 stages (from the README):
 1. T1 up to a constant: the repeating sectors = fill; normalization by the first byte gives T1^T1[0].
 2. The constant: a brute force of 256 variants of g, T1=norm^g, decryption of the first 2 sectors, the "directory validity" scoring (the record count + the coherence of the extents).
 3. Observations: the sectors that became constant after subtracting T1 give T2[a]^T3[b] (a majority vote for each cell (a,b)).
 4. T2/T3: a bipartite graph, a majority iteration (gauge T2[0]=0), until convergence — it tolerates bad cells (analogous to LDPC bit-flipping).
 5. T3 repair: for each b, a byte histogram over all sectors of the block; argmax(count[c]+count[c^0xFF]); choosing the member that gives more zeros (printable scoring is NOT reliable: XORed UTF-16LE can look "more readable" than the correct text).
Acceptance: full directory validation + CRC on all images; the SHA-256 of the tables is written into key.json. The MINIMAL set: Z_8_0311.bin, Z7_2_0170.bin, Z_6_0380.bin, Z_50_0260.bin (Z50 is in the set!).
solve_signature_e7.py: K8 = seed ^ k, k[i]=(b + a*((i+1)*M + i*(i+1)//2)) & 0xFF; M∈{0x260, 0xD3}; the seed lies 24 bytes before the SHA-1 IV literal (0123456789abcdef LE); a brute force of 2*256*256=131072 combinations per seed candidate; several revisions must converge on one K8. Only Z8/Z9 (the model from the name of the first module 2070/1990); E6 builds the seed from immediates — a different method.
repack_firmware.py: --patch-module MOD:OFF:HEX, --replace-module MOD=PATH, --selftest (a repack without edits must match bit-for-bit), exit codes 0..11.

## 4. 11ly322/z5-fw-research (Z5/Z50 = our EXPEED 6 class)

docs/digest.md: the digest chain in eg: the entry eg+0x1b6e10, inject_k8 (eg+0x1bdd96) copies 8 bytes from 0x10000088 (ROM) into ctx+0xC, digest_entry (eg+0x1beeda): state=rev(~0x448)=0xB7FBFFFF, cb(ctx+0xC,8,state) → K8; K8 = ROM[0x10000088:0x10000090] ^ keystream; header[0:0x14]==SHA1(body[0x20:]||K8).
KDF (eg+0x1bdca8): the tables T,U (256 B each, eg+0x1ce10e4/0x1ce11e4 for Z5); x=fold(state)=a 4-byte XOR; b=T[x]; acc=the number from the model name "Z_5" (toupper, space → special), a=U[acc]; k[i]=b+a*((i+1)*0x260+i*(i+1)/2) mod 256. Z5: acc=55, a=0xa3, b=0x47. Cross-check: acc("Z_8")=58 → U[58]=0x7f matched the E7 solver.
A full offline scan with a 1-byte step of all 8-byte windows: no window XOR keystream gives the SHA1 → the seed does NOT lie in plaintext in the firmware → a container with a modified body cannot be signed; the way is bare modules.
The load base 0x10020000: empirics — 38% of the literal addresses = push prologues at 0x10020000 vs 0.6% at 0x10000000.
keys/z5_xor_tables.json: T1/T2/T3 hex + SHA-256 + sources (Z7_2_0170.bin...). One table for Z5/Z6/Z7II/Z50/Z6II/Z8 (the method: the same tables decrypt and validate by CRC on different cameras).
flashing.md: the bare module EG1650??.BIN (?? = the minor version), the root or firmware/ on FAT32; the version comparison is by NAME, not by the Ver. string; the update is rejected if the name-version is not higher; crc16(module)==0 is mandatory; "There is many update files." when there are several.
patches.md: concrete patches (verify disabling 0x1B6E10 → movs r0,#0; bx lr; 900s; the bitrate tables 0x6FC844 stride 0x1C; the video table 0x685584 16x0x12; a code cave in the last 4096 B of the module, a veneer ldr.w r3,[pc,#4]; bx r3; .word). The 135 Mbps upper limit — the H.264 Level 5.0 MaxBR, not a table.
tools/: z5fw.py (a library: crc16, crypt, parse), verify.py, mkmodule.py, decrypt.py.

## 5. LuoStickmin E4/E5 tool (12 models, 22 DSLR versions)

README.en.md §3.2-3.3: the same 5-stage scheme, the tables are shared per generation; "keystream reuse + known plaintext". The key theory: the sector structure K(s+p)=T1[p]^C(s). The wrappers: A (tag@0x00, no header), B (a 32B header, tag@0x20), C (0x260, Z5II/Z50II/Z6III/ZR — rejected).
docs/k8-dslr.en.md: the K8 generator as an equivalent parametrization: value=T1[index]; inc=0x160*step; 8 times: value+=inc; inc+=step; ks[j]=value; K8=raw^ks, raw=D319A081BBF520EF @0x10000080 — one constant for all 5 models. A brute force of 65536 (index,step), the judge is SHA1(body||K8)==header[0:20]. k8_solve.c: the SHA1 midstate of the body once, 65536 finalizations — seconds.
T1 is present in EVERY image (found by the offsets in the decrypted modules) — the technique: the generator table lies in the firmware itself.
repack_firmware.py --k8 recomputes the keyed digest; --keep-tags preserves the ASCII tags in the 8-byte reserved fields (the D750 _wma entry tag "crc.bin").
keys/: the d3400/d500/d5600/d5/d850 K8 JSON. VALIDATION_MATRIX.md, ISSUES_TO_CREATE.md.
Related: LuoStickmin_E4_HQ_VID — a data-driven patcher: a profile JSON describes the table (offset/stride/fields), patches with expect checks of the stock values, utf16 menu labels (taking into account the absence of the 'Q' glyph in the font!), --check/verify "not a single byte outside the declared fields is changed". scan_movie_modes.py searches for the tables.

## 6. noahengelking/nikon-d7500-firmware-notes

METHOD.md: acquire→hash; triage (read-only: entropy, space label, module table, CRC); decrypt (the public tables); validate (both CRC levels); K8 via a 65,536-candidate search (the upstream raw constant); repack with a modified version (an offline pass); the feature comparison via UTF-16LE strings with exact phrases; Unicorn emulation of the modules at hypothetical bases ("each base is a hypothesis until the code has executed").
tools/triage.py — entropy/shannon, KEYWORDS, space32, module-table sanity. tools/m0_unicorn.py — the map FLASH 0x10000000 (the b-module), CODE 0x40000000 (the a-module), RAM 0x90000000, SP=RAM+0x1000000, LR=0xDEADBEEF, ENTRY from the vector table; hook_code tracing up to 4000 instructions, a stop on fault.
FINDINGS.md: D850-only features via a UTF-16 diff: "Peaking in the D7500 is not present and not dormant".

## 7. Patchers and unlock tools

PIPA12344_NikonFirmwarePatch-04.18: z8prores/{package,patcher,layout,menu,a64,back_half}.py; patch.py — an offline builder for the Z8: require_official_input (a stock check), Package.replace_eg → a new module eg2070_<ver><tag>.bi, verify_pair (an independent verification), --code-source prebuilt|source (clang for the native inserts). features.py: build/compose/merge by features (prores, raw precapture, pixel shift, opengate).
XinmiaoZhao_NikonFirmwarePatch — a related project (the Z series, docs h265/anamorphic/log).
NikonUnlock: a PTP/WPD transport (Windows WPD without drivers), the vendor commands 0x94FD/0x94FE (internal cmd F001 service enter / F002 exit), 0x94FF read; unlock_hdmi_raw*.py, unlock_languages.py; keys/*.KEY 32B — the authorization files of the cameras, placed on the card; MAGIC 0x548B3FBA, ITEM8_SIZE 0x1FFFC. Entirely without reflashing.
Findefor_Z6ModKit: scripts/fw_inspect.py (capstone Thumb, BASE 0x10020000, a SHA-256 pin of the image), ex_inspect.py (the EX module BASE 0x08000000), analyze_ex_peripherals.py — a Unicorn run of the EX config code with recording stubs for I2C/GPIO/RTOS ("explicit stubs, not a hardware model"), analyze_bitrate/video_path/ptp/service_recovery; docs/RESEARCH.md with the boundaries of the conclusions (e.g. H.264 Level 6.1 at ≥160 Mbps).
gr3x-fw-hack: docker (kernel-buildenv, mock-buildenv, system), tools/extract-firmware.sh, build-kernel.sh, mocks/libcmfwk-rs, libshmem_manager-rs (Rust mocks of the libraries), analysis (emba, cwe_checker, firmwalker) — an embedded Linux analysis pipeline.
XCQi_Nikon-1-custom-firmware: cameras/J5, docs/DEVELOPMENT.md, JSON menu translations.
MJ-best_np3-lab: the Rust crates/np3-core + Electron/Android applications — work with NP3 (Nikon picture control/profiles).
alperkaganavci_nikon-raw-playback: oracle/ (Rust), build/patches for IINA/mpv — Nikon RAW playback; docs/format/.
PIPA12344_z8-card-wav, z8-full-pool-shutter-sound, South-Bridge_z8-custom-shutter-sound, YCX81_lut-to-np3, haotiandi1011-lgtm 1dlut-z30 — resource patches (wav/lut/np3) for Z8/Z30.
wonder-lantern-z50-firmware: a READY patch for Z50 C2.60 (our camera!): eg1630_026000_patch.bin = a BARE module (the first word 202f00ea = b +0xbc88, Ver.02.60.00 at +0x20), the size 31,426,722; the custom shutter sound from SD (SHUTTER.WAV / SHUTTER/1..4.WAV, WAV PCM mono 8k 16-bit ≤1.08 s = 17280 B of data, prepare_wav.py resamples), the config WL-SOUND.CFG, the menu in SETUP; the behavior: it triggers only when Silent photography is ON.
WonderLantern_wonder-lantern-z30 == wonder-lantern-z30 (a duplicate): patch.py + patch_gui.py — byte-verifiable patches of the stock Z_30_0120.bin → the output EG209020.BIN; 15 features (shutter-sound, m900, bitrate uncap, aspect, zebra, wifi-5ghz country request, date-stamp, portrait-ui, nef-menu, gyro-evr, 3d-tracking, af-frame-colour...).
wonder-lantern-z5: patch.py + card/Z5APP.BIN — the "card module" concept: the patched MAIN loads Z5APP.BIN from the card; src/card_module/build.py against the z5mod SDK (youyli03/z5mod), fingerprint checks (sdk_sources.json SHA256), tests/verify_*.py run real C functions on the host; docs/CARD_MODULE_BUILD.md, BURST_SPEED.md, PORTRAIT_UI.md.
WonderLantern_Fenestra / PIPA12344_Fenestra-Z8-C311-source / YCX81_fenestra-z8: Fenestra — a controller browser for the Z8 emulator (tools/control.html, control.py, stream.py).
JWKTCN_z7ii-extensions, LORDHanashiro_nikon-z7ii-research, xtd1145_z6ii-fw-lab, tokim25_nikon-z30-research, s3lemming_z9-firmware-patch, RdWing_z63patch, sedirk_nikon-z-astro — research texts/patches (without major tooling at first glance).

## 8. QEMU models

WonderLantern_z8-qemu: qemu/nikon-z8-lab.c — 24195 lines; the machine nikon-z8-lab + the subtype nikon-z8-full-lab (+nikon-zr-lab); 4x Cortex-A53 (AArch64), GICv3 (qdev arm-gicv3, redist-region-count), RVBAR 0x40160000, cntfrq 24 MHz, start-powered-off for the non-zero CPUs; a catch-all unknown_ops at 2^40 with priority -100; NOR (rom_device + command timers), image RAM 128 MiB @0x40000000, boot mailbox 0x0821f000, service SRAM, dsp_load_ram[i], image banks; boot DMA @0x155c0000; PCIe init; SDHCI TYPE_SYSBUS_SDHCI @0x17820000; the display: scanout from the guest memory, tracked requested/active framebuffer banks, an indexed composer format 0x05030027; capture: synthetic RGGB (NZ9RAW1), NV16, JPEG, NVMe; saved photos via a decoder; the machine property pages (bootstrap-fixtures, adc-fixture, serial-fixture, nor-model, pcie-...) with error_report mutual requirements. docs/architecture.md describes the boundaries ("retained requests do not establish DMA completion").
WonderLantern_z30-qemu: QEMU 10.2.4, assisted emulation: the host calls the original firmware functions at the task checkpoints; a GUI at http://127.0.0.1:8766 (tools/gui.py, run.py, verify.py, tests/verify.py); a double-buffered LCD 720x480; the MY MENU navigation is confirmed.
WonderLantern_z9-qemu: 4x AArch64, an 82 MB payload (similar to z8).
LuoStickmin_D750-QEMU: docs/architecture.en.md — the best "textbook" on building from scratch: the overlay form (nikon-d750-lab.c/.h in hw/arm/, meson.build, Kconfig, default.mak; prepare_source.py installs the overlay idempotently, a CharFrontend/CharBackend substitution adapted for 10.x/11.x); the map: a catch-all 4GiB @0 priority -1000 (it logs pc/addr/size/value, the first 512 individually, then 1/4096; strict=on → a stop after the first), low RAM 64K @0 (the vectors), a halt window 4B @0xFF0 (the aux LR), flash 8MiB @0x10000000 (-bios a1010 @0x10018000), a9mpcore_priv @0xE000E000 (MEASURED: the first MMIO of a1010 = 0xE000E180 GIC ICENABLER0), a candidate UART @0x80005000 (+0x10 TX, +0x11 status=0x03 assumption), main RAM @0x90000000. Boot: boot-mode=stub (an identity page table + a trampoline @0x1000 → branch 0x9025D700, a thumb-fix bx literal) or entry (PC=0x9027D52C + SP=ram_top-0x100, LR=0xFF0, r0=0). Why not arm_load_kernel: not Linux, the "put the bytes in place, set the PC" semantics is needed (load_image_targphys + cpu_set_pc). The LCD dump: the host reads the guest RAM into PPM on timer/halt (not a display device). run.py aggregates qemu.log into session.json.mmio.by_address (addr x dir x count x first PC). tools/: fwscan.py, m1_analyze.py, probe.py, stub_trace.py, build.py, run.py.
n3therlands_z7-qemu, YCX81_z8-qemu, new-Beginner_z62-qemu (many start-*.cmd profiles: menu-reference, video, encoder-controls, native-scene, transaction...), xiaoqingfeng0526_z62-qemu-lab (patches/, scripts/, examples/, VALIDATION.md) — forks/variants of the same family.
abaeyens_qemu-expeed, cokeenet_zve10-qemu — other EXPEED/Sony emulators.
Our model: <workspace>/emulator/emulator/qemu/nikon-z50-display.c (4945 lines, the machine nikon-z50-display, cortex-a15, TYPE_A15MPCORE_PRIV, the z50_unknown_ops catch-all, SDHCI+SD card, the bootloader mode Z50_BOOTLOADER env: HWBOOT dump @0, NOR 0x10000000, GIC CBAR, GPIO 0x0428201c bit 9 the service-boot pin, DDR/PLL "ready"); prepare_z50.py (2054) — patches the z30-qemu source into .build/qemu-10.2.4 (a Python overlay, like LuoStickmin's prepare_source.py); arm926_hidh_model.py, boot_z50.py, boot_health.py, bootlog_qemu.py, control_z50.py, create_sd.py, ~60 lab probe scripts (lv_step22_*, frame_dma_probe, isp_row_ram_probe, capture_mmio_trace, guest_store_probe etc.), README-RU.md 104 KB.

## 9. Our tools

<workspace>/firewere/tools/:
- import_ghidra.py — turns the Ghidra export (functions.jsonl + c/NNNN/*.c) into the tree firmware/<module>/<addr8>_<name>.c + protos/<module>.h + all_protos.h + INDEX.csv + _MODULE.md.
- gen_type_seed.py — symbols/verified.json + symbols.json → build/type_seed.json (kind func|data|reg labels, structures, arm_entries by [STATIC] signatures of the E92D4010 type → TMode=0).
- reexport_typed.py — the pipeline: gen_type_seed → analyzeHeadless import z50-eg-stock.bin base 0x10020000 ARM:LE:32:v7 → preScript Z50TypeSeed.java (the labels+structures+ARM mode BEFORE the analysis) → the analysis → postScript Z50FullExport.java (decompilation in 8 threads) → import_ghidra.py --export-dir --fresh.
- merge_atlas_symbols.py — merges atlas.json (47k functions) + tkernel-abi-s27.json into symbols/verified.json (the manual labels take priority).
- check_tree.py — a quick structural check of the .c (a provenance header, brace balance, a non-empty function).
- cc_check.py — gcc -fsyntax-only in the strict/relaxed modes (relaxed = () instead of the argument list, to separate the artifacts of decompiler desync).
- build_image.py — builds EG-RECON.BIN from the sources (start.S + selftest.c + mem.c) via xpack arm-none-eabi-gcc; a manifest with SHA-256 and addresses.
- qemu_recon_evidence.py — loads EG-RECON.BIN into the native QEMU (the command repeats boot_z50.py verbatim; nikon-z50-display, 2 CPUs, loader 0x10020000, icount shift=6), via GDB-RSP (the upstream rsp.py) a breakpoint on recon_checkpoint, reads recon_results.
- other: apply_callgraph, repair_callgraph, proto_consensus, proto_sync_defs, gen_data_protos, fix_thunk_protos, msg_autoname, name_tkernel_svcs, tk_svc_map, gen_tk_offsets, gen_kernel_conf, build_kernel_image, qemu_kernel_diag/step/step2/trace/evidence, qemu_svc_journal(_v2), verify_recon, detect_varargs, arity_report, annotate_writers, gap_entries_*, p4_*, patch_p4_playback, resizer_gen, tron_fetch(+wayback, pdf2txt), fetch_ghidra.ps1, ghidra-server/.
<workspace>/линукс/sapp/:
- build_sapp_linux.py — SAPP linux-r3: a bootstrap SAPP.BIN <512B (the card, mount, reading LNXSTG.BIN with 128-byte requests), BOOTLOG.BIN a single-sector PIO log, de-init before the jump (TLBIALL, 0x6ec, 0x5bc(1) GIC off, 0x854) in the resume-r8..r12 order, verified on the camera.
- run_kernel_unicorn.py — a real zImage+DTB+initramfs in Unicorn as after SAPP linux-r2; decompression @0xA0008000, the z50led=/z50log= labels, PIO into KERNLOG.BIN; a stop on the first timer wait.
- klog_v2.py — the KERNLOG.BIN v2 decoder (sector 0 header, ring 1..count-2, the last sector is the early-mark; KNONCE 4x u32, MAGIC 0x474f4c4b).
- z50_service.py — a boot-mark service in DDR: MAILBOX 0xA0001000, RECORD 0xA0001200, SERVICE 0xA0002000 (VBAR+ARM code); the decompressor maps 0xA0000000-0xAFFFFFFF 1:1 executable.
- read_z50_card.py — reading BOOTLOG.BIN/KERNLOG.BIN from the card, a Z50REPORT.TXT/KERNLOG.TXT report (stdlib only).
- sapp1-layout.json — a memory map: only 0xA0000000-0xDFFFFFFF responds (a survey from the camera), zImage 0xa2000000, kernel 0xa0008000, dtb 0xa8000000, initramfs 0xa8100000; the LCD planes reserve @0xdfc00000.
- test_sapp_linux.py.
<workspace>/mv10/tools/: compare_irq_mb86s7x.py, dump_ranges.py, dump_sysconf.py, extract_pdfs.py, find_bl_xrefs.py, find_secondary_core_start.py, identify_pdfs.py, tron_media_inventory.py (the MB86S7X/TRON block — Socionext Milbeaut).
<workspace>/mv10/tmp/: egdis.py (capstone disassembly of EG1630WE, VA=file+0x10020000, find_xrefs by the literals and ADR), ptrscan.py (a search for <I pointers to the known HWBOOT strings), xref.py (PC-relative add/sub and ldr [pc,#imm] → strings), boot_scan.py (a disassembly of HWBOOT with a table of the target strings), flow.py (a recursive-descent flood disassembly ARM+Thumb with a queue, lit_known).
<workspace>/mv10/tmp/exemu2/ex_feed.py — a co-simulator of the EX MCU (STM32F4, Unicorn, import run_ex1630): feeding frames into USART2 RX (0x40004400, IRQ 38), observing TX, CDSC_FLAG 0x2000F8C6, cmd landing zones (0x20010EC4 cmd1, 0x20010FDE cmd6...), GPIO.
<workspace>/mv10/apps/fwpatch/: build_sapp*.py (the full family of the SAPP payload builders), fat32img.py, loader-e2e-*-card.img — e2e test images.

## 10. Other repos with tools (quick pass)

- trolldbois_theta — Jupyter notebooks of the Ricoh Theta S firmware cryptanalysis: Theta-kt-attack.ipynb, Theta-key-bit-pattern.ipynb, ThetaS-firmware-*-xor.ipynb; firmwares/keys/. A classic example of XOR key recovery from known plaintext.
- sputier_raw-net — a C# (.NET) Nikon RAW decoder (Eleris.RawNet) + benchmarks. Not firmware.
- RafalB82_sony-a6000-re — docs + tools (apply-dfe-names.py, backup.py): the names of the Sony DFE blocks.
- Pinksert_D300-emulator-analysis — emu/frbox: a PURE Python emulator of the Fujitsu FR30 (D300!) with fr30.cpu (a binutils description), fr30-opc.c, fr_selftest (54 CPU tests), frbox_selftest (345 whole-system), fr_dis/fr_emu/fr_irq/fr_itron/fr_svc/fr_mn, realos-systemcalls.properties; data/A3000111.bin, B3000111.bin in the repo; the B part of the Java NikonEmulator. A precedent of emulating a non-ARM Nikon core.
- AleLosco_OpenEXPEED-Nikon-D90-Firmware-Research — docs (boot-and-ghidra, firmware-formats, communication-topology) + ghidra/*.java scripts (D90A84Protocol.java, D90AChannels.java).
- chen001-design_nikon-z50-downloads — a builder/downloader (FFmpeg licenses) — utilitarian.
- lukaj99_ticoraw — a Rust Nikon RAW decoder (book/mdbook, conformance).
- Maiengelei_Nikon_Pixel_Merge — a C++ pixel-shift merge (pdaf.hpp!), Maiengelei_Nikon_USB_Export — a Swift PTP/USB export.
- iant4093_TruongStream — a Tauri/Rust application (UI).
- terraseraph_nikon-remote — an Electron + PowerShell bridge.
- Thresher1861_NikonAIControl — an Android (Gradle) application.
- ottoiksmaler_nx500_nx1_modding — Samsung NX modding (to check when the occasion arises).
- ea_bosch_headunit_root, hypoxic_GP2-linux-4.19.124, jr4qpv_rtk_kernel, dwc3-reference-fragments, zynqmp-regs-trm-md-usb3-fragments — kernel/USB references.
- tron-forum_* (mtk3_bsp, tkernel_2, t2ex, mtkernel_3...) — the T-Kernel/MB86S7X BSP sources (our m10v base).
- killsmm_m10v_*, zhaoo_m10v, m10v_ca7_rtos, m10v_mono, linux-mainline-milbeaut, tkernel — the M10V environment.
- stubby-1.60.1 — a DNS-over-TLS utility (irrelevant).
- GITHUB-*-RU.md in the sources root — our GitHub-search summaries.

## Gaps (not found / not analyzed in the session)

- scanfsec_hasselblad_monitor does not exist as a separate repo (the monitor is inside hasselblad-x-unleashed/hasselblad_monitor).
- WonderLantern_z9-qemu: the content is only README + qemu/? (did not go deeper).
- The "earле" call from the task was not identified (maybe earle? no such repo in sources).
- Konamill-bot_--_x2d-cim-notes, PacoZhou1_--_Open-Hasselblad, duart38_--_Hazel-firmware, Jimmy6Smiles_* — not opened in this session (textual/X2D notes).
- PIPA12344 z8prores/patcher.py, a64.py, back_half.py (the mechanics of the A64 inserts) — names only, the contents not read.

## Provenance

- `<workspace>` — the research workspace [`Z:\proshivka`](https://github.com/n510z/z50-open-gate/blob/main/collection/README.md) (not part of the repository).
