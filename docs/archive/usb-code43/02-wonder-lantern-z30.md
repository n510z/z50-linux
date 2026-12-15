# Wonder Lantern Z30: the mechanics of live debugging and the patch pipeline (the main sample)

[Русская версия](02-wonder-lantern-z30.ru.md)

> Archival document. Original: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\round2\re-hw\02-wonder-lantern-z30.md.


Repo: sources/wonder-lantern-z30 (== WonderLantern_wonder-lantern-z30), Nikon Z30 C 1.20, EG ARM926 (33.9MB) + EX Cortex-M (512KB) + tpj (32KB).

## 1. The SD module host (ZMOD) — the most portable technique
- docs/modules.md: the patch creates a "host" in the EG with a fixed ABI (v2: init(api,ctx), set_run_handler, get_property, set_text, a 64-byte context). The modules are Thumb PIC ≤16KiB, without external symbols, loaded from SD (Z30/CORE.ZMOD), a 64-byte header: platform+ABI+entry+length+CRC32.
- The module calls the stock functions VIA ADDRESSES (POOL_ALLOC 0x10211F4D, FS_OPEN 0x102C8AFD, FS_WRITE 0x102C8A6B, FS_CLOSE 0x102C89EF, RANGE_SERVICE 0x10035AAC — cache maintenance, Z30_TIME_US 0x101D8301, 171 callers).
- Portability to the Z50: we have the EX MCU protocol and the EG decompile — the same five primitives (pool, fs, cache service, time) can be found by a literal sweep over EG 2.60.

## 2. af_log — the research logger of RAM windows (the main reverse-engineering tool)
- modules/af_log/af_log.c: the WINDOWS[][2] table = {address, length} of the static RAM areas (0xC23xxxxx/0xC25xxxxx — the AF/detection/UI data).
- The hook: IMU_HOOK_CELL 0xC1832D48 — a "dormant cell" in an unused page-0 menu record. The patch (src/z30_extensions/features/imu_hook.py): at the stock site of the IMU task 0x1021C360 (bl accel_read; cmp r0,#1; bne fail) 8 bytes are replaced by a jump into a stub: the stock call is preserved, then ldr IMU_CELL; cbz → the stock path; otherwise blx r3 = the module callback (cb(stock_result)).
- tick(): every 50ms it copies all the windows into now[]; if at least one byte changed — it writes a record {t_ms, tick, the window data} into a 4MB ring buffer (POOL_ALLOC).
- save(): the DSB/DMB barrier, the stock RANGE_SERVICE(addr,len,1,2) for cache-clean, FS_OPEN→write_all(in 64KB chunks)→FS_CLOSE to A:\Z30\AFnnnnnn.BIN; the header: magic 'AFLOGn', LOG_VERSION, rec_bytes, count, ticks, dropped, NWIN, the list of windows {base,bytes} — the file is self-documenting.
- Logs 1-12 are iterative: each next log adds windows next to the already-found structures (see the comments to LOG4..LOG12: 0xC237F578 a debug record AF:%d X Y W H; 0xC259EF18 the list of subjects +0x38 count, records of 0x40 bytes; 0xC237E2E8 the detection result 0xF0; the UI frame lists 0xC237C300).
- Parsers: research/af/parse_aflog.py etc.; the Python parser restores the windows from the header.
- THE KEY METHOD: log not "everything in a row" but windows around an already-known structure + a hypothesis in a comment; iteration by iteration it narrows down.

## 3. "Dormant hook cell" — a pattern for firmware hooks
- evr_hook.py: dormant cells in an unused menu record 0xC1832D24 (+0x10 sound, +0x14 aspect, +0x18 LUT, +0x20 e-VR, +0x24 IMU). At load 0 → the stock behavior; the module writes a Thumb pointer → a callback in the stock task.
- The VrMx task: 2 e-VR paths, the sites 0x100B97B8/0x100B9738, the stub calls cb(input,result,meta,path) — the callback can OVERWRITE the result (frame injection for EVR).
- For the Z50: find "unused" RAM records (the page-0 menu, unused structure fields) for the hook cells — safer than allocating.

## 4. 3D-tracking PR36 — the feature-work method (docs/3d-tracking.md)
- A hypothesis from the log: the stock touch-start sets the flag 0xC18C7240 → from that moment the AF-chooser selects the mode 0x203 (subject AF). The patch: a hook on the stock function that writes the detection result 0x101944B0 (always called at 10-20 Hz), under the conditions (tracking active 0xC237F688, the tracker alive 0xC23AA024, the flag 0, a subject present 0xC237E3E4 1-5, the distance ≤ the threshold) it sets the flag.
- The v1 failure: a hook on the tracker dispatch tables did not work ("the wrong path") — the conclusion: hook the DATA FLOW (the write point), not the dispatch tables.
- "Method B": find the entry "enter tracking mode" 0x1045A1AE via an xref from the stock OK handler — call the stock function, do not emulate keys.
- Unicorn tests ON THE ASSEMBLED image (tests/test_tracking3d.py): a run of the hook with synthetic registers, a check of the stock bytes/stack/registers; QEMU tests of the menu; then real camera.
- Diagnostics in production (v42-46): call/step counters in the state block, readable by the next af_log run (LOG11 via trk3d_get). The iterative cycle: patch → camera → log → parser → correction (v41→v46: coordinate calibration by fitting over 325 pairs).
- GPU output: drawing into the live layer via the stock GPU-submit point 0x1055D112, the layer 0xC18200C0 (720×480); first make sure this is the liveview submit (the UI phase, descriptor A03, the size) — otherwise everything is erased (the v43 lesson: the erase-on-wrong-submit bug).
- Performance (v45): do NOT read the uncached VRAM when erasing — only write.

## 5. The patch pipeline (docs/build.md, PATCH_GUIDE)
1) SHA-256 of the whole package; 2) the recovery of the periodic XOR mask from the known zero positions (equations, not a ready-made table); 3) the parsing of the container, the CRC of the modules, extract EG; 4) the patches = {offset, expected bytes, replacement} with a check of the expected bytes/bounds/no overlap; 5) code hooks: an append to the EG before the trailing CRC + a patch of the jump; 6) rebuild the CRC, a JSON report (offsets, the old/new bytes, SHA).
- The Keystone assembler for Thumb; a cache of the assembled code (1023 combinations) for the GUI.
- The verification discipline: a camera_verified:false field; offline≠camera; the records fix WHAT was verified.

