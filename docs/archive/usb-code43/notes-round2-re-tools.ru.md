# Round2: обзор инструментов реверса прошивок (заметки исследователя)

[English version](notes-round2-re-tools.md)

> Архивный документ. Первоисточник: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\round2\re-tools\NOTES-round2-re-tools.md, 2026-11-22.

Обозначения (теги оригинала приведены к латинским): [STATIC] — статическое доказательство (дизасемблирование/декомпилят); единственное употребление — в описании gen_type_seed.py, отдельной легенды в документе нет.

Дата: 2026-11-22. Репозитории в <workspace>/mv10/sources/, наши инструменты в
<workspace>/firewere/tools, <workspace>/линукс/sapp, <workspace>/mv10/tools,
<workspace>/mv10/tmp/*.py, <workspace>/mv10/tmp/exemu2, <workspace>/emulator/emulator.
Ничего не менялось и не удалялось; только чтение.

## 1. keowu/sjcam — парсеры AllWinner/Novatek

- Reversing Scripts/AllWinner EGON - Firmware Parser/egon_parser/ (core.py, checksum.py, models.py, subparsers.py, actions.py)
  eGON header: b_instructions(4) magic(8, "eGON.BT0") checksum@0x0C length@0x10, SPL-поля; checksum = сумма BE/LE u32-слов c STAMP_VALUE, полеполе 0x0C.
  update_egon_checksum(): записать STAMP в 0x0C, посчитать, вписать. Разбор разделов: boot0 @0, android boot @0x40000/0x20000/0x8000 (magic ANDR), squashfs скан от 0x100000 до 0x800000 шаг 0x1000, JFFS2 от 0x700000, JPEG-splash от 0x780000; gaps-отчёт.
- IMAGEWTY parser (allwinner_imgtwy): конфиг-файл [IMAGE_CFG]/[FILELIST] — сохранение и загрузка метаданных заголовка и file-таблицы для repack; checksum: сумма u32-слов по 64КБ-блокам; виртуальные файлы V*.fex хранят CRC первого слова, check_virtual_files_checksum(update=True) умеет чинить.
- Novatek BCL1 (novatek_bcl1): LZ-распаковка (escape-byte, var-size LEB128-подобный: 7 бит/сдвиг), затем carve: JPEG (FFD8FFE0..FFD9), RIFF/AVI; зазоры сохраняются как N_firmCode.bin.
- Уроки PoC (README): unauth HTTP endpoint пишет full_img.fex на карту → камера сама ставит как OTA → произвольная прошивка (CVE-2026-52656). Приём: «прошивочный файл как полезная нагрузка другого канала».
- AVIOCTRL Script/Ута.py — клиент TCP:6666 proprietary-протокола (логин, keepalive, IOCTRL-фреймы) на чистом stdlib.

## 2. Hasselblad CIM (Soptik1290 toolkit, scanfsec cim-diffs, WeiCheng97)

Формат .cim (docs/02):
- Публичный заголовок 0x00..0x7F текстовый: VHABCIM\r\n, парт-номер, версия, дата YYYY-MM-DD, время HH:MM:SS, 0x1A, 0x3F=format=3, 0x40 isEncrypted magic 41 88 6a 34, 0x44 BE32 total size.
- AES-128-CBC, статический ключ 93F82CA244AB29E0366934D56713EEA2; IV = MD5(IV_SALT || time_buf), time_buf = [yy/100, yy%100, mo, da, hh, mm, ss, 0*9]; CBC-сброс каждые 4096 байт И на начале каждого ItemHeader (0x200,0x300,...).
- ItemHeader 0x100 Б каждый: +0x24 BE32 offset, +0x28 BE32 length, +0x2C MD5(content+MAGIC_HASH_SALT), +0x60 ASCII имя, +0x7E \r\n.
- PrivateHeader checksum (двухэтапный): MD5(enc[0x200:EOF] || HASH_SALT) -> hash1; MD5(hash1 || priv_plain[0x20:0x180]). Проверен на 6 официальных релизах 100%.
- Нет асимметричной подписи → repack проходит все проверки.
- Метод находжения ключа: база — YuHaoyua/hasselblad-cim-firmware-extractor; структуры восстановлены реверсом /usr/bin/upgrade-daemon (Cim::PublicHeader/PrivateHeader/ItemHeader/EncryptedFileReader), адреса verifyChecksumFormat3 @0x2d6ac, read @0x30170.

Soptik1290 инструменты:
- hasselblad_extract.py (244) — расшифровка + скан таблицы файлов regex'ом (16+ нулей, ASCII-имя, meta 24 байта перед).
- hasselblad_pack.py (196) — repack: шаблон из оригинала, пересчёт смещений с выравниванием 0x200, 2-этапный checksum.
- patch_victory_qrc_file.py — in-place патч Qt Resource: TREE_BASE 14-байтные ноды BE, флаги 0x02 dir / 0x01 zlib; DATA_BASE блок [len BE32][size BE32][zlib]; слот = разница data_offset'ов; zlib level 9 освобождает десятки-сотни байт; удаление комментариев в QML освобождает ещё.
- verify_firmware_safety.py (887) — офлайн-валидатор.
- build_custom_firmware.py (644) — сборщик кастомной прошивки (модули: lite, boot speed, battery, AFC...).
- cim_emulator_loader.py (435) — прямой бут .cim: расшифровка, U-Boot A/B-имитация, автопоиск Qt-ресурсных таблиц (DATA_BASE по сигнатуре "...\x1aimport QtQuick", NAMES_BASE по UTF-16BE "controlscreen"+hash) в ЛЮБОЙ версии victory-gui, кэш QML, бут UI-эмулятора.
- arm_emulator/ — Docker+qemu-armhf: rootfs.tar.bz2 из rootfs-item разворачивается в chroot, victory-gui подменяется, patch_libm.py чинит GLIBC для Mesa swrast; mock_hardware_dbus.py подменяет D-Bus железа.

scanfsec/cim-diffs-public: готовые диффы 100+ пар версий; генератор cim-diffs.py (autodiff/scan/products/versions через api.hasselblad.com); каждый pair: [README.md](README.md) (человеческий отчёт: CIM items +0/-0/~, файловое дерево по top-dir, ELF-символы +funcs/-objs, строки новые, скрипты, линзовые прошивки hex-регионы) + result.json.gz. Слои диффа: CIM items / OTA images / filesystem tree / ELF symbols / strings / scripts&configs / lens firmware.

WeiCheng97 (X2D 5g-unlock): firmware/tools/extract_cim.py, repack_cim_adb.py, repack_cim_region.py, verify_cim.py.
- Инжект: в начало hbl-post-upgrade (после первой строки) вставляется shell-блок: setprop sys.usb.config none / rndis,mass_storage,bulk,acm,adb; sed -i setup_usb.sh для персистенции; лог в /data/adb_enable.log.
- repack: assert хешей всех файлов, смещения сдвигаются (ALIGN 0x200), hash1 (в entry +0x00) оставляют старым для неизменённых, hash2 (+0x2C) пересчитывают.
- Без перепрошивки: TCP 30303 → msg2dbus(signal 0x05, origin=9, dest=5, type=252) → testd (root factory daemon) → cmd 49 ProdConfig field 13 wifiRegion (EU=0 US=1 CN=6 JP=8 KR=9); cmd 52 OsSystemCommand func=1 +0x14 = "/system/bin/reboot". Кадр 257 байт, CRC16-XMODEM по body[0x10:0xFC], cookie echo. Ответы бывают 1024-байтными zero-padded записями или 257-байтными кадрами.

derrickyau9 (X2DII ADB Enable): x2dii_protocol.py — CRC16-XMODEM, cmd 65 (HBLSHELL) func=1 payload=command\0 → root shell по 30303; лимит 232 байта на команду. x2dii_adb_enable.py — визард: probe → shell id (read-only) → getprop ro.product.device (eagle2_hb722) → append pubkey в /blackbox/system/adb/misc/adb/adb_keys (staging + сохранение существующих) → setprop sys.usb.config none; sleep 1; setprop sys.usb.config rndis,mass_storage,bulk,acm,adb → ожидание ADB-устройства с проверкой identity (до 90 c). Никогда не сообщает успех по факту одной отправки.

scanfsec/hasselblad-x-unleashed: hasselblad_monitor/kernel_runtime/uvc_ssp_guard.c и uvc_iso_recover.c — kprobe-модули для Android-ядра 5.4.123-rt59-ab316:
- kheaders.ko с камеры (system_decrypted/lib/modules/kheaders.ko) содержит embedded headers — извлекают ОФЛАЙН, не загружая на устройстве; CONFIG_MODVERSIONS выключен; сверяют sizeof(struct module)=704, usb_function SS=32 SSP=40, arm64 module.lds PLT-плейсхолдеры.
- uvc_ssp_guard: kprobe на config_ep_by_speed_and_alt+0x50; pre_handler читает regs->regs[4] (курсор массива дескрипторов), если 0 и скорость SSP и set_alt совпадает с адресом vendor-функции — подменяет x4 на f->ss_descriptors (SS fallback). Второй kprobe usb_add_function+0xe8 (x19=f, x20=c) чинит отсутствующий SSP-массив. «Armed» по умолчанию false; при активации сверяются точные instruction-сигнатуры и адреса — не совпало, отказ.
- uvc_iso_recover: ISO IN completion с -EXDEV(-18) → статус в запросе меняется на 0, чтобы обычный callback переиспользовал реквесты; адрес gadget-callback берётся по exported anchor (в ядре есть другой callback с тем же именем — проверяют сигнатуры/оффсеты).
- Супервизор uvc_ssp_trial.sh: грузит гварды ДО SBPC USB setup, выгружает после timed restore; при неудаче restore гвард сохраняется; никакие boot/init файлы не меняются; артефакты-доказательства в /blackbox (result.json).

## 3. WonderLantern nikon-fw-key-tool (эталонный вывод XOR-таблиц и K8)

[README.md](README.md) полностью описывает метод. Формат: 32-байт plaintext-заголовок [20B SHA1 digest][12B unknown], body: 32 пробела, BE32 count, BE32 dirsize=48+32*count, директория 32Б-записи [name16][off BE32][len BE32][8 нулей], модули вплотную, каждый кончается BE16 CRC, пакет CRC BE16, 14 нулей. CRC-16/CCITT poly 0x1021 init 0; CRC(payload||CRC)==0 → пакет CRC не ловит правку модуля с пересчитанным модулем-CRC (нужно проверять оба уровня).
XOR: plain[i] = cipher[i] ^ T1[i&0xFF] ^ T2[(i>>8)&0xFF] ^ T3[(i>>16)&0xFF], период 2^24.
extract_key.py 5 стадий (из README):
 1. T1 с точностью до константы: повторяющиеся сектора = fill; нормировка по первому байту даёт T1^T1[0].
 2. Константа: перебор 256 вариантов g, T1=norm^g, расшифровка первых 2 секторов, скоринг «валидность директории» (кол-во записей + сцепленность extents).
 3. Наблюдения: сектора, ставшие константными после вычета T1, дают T2[a]^T3[b] (мажоритарный голос по каждой ячейке (a,b)).
 4. T2/T3: двудольный граф, мажоритарная итерация (gauge T2[0]=0), до сходимости — терпит плохие ячейки (аналог LDPC bit-flipping).
 5. Ремонт T3: для каждого b гистограмма байт по всем секторам блока; argmax(count[c]+count[c^0xFF]); выбор члена, дающего больше нулей (printable-скоринг НЕ надёжен: XORed UTF-16LE может выглядеть «читабельнее» правильного текста).
Приёмка: полная валидация директории + CRC на всех образах; в key.json пишутся SHA-256 таблиц. MINIMAL-набор: Z_8_0311.bin, Z7_2_0170.bin, Z_6_0380.bin, Z_50_0260.bin (Z50 в наборе!).
solve_signature_e7.py: K8 = seed ^ k, k[i]=(b + a*((i+1)*M + i*(i+1)//2)) & 0xFF; M∈{0x260, 0xD3}; seed лежит за 24 байта до литерала SHA-1 IV (0123456789abcdef LE); перебор 2*256*256=131072 комбинаций на seed-кандидат; несколько ревизий обязаны сойтись на одном K8. Только Z8/Z9 (модель из имени первого модуля 2070/1990); E6 строит seed из иммедиатов — другой метод.
repack_firmware.py: --patch-module MOD:OFF:HEX, --replace-module MOD=PATH, --selftest (repack без правок должен совпасть бит-в-бит), выходные коды 0..11.

## 4. 11ly322/z5-fw-research (Z5/Z50 = наш класс EXPEED 6)

docs/digest.md: дайджест-цепочка в eg: вход eg+0x1b6e10, inject_k8 (eg+0x1bdd96) копирует 8 байт из 0x10000088 (ROM) в ctx+0xC, digest_entry (eg+0x1beeda): state=rev(~0x448)=0xB7FBFFFF, cb(ctx+0xC,8,state) → K8; K8 = ROM[0x10000088:0x10000090] ^ keystream; header[0:0x14]==SHA1(body[0x20:]||K8).
KDF (eg+0x1bdca8): таблицы T,U (по 256 Б, eg+0x1ce10e4/0x1ce11e4 для Z5); x=fold(state)=4 байта XOR; b=T[x]; acc=число из имени модели "Z_5" (toupper, пробел → спец.), a=U[acc]; k[i]=b+a*((i+1)*0x260+i*(i+1)/2) mod 256. Z5: acc=55, a=0xa3, b=0x47. Сверка: acc("Z_8")=58 → U[58]=0x7f совпал с E7-солвером.
Полный офлайн-скан 1-байтовым шагом всех 8-байтных окон: ни одно окно XOR keystream не даёт SHA1 → seed в открытую НЕ лежит в прошивке → контейнер с правкой body не подписать; путь — босые модули.
База загрузки 0x10020000: эмпирика — 38% литеральных адресов = push-прологи при 0x10020000 vs 0.6% при 0x10000000.
keys/z5_xor_tables.json: T1/T2/T3 hex + SHA-256 + sources (Z7_2_0170.bin...). Одна таблица на Z5/Z6/Z7II/Z50/Z6II/Z8 (метод: одни и те же таблицы расшифровывают и валидируются CRC на разных камерах).
flashing.md: босый модуль EG1650??.BIN (?? = минорная версия), корень или firmware/ на FAT32; сравнение версий по ИМЕНИ, не по Ver.-строке; обновление отклоняется, если имя-версия не выше; crc16(модуль)==0 обязателен; «There is many update files.» при нескольких.
patches.md: конкретные патчи (verify-отключение 0x1B6E10 → movs r0,#0; bx lr; 900s; bitrate-таблицы 0x6FC844 stride 0x1C; video-таблица 0x685584 16x0x12; code cave в последних 4096 Б модуля, veneer ldr.w r3,[pc,#4]; bx r3; .word). Верхняя граница 135 Mbps — H.264 Level 5.0 MaxBR, не таблица.
tools/: z5fw.py (библиотека: crc16, crypt, parse), verify.py, mkmodule.py, decrypt.py.

## 5. LuoStickmin E4/E5 tool (12 моделей, 22 версии DSLR)

README.en.md §3.2-3.3: та же 5-стадийная схема, таблицы общие на поколение; «keystream reuse + known plaintext». Ключевая теория: секторная структура K(s+p)=T1[p]^C(s). Обёртки: A (tag@0x00, без заголовка), B (32Б header, tag@0x20), C (0x260, Z5II/Z50II/Z6III/ZR — отвергается).
docs/k8-dslr.en.md: K8 генератор как эквивалентная параметризация: value=T1[index]; inc=0x160*step; 8 раз: value+=inc; inc+=step; ks[j]=value; K8=raw^ks, raw=D319A081BBF520EF @0x10000080 — константа одна на все 5 моделей. Перебор 65536 (index,step), судья SHA1(body||K8)==header[0:20]. k8_solve.c: SHA1 midstate тела один раз, 65536 финализаций — секунды.
T1 присутствует в КАЖДОМ образе (найдена по оффсетам в decrypted модулях) — приём: таблица-генератор лежит в самой прошивке.
repack_firmware.py --k8 пересчитывает keyed digest; --keep-tags сохраняет ASCII-теги в 8-байтовых резервных полях (D750 _wma entry tag "crc.bin").
keys/: d3400/d500/d5600/d5/d850 K8 JSON. VALIDATION_MATRIX.md, ISSUES_TO_CREATE.md.
Смежное: LuoStickmin_E4_HQ_VID — data-driven патчер: profile JSON описывает таблицу (offset/stride/fields), патчи с expect-проверками стоковых значений, utf16-метки меню (с учётом отсутствия глифа 'Q' в шрифте!), --check/verify «ни один байт вне заявленных полей не меняется». scan_movie_modes.py ищет таблицы.

## 6. noahengelking/nikon-d7500-firmware-notes

METHOD.md: acquire→hash; triage (read-only: entropy, space label, module table, CRC); decrypt (публичные таблицы); validate (оба CRC уровня); K8 через 65,536-кандидатный поиск (upstream raw-константа); repack с изменённой версией (офлайн-pass); сравнение фич через UTF-16LE строки exact-фразами; Unicorn-эмуляция модулей на гипотетических базах («каждая база — гипотеза, пока код не исполнился»).
tools/triage.py — entropy/shannon, KEYWORDS, space32, module-table sanity. tools/m0_unicorn.py — map FLASH 0x10000000 (b-модуль), CODE 0x40000000 (a-модуль), RAM 0x90000000, SP=RAM+0x1000000, LR=0xDEADBEEF, ENTRY из векторной таблицы; hook_code трассировка до 4000 инструкций, стоп на fault.
FINDINGS.md: D850-only фичи через UTF-16 дифф: «Peaking в D7500 не присутствует и не дремлет».

## 7. Патчеры иUnlock-инструменты

PIPA12344_NikonFirmwarePatch-04.18: z8prores/{package,patcher,layout,menu,a64,back_half}.py; patch.py — офлайн сборщик для Z8: require_official_input (проверка стокового), Package.replace_eg → новый модуль eg2070_<ver><tag>.bi, verify_pair (независимая проверка), --code-source prebuilt|source (clang для нативных вставок). features.py: build/compose/merge по фичам (prores, raw precapture, pixel shift, opengate).
XinmiaoZhao_NikonFirmwarePatch — родственный проект (Z-серия, docs h265/anamorphic/log).
NikonUnlock: PTP/WPD транспорт (Windows WPD без драйверов), vendor-команды 0x94FD/0x94FE (internal cmd F001 service enter / F002 exit), 0x94FF read; unlock_hdmi_raw*.py, unlock_languages.py; keys/*.KEY 32Б — авторизационные файлы камер, кладутся на карту; MAGIC 0x548B3FBA, ITEM8_SIZE 0x1FFFC. Полностью без перепрошивки.
Findefor_Z6ModKit: scripts/fw_inspect.py (capstone Thumb, BASE 0x10020000, SHA-256-пин образа), ex_inspect.py (EX-модуль BASE 0x08000000), analyze_ex_peripherals.py — Unicorn-прогон EX-конфиг-кода с recording-стабами I2C/GPIO/RTOS («явные стабы, не модель железа»), analyze_bitrate/video_path/ptp/service_recovery; docs/RESEARCH.md с границами вывода (напр. H.264 Level 6.1 при ≥160 Mbps).
gr3x-fw-hack: docker (kernel-buildenv, mock-buildenv, system), tools/extract-firmware.sh, build-kernel.sh, mocks/libcmfwk-rs, libshmem_manager-rs (Rust-моки библиотек), analysis (emba, cwe_checker, firmwalker) — pipeline анализа embedded Linux.
XCQi_Nikon-1-custom-firmware: cameras/J5, docs/DEVELOPMENT.md, переводы меню JSON.
MJ-best_np3-lab: Rust crates/np3-core + Electron/Android приложения — работа с NP3 (Nikon picture control/профили).
alperkaganavci_nikon-raw-playback: oracle/ (Rust), build/patches для IINA/mpv — воспроизведение Nikon RAW; docs/format/.
PIPA12344_z8-card-wav, z8-full-pool-shutter-sound, South-Bridge_z8-custom-shutter-sound, YCX81_lut-to-np3, haotiandi1011-lgtm 1dlut-z30 — ресурсные патчи (wav/lut/np3) для Z8/Z30.
wonder-lantern-z50-firmware: ГОТОВЫЙ патч для Z50 C2.60 (наша камера!): eg1630_026000_patch.bin = БОСЫЙ модуль (первое слово 202f00ea = b +0xbc88, Ver.02.60.00 на +0x20), размер 31,426,722; custom shutter sound из SD (SHUTTER.WAV / SHUTTER/1..4.WAV, WAV PCM mono 8k 16-bit ≤1.08 c = 17280 Б данных, prepare_wav.py ресемплирует), конфиг WL-SOUND.CFG, меню в SETUP; поведение: срабатывает только при Silent photography ON.
WonderLantern_wonder-lantern-z30 == wonder-lantern-z30 (дубликат): patch.py + patch_gui.py — байтово-верифицируемые патчи стокового Z_30_0120.bin → выход独立 EG209020.BIN; 15 фич (shutter-sound, m900, bitrate uncap, aspect, zebra, wifi-5ghz country request, date-stamp, portrait-ui, nef-menu, gyro-evr, 3d-tracking, af-frame-colour...).
wonder-lantern-z5: patch.py + card/Z5APP.BIN — концепция «карточного модуля»: патченный MAIN загружает Z5APP.BIN с карты; src/card_module/build.py против z5mod SDK (youyli03/z5mod), fingerprint-проверки (sdk_sources.json SHA256), tests/verify_*.py запускают реальные C-функции на хосте; docs/CARD_MODULE_BUILD.md, BURST_SPEED.md, PORTRAIT_UI.md.
WonderLantern_Fenestra / PIPA12344_Fenestra-Z8-C311-source / YCX81_fenestra-z8: Fenestra — контроллер-браузер для Z8-эмулятора (tools/control.html, control.py, stream.py).
JWKTCN_z7ii-extensions, LORDHanashiro_nikon-z7ii-research, xtd1145_z6ii-fw-lab, tokim25_nikon-z30-research, s3lemming_z9-firmware-patch, RdWing_z63patch, sedirk_nikon-z-astro — исследовательские тексты/патчи (без крупного тулинга на первый взгляд).

## 8. QEMU-модели

WonderLantern_z8-qemu: qemu/nikon-z8-lab.c — 24195 строк; машина nikon-z8-lab + subtype nikon-z8-full-lab (+nikon-zr-lab); 4x Cortex-A53 (AArch64), GICv3 (qdev arm-gicv3, redist-region-count), RVBAR 0x40160000, cntfrq 24 MHz, start-powered-off для не-нулевых CPU; catch-all unknown_ops на 2^40 с priority -100; NOR (rom_device + таймеры команд), image RAM 128 MiB @0x40000000, boot mailbox 0x0821f000, service SRAM, dsp_load_ram[i], image banks; boot DMA @0x155c0000; PCIe init; SDHCI TYPE_SYSBUS_SDHCI @0x17820000; дисплей: сканаут из памяти гостя, tracked requested/active framebuffer banks, indexed-композитор format 0x05030027; capture: synthetic RGGB (NZ9RAW1), NV16, JPEG, NVMe; сохранённые фото через декодер; страницы свойств машины (bootstrap-fixtures, adc-fixture, serial-fixture, nor-model, pcie-...) с error_report-взаимными требованиями. docs/architecture.md описывает границы («retained requests do not establish DMA completion»).
WonderLantern_z30-qemu: QEMU 10.2.4, assisted emulation: хост вызывает оригинальные функции прошивки на чекпоинтах задач; GUI на http://127.0.0.1:8766 (tools/gui.py, run.py, verify.py, tests/verify.py); двойной буфер LCD 720x480; MY MENU навигация подтверждена.
WonderLantern_z9-qemu: 4x AArch64, 82 MB payload (аналогично z8).
LuoStickmin_D750-QEMU: docs/architecture.en.md — лучший «учебник» по построению с нуля: overlay-форма (nikon-d750-lab.c/.h в hw/arm/, meson.build, Kconfig, default.mak; prepare_source.py устанавливает оверлей идемпотентно, CharFrontend/CharBackend подмена под 10.x/11.x); карта: catch-all 4GiB @0 priority -1000 (log pc/addr/size/value, первые 512 индивидуально, потом 1/4096; strict=on → stop после первого), low RAM 64К @0 (вектора), halt window 4Б @0xFF0 (aux LR), flash 8MiB @0x10000000 (-bios a1010 @0x10018000), a9mpcore_priv @0xE000E000 (ВЫМЕРЕНО: первый MMIO a1010 = 0xE000E180 GIC ICENABLER0), candidate UART @0x80005000 (+0x10 TX, +0x11 status=0x03 assumption), main RAM @0x90000000. Boot: boot-mode=stub (identity page table + trampoline @0x1000 → branch 0x9025D700, thumb-fix bx-литерал) или entry (PC=0x9027D52C + SP=ram_top-0x100, LR=0xFF0, r0=0). Почему не arm_load_kernel: не Linux, нужна «байты положили, PC поставил» семантика (load_image_targphys + cpu_set_pc). LCD dump: хост читает guest RAM в PPM по таймеру/халту (не дисплей-девайс). run.py агрегирует qemu.log в session.json.mmio.by_address (addr x dir x count x first PC). tools/: fwscan.py, m1_analyze.py, probe.py, stub_trace.py, build.py, run.py.
n3therlands_z7-qemu, YCX81_z8-qemu, new-Beginner_z62-qemu (много start-*.cmd профилей: menu-reference, video, encoder-controls, native-scene, transaction...), xiaoqingfeng0526_z62-qemu-lab (patches/, scripts/, examples/, VALIDATION.md) — форки/варианты того же семейства.
abaeyens_qemu-expeed, cokeenet_zve10-qemu — прочие эмуляторы EXPEED/Sony.
Наша модель: <workspace>/emulator/emulator/qemu/nikon-z50-display.c (4945 строк, machine nikon-z50-display, cortex-a15, TYPE_A15MPCORE_PRIV, z50_unknown_ops catch-all, SDHCI+SD card, bootloader-режим Z50_BOOTLOADER env: HWBOOT dump @0, NOR 0x10000000, GIC CBAR, GPIO 0x0428201c bit 9 service-boot pin, DDR/PLL «ready»); prepare_z50.py (2054) — патчит исходник z30-qemu в .build/qemu-10.2.4 (питон-оверлей, как prepare_source.py у LuoStickmin); arm926_hidh_model.py, boot_z50.py, boot_health.py, bootlog_qemu.py, control_z50.py, create_sd.py, ~60 лабораторных probe-скриптов (lv_step22_*, frame_dma_probe, isp_row_ram_probe, capture_mmio_trace, guest_store_probe и т.д.), README-RU.md 104 КБ.

## 9. Наши инструменты

<workspace>/firewere/tools/:
- import_ghidra.py — превращает экспорт Гидры (functions.jsonl + c/NNNN/*.c) в дерево firmware/<module>/<addr8>_<name>.c + protos/<module>.h + all_protos.h + INDEX.csv + _MODULE.md.
- gen_type_seed.py — symbols/verified.json + symbols.json → build/type_seed.json (метки kind func|data|reg, структуры, arm_entries по [STATIC] сигнатурам типа E92D4010 → TMode=0).
- reexport_typed.py — пайплайн: gen_type_seed → analyzeHeadless import z50-eg-stock.bin base 0x10020000 ARM:LE:32:v7 → preScript Z50TypeSeed.java (метки+структуры+ARM-режим ДО анализа) → анализ → postScript Z50FullExport.java (декомпиляция 8 потоков) → import_ghidra.py --export-dir --fresh.
- merge_atlas_symbols.py — вливает atlas.json (47k функций) + tkernel-abi-s27.json в symbols/verified.json (ручные метки приоритетны).
- check_tree.py — быстрая структурная проверка .c (provenance-шапка, баланс скобок, непустая функция).
- cc_check.py — gcc -fsyntax-only в режимах strict/relaxed (relaxed = () вместо списка аргументов, чтобы отделить артефакты рассинхрона декомпилятора).
- build_image.py — собирает EG-RECON.BIN из исходников (start.S + selftest.c + mem.c) через xpack arm-none-eabi-gcc; manifest с SHA-256 и адресами.
- qemu_recon_evidence.py — грузит EG-RECON.BIN в нативный QEMU (команда повторяет boot_z50.py дословно; nikon-z50-display, 2 CPU, loader 0x10020000, icount shift=6), через GDB-RSP (upstream rsp.py) брейкпоинт на recon_checkpoint, читает recon_results.
- прочее: apply_callgraph, repair_callgraph, proto_consensus, proto_sync_defs, gen_data_protos, fix_thunk_protos, msg_autoname, name_tkernel_svcs, tk_svc_map, gen_tk_offsets, gen_kernel_conf, build_kernel_image, qemu_kernel_diag/step/step2/trace/evidence, qemu_svc_journal(_v2), verify_recon, detect_varargs, arity_report, annotate_writers, gap_entries_*, p4_*, patch_p4_playback, resizer_gen, tron_fetch(+wayback, pdf2txt), fetch_ghidra.ps1, ghidra-server/.
<workspace>/линукс/sapp/:
- build_sapp_linux.py — SAPP linux-r3: bootstrap SAPP.BIN <512Б (карта, маунт, чтение LNXSTG.BIN 128-байтовыми запросами), BOOTLOG.BIN одно-секторный PIO-журнал, деinit перед прыжком (TLBIALL, 0x6ec, 0x5bc(1) GIC off, 0x854) в порядке resume-r8..r12, проверено на камере.
- run_kernel_unicorn.py — реальный zImage+DTB+initramfs в Unicorn как после SAPP linux-r2; декомпрессия @0xA0008000, z50led=/z50log= метки, PIO в KERNLOG.BIN; стоп на первом ожидании таймера.
- klog_v2.py — декодер KERNLOG.BIN v2 (сектор 0 header, ring 1..count-2, последний сектор — early-mark; KNONCE 4x u32, MAGIC 0x474f4c4b).
- z50_service.py — boot-mark сервис в DDR: MAILBOX 0xA0001000, RECORD 0xA0001200, SERVICE 0xA0002000 (VBAR+код ARM); decompressor мапит 0xA0000000-0xAFFFFFFF 1:1 executable.
- read_z50_card.py — чтение BOOTLOG.BIN/KERNLOG.BIN с карты, отчёт Z50REPORT.TXT/KERNLOG.TXT (stdlib only).
- sapp1-layout.json — карта памяти: только 0xA0000000-0xDFFFFFFF отвечает (survey с камеры), zImage 0xa2000000, kernel 0xa0008000, dtb 0xa8000000, initramfs 0xa8100000; LCD planes резерв @0xdfc00000.
- test_sapp_linux.py.
<workspace>/mv10/tools/: compare_irq_mb86s7x.py, dump_ranges.py, dump_sysconf.py, extract_pdfs.py, find_bl_xrefs.py, find_secondary_core_start.py, identify_pdfs.py, tron_media_inventory.py (MB86S7X/TRON-блок — Socionext Milbeaut).
<workspace>/mv10/tmp/: egdis.py (capstone-дизасм EG1630WE, VA=file+0x10020000, find_xrefs по литералам и ADR), ptrscan.py (поиск <I указателей на известные строки HWBOOT), xref.py (PC-relative add/sub и ldr [pc,#imm] → строки), boot_scan.py (дизасм HWBOOT с таблицей целевых строк), flow.py (recursive-descent flood-дизасм ARM+Thumb с очередью, lit_known).
<workspace>/mv10/tmp/exemu2/ex_feed.py — косимулятор EX MCU (STM32F4, Unicorn, import run_ex1630): подача кадров в USART2 RX (0x40004400, IRQ 38), наблюдение TX, CDSC_FLAG 0x2000F8C6, cmd landing zones (0x20010EC4 cmd1, 0x20010FDE cmd6...), GPIO.
<workspace>/mv10/apps/fwpatch/: build_sapp*.py (полное семейство сборщиков SAPP-пейлоадов), fat32img.py, loader-e2e-*-card.img — образы e2e-тестов.

## 10. Прочие репо с инструментами (быстрый проход)

- trolldbois_theta — Jupyter-ноутбуки криптоанализа прошивки Ricoh Theta S: Theta-kt-attack.ipynb, Theta-key-bit-pattern.ipynb, ThetaS-firmware-*-xor.ipynb; firmwares/keys/. Классический пример вывода XOR-ключа по известному plaintext.
- sputier_raw-net — C# (.NET) декодер Nikon RAW (Eleris.RawNet) + бенчмарки. Не прошивка.
- RafalB82_sony-a6000-re — docs + tools (apply-dfe-names.py, backup.py): имена DFE-блоков Sony.
- Pinksert_D300-emulator-analysis — emu/frbox: ЧИСТЫЙ Python-эмулятор Fujitsu FR30 (D300!) с fr30.cpu (binutils-описание), fr30-opc.c, fr_selftest (54 CPU-теста), frbox_selftest (345整机), fr_dis/fr_emu/fr_irq/fr_itron/fr_svc/fr_mn, realos-systemcalls.properties; data/A3000111.bin, B3000111.bin в репо; B-часть Java NikonEmulator. Прецедент эмуляции не-ARM ядра尼кон.
- AleLosco_OpenEXPEED-Nikon-D90-Firmware-Research — docs (boot-and-ghidra, firmware-formats, communication-topology) + ghidra/*.java скрипты (D90A84Protocol.java, D90AChannels.java).
- chen001-design_nikon-z50-downloads — сборщик/загрузчик (FFmpeg лицензии) — утилитарное.
- lukaj99_ticoraw — Rust-декодер Nikon RAW (book/mdbook, conformance).
- Maiengelei_Nikon_Pixel_Merge — C++ pixel-shift merge (pdaf.hpp!), Maiengelei_Nikon_USB_Export — Swift PTP/USB экспорт.
- iant4093_TruongStream — Tauri/Rust приложение (UI).
- terraseraph_nikon-remote — Electron + PowerShell bridge.
- Thresher1861_NikonAIControl — Android (Gradle) приложение.
- ottoiksmaler_nx500_nx1_modding — самсунг NX моддинг (проверить при случае).
- ea_bosch_headunit_root, hypoxic_GP2-linux-4.19.124, jr4qpv_rtk_kernel, dwc3-reference-fragments, zynqmp-regs-trm-md-usb3-fragments — референсы ядра/USB.
- tron-forum_* (mtk3_bsp, tkernel_2, t2ex, mtkernel_3...) — исходники T-Kernel/MB86S7X BSP (наша m10v база).
- killsmm_m10v_*, zhaoo_m10v, m10v_ca7_rtos, m10v_mono, linux-mainline-milbeaut, tkernel — M10V окружение.
- stubby-1.60.1 — DNS-over-TLS утилита (иррелевантно).
- GITHUB-*-RU.md в корне sources — наши сводки по GitHub-поиску.

## Лакуны (не найдено/не разобрано за сессию)

- scanfsec_hasselblad_monitor как отдельный репо отсутствует (монитор внутри hasselblad-x-unleashed/hasselblad_monitor).
- WonderLantern_z9-qemu: контент только README + qemu/? (не углублялся).
- Вызов «earле» из задания не опознан (возможно earle? нет такого репо в sources).
- Konamill-bot_--_x2d-cim-notes, PacoZhou1_--_Open-Hasselblad, duart38_--_Hazel-firmware, Jimmy6Smiles_* — не открыты в этой сессии (текстовые/X2D-заметки).
- PIPA12344 z8prores/patcher.py, a64.py, back_half.py (механика A64-вставок) — только имена, содержимое не читано.

## Первоисточники

- `<workspace>` — рабочее пространство исследований [`Z:\proshivka`](https://github.com/n510z/z50-open-gate/blob/main/collection/README.ru.md) (в репозиторий не входит).
