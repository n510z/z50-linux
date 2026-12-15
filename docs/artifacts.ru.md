# Артефакты `out/`: происхождение и регенерация

[English version](artifacts.md)

Каталог `out/` в исследовательском воркспейсе — рабочая свалка ~100 комплектов
и трасс; в репозиторий взята только кураторская выборка. Ниже — что именно,
откуда и как перегенерировать.

## Включено в репозиторий

| Путь | Происхождение | Как перегенерировать |
|---|---|---|
| [`out/desktop.png`](../out/desktop.png) | снимок GUI стенда QEMU | запуск стенда ([`run-qemu.ps1`](../run-qemu.ps1)) |
| [`out/menu-yyuv.png`](../out/menu-yyuv.png) (48 КБ) | эталонный кадр ЖК с камеры (LCDREF, 27.11) | [`nka/build_lcdref.py`](../nka/build_lcdref.py) + чтение карты |
| `out/logs/lcd-*.log`, `lcd-*.txt` | диагностика ЖК r49 (байтовый порядок, нейтральные кадры, адреса видео-слоёв) + живой реплей | комплект с `lcd`/`lcd diag` командами USB-консоли |
| [`out/camera-runs/run43-Z50REPORT.TXT`](../out/camera-runs/run43-Z50REPORT.TXT) + [`run43-KERNLOG.TXT`](../out/camera-runs/run43-KERNLOG.TXT) | последний полный отчёт загрузки с метками (23.11) | камерный прогон комплекта + `sapp/read_z50_card.py E:\` |
| [`out/camera-runs/r75-boot.log`](../out/camera-runs/r75-boot.log), [`r75-kernel.log`](../out/camera-runs/r75-kernel.log) | первый поток с ЖК-сканаутом, 2 ГиБ, selftest (29.11) | там же |
| `out/camera-runs/r92-wifi-internet.txt` | DNS+HTTP через wlan0 на камере (04.12) | там же |
| `out/camera-runs/r100-hardware-*.txt` | интернет, локальное видео, YouTube-транскрипт на камере (05.12) | там же |
| [`out/camera-runs/r102-usb-install.txt`](../out/camera-runs/r102-usb-install.txt), [`r102-nv16-camera.txt`](../out/camera-runs/r102-nv16-camera.txt) | установка комплекта по USB; NV16-скан на камере | там же |
| [`out/camera-runs/verified-lower-map-lcd.txt`](../out/camera-runs/verified-lower-map-lcd.txt), [`verified-lower-black-panel.txt`](../out/camera-runs/verified-lower-black-panel.txt) | верификация нижних банков регистров LCD/панели (27.11) | пробы через USB-консоль |
| `out/camera-runs/h264-*`, `first-*`, `sequence8-*`, `save8-*`, `drain8-*`, [`gevg-baseline-60908bd3.txt`](../out/camera-runs/gevg-baseline-60908bd3.txt) | журналы декодера H.264 на камере (06.12 — 07.12): резервирование DMA, питание и PD1, цикл ядра, первый кадр, серия восьми кадров, счётчики планировщика; разбор — [h264-decoder-on-camera](h264-decoder-on-camera.ru.md) | камерный прогон комплектов [`out/h264-kits/`](../out/h264-kits/) (`test_h264_power_usb.py`) |
| [`out/camera-runs/sd-ui-baseline-20261207-024150.txt`](../out/camera-runs/sd-ui-baseline-20261207-024150.txt), [`boot-ui-sd-ed3da380-1796600576808737400.txt`](../out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt) | камера 2026-12-07 02:41: рабочий стол с карты на ядре с драйвером декодера, прямое чтение карты; второй журнал — метки этапа рабочего стола прежнего init r102 (та же загрузка, что у теста восьми кадров); разбор — [sd-card-speed](sd-card-speed.ru.md) | тот же прогон (USB-консоль) |
| [`out/camera-runs/h264-clock-baseline.txt`](../out/camera-runs/h264-clock-baseline.txt), [`h264-boot-reservation-kmsg.txt`](../out/camera-runs/h264-boot-reservation-kmsg.txt) | базлайн слов тактов до включения декодера; kmsg-дамп резервирования пуст — его не сняли. Примечание к публикации: листинг корня карты (456 строк имён файлов), изначально попавший в clock-baseline, изъят до публикации — журнал короче оригинала | там же |
| [`out/h264-kits/`](../out/h264-kits/) | девять этапов тестового драйвера декодера (`-memory-probe`, `-platform-probe`, `-pd1`, `-core`, `-first-frame`, `-first-picture`, `-sequence8`, `-save8`, `-drain8`): только текстовые метаданные — `board.dts`, `manifest.json`, `usb-install.json`, `qemu-pool-test.log` (где есть) | [`tools/kernel/build_h264_memory_probe.py`](../tools/kernel/build_h264_memory_probe.py) (ядро этапа) |
| [`out/kit-r102/`](../out/kit-r102/) | кураторская копия **текстовых метаданных** комплекта `linux-r102-early-desktop` (05.12): манифесты, `prepare-card.ps1`, `release/{kernel.config, board.dts, manifest.json}`. Двоичные файлы комплекта (ZIMAGE, Z50.DTB, INITRD.GZ и т.д.) в git-дерево не входят — они публикуются в GitHub Release: [release/README.ru.md](../release/README.ru.md) | [`build-kernel.sh`](../build-kernel.sh) + `build_lcd_release.py --ddr2g --kernel-dir …` (полный комплект добавляет INITRD.GZ, DESK93.SFS, YT101.ZIP, M22A9C5A.* и SAPP.BIN/LNXSTG.BIN из `z50-sapp`) |
| [`out/kit-r103-ui/`](../out/kit-r103-ui/) | текстовые метаданные комплекта `linux-r103-ui` (kit-7, 2026-12-07 02:37): `manifest.json`, `prepare-card.ps1`, [`release/`](../release/) (kernel.config, board.dts, manifest.json, measurements.json, патчи); в двух манифестах пути профиля заменены на `%USERPROFILE%`; бинарников в дереве нет; разбор — [ui-kit-r103](ui-kit-r103.ru.md) | `build_linux2.py --kit-name linux-r103-ui` |
| [`out/ui-bench/`](../out/ui-bench/) (`r102-1`, `r102-2`, `r103-1`, `r103-2`, `card-1`) | прогоны стенда QEMU серии 2 (r103 — сборка kit-5): `result.json`, `serial.log` и сводка `series2-summary.txt`; снимки экрана в `r103-1` и `2-settings-open.png` в `r102-1`; числа эмулятора (TCG), не камеры; разбор — [ui-kit-r103](ui-kit-r103.ru.md) | стенд [`tools/ui-bench/`](../tools/ui-bench/) (`ui_bench.py`) |
| `out/h264-stock-trace/*.NKA` | NKA-трассировщик кодека (SNAKE.NKA = сборка [`nka/h264_trace.c`](../nka/h264_trace.c), prior-card-app.NKA = карточное приложение стока) | [`nka/build.py`](../nka/build.py) |
| `out/h264-stock-trace/stock-run07/{HC06TEST.JSON, report.json}`, [`stock-run10/report.json`](../out/h264-stock-trace/stock-run10/report.json) | отчёты трассировок воспроизведения стока HC06/HC09: run10 — 187 замеров за 24,54 с, настройки декодера стока (13 банков, две рабочие области, таблица-патч); эталон проб — [`HC06TEST.JSON`](../out/h264-stock-trace/stock-run07/HC06TEST.JSON); разбор — [h264-decoder-on-camera](h264-decoder-on-camera.ru.md) | [`nka/h264_trace.c`](../nka/h264_trace.c) на штатной прошивке |

## Намеренно НЕ включено (объём/дубли)

- `out/zImage`, `out/initramfs.cpio.gz` — продукты сборки стенда QEMU и ранних
  комплектов; перегенерируются (`pack.py`, `pack_qemu.py`) и в дерево не входят;
- `out/linux-r1…r102/` — все промежуточные комплекты (только r102 взята как
  пример и как «последний образ»);
- `out/initramfs.prev.cpio.gz`, `initramfs.r7/r13.cpio.gz`, `z50-gui*`,
  `zImage.prev` — прошлые сборки;
- `out/stock-*-trace*` (~25 каталогов) — трассы стока BT/Wi-Fi/питания/тач:
  большие бинарные дампы; методы съёма — `nka/`, декодеры — в корне репозитория
  (`btup_decode.py` и т.п.);
- `out/USB-R40-RESEARCH.zip` (5.7 МБ), `out/debug-s70l/`, `out/input-capture-r1/`,
  `out/lcdref/` (кроме фото), `out/sd-ddr-probe-v1/`, `out/release-sapp2-*` —
  смежные исследования соседних репозиториев;
- `out/builds/<hash>/` — старые initramfs-сборки;
- `DESK93.SFS`, `INITRD.GZ` r9x, `M22A9C5A.*`, `YT101.ZIP` из комплекта r102 —
  320 МБ, перегенерируются `desktop/`-скриптами и `build_lcd_release.py`;
  готовый комплект публикуется в GitHub Release
  ([release/README.ru.md](../release/README.ru.md)).
- двоичные файлы комплекта r103-ui (`INITRD.GZ`, `MEDIA93.SFS`, `ZIMAGE`, …) — собраны,
  но в дерево не входят и релизом пока не публиковались
  ([release/README.ru.md](../release/README.ru.md)).

## `usbtrace/` (3 поколения USB-трассировщиков)

Кураторская выборка: README всех трёх поколений (RU), текущие состояния
USBTRACE3/4, сборщики и читалки 4-го поколения. Это инструменты реверса
**штатного** USB-стека (стендовые пробы + камерные прогоны); результаты
(понимание DWC3-гаджета, фиксы r40–r48) вошли в ядро и `debugshell_linux.go`.
Полные дампы — в воркспейсе (`usbtrace/camera-runs`, `usbtrace/runs`).

## Происхождение прочего

- `BCM4345C0.hcd` (патч-реестр Bluetooth-чипа) — извлекается `extract_bt_patch.py`
  из штатного образа; в дерево не входит, лицензионный статус неясен —
  [firmware/README.ru.md](../firmware/README.ru.md).
- `font.bin` и `lcd_reference.bin` (182 КБ / 1 МБ) — эталонный кадр ЖК и шрифт
  панели, снятые NKA-приложением `nka/lcdref.c` со штатной прошивки; в
  репозиторий не включены (крупные бинарные дампы), хотя Go-код встраивает их
  через `//go:embed` (`ui.go`, `lcd_diagnostic_linux.go`) — без них `go build`
  не проходит (см. «Быстрый старт» в README). Живой эталон — `out/menu-yyuv.png`.
- `lcd_rgb565_live.txt`, `lcd_sequence.txt`, `z30-arm-cluster.txt` — рабочие
  заметки/продукты генератора, включены как часть дерева сборки.

## Первоисточники

workspace: [`линукс/out`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out) — исходный каталог артефактов (~100 комплектов `linux-r1…r102`, трассы стока, USB-исследования); кураторская выборка скопирована в `out/` репозитория (2026-11-20 — 2026-12-07)
workspace: [`линукс/out`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out) — декодерные комплекты h264-linux-*, трасса штатного воспроизведения, журналы камеры 2026-12-06 — 2026-12-07
tmp: C:\tmp\z50-linux2-work\LC — комплект linux-r103-ui (сборка kit-7) и прогоны стенда QEMU серии 2 (2026-12-07)
