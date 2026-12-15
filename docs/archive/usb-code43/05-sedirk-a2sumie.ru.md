# sedirk_nikon-z-astro-firmware + A2Sumie NijiN: ISP-реконструкция Z6, RAW-декодер, AF-архитектура Z8

[English version](05-sedirk-a2sumie.md)

> Архивный документ. Первоисточник: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\round2\re-hw\05-sedirk-a2sumie.md.


## sedirk_nikon-z-astro-firmware (Z6 C3.80, ARM926 EG1620, 23 релиза, 105 патч-спанов)
### Методика (главное)
1. **Старт от внешнего prior-art**: Mark Shelley's исследования (markshelley.co.uk) уже описали артефакты (concentric rings = периодическая цифровая коррекция; методика диагностики flat/ratio). Документ SOURCES.md фиксирует ссылки+снапшоты. → ИСКАТЬ ВНЕШНЮЮ РЕВЕРС-БАЗУ ПЕРЕД ЧТЕНИЕМ ФИРМВАРЕ.
2. **Контейнер**: XOR-маски (column/row/block, 3×256B) восстанавливаются ДИНАМИЧЕСКИ из структурных нулевых паддингов (spanning-tree differential recovery, tools/fw/z6_c380_container.py + z6_c380_zero_samples.json) — без распространения таблиц.
3. **ISP-реконструкция** (README + docs/01): фронтенд ISP инжектит периодический gain (4.39 DN) и 2D shading (54 полиноминальных коэффициента) + Q12 канальные множители (0x10122CBC) → диагностика по FFT-гребёнке гистограммы RAW (0.2276 cyc/DN) + flat-кадры; патч: маршрутизация full-size RAW мимо backend-буферов, обнуление 54 коэффициентов, Q12→4096 (1.0x), режим lossless hardware bit-packer.
4. **Property-система RTOS**: ROM property table slots проверяются перед патчем; переключатель меню = настоящий PID 0x0526 (RAM 0xC24CDEA0) + lock PID 0x130A=0 @ 0x1014BB28. → ПОИСК «PID-ХУКОВ» В НАШЕМ EG 2.60 — способ добавить менюшные опции через штатную property-систему.
5. **Верификация**: Unicorn-нативные прогоны на чистом клоне (437-case RAW pipeline matrix, 28-case регистровая/NZCV-консервация, 24.5MP packing round-trip, negative gates), updater-пробник (7 проверок файлов прошивки, 5 прогонов flash-планировщика с инъекцией erase-сбоя); LibRaw 0.22.2 как независимый оракул пиксель-в-пиксель (130 NEF); --rebuild-from-source: Capstone re-emit Thumb-патчей и побайтовая сверка с JSON-рецептом.
6. **Star Eater**: 3×3 same-color neighborhood clamp (max8+8k) найден → обход; проверка на 112 замороженных hot-pixel записях (0/112 clamp hits) + bias noise метрики.
7. **Shutter table**: расширение 1/3-EV таблиц выдержек + UI-лейблы + делители таймера (docs/04). Интервалометр: хук callback завершения экспозиции 0x101FF392 + инъекция end-time предиктора 0x1049C26C→0x1002E000 (code cave).
8. QEMU для UI-превью; сборка детерминированная (stdlib-only builder), verify.py оффлайн проверяет 105 патч-инвариантов.

## A2Sumie_NijiN.WaveletRawDec (clean-room декодер TicoRAW/Sony ARW6)
- Реверс формата ПО ОБРАЗЦАМ ФАЙЛОВ (не прошивка!): ISOBMFF/TIFF-парсинг, Entropy-модели (Golomb-Rice 4-coef quad, GCLI unary), IDWT LeGall 5/3, Star-Tetrix RCT, NLT LUT восстановлены из бит-потоков; эталон = побитовая сверка с референс-декодером камеры (0 mismatched pixels на 132-кадровом корпусе Z8).
- Метод: «bit-exact reconstruction»: неизвестные элементы формата (NLT, sign-expansion) выводятся как consteval-таблицы и валидируются на корпусе из сотен файлов.

## A2Sumie_NijiN.converters (SE-NZ: Sony E→Nikon Z адаптер на HC32F460; docs/ez-reference — Z8 AF study)
- **Z8_SONY_AF_ARCHITECTURE_STUDY.md**: AF-архитектура Z8 3.12 реконструирована из AArch64 machine-code математики (секция eg2070, baddr 0x40160000): PDAF-ядро 0x40DB76B0 (рациональная формула D1=256+q(c0,d_q8), Q16 saturating деление [-32768,32767] @ 0x40DB7864), CMD 0xC0/E2/E4/E6 dispatch, F#-зависимые скорости поиска; СРАВНЕНИЕ с чужим коммерческим адаптером (Megadap ETZ21 Pro Plus, Cortex-M4 дизасм) и собственной реализацией (BORYOZA V2.17) → найдены 4 математических дефекта своей прошивки (двойное деление (1+β)², полюс c0=-5 @ 51.2mm, tolerance 40 SE глотает команды, E4 delta_cz bypass) → V2.18 фикс + closed-loop benchmark (реальные объективы, green-lock критерий).
- Приём: «реф-математика из дизасма» + «замкнутый стенд с метриками (overshoot µm, err SE, кадры до green)» + сравнение с чужим продуктом = экстракция недокументированного протокола.
- Протоколы: Z-mount SPI3 slave + SPI1 hotline 1kHz, E-mount USART1 750kbps→1.5Mbps, VSync 60/120Hz scheduler; lens DB 275 объективов с Huffman/sparse CMD 0x24 decompression (спектральные кривые).
- Внутренние проверки: pack_pub.py — 0 VFP в .ramfunc/IRQ, границы разделов flash, blackbox ring 256×32B tear-safe, journal CRC32+COMMIT.
