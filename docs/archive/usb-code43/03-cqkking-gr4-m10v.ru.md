# cqkking Ricoh GR4: реверс CEVA-CV DSP / ISP / 4K на том же M10V (прямо наш SoC!)

[English version](03-cqkking-gr4-m10v.md)

> Архивный документ. Первоисточник: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\round2\re-hw\03-cqkking-gr4-m10v.md.


Оба репо: sources/cqkking_ricoh-gr4-ai-af-mod, sources/cqkking_ricoh-gr4-4k-mod. GR IV = Socionext SC2000a = Milbeaut M10V (4x A7: 3 RTOS + 1 Linux, Cortex-M0 supervisor @ 0x3FFE0000). ПРИМЕНИМО К Z50 ПОЧТИ НАПРЯМУЮ.

## 1. Откуда они ЗНАЛИ адреса (ключевой вопрос)
- **02_PARTPARA.bin** — раздел контейнера с физической картой памяти SoC: 0x41000000/8MB = окно CEVA-CV DSP (offset 0x58..0x68 в разделе). ЧИТАТЬ РАЗДЕЛ КАРТЫ ПАМЯТИ — первый шаг.
- **10_SHELLCMD.bin** — ОТДЕЛЬНЫЙ РАЗДЕЛ ПРОШИВКИ = ASCII-текст: строки "имя, 0xADDR" (651 команда GR4; у K-3 III — 11_SHELLCMD.bin, 958 команд). Парсер: tools/rtos_analyzer.py parse_shellcmd() — просто split(",") на строки. Так получены имена DSP_load/DSP_start/DSP_test/CamCtl*/wlan_rf_test* и их адреса. → У Z50 проверить наличие аналогичного символьного раздела в EG 2.60!
- **C++ RTTI + строки исходников**: .rodata содержит "src/DeepLearningService.cpp", "src/H264Processor.cpp" и т.п.; xref через movw/movt-пары (tools/rtos_analyzer.py find_movw_movt_xrefs(): поиск паттерна MOVW rd,#lo; MOVT rd,#hi в окне ±8 слов) — активные vs GC-stripped (--gc-sections) различаются наличием активных xref. Аудит: analysis/rtos_decompilation_audit.md.
- **DTB внутри 06_LINUX.bin**: shared_commem (movie-rec-addr 0x4ff00024, hevc 0x4ff0005c, ribery 0x4ff0003c), fb@28902000 c нодами "4k"/"4k4444", snipcufs_rtos ipcu_unit/ch — карта shared memory из device tree!
- RTOS base 0x53000000 + payload offset формула (vaddr-0x53000000+0x17d10).

## 2. Контейнер прошивки (tools/fw_container.py)
- Magic "RICOH\0\0\0", header 128B, LZSS-фреймы (MAX_DISTANCE 0x2000, LITERAL_CHUNK 0x6000), footer A5 5A 5A A5; двойная контрольная сумма word_sum==0 (сумма LE-u32 всего payload); 13 секций BOOTPARA..RES; 31 RES-файл; INITFS = SquashFS 4.0 LZ4.
- Пересборка: diff_offsets → rebuild_container с литеральными фреймами для изменённых блоков; проверка word_sum.
- (У Nikon Z50: наш SAPP-пайплайн уже умеет; но идея «word_sum==0 двойной checksum» может всплыть в EG.)

## 3. DSP CEVA-CV awakening (ai-af-mod)
- Статус: GR4 от рождения имеет полный DspService (код 0x539658c4..0x53967d00, vt 0x5411c520), mailboxes DspExc/DspReq/DspSF/DspMtx, но НЕ имеет 06_DSP.bin (партнёр DSP firmware отсутствует) → DSP мёртв.
- PFFactory::DeviceBuildPackage/DeviceInitialize (0x5376e18c/0x5376e4e4) вызывают DspFactory::GetDspService()->BuildPackage() и Initialize() — драйвер инициализируется, но не грузит прошивку.
- DspService::LoadDsp(m_dspService,'C',0,0) + Start() — найдены через SHELLCMD (DSP_load 0x5305aea4, DSP_start 0x5305b4d0, DSP_test 0x5305b68c).
- Payload слайсинг (dsp_splitter.py): 06_DSP.bin (K-3 III) → DF_EX.BIN 5,251,648B (chunk0 CEVA-CV core @ 0x52100000 + chunk1 CNN weights), DF_ID_S.BIN 64KB @ 0x524ec000, DF_IP.BIN 16KB @ 0x524fc000; byte-perfect verify.
- Stage2 хук: trampoline на LiveViewProcess3aContoller 0x53676ab8 → b #0x53000d60 (code cave в RTOS); non-blocking init.
- Stage3 (FEAT_DSP_STAGE3_AI_TRACK.md): Cave 2 в FaceDetectionService Task 0x5386ea8c; использует «резервный байт» [r4,#0x13e], который ctor обнуляет — как маркер «первая загрузка»; ждать SD 20 кадров, потом каждые 64 кадра retry LoadDsp→Start→Test.
- Кадр в DSP: AhipService::WaitFrame, dequeue *(*(0x55080350+0x424)), InvalidateDataCache 0x538f0454 / FlushDataCache 0x538f04c4 (стоковые функции кеш-мейнтенанса), YUV420→56x56 RGB планарный ассемблерный конвертер, сообщение 10-word @ 0x517e0000, SendMessage(msg_id=4, timeout=100) / WaitMessage; выход: 3-канальная 56x56 int16 heatmap @ 0x51609a00; парсинг пика (max_diff,col,row,area); пороги.
- Результат → мимикрия под стоковую face-detection: m_DetectedFaceResult [r4,#0x78], face_count=1, seeding [r4,#0x100..0x10c] (обход SelectMainFace cold-start rejection), затем стоковый UpdateFaceDetectionResult 0x5386e0e4 → стоковый ZafPredictor/PDAF рисует рамку. ГЛАВНЫЙ ПАТТЕРН: не строить свой AF, а впаивать результат в стоковую структуру данных на правильном хуке.

## 4. 4K-мод (4k-mod) — ISP/сенсорная конвейерная методика
- Иерархия: Movie Mode index (r1 0..9) → jump table 0x536497E8 (PC-relative ldrls pc,[pc,r1,lsl#2]) → CreateRecipeSequence* функции. Hijack: 4 байта в ячейке таблицы (Case 3 FHD24p → CreateRecipeSequenceMov4kExt).
- MovieRecordTable 0x5435F60C, stride 0x1D0, 15+ записей (res,fps,bitrate,codec) — Slots 0-8 в стоке УЖЕ 4K 3840x2160 (взять готовые).
- 11ResizeModel 0x53DBF008: 12 дескрипторов (w,h,flags stride 12): 6192x3480 full, 3840x2160 (flags 0x10100), 1920x1080.
- Сенсор: SelectSensorDriveMode 0x536568d4/0x5365693c/0x53656a28; таблица Sensor Mode→CIS Mode @ 0x536717e0; CIS Mode 3 = full-width 6240x3510 с биннингом 3x3 (full FOV), CIS Mode 0x12 = 4592x2584 (crop); патч записи jump table entry 3/4 (0x536717EC/F0) 0x53671a94→0x53671a68. ИТОГ: 4K-стрим сенсора → ISP downscale → 3K запись.
- Прямая инъекция размеров: mov r0,#0xc00 (3072) / #0x6c0 (1728) на 0x5365A718/24.
- Watchdog-логика изменения: ОДНА подсистема за раз (сенсор отдельно от кодека) — иначе при WDT-краше не отличить причину (DMA overflow vs SLVS-EC timing vs незалинкованный HEVC task).
- Термобезопасность: GoPro GP1 = тот же кремний: 1.7W @ 4K30 H264; правила: не отключать thermal thresholds, 5-10 мин континуус.
- Веры: verify_4k_video.py — 8 наборов проверок (silicon topology, jump tables, movie records, VDI allocator, patch diffs, bitstreams); scan_video_tables.py — сканер бинарника на таблицы разрешений/кодеков.

## 5. Cross-firmware портирование (K-3 III → GR4)
- Один SoC (M10V) в GR IV, K-3 III, GoPro HERO6-9 (GP1): перенос модулей ПЕРЕД ИСПОЛЬЗОВАНИЕМ оценивается матрицей feasibility (Tier1: same-SoC + драйвер жив; Tier2: у нас лучше; Tier3: hardware-specific — не переносить).
- Сравнение размеров классов/втаблов (AfCommonFilter 3156B vs 988B и т.д.) — количественная оценка «что умеет каждая прошивка».
- Разделы прошивки как источник знаний: 13_FDRVPARA.bin (параметры моторов линзы), 08_SRIC.bin (линзовая шина).

## Спец. для Z50
- Ищем в EG 2.60: (a) PARTPARA-аналог (карта памяти — у нас наверняка есть от SAPP/ загрузчика); (b) SHELLCMD-таблицу (name,addr в ASCII или списком указателей) — у Sigma fp 77 команд, у Pentax 425, у GR4 651 — вероятно и у Nikon есть; (c) строки "src/*.cpp" и movw/movt literal-sweep (наш EG-декомпил уже это умеет, но movw/movt-парный xref-поиск конкретизировать); (d) DTB в Linux-части прошивки (shared_commem, IPCU-каналы) — у нас linux-4.9/4.4 BSP есть в m10v_mono.
- DspService-аналог у Z50: если M10V DSP окно 0x41000000 отсутствует в карте — DSP может быть отключён; проверять по 02_PARTPARA-аналогу и по наличию DspExc/DspReq-строк в RTOS.
- CEVA-хост-протокол: SendMessage/WaitMessage mailbox + 10-word message struct + cache invalidate до/после — шаблон для любого со-процессора M10V.