## 6. Sensor/readout locating (docs/sensor-readout-locating.md) — a 5-step method
1) Split the modules by architecture (the first 16 bytes: a Cortex-M vector table 0x2000xxxx/0x08xxxxxx; 0x4000xxxx literals = STM32 peripherals) — the Z30 EX = an STM32-like MCU.
2) EG: find the "mode table → selector → consumers" (30×0x1C records 0x10713154; the selector 0x1035566C switch; the call graph via a full BL scan).
3) Unicorn on the encoder constructor → the hardware ceiling (a pixel rate of ~249Mpx/s = Level 5.1; 4K60 = 2x → not possible).
4) The MCU side: peripheral windows, command tables (id,len,handler) next to the McuCm* objects, timing records (HTS/VTS), a cross-check of the command id EG↔EX.
5) The modifiability matrix (the EG table/MCU/sensor ROM/hardware limit).
- The conclusion for the Z50: our ARM926 EG ↔ EX MCU — the same topology; the CaptureSensorSer analog: the service name in the EG, the commands go into the EX. A literal sweep over the EG ("readout", "MIPI", "LVDS" zero hits — do not search the EG where it is not there).

## 7. QEMU verification of the UI (docs/ui-qemu.md, WonderLantern_z30-qemu)
- z30-qemu runs the stock EG natively; the checks: menu strings/slots (300 slots × 51 bytes, reading from QEMU), screenshot pixel checks (non-black/white pixels counting), synthetic input (touch/key events), fixture SD.
- Experience: text slots — check the intersections with the stock slots; "the synthetic SD is a diagnostic model".
