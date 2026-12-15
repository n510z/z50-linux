# tools/sapp-sessions — сценарии сборки и прогонов Linux r5–r48 через SAPP

[English version](README.md)

Сценарии серии камерных прогонов Linux r5–r48 (2026-11-20 — 2026-11-29), в которых ядро
загружалось на камеру с SD-карты через SAPP-путь загрузочного ПЗУ: сборщики комплектов, патчеры
загрузчика LNXSTG, per-run регрессионные тесты питания и тактирования, run-скрипты и утилиты
чтения карты. Итоги каждого прогона — в журналах [`out/camera-runs/`](../../out/camera-runs/) этого репозитория и в
[docs/boot-on-camera.ru.md](../../docs/boot-on-camera.ru.md); цепь загрузки описана там же,
сборка комплекта — в [docs/build.ru.md](../../docs/build.ru.md). Серии r40–r48 (исследование
«stocknopd» — питания и клок-доменов DWC3 перед подъёмом USB) связаны с каталогом
[tools/usb-code43-research/](../usb-code43-research/README.ru.md), а последние комплекты
(r75+, SMP, ЖК, Wi-Fi) описаны в [docs/status.ru.md](../../docs/status.ru.md).

## Куда разошлись бывшие дубликаты

Раньше в каталоге лежали точные копии одних и тех же файлов в нескольких местах; при чистке
2026-12-06 каждый файл оставлен в одном экземпляре. Свободные копии `test_r30…r39*.py` в корне
каталога удалены — оригиналы живут в [`session-2026-11-22/`](session-2026-11-22/). [`work-share/`](work-share/) лишился 24 файлов,
байт-в-байт совпадавших с датированными session-папками или с [`tools/kernel/`](../kernel/): `apply.py`,
`build.sh`, `post.sh`, `rebuild.sh` (ныне [`tools/kernel/buildvm/`](../kernel/buildvm/) и
[`tools/kernel/apply_z50_stage_led.py`](../kernel/apply_z50_stage_led.py)), `r40.sh`…`r48.sh`, `test_r40_addr.c`, `test_r41_rampd6.c`,
`test_r42_cable.c`, `test_r43_rewrite.c`, `test_r44_matrix.c`, `test_usbclk4_buffer.c`,
`dwc3-z50-r43.py`, `dwc3-z50-r46.py`, `dwc3-z50-r48.py`, `usb-z50-r47.py`, `z50-stages.c` — все
они теперь в `session-2026-11-2x-rNN/`. Кроме того: `build_usbclk.py` остался только в
[`session-2026-11-22/`](session-2026-11-22/), `dwc3-z50-r43.py` — только в [`session-2026-11-23-r43/`](session-2026-11-23-r43/); отставшая копия
`test_r37_stockprobe.retired.py` удалена; `scan_clkrst.py` живёт в
[`tools/usb-code43-research/fix-2026-11-21/clkmap/`](../usb-code43-research/fix-2026-11-21/clkmap/); копия `linux-z50-stage.h` из [`work-k/`](work-k/)
удалена (оригинал — [`tools/kernel/src/include/linux/z50-stage.h`](../kernel/src/include/linux/z50-stage.h)). Полный состав каталога —
в [FILES.tsv](FILES.tsv).

## Состав

227 файлов; группы ниже — по подкаталогам, полный список — в [FILES.tsv](FILES.tsv).

