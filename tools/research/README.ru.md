# tools/research — серии исследований ЖК-тракта и производительности

[English version](README.md)

Две исследовательские серии. `socionext-lcd/` — серия исследований от 2026-11-24 по ЖК-тракту и
загрузке Linux на SoC Socionext Milbeaut M10V: пять экспериментов (a2–a5) и общие утилиты `main/`.
Их итоги — в состоянии ЖК и загрузки ([docs/status.ru.md](../../docs/status.ru.md)) и в описании
цепи загрузки ([docs/boot-on-camera.ru.md](../../docs/boot-on-camera.ru.md)). `perf-overclock/` —
серия от 2026-12-04: статический разбор регистров PLL разгона (`0x04264xxx`) в образе EG,
кандидаты правок Go-файлов интерфейса по камерным прогонам 91–94 и извлечение страничного дампа
ядра; итоги — в репозитории [z50-cpu-perf](https://github.com/n510z/z50-cpu-perf/blob/main/README.ru.md).

## Состав

64 файла; группы — по подкаталогам, полный список с размерами, датами и первым комментарием —
в [FILES.tsv](FILES.tsv).

| Каталог | Файлов | Что это |
|---|---|---|
| `socionext-lcd/a2-emulator/src/` | 4 | Модель кодировщика/сцены для эмуляции LCD: `encmodel.h` + `encmodel_test.c`, `mp4build.py`, `find_calls.py`; `emu_watch.py` и `mkscene.py` здесь не дублируются — байт-в-байт копии живут в соседнем репозитории [z50-open-gate](https://github.com/n510z/z50-open-gate/blob/main/README.ru.md), [tools/round2/b4q-og-qemu/src/](https://github.com/n510z/z50-open-gate/tree/main/tools/round2/b4q-og-qemu/src) |
| `socionext-lcd/a2b-opengate/src/` | 13 | Правки прошивки EG для исследования open gate (см. [z50-open-gate](https://github.com/n510z/z50-open-gate/blob/main/README.ru.md)): `apply_final_edits.py`…`apply_final_edits5.py`, поиск таблиц (`atlas_lookup.py`, `find_mapping.py`), дизассемблер и xref (`disasm.py`, `find_callers.py`, `xrefs_range.py`, `dump_u16.py`, `dump_u32.py`), `ctx.py`; `apply_final_edits6.py`, `contract_tall.py`, `find_videotables.py`, `test_selector_unicorn.py` живут только в [z50-open-gate](https://github.com/n510z/z50-open-gate/blob/main/README.ru.md), [tools/round2/b4a-og-unicorn/src/](https://github.com/n510z/z50-open-gate/tree/main/tools/round2/b4a-og-unicorn/src) |
| `socionext-lcd/a3-lcd-power/` | 8 | Питание и выводы LCD: таблица выводов EG (`pintable.py`, `pintab.py` — из журналов lcd-probe-20261123), помощник EX MCU (`extool.py`), сканы MMIO и ветвлений (`mmioscan.py`, `bref.py`), `relib.py`, `dumpd.py`, `summ_logs.py` |
| `socionext-lcd/a4-linuxapp/src/` | 7 | NKA-приложение LINUXAPP — загрузка Linux из работающей штатной прошивки (см. [z50-apps-menu](https://github.com/n510z/z50-apps-menu/blob/main/README.ru.md)): `linuxapp.c`, `build_linuxapp.py`, `test_linuxapp.py`, сканы GIC и таблиц страниц (`gic_scan.py`, `l1table_probe.py`), `disasm_probe.py`, `park_stub.py` |
| `socionext-lcd/a5-lcd-controller/src/` | 6 | Контроллер LCD: каркас fbdev-драйвера `nikon-z50-fb.c`, карта вызовов прошивки (`fw_callgraph.py`), аргументы гейта CLKSTOP (`clkstop_args.py`), `movwt.py`, `replay_diff.py`, `test_fb_sequence.py` |
| `socionext-lcd/main/` | 14 | Общие утилиты серии: `clkstop/` (декодер CLKSTOP1..5 `0x04280078`, `make_replay11.py`, `list_ports.ps1`), `emu-video/` (`test_emurec.sh`, `stop_emurec.ps1`), `lcd/` (`make_lcd_tests.py`, `make_replay14.py`), `spi8/` (`find_spi_users.py`), правки отчётных документов серии (`patch_doc47_v2.py`…`patch_doc48_v3.py`, `patch_totals_v2.py` — документы 47/48 воркспейса, в репозиторий не входят) |
| `perf-overclock/oc-clock/` | 5 | Разгон клока: литералы `0x04264xxx` PLL в образе EG — `disasm_pll.py`, `disasm_sites.py`, `deep_sites.py`, `scan_movt.py`, контрольная сверка `oc_check_coord.py` |
| `perf-overclock/ui-perf/candidates/` | 6 | Кандидаты правок Go-файлов интерфейса по прогонам 91–94: `lcd_linux.go`, `lcd_pixels.go`, `journal_linux.go`, `xdesktop_linux.go` + тесты (`xdesktop_linux_test.go`, `lcd_pokedelay_test.go`) |
| `perf-overclock/coord-pgdump/` | 1 | `extract_pgdump.py` — извлечение страничного дампа ядра (`z50_st…`) |

## Как запускать

- Зависимости (колонка импортов в `FILES.tsv`): `capstone` (15 скриптов), `numpy` (2),
  `PIL`/Pillow (1), `av`/PyAV (2), `keystone` (2), `unicorn` (1). Модули исследовательского
  воркспейса, в репозиторий не входящие: `build_nka`, `test_apps_s140`.
- **Жёсткие пути рабочей станции:** 27 из 64 файлов (пометка USERPATH в `FILES.tsv`) содержат
  зашитые пути исследовательской машины — перед запуском отредактируйте пути вверху скрипта:
  23 в `socionext-lcd/` и 4 в `perf-overclock/`.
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
сохраняют свои заголовки: `socionext-lcd/a2-emulator/src/encmodel.h` и `encmodel_test.c` —
`GPL-2.0-or-later`, `socionext-lcd/a4-linuxapp/src/linuxapp.c` — `GPL-3.0-or-later`,
`socionext-lcd/a5-lcd-controller/src/nikon-z50-fb.c` — `GPL-2.0`. Остальные файлы покрыты лицензией
репозитория — GNU GPL v3.0 или новее (файл [LICENSE](../../LICENSE) в корне репозитория).

## Первоисточники

workspace: Z:\proshivka\линукс — эксперименты Socionext LCD (2026-11-24) и исследования производительности/разгона (2026-12-04)
