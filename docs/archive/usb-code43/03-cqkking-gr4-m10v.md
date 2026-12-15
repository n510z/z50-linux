# cqkking Ricoh GR4: CEVA-CV DSP / ISP / 4K reverse engineering on the same M10V (practically our SoC!)

[Русская версия](03-cqkking-gr4-m10v.ru.md)

> Archival document. Original: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\round2\re-hw\03-cqkking-gr4-m10v.md.


Both repos: sources/cqkking_ricoh-gr4-ai-af-mod, sources/cqkking_ricoh-gr4-4k-mod. GR IV = Socionext SC2000a = Milbeaut M10V (4x A7: 3 RTOS + 1 Linux, Cortex-M0 supervisor @ 0x3FFE0000). APPLIES TO THE Z50 ALMOST DIRECTLY.

## 1. Where they got the addresses FROM (the key question)
- **02_PARTPARA.bin** — a container section holding the SoC's physical memory map: 0x41000000/8MB = CEVA-CV DSP window (offset 0x58..0x68 within the section). READING THE MEMORY MAP SECTION is step one.
- **10_SHELLCMD.bin** — a SEPARATE FIRMWARE SECTION = ASCII text: strings of the form "name, 0xADDR" (651 GR4 commands; the K-3 III has 11_SHELLCMD.bin with 958 commands). Parser: tools/rtos_analyzer.py parse_shellcmd() — simply split(",") per line. This is how the DSP_load/DSP_start/DSP_test/CamCtl*/wlan_rf_test* names and their addresses were obtained. → For the Z50, check whether EG 2.60 has a similar symbol section!
- **C++ RTTI + source-file strings**: .rodata contains "src/DeepLearningService.cpp", "src/H264Processor.cpp" etc.; xrefs via movw/movt pairs (tools/rtos_analyzer.py find_movw_movt_xrefs(): searching for the MOVW rd,#lo; MOVT rd,#hi pattern within a ±8-word window) — active vs GC-stripped (--gc-sections) builds differ by the presence of live xrefs. Audit: analysis/rtos_decompilation_audit.md.
- **DTB inside 06_LINUX.bin**: shared_commem (movie-rec-addr 0x4ff00024, hevc 0x4ff0005c, ribery 0x4ff0003c), fb@28902000 with "4k"/"4k4444" nodes, snipcufs_rtos ipcu_unit/ch — the shared-memory map straight out of the device tree!
- RTOS base 0x53000000 + payload offset formula (vaddr-0x53000000+0x17d10).

## 2. Firmware container (tools/fw_container.py)
- Magic "RICOH\0\0\0", 128B header, LZSS frames (MAX_DISTANCE 0x2000, LITERAL_CHUNK 0x6000), footer A5 5A 5A A5; double word_sum==0 checksum (sum of LE-u32 over the whole payload); 13 sections BOOTPARA..RES; 31 RES files; INITFS = SquashFS 4.0 LZ4.
- Rebuild: diff_offsets → rebuild_container with literal frames for the changed blocks; word_sum verification.
- (For the Nikon Z50: our SAPP pipeline can already do this; but the "word_sum==0 double checksum" idea may surface in EG.)

## 3. CEVA-CV DSP awakening (ai-af-mod)
- Status: the GR4 ships with a full DspService (code 0x539658c4..0x53967d00, vt 0x5411c520), mailboxes DspExc/DspReq/DspSF/DspMtx, but does NOT have 06_DSP.bin (the partner DSP firmware is absent) → the DSP is dead.
- PFFactory::DeviceBuildPackage/DeviceInitialize (0x5376e18c/0x5376e4e4) call DspFactory::GetDspService()->BuildPackage() and Initialize() — the driver initializes but does not load the firmware.
- DspService::LoadDsp(m_dspService,'C',0,0) + Start() — found via SHELLCMD (DSP_load 0x5305aea4, DSP_start 0x5305b4d0, DSP_test 0x5305b68c).
- Payload slicing (dsp_splitter.py): 06_DSP.bin (K-3 III) → DF_EX.BIN 5,251,648B (chunk0 CEVA-CV core @ 0x52100000 + chunk1 CNN weights), DF_ID_S.BIN 64KB @ 0x524ec000, DF_IP.BIN 16KB @ 0x524fc000; byte-perfect verify.
- Stage2 hook: trampoline at LiveViewProcess3aContoller 0x53676ab8 → b #0x53000d60 (code cave in the RTOS); non-blocking init.
- Stage3 (FEAT_DSP_STAGE3_AI_TRACK.md): Cave 2 in the FaceDetectionService Task 0x5386ea8c; uses the "spare byte" [r4,#0x13e], which the ctor zeroes — as a "first load" marker; wait for SD 20 frames, then retry LoadDsp→Start→Test every 64 frames.
- Frame into the DSP: AhipService::WaitFrame, dequeue *(*(0x55080350+0x424)), InvalidateDataCache 0x538f0454 / FlushDataCache 0x538f04c4 (stock cache-maintenance functions), YUV420→56x56 RGB planar assembly converter, 10-word message @ 0x517e0000, SendMessage(msg_id=4, timeout=100) / WaitMessage; output: 3-channel 56x56 int16 heatmap @ 0x51609a00; peak parsing (max_diff,col,row,area); thresholds.
- Result → mimicking the stock face detection: m_DetectedFaceResult [r4,#0x78], face_count=1, seeding [r4,#0x100..0x10c] (bypassing SelectMainFace cold-start rejection), then stock UpdateFaceDetectionResult 0x5386e0e4 → stock ZafPredictor/PDAF draws the box. KEY PATTERN: do not build your own AF; instead inject the result into the stock data structure at the right hook.

## 4. 4K mod (4k-mod) — ISP/sensor pipeline methodology
- Hierarchy: Movie Mode index (r1 0..9) → jump table 0x536497E8 (PC-relative ldrls pc,[pc,r1,lsl#2]) → CreateRecipeSequence* functions. Hijack: 4 bytes in a table cell (Case 3 FHD24p → CreateRecipeSequenceMov4kExt).
- MovieRecordTable 0x5435F60C, stride 0x1D0, 15+ entries (res,fps,bitrate,codec) — Slots 0-8 in stock are ALREADY 4K 3840x2160 (take the ready-made ones).
- 11ResizeModel 0x53DBF008: 12 descriptors (w,h,flags, stride 12): 6192x3480 full, 3840x2160 (flags 0x10100), 1920x1080.
- Sensor: SelectSensorDriveMode 0x536568d4/0x5365693c/0x53656a28; Sensor Mode→CIS Mode table @ 0x536717e0; CIS Mode 3 = full-width 6240x3510 with 3x3 binning (full FOV), CIS Mode 0x12 = 4592x2584 (crop); patch of jump table entry 3/4 (0x536717EC/F0) 0x53671a94→0x53671a68. NET RESULT: 4K sensor stream → ISP downscale → 3K recording.
- Direct size injection: mov r0,#0xc00 (3072) / #0x6c0 (1728) at 0x5365A718/24.
- Watchdog logic for the changes: ONE subsystem at a time (sensor separately from the codec) — otherwise a WDT crash leaves the cause indistinguishable (DMA overflow vs SLVS-EC timing vs an unlinked HEVC task).
- Thermal safety: GoPro GP1 = the same silicon: 1.7W @ 4K30 H264; rules: do not disable thermal thresholds, 5-10 min continuous.
- Verifiers: verify_4k_video.py — 8 sets of checks (silicon topology, jump tables, movie records, VDI allocator, patch diffs, bitstreams); scan_video_tables.py — a binary scanner for resolution/codec tables.

## 5. Cross-firmware porting (K-3 III → GR4)
- One SoC (M10V) in the GR IV, K-3 III, GoPro HERO6-9 (GP1): module porting is assessed with a feasibility matrix BEFORE USE (Tier1: same-SoC + driver alive; Tier2: ours is better; Tier3: hardware-specific — do not port).
- Comparing class/vtable sizes (AfCommonFilter 3156B vs 988B etc.) — a quantitative assessment of "what each firmware can do".
- Firmware sections as a knowledge source: 13_FDRVPARA.bin (lens motor parameters), 08_SRIC.bin (lens bus).

## Z50-specific
- We look for in EG 2.60: (a) a PARTPARA analog (memory map — we almost certainly have one from the SAPP/bootloader); (b) a SHELLCMD table (name,addr in ASCII or as a list of pointers) — Sigma fp has 77 commands, Pentax 425, GR4 651 — Nikon probably has one too; (c) "src/*.cpp" strings and a movw/movt literal sweep (our EG decompile can already do this, but the movw/movt-pair xref search should be made more specific); (d) a DTB in the Linux part of the firmware (shared_commem, IPCU channels) — we have the linux-4.9/4.4 BSP in m10v_mono.
- Z50 DspService analog: if the M10V DSP window 0x41000000 is absent from the map, the DSP may be disabled; check via the 02_PARTPARA analog and by looking for DspExc/DspReq strings in the RTOS.
- CEVA host protocol: SendMessage/WaitMessage mailbox + 10-word message struct + cache invalidate before/after — a template for any M10V co-processor.
