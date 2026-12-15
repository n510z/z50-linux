# tools/usb-code43-research — серия исследований USB «code 43»

[English version](README.md)

Серия исследований от 2026-11-21 и 2026-11-23 по проблеме «code 43» (USB-устройство не опознано
хостом) в USB-стеке Z50 на базе DWC3: карта клоков и ресетов, реверс кода DWC3 в прошивке EG,
сканы межсоединений (GPV/NIC-400) и сравнительное исследование на дампах камеры Sony ZV-E10.
Результаты серии легли в исследования загрузки r40–r48
([tools/sapp-sessions/](../sapp-sessions/README.ru.md)) и в USB-трассировщики
[usbtrace/](../../usbtrace/README.ru.md); смежный реверс USB-стека штатной прошивки — в
репозитории [z50-firmware-re](https://github.com/n510z/z50-firmware-re/blob/main/README.ru.md).

## Состав

58 файлов; полный список с размерами, датами и первым комментарием — [FILES.tsv](FILES.tsv).

| Каталог | Файлов | Что это |
|---|---|---|
| [`fix-2026-11-21/clkmap/`](fix-2026-11-21/clkmap/) | 5 | Карта клоков/ресетов: [`dis.py`](fix-2026-11-21/clkmap/dis.py), [`lit_scan.py`](fix-2026-11-21/clkmap/lit_scan.py), [`scan_callers.py`](fix-2026-11-21/clkmap/scan_callers.py), [`scan_callers2.py`](fix-2026-11-21/clkmap/scan_callers2.py), [`scan_clkrst.py`](fix-2026-11-21/clkmap/scan_clkrst.py) |
| [`fix-2026-11-21/dwc3/`](fix-2026-11-21/dwc3/) | 5 | Разбор дампов DWC3: [`binmap.py`](fix-2026-11-21/dwc3/binmap.py), [`parse_dumps.py`](fix-2026-11-21/dwc3/parse_dumps.py), [`scan_dumps.py`](fix-2026-11-21/dwc3/scan_dumps.py), [`scan_live.py`](fix-2026-11-21/dwc3/scan_live.py), [`sysregs.py`](fix-2026-11-21/dwc3/sysregs.py) |
| [`fix-2026-11-21/eg-re/`](fix-2026-11-21/eg-re/) | 7 | Реверс прошивки EG вокруг USB: [`bl_scan.py`](fix-2026-11-21/eg-re/bl_scan.py), [`egdis2.py`](fix-2026-11-21/eg-re/egdis2.py), [`lean_sweep.py`](fix-2026-11-21/eg-re/lean_sweep.py), [`resolve_arm.py`](fix-2026-11-21/eg-re/resolve_arm.py), `sweep_literals.py`, [`sweep_v2.py`](fix-2026-11-21/eg-re/sweep_v2.py), [`trace_refs.py`](fix-2026-11-21/eg-re/trace_refs.py) |
| [`fix-2026-11-21/input-power/`](fix-2026-11-21/input-power/) | 2 | [`unpack_initramfs.py`](fix-2026-11-21/input-power/unpack_initramfs.py), [`check_abi.py`](fix-2026-11-21/input-power/check_abi.py) — питание/вход и разбор initramfs |
| [`fix-2026-11-21/lcd/`](fix-2026-11-21/lcd/) | 1 | [`parse_lcd_dump.py`](fix-2026-11-21/lcd/parse_lcd_dump.py) — разбор дампа LCD |
| [`fix-2026-11-21/links/`](fix-2026-11-21/links/) | 4 | Поиск внешних источников: [`drill_linuxbsp.py`](fix-2026-11-21/links/drill_linuxbsp.py), [`search_github.py`](fix-2026-11-21/links/search_github.py), [`triage_group_a.py`](fix-2026-11-21/links/triage_group_a.py), [`triage_m10v_mono_tree.py`](fix-2026-11-21/links/triage_m10v_mono_tree.py) |
| [`fix-2026-11-21/round2/interconnect/`](fix-2026-11-21/round2/interconnect/) | 6 | Шина/межсоединения: GPV-сканы ([`scan_eg_gpv.py`](fix-2026-11-21/round2/interconnect/scan_eg_gpv.py), [`dis_gpv.py`](fix-2026-11-21/round2/interconnect/dis_gpv.py)), литералы `0x1B110000` ([`refs_1b11.py`](fix-2026-11-21/round2/interconnect/refs_1b11.py)), декодер CLKSTOP ([`decode_clkstop.py`](fix-2026-11-21/round2/interconnect/decode_clkstop.py)), [`pool_dump.py`](fix-2026-11-21/round2/interconnect/pool_dump.py), [`scan_stock_dumps.py`](fix-2026-11-21/round2/interconnect/scan_stock_dumps.py) |
| [`fix-2026-11-21/round2/planb/`](fix-2026-11-21/round2/planb/) | 8 | «План Б»: как литералы MMIO DWC3 выглядят в EG — [`calib_eg.py`](fix-2026-11-21/round2/planb/calib_eg.py), [`scan_eg_mmio.py`](fix-2026-11-21/round2/planb/scan_eg_mmio.py), [`scan_eg_movw.py`](fix-2026-11-21/round2/planb/scan_eg_movw.py), [`xref_usb30.py`](fix-2026-11-21/round2/planb/xref_usb30.py), [`find_loaders.py`](fix-2026-11-21/round2/planb/find_loaders.py), [`eg_strings.py`](fix-2026-11-21/round2/planb/eg_strings.py), [`disas.py`](fix-2026-11-21/round2/planb/disas.py); [`dbgfs_main.c`](fix-2026-11-21/round2/planb/dbgfs_main.c) — копия `debugfs.c` драйвера DWC3 из ядра для сравнения |
| [`fix-2026-11-21/round2/trace/`](fix-2026-11-21/round2/trace/) | 10 | Свипы литералов и xref: `sweep_literals.py`, [`xref_literal.py`](fix-2026-11-21/round2/trace/xref_literal.py), [`xrefs2.py`](fix-2026-11-21/round2/trace/xrefs2.py), [`arm926_sweep.py`](fix-2026-11-21/round2/trace/arm926_sweep.py), [`disasm.py`](fix-2026-11-21/round2/trace/disasm.py), [`domtable.py`](fix-2026-11-21/round2/trace/domtable.py), [`domtable2.py`](fix-2026-11-21/round2/trace/domtable2.py), [`dump0426.py`](fix-2026-11-21/round2/trace/dump0426.py), [`dump0426b.py`](fix-2026-11-21/round2/trace/dump0426b.py), [`emu_53074.py`](fix-2026-11-21/round2/trace/emu_53074.py) |
| [`zve10-2026-11-23/mxic/`](zve10-2026-11-23/mxic/) | 1 | [`sweep_mxic.py`](zve10-2026-11-23/mxic/sweep_mxic.py) — свип MXIC/GPV по базам EG и HWBOOT |
| [`zve10-2026-11-23/nic400/`](zve10-2026-11-23/nic400/) | 9 | Сканы NIC-400 по полному образу: [`blscan.py`](zve10-2026-11-23/nic400/blscan.py), [`callees.py`](zve10-2026-11-23/nic400/callees.py), [`coderef.py`](zve10-2026-11-23/nic400/coderef.py), [`devmap.py`](zve10-2026-11-23/nic400/devmap.py) (регистрация устройств через `0x101bbfb4`), [`emu_nic.py`](zve10-2026-11-23/nic400/emu_nic.py) (эмуляция FUN_103314b4 «NIC-400 apply» в Unicorn с записью MMIO), [`pin_callers.py`](zve10-2026-11-23/nic400/pin_callers.py), [`ptrscan.py`](zve10-2026-11-23/nic400/ptrscan.py), [`ramscan.py`](zve10-2026-11-23/nic400/ramscan.py), [`sweep28.py`](zve10-2026-11-23/nic400/sweep28.py) |

## Как запускать

- Зависимости (колонка импортов в `FILES.tsv`): `capstone` (19 скриптов), `unicorn` (2). Внешних
  зависимостей воркспейса, кроме этих pip-пакетов, у каталога нет.
- **Жёсткие пути рабочей станции:** 43 из 58 файлов (пометка USERPATH в `FILES.tsv`) содержат
  зашитые пути исследовательской машины и имена локальных дампов — перед запуском отредактируйте
  пути вверху скрипта. Практически весь [`zve10-2026-11-23/`](zve10-2026-11-23/) (10 из 10) и большая часть
  [`fix-2026-11-21/`](fix-2026-11-21/) (33 из 48) — с путями.
- 9 скриптов упоминают файл образа прошивки (FWREF = 9, все в [`zve10-2026-11-23/`](zve10-2026-11-23/) — образы
  ZV-E10); сами образы в дерево не входят.

## Статус

Исторические исследовательские скрипты: сохранены как запись того, как локализовывалась проблема
USB «code 43» и какие ветки проверки проверялись (включая «план Б» и сравнение с ZV-E10).
Каталог не сопровождается. Продолжение темы — трассировщики
[usbtrace/](../../usbtrace/README.ru.md) и прогоны r40–r48 в
[tools/sapp-sessions/](../sapp-sessions/README.ru.md).

## Лицензия и права

Большинство собственных скриптов каталога заголовков лицензий не несут; исключения сохраняют
свои заголовки: шесть скриптов [`fix-2026-11-21/`](fix-2026-11-21/) ([`clkmap/dis.py`](fix-2026-11-21/clkmap/dis.py), [`clkmap/lit_scan.py`](fix-2026-11-21/clkmap/lit_scan.py),
[`clkmap/scan_callers.py`](fix-2026-11-21/clkmap/scan_callers.py), [`clkmap/scan_callers2.py`](fix-2026-11-21/clkmap/scan_callers2.py), [`dwc3/scan_dumps.py`](fix-2026-11-21/dwc3/scan_dumps.py), [`dwc3/sysregs.py`](fix-2026-11-21/dwc3/sysregs.py)) —
`GPL-3.0-or-later`, и [`fix-2026-11-21/round2/planb/dbgfs_main.c`](fix-2026-11-21/round2/planb/dbgfs_main.c) — копия файла драйвера DWC3
ядра Linux, сохраняет лицензию ядра (GPL-2.0). Остальные файлы покрыты лицензией репозитория —
GNU GPL v3.0 или новее (файл [LICENSE](../../LICENSE) в корне репозитория).

## Первоисточники

workspace: [`линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102) — исследования USB «code 43» (fix-2026-11-21, zve10-2026-11-23), 2026-11-21 — 2026-11-23