| Группа | Файлов | Что это |
|---|---|---|
| корень | 14 | Общие прогонщики и тесты: [`run_kernel_unicorn.py`](run_kernel_unicorn.py) (реальные `zImage`+DTB+initramfs в Unicorn), [`test_sapp_linux.py`](test_sapp_linux.py), [`test_ddr_windows.py`](test_ddr_windows.py), per-run тесты [`test_r27_powerup.py`](test_r27_powerup.py), [`test_r28_domain.py`](test_r28_domain.py), [`test_r40_stocknopd.py`](test_r40_stocknopd.py)…[`test_r48_stocknopd.py`](test_r48_stocknopd.py) |
| [`session-2026-11-22/`](session-2026-11-22/) | 44 | Серия r27–r39: сборщики комплектов [`make_r27.py`](session-2026-11-22/make_r27.py)…[`make_r39.py`](session-2026-11-22/make_r39.py), патчеры [`patch_r27_loader.py`](session-2026-11-22/patch_r27_loader.py)…[`patch_r39.py`](session-2026-11-22/patch_r39.py), тесты [`test_r27_powerup.py`](test_r27_powerup.py)…[`test_r39_stocknopd.py`](session-2026-11-22/test_r39_stocknopd.py), USB-клок `usbclk.c` + [`build_usbclk.py`](session-2026-11-22/build_usbclk.py) |
| [`session-2026-11-22-r40/`](session-2026-11-22-r40/), `-r41/` | 5 + 5 | Прогоны r40, r41: `rNN.sh`, `edit_rNN.py`, `gen_test_rNN.py`, [`fix_bundle_dtb.py`](session-2026-11-22-r41/fix_bundle_dtb.py), C-тесты ([`test_r40_addr.c`](session-2026-11-22-r40/test_r40_addr.c), [`test_r41_rampd6.c`](session-2026-11-22-r41/test_r41_rampd6.c)), `usbclk.c`, [`test_usbclk4.py`](session-2026-11-22-r40/test_usbclk4.py) |
| [`session-2026-11-23-r42/`](session-2026-11-23-r42/)…`-r48/` | 5, 6, 4, 3, 5, 3, 3 | Прогоны r42–r48: `rNN.sh`, `edit_rNN.py`, `gen_test_rNN.py`, `fix_bundle_dtb_rNN.py`, тесты C-кода ([`test_r42_cable.c`](session-2026-11-23-r42/test_r42_cable.c), [`test_r43_rewrite.c`](session-2026-11-23-r43/test_r43_rewrite.c)), [`z50-stages.c`](../../z50-stages.c), `dwc3-z50-rNN.py`, [`usb-z50-r47.py`](session-2026-11-23-r47/usb-z50-r47.py) |
| [`work-k/`](work-k/) | 101 | Мастер-каталог правок ядра: [`edit_r5.py`](work-k/edit_r5.py)…`edit_r48.py`, сборщики [`apply.py`](work-k/apply.py), [`dt.py`](work-k/dt.py), [`bsl.py`](work-k/bsl.py), [`build_sapp_linux.py`](work-k/build_sapp_linux.py), эмуляция EG/загрузчика (`emu_eg*.py`, [`emu_loader.py`](work-k/emu_loader.py)), сборки комплектов [`kit9.sh`](work-k/kit9.sh)…[`kit26.sh`](work-k/kit26.sh), карточные утилиты ([`read_z50_card.py`](work-k/read_z50_card.py), [`prepare-card.ps1`](work-k/prepare-card.ps1), [`format-card-fat32.ps1`](work-k/format-card-fat32.ps1)), исходники Milbeaut ([`clk-milbeaut.c`](work-k/clk-milbeaut.c), [`timer-milbeaut.c`](work-k/timer-milbeaut.c), [`milbeaut-xdmac.c`](work-k/milbeaut-xdmac.c), [`platsmp.c`](work-k/platsmp.c)), копии [`z50-stages.c`](../../z50-stages.c), [`z50-stage.h`](work-k/z50-stage.h), [`debugshell_linux.go`](../../debugshell_linux.go), консоль [`z50_console.py`](work-k/z50_console.py) |
| [`work-share/`](work-share/) | 29 | Run-скрипты прогонов без своего session-каталога: [`r5.sh`](work-share/r5.sh)…[`r26.sh`](work-share/r26.sh), [`r29.sh`](work-share/r29.sh), [`r76.sh`](work-share/r76.sh); помощники [`dwc3-z50.py`](work-share/dwc3-z50.py), [`peek.sh`](work-share/peek.sh), [`release.py`](../../release.py), [`r29_mmio_test.c`](work-share/r29_mmio_test.c) |

## Как запускать

- Зависимости (колонка импортов в `FILES.tsv`): `unicorn` (27 скриптов), `capstone` (4),
  `serial` (pyserial, 1). Модули исследовательского воркспейса, в репозиторий не входящие:
  `build_sapp_linux` (37 импортов; сборщик из репозитория
  [z50-sapp](https://github.com/n510z/z50-sapp/blob/main/tools/README.ru.md)), `z50_service`, `klog_v2`, `sapp_pio_log`,
  `build_sapp_filelog`, `build_nka`, `z50_ptp`, `video_profiles_lab`, `build_z50`,
  `build_usb_debug_s69`, `test_apps_s140` и др.
- **Жёсткие пути рабочей станции:** 106 из 227 файлов (пометка USERPATH в `FILES.tsv`) содержат
  зашитые пути исследовательской машины — перед запуском отредактируйте пути вверху скрипта.
  Больше всего их в [`work-k/`](work-k/) (63) и [`session-2026-11-22/`](session-2026-11-22/) (31); [`work-share/`](work-share/) и
  [`session-2026-11-22-r40/`](session-2026-11-22-r40/) — чистые.
- 29 скриптов упоминают файл образа прошивки или модуль (FWREF = 29 в `FILES.tsv`); сами образы
  в дерево не входят — готовые комплекты публикуются в GitHub Release.

## Статус

Исторические исследовательские скрипты: сохранены как запись того, как собирался и проверялся
каждый прогон r5–r48 (включая неудавшиеся варианты r27–r39 по питанию/тактированию и
завершившиеся успехом r40–r48 «stocknopd»). Каталог не сопровождается; свежие комплекты r9x и
r102 собираются сценариями из корня репозитория ([docs/build.ru.md](../../docs/build.ru.md)).

## Лицензия и права

Часть собственных файлов каталога несёт SPDX-заголовок (`GPL-3.0-or-later` у [`work-k/z50_linux_dump.py`](work-k/z50_linux_dump.py),
[`work-k/z50_usb_dump2.py`](work-k/z50_usb_dump2.py), [`work-k/build_usb_debug_s70l.py`](work-k/build_usb_debug_s70l.py), [`session-2026-11-22/usbclk.c`](session-2026-11-22/usbclk.c),
[`session-2026-11-22-r40/usbclk.c`](session-2026-11-22-r40/usbclk.c); `GPL-2.0` у
файлов `z50-stages.c`, `z50-stage.h`, `asm-z50-stage.h` — см. первые строки файлов); остальные
собственные скрипты и исходники заголовков лицензий не несут; они покрыты лицензией репозитория —
GNU GPL v3.0 или новее (файл [LICENSE](../../LICENSE) в корне репозитория). Файлы Milbeaut
(`clk-milbeaut.c`, `platsmp.c` и др.) — фрагменты ядра Linux, они сохраняют GPL-2.0.

## Первоисточники

workspace: [`линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102) — сценарии сборки и прогонов комплектов r5–r48 (каталоги work-k, work-share и session-2026-11-*), 2026-11-20 — 2026-11-29
