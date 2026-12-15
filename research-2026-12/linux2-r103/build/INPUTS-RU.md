# Входы сборки linux2: пути и sha256

**Дата:** 2026-12-06. Агент L-T. Сборщик: [`Z:\proshivka\linux2\build\build_linux2.py`](build_linux2.py).
Все входы читаются по путям (по умолчанию из [`Z:\proshivka\линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102)) и НЕ копируются и не
изменяются в исходном дереве; каждый вход записывается с размером и sha256 в ключ `inputs`
manifest'а собранного комплекта.

## Источники (сборятся заново)

| Что | Путь по умолчанию |
|---|---|
| Дерево исходников (`--src`) | [`Z:\proshivka\linux2\base`](../base/) (Go-исходники, `desktop\`, `sapp\`, `kernel\` конфиги/патчи, `firmware\brcm`) |
| Go init | собирается `go build -trimpath -ldflags="-s -w"` (GOOS=linux GOARCH=arm GOARM=7,softfloat) из копии дерева в локальном scratch |
| lcd_sequence.txt | генерируется `make_lcd_sequence.generate()` из `линукс\usbtrace\runs\lcd-probe-20261123\{replay-10-noise-start,tg-a-island3,tg-b-write}.txt` |

## Неизменяемые входы (проверены сверкой с r102)

| Вход | Путь | sha256 |
|---|---|---|
| Ядро zImage (для QEMU-стенда) | `линукс\out\linux-r102\release\zImage` (3 275 888 Б); локальная копия `C:\tmp\z50-linux2-work\LT\inputs\zImage-r102` | `15621d6bc5407a719f0b83b69468837a97f1d7ae869eaa232f30c09f6b8efc0b` |
| Ядро Image (карточный ZIMAGE, прямой вход на камере; для QEMU НЕ годится) | `линукс\out\linux-r102\ZIMAGE` (6 618 036 Б) | `3a66bcbb72b408c61150dd9f1f840ed26bbb6faa3fed0fad0013b86171237fd4` |
| Ядро Image (= карточный ZIMAGE) | `линукс\out\linux-r102\ZIMAGE` | `3a66bcbb72b408c61150dd9f1f840ed26bbb6faa3fed0fad0013b86171237fd4` |
| System.map | `линукс\out\linux-r102\release\System.map` | `4e6fe7dab8c5aa417bd1c1d69ea2bc3c18477d8f06877310ba0c2db60ffe79f4` |
| kernel.config | [`линукс\out\linux-r102\release\kernel.config`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/out/linux-r102/release/kernel.config) | `fd41a242b750513b0a6630e3a26777a3135404fa8ac2b977a53d1d6ddcd3a481` |
| Базовый рабочий стол DESK93.SFS | `линукс\out\linux-r102\DESK93.SFS` (215404544 Б) | `84b57676d3575027e2ba3a18fcbf232053308df5596a7e60c765ef37fa486a50` |
| Медиа-слой (5 частей = один SquashFS) | `линукс\out\linux-r102\M22A9C5A.000`–`.004` (конкатенация; 83763200 Б) | `22a9c5acdf5781ad63e87c64ee2962f81ec4572e35344f155387dfc5fa622b72` (= `media.sha256` внутри INITRD.GZ; имена частей выводятся из префикса sha256) |
| YouTube-библиотека YT101.ZIP | `линукс\out\linux-r102\YT101.ZIP` (9268563 Б) | `7b19e9d09de7718dc9d169b81f440f30d6022001258339a7b0a8c8821f629ec2` |
| bluetoothd (Debian bookworm armel) | извлечён из `линукс\out\linux-r102\INITRD.GZ` (`etc/z50-desktop/bluetoothd`) → рабочая копия `C:\tmp\z50-linux2-work\LT\inputs\bluetoothd` (1267156 Б) | `d6c4e360f7b095d5eb1dc4737a3a80ea2221b477cda732533dc9e0a5ecd99aa7` (сверяется сборщиком) |
| Отчёт Wi-Fi WLANID.BIN | `линукс\out\camera-runs\stock-touch-radio-20261128-132307\WLANID.BIN` | `1538db09ab379fdaed9ab4c9d302f33f66d676b8b8a158559419d47ad089039f` |
| Wi-Fi утилиты (soft-float armel) | `линукс\buildenv\r89-wifi-tools.tar` | `6dd1a6d0f0552b92f69c3f206b576e9769c1e1525b5913e96b0c85389fb3e692` (совпадает с `armel_wifi_tools_sha256` в release-manifest r102) |
| Прошивка BCM4345C0.hcd | `linux2\base\firmware\brcm\BCM4345C0.hcd` | см. manifest комплекта |
| Сетевой дамп eg.bin | `линукс\buildenv\work\eg.bin` | см. manifest комплекта |
| Шаблон загрузчика (bundle) | [`линукс\out\release-sapp2-r48\`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/release-sapp2-r48) (board.dts/manifest/kernel.config) | каталог |
| prepare-card.ps1 (шаблон) | [`линукс\out\linux-r48\prepare-card.ps1`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/out/linux-r48/prepare-card.ps1) | файл |
| Go SDK | `линукс\buildenv\z50-go-sdk\` (go/src отсутствует → распаковывается `go.zip`, sha256 `b751a1136cb9d8a2e7ebb22c538c4f02c09b98138c7c8bfb78a54a4566c013b1`) | файл |
| dtc | `линукс\buildenv\temp-tools\z50-dtc-181\mingw64\bin\dtc.exe` | файл |
| fwpatch-ассемблерные помощники | [`Z:\proshivka\mv10\apps\fwpatch\`](https://github.com/n510z/z50-firmware-re/tree/main/mv10-workspace/apps/fwpatch) (`build_sapp_filelog`, `sapp_pio_log`) — путь, который `sapp\build_sapp_linux.py` вычисляет как `HERE.parents[1]` | каталог |

## Настройки-слоя в r102 НЕТ

`etc/z50-desktop/apps.sfs` внутри INITRD.GZ r102 отсутствует: r102 собран без `--settings-image`,
«Настройки» (xfce4-settings-manager) лежат в базовом DESK93.SFS. Сборщик принимает `--settings-image`
на будущее, но по умолчанию ничего не добавляет.

## Замечание про QEMU

Для стенда (`tests\ui_bench.py`) метаданные меди-слоя (`media.sha256/media.bytes/media.blocks`)
по умолчанию вырезаются из локальной копии INITRD.GZ: в QEMU нет SD-карты с частями `M22A9C5A.*`,
и без вырезания Go-init падает на `assembleDesktop` (`stage=desktop.failed`).
