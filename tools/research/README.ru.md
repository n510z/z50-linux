# tools/research — серии исследований ЖК-тракта и производительности

[English version](README.md)

Две исследовательские серии. [`socionext-lcd/`](socionext-lcd/) — серия исследований от 2026-11-24 по ЖК-тракту и
загрузке Linux на SoC Socionext Milbeaut M10V: пять экспериментов (a2–a5) и общие утилиты `main/`.
Их итоги — в состоянии ЖК и загрузки ([docs/status.ru.md](../../docs/status.ru.md)) и в описании
цепи загрузки ([docs/boot-on-camera.ru.md](../../docs/boot-on-camera.ru.md)). [`perf-overclock/`](perf-overclock/) —
серия от 2026-12-04: статический разбор регистров PLL разгона (`0x04264xxx`) в образе EG,
кандидаты правок Go-файлов интерфейса по камерным прогонам 91–94 и извлечение страничного дампа
ядра; итоги — в репозитории [z50-cpu-perf](https://github.com/n510z/z50-cpu-perf/blob/main/README.ru.md).

## Состав

64 файла; группы — по подкаталогам, полный список с размерами, датами и первым комментарием —
в [FILES.tsv](FILES.tsv).

| Каталог | Файлов | Что это |
|---|---|---|
| [`socionext-lcd/a2-emulator/src/`](socionext-lcd/a2-emulator/src/) | 4 | Модель кодировщика/сцены для эмуляции LCD: [`encmodel.h`](socionext-lcd/a2-emulator/src/encmodel.h) + [`encmodel_test.c`](socionext-lcd/a2-emulator/src/encmodel_test.c), [`mp4build.py`](socionext-lcd/a2-emulator/src/mp4build.py), [`find_calls.py`](socionext-lcd/a2-emulator/src/find_calls.py); `emu_watch.py` и `mkscene.py` здесь не дублируются — байт-в-байт копии живут в соседнем репозитории [z50-open-gate](https://github.com/n510z/z50-open-gate/blob/main/README.ru.md), [tools/round2/b4q-og-qemu/src/](https://github.com/n510z/z50-open-gate/tree/main/tools/round2/b4q-og-qemu/src) |
| [`socionext-lcd/a2b-opengate/src/`](socionext-lcd/a2b-opengate/src/) | 13 | Правки прошивки EG для исследования open gate (см. [z50-open-gate](https://github.com/n510z/z50-open-gate/blob/main/README.ru.md)): [`apply_final_edits.py`](socionext-lcd/a2b-opengate/src/apply_final_edits.py)…[`apply_final_edits5.py`](socionext-lcd/a2b-opengate/src/apply_final_edits5.py), поиск таблиц ([`atlas_lookup.py`](socionext-lcd/a2b-opengate/src/atlas_lookup.py), [`find_mapping.py`](socionext-lcd/a2b-opengate/src/find_mapping.py)), дизассемблер и xref ([`disasm.py`](socionext-lcd/a2b-opengate/src/disasm.py), [`find_callers.py`](socionext-lcd/a2b-opengate/src/find_callers.py), [`xrefs_range.py`](socionext-lcd/a2b-opengate/src/xrefs_range.py), [`dump_u16.py`](socionext-lcd/a2b-opengate/src/dump_u16.py), [`dump_u32.py`](socionext-lcd/a2b-opengate/src/dump_u32.py)), [`ctx.py`](socionext-lcd/a2b-opengate/src/ctx.py); `apply_final_edits6.py`, `contract_tall.py`, `find_videotables.py`, `test_selector_unicorn.py` живут только в [z50-open-gate](https://github.com/n510z/z50-open-gate/blob/main/README.ru.md), [tools/round2/b4a-og-unicorn/src/](https://github.com/n510z/z50-open-gate/tree/main/tools/round2/b4a-og-unicorn/src) |
| [`socionext-lcd/a3-lcd-power/`](socionext-lcd/a3-lcd-power/) | 8 | Питание и выводы LCD: таблица выводов EG ([`pintable.py`](socionext-lcd/a3-lcd-power/pintable.py), [`pintab.py`](socionext-lcd/a3-lcd-power/pintab.py) — из журналов lcd-probe-20261123), помощник EX MCU ([`extool.py`](socionext-lcd/a3-lcd-power/extool.py)), сканы MMIO и ветвлений ([`mmioscan.py`](socionext-lcd/a3-lcd-power/mmioscan.py), [`bref.py`](socionext-lcd/a3-lcd-power/bref.py)), [`relib.py`](socionext-lcd/a3-lcd-power/relib.py), [`dumpd.py`](socionext-lcd/a3-lcd-power/dumpd.py), [`summ_logs.py`](socionext-lcd/a3-lcd-power/summ_logs.py) |
| [`socionext-lcd/a4-linuxapp/src/`](socionext-lcd/a4-linuxapp/src/) | 7 | NKA-приложение LINUXAPP — загрузка Linux из работающей штатной прошивки (см. [z50-apps-menu](https://github.com/n510z/z50-apps-menu/blob/main/README.ru.md)): [`linuxapp.c`](socionext-lcd/a4-linuxapp/src/linuxapp.c), [`build_linuxapp.py`](socionext-lcd/a4-linuxapp/src/build_linuxapp.py), [`test_linuxapp.py`](socionext-lcd/a4-linuxapp/src/test_linuxapp.py), сканы GIC и таблиц страниц ([`gic_scan.py`](socionext-lcd/a4-linuxapp/src/gic_scan.py), [`l1table_probe.py`](socionext-lcd/a4-linuxapp/src/l1table_probe.py)), [`disasm_probe.py`](socionext-lcd/a4-linuxapp/src/disasm_probe.py), [`park_stub.py`](socionext-lcd/a4-linuxapp/src/park_stub.py) |
| [`socionext-lcd/a5-lcd-controller/src/`](socionext-lcd/a5-lcd-controller/src/) | 6 | Контроллер LCD: каркас fbdev-драйвера [`nikon-z50-fb.c`](socionext-lcd/a5-lcd-controller/src/nikon-z50-fb.c), карта вызовов прошивки ([`fw_callgraph.py`](socionext-lcd/a5-lcd-controller/src/fw_callgraph.py)), аргументы гейта CLKSTOP ([`clkstop_args.py`](socionext-lcd/a5-lcd-controller/src/clkstop_args.py)), [`movwt.py`](socionext-lcd/a5-lcd-controller/src/movwt.py), [`replay_diff.py`](socionext-lcd/a5-lcd-controller/src/replay_diff.py), [`test_fb_sequence.py`](socionext-lcd/a5-lcd-controller/src/test_fb_sequence.py) |
| [`socionext-lcd/main/`](socionext-lcd/main/) | 14 | Общие утилиты серии: [`clkstop/`](socionext-lcd/main/clkstop/) (декодер CLKSTOP1..5 `0x04280078`, [`make_replay11.py`](socionext-lcd/main/clkstop/make_replay11.py), [`list_ports.ps1`](socionext-lcd/main/clkstop/list_ports.ps1)), [`emu-video/`](socionext-lcd/main/emu-video/) ([`test_emurec.sh`](socionext-lcd/main/emu-video/test_emurec.sh), [`stop_emurec.ps1`](socionext-lcd/main/emu-video/stop_emurec.ps1)), [`lcd/`](socionext-lcd/main/lcd/) ([`make_lcd_tests.py`](socionext-lcd/main/lcd/make_lcd_tests.py), [`make_replay14.py`](socionext-lcd/main/lcd/make_replay14.py)), [`spi8/`](socionext-lcd/main/spi8/) ([`find_spi_users.py`](socionext-lcd/main/spi8/find_spi_users.py)), правки отчётных документов серии ([`patch_doc47_v2.py`](socionext-lcd/main/patch_doc47_v2.py)…[`patch_doc48_v3.py`](socionext-lcd/main/patch_doc48_v3.py), [`patch_totals_v2.py`](socionext-lcd/main/patch_totals_v2.py) — документы 47/48 воркспейса, в репозиторий не входят) |
| [`perf-overclock/oc-clock/`](perf-overclock/oc-clock/) | 5 | Разгон клока: литералы `0x04264xxx` PLL в образе EG — [`disasm_pll.py`](perf-overclock/oc-clock/disasm_pll.py), [`disasm_sites.py`](perf-overclock/oc-clock/disasm_sites.py), [`deep_sites.py`](perf-overclock/oc-clock/deep_sites.py), [`scan_movt.py`](perf-overclock/oc-clock/scan_movt.py), контрольная сверка [`oc_check_coord.py`](perf-overclock/oc-clock/oc_check_coord.py) |
| [`perf-overclock/ui-perf/candidates/`](perf-overclock/ui-perf/candidates/) | 6 | Кандидаты правок Go-файлов интерфейса по прогонам 91–94: [`lcd_linux.go`](../../lcd_linux.go), [`lcd_pixels.go`](../../lcd_pixels.go), [`journal_linux.go`](../../journal_linux.go), [`xdesktop_linux.go`](../../xdesktop_linux.go) + тесты ([`xdesktop_linux_test.go`](../../xdesktop_linux_test.go), [`lcd_pokedelay_test.go`](perf-overclock/ui-perf/candidates/lcd_pokedelay_test.go)) |
| [`perf-overclock/coord-pgdump/`](perf-overclock/coord-pgdump/) | 1 | [`extract_pgdump.py`](perf-overclock/coord-pgdump/extract_pgdump.py) — извлечение страничного дампа ядра (`z50_st…`) |

## Как запускать

- Зависимости (колонка импортов в `FILES.tsv`): `capstone` (15 скриптов), `numpy` (2),
  `PIL`/Pillow (1), `av`/PyAV (2), `keystone` (2), `unicorn` (1). Модули исследовательского
  воркспейса, в репозиторий не входящие: `build_nka`, `test_apps_s140`.
- **Жёсткие пути рабочей станции:** 27 из 64 файлов (пометка USERPATH в `FILES.tsv`) содержат
  зашитые пути исследовательской машины — перед запуском отредактируйте пути вверху скрипта:
  23 в [`socionext-lcd/`](socionext-lcd/) и 4 в [`perf-overclock/`](perf-overclock/).
- 5 скриптов упоминают файл образа прошивки или модуль (FWREF = 5 в `FILES.tsv`); сами образы в
  дерево не входят — готовые комплекты публикуются в GitHub Release.

## Статус

Исторические исследовательские скрипты: сохранены как запись того, как был получен каждый
результат серии 2026-11-24 (ЖК) и серии 2026-12-04 (производительность/разгон). Каталог не
сопровождается. Отчётные документы экспериментов (документы 47/48 воркспейса) в репозиторий не
входят; состояние ЖК и загрузки — в [docs/status.ru.md](../../docs/status.ru.md) и
[docs/roadmap.ru.md](../../docs/roadmap.ru.md).

## Лицензия и права

Большинство собственных скриптов и исходников каталога заголовков лицензий не несут; исключения
сохраняют свои заголовки: [`socionext-lcd/a2-emulator/src/encmodel.h`](socionext-lcd/a2-emulator/src/encmodel.h) и `encmodel_test.c` —
`GPL-2.0-or-later`, [`socionext-lcd/a4-linuxapp/src/linuxapp.c`](socionext-lcd/a4-linuxapp/src/linuxapp.c) — `GPL-3.0-or-later`,
[`socionext-lcd/a5-lcd-controller/src/nikon-z50-fb.c`](socionext-lcd/a5-lcd-controller/src/nikon-z50-fb.c) — `GPL-2.0`. Остальные файлы покрыты лицензией
репозитория — GNU GPL v3.0 или новее (файл [LICENSE](../../LICENSE) в корне репозитория).

## Первоисточники

workspace: [`линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102) — эксперименты Socionext LCD (2026-11-24) и исследования производительности/разгона (2026-12-04)
