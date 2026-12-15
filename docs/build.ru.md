# Сборка: ядро, initramfs, GUI, комплекты

[English version](build.md)

Здесь описан полный цикл сборки: ядро Linux для камеры, initramfs, Go-GUI,
Wi-Fi-тулзы, BlueZ-профиль, X-десктоп и выпуск комплекта на карту. Квирки среды
(обязательные к прочтению) — в конце и в [pitfalls.ru.md](pitfalls.ru.md).

## 1. Ядро для камеры

- **Источник:** vanilla Linux **6.1.176**, ревизия `fdb6fcb41cc741ad5eaa7995f278dfcb94fdf795`
  (ветка 6.1.y; поддержка Milbeaut/M10V уже в мейнлайне). Дерево ядра в репозиторий
  **не входит** — получите его из linux-stable и переключитесь на указанный коммит.
- **База конфига:** `multi_v7_defconfig`, затем `scripts/config` включает
  `ARCH_MILBEAUT`, `ARCH_MILBEAUT_M10V`, `SMP`, `HIGHMEM`, `BLK_DEV_INITRD`,
  `RD_GZIP`, `FB`, `FB_SIMPLE`, FAT/VFAT/EXFAT + NLS, `PROC_PAGE_MONITOR`,
  `AUTO_ZRELADDR`; выключает `SUSPEND`, `HIBERNATION`, `HOTPLUG_CPU`. Поверх
  мерджится фрагмент `bluetooth.config` (`CONFIG_BT`, `CONFIG_BT_HCIUART` H4,
  `CONFIG_SERIAL_DEV_BUS` и пр.), затем `olddefconfig`.
- **Патчи (в репозитории):**
  - `milbeaut-smp-bounds.patch` — границы/ячейки SMP из resource DT (число ядер
    драйвер берёт из размера resource DT);
  - `kernel-stages.patch` — метки `kernel.enter`, `kernel.arch-ready`,
    `kernel.irq-init-returned`, `kernel.time-init-returned` в кольцевом буфере.
- **Ещё патчи, конфиги и клей (в репозитории):** `z50-stage-led.patch` (LED-метки),
  `z50-wifi-sdhci.patch` (SDIO1 Wi-Fi), `z50-sd-handover-time.patch` (параметр
  `z50_stages.sd_handover_ms` — отсрочка передачи карты драйверу sdhci), платформенный
  клей `z50-stages.c` (mach-milbeaut: выпуск ядра-1 из ROM-park `0x04008FF0`,
  журнальная консоль на карту через PIO SDHCI, handover в sdhci), конфиг серии
  `z50-sapp.config` (`make allnoconfig KCONFIG_ALLCONFIG=…`), `z50-wifi.config`,
  devicetree `z50-bringup.dts`.
- **Скрипт:** `build-kernel.sh REPO PROFILE MEASUREMENTS.json RELEASE_DIR` —
  создаёт временный `git worktree` на ревизии, применяет оба патча, конфигурирует,
  собирает `zImage`, затем собирает Go-GUI (`out/z50-gui`), пакует initramfs
  (`pack.py`) и выпускает комплект (`release.py`).

### Профили (release.py)

`single` (1 CPU / 368 МиБ), `smp` (2 CPU / 368 МиБ), `full` (2 CPU / 2 ГиБ).
Входной JSON измерений содержит `memory_survey` (ссылка на измерения), `reserved`
(постоянные резервы окна: owner, evidence, base, size), `placement` (адреса zImage,
kernel, dtb, initramfs). Для `smp`/`full` нужны измеренные `mpidr_affinity`
(CPU0, CPU1), `smp_sram_base` + `smp_evidence`. Необязательный `logdev` — раздел SD.
**Подтверждённого набора этих параметров для холодной загрузки Z50 нет — рабочая
цепь идёт через SAPP-загрузчик, а не через самостоятельный zImage-старт.**

### Сборочная VM (критичные квирки)

В исходной серии ядро собиралось в отдельной Alpine x86_64 VM на хосте: рабочая
копия дерева ядра, вспомогательный сценарий запуска VM и HTTP-шара для передачи
файлов — всё это было частью исследовательского воркспейса (см.
«Первоисточники» в конце документа и [artifacts.ru.md](artifacts.ru.md)). Внутри
VM дерево и объекты жили в отдельных каталогах; полная сборка занимала ≈ 2 ч,
инкрементальная ≈ 7 мин.

- **Всегда** экспортируйте `ARCH=arm CROSS_COMPILE=arm-none-eabi-` перед любым
  `make`: голый `make olddefconfig` переписывает `.config` под x86 (держите под
  рукой сохранённый базовый `.config` для восстановления).
- VM и камерный эмулятор называются одинаково `qemu-system-arm.exe` — различайте по
  командной строке (`Get-CimInstance Win32_Process`); сборочную VM другой сессии —
  не убивать.
- QEMU под Windows не открывает UNC-форму `\\vmware-host\…`, которую возвращает
  `Path.resolve()` для файлов на сетевом диске — используйте `os.path.abspath`
  и короткие относительные имена.

### Известные несовпадения конфига (для отдельной сборки)

Проверено по `release/kernel.config` комплекта r9x: `CC_OPTIMIZE_FOR_SIZE=y` (-Os),
`THUMB2_KERNEL` выключен (ARM-режим), `PREEMPT_NONE`, `PERF_EVENTS` выключен
(при том что PMU железо считает), `VFP=y`/`NEON=y` при отсутствии VFP/NEON в
кремнии (ядро пишет «VFP support v0.3: not present»). Для «быстрой» сборки:
`CONFIG_CC_OPTIMIZE_FOR_PERFORMANCE`, `-mtune=cortex-a7`, убрать `CONFIG_NEON`,
включить `CONFIG_PERF_EVENTS`, рассмотреть Thumb-2 (риск регрессий патчей).

### Ядро с драйвером декодера H.264

Отдельная ветка сборки — ядро с платформенным драйвером декодера H.264. Файлы
`z50_h264_platform.c`, `z50_h264_regs.c`, `z50_h264_regs.h` из `tools/kernel/` кладутся в
`drivers/soc/` дерева Linux 6.1.176, а в `drivers/soc/Makefile` добавляются строки
`obj-y += z50_h264_platform.o` и `obj-y += z50_h264_regs.o`. Сборка идёт в той же Alpine x86_64
VM; сценарии — `tools/h264-build/`: `drain_vm.py` запускает машину, `drain_setup.py` ставит
пакеты, `drain_build.py` передаёт исходники и собирает, `drain_export.py` выгружает
`Image`/`zImage` со сверкой SHA-256. Перед `make` экспортируются
`ARCH=arm CROSS_COMPILE=arm-none-eabi-` и переменные воспроизводимости `KBUILD_BUILD_USER=z50`,
`KBUILD_BUILD_HOST=builder`, `KBUILD_BUILD_VERSION=1` и фиксированный `KBUILD_BUILD_TIMESTAMP`;
команда сборки — `make O=… -j3 zImage`, после неё в `System.map` проверяется символ драйвера.
Инкрементальная сборка занимает около 7 минут после первой установки пакетов.
Маркер `output drain` подтверждает, что в ядре нужная версия драйвера. Подробности,
включая device tree и установку комплекта, — раздел 8
[h264-decoder-on-camera.ru.md](h264-decoder-on-camera.ru.md).

## 2. GUI и initramfs

- GUI — одиночный Go-пакет (`module z50gui`, go 1.22 в `go.mod`; собирался Go 1.24):
  `GOOS=linux GOARCH=arm GOARM=7,softfloat CGO_ENABLED=0 go build -trimpath
  -ldflags='-s -w' -o out/z50-gui .` — именно **soft-float**: VFP/NEON в кремнии нет,
  armhf-бинарники падают SIGILL.
- `pack.py` пакует `out/initramfs.cpio.gz` (минимальный initramfs: нужны devtmpfs,
  procfs, sysfs, evdev, fbdev truecolor 16/24/32 бита). Проверка раскладки —
  `python3 -m unittest test_layout`.
- Крупные комплекты r9x несут `INITRD.GZ` (~11 МБ, Debian armel userland) и
  `DESK93.SFS` (squashfs X-десктопа, ~215 МБ) — собираются скриптами `desktop/`
  (`build-rootfs.sh`, `build-app-layer.sh`, `pack_youtube.py`) на Linux-хосте.
- Квирки Go-SDK проекта: в воркспейсе использовался обрезанный Go 1.24.4
  (linux/arm-вариант; путь — в «Первоисточниках»), в нём нет `encoding/hex`;
  `syscall` для linux/arm без `Poll`/`PollFd`/`CRTSCTS` и
  `Termios.Speed` (используется сырой `SYS_POLL`, свой hex-кодек, скорость задаётся
  битами CBAUD в `Cflag`, B3000000 = 0x100d). Юнит-тесты гоняются нативно только на
  чистых парах файлов: `go.exe test bt_hci.go bt_hci_test.go`. Кросс-сборка всего
  пакета с сетевого диска занимает 5–10 минут — запускать в фоне. `gofmt -l .` в
  корне рекурсирует в `out/`/`buildenv/` — передавайте имена файлов.

## 3. Wi-Fi и Bluetooth

- **Wi-Fi-тулзы (armel):** `build_wifi_armel.py` / `build-wifi-tools.sh` собирают
  wpa_supplicant/wpa_cli и клиентов под soft-float armel; сборка проверяет ELF
  (hard-float падал SIGILL на камере). `wifi-dhcp.sh`, `wifi_connect.py`,
  `smoke_wifi.py` — проверка DHCP/DNS/HTTP (та же проверка, что прошла на камере в r92).
- **BlueZ:** `build-bluez.sh /путь/к/buildroot-2025.02.19` — профиль Buildroot
  с D-Bus, bluetoothd, bluetoothctl; результат по умолчанию в
  `~/z50-buildroot/images/rootfs.cpio.gz`. Сборка профиля и реальное сопряжение
  требуют проверки.

## 4. QEMU-стенд (ПК)

- `run-qemu.ps1` — собирает GUI и запускает `qemu-system-arm -M virt` (2 Cortex-A7,
  512 МиБ) с ядром Debian `6.1.0-50-armmp` (`out/zImage`) и `out/qemu.cpio.gz`
  (GUI + модули VirtIO). QEMU берётся из PATH или `-Qemu <путь>`.
- `pack_qemu.py data.tar` — вытаскивает ядро/модули из
  `linux-image-6.1.0-50-armmp_6.1.176-1_armhf.deb`
  (SHA-256 `ddd1d8dd0c6beabb9eb96bcfab26549eb30c63331bae31de481ffae4af0e982a`;
  на стенде armhf-ядро исполняется, потому что у QEMU-машины есть VFP/NEON —
  в отличие от реального Z50).
- `smoke.py` — проверки: `--profile single|smp|full`, `--card` (SD-испытание),
  `--exfat normal|full|absent` (нужен Python-пакет FATtools 1.1.23; снимки экрана —
  Pillow). Проверка читает виртуальный дисплей, шлёт Tab и сверяет смену вкладки.
- Вкладки стенда: System (ядра/память/версия ядра), Input (evdev-устройства),
  Bluetooth (число HCI-контроллеров). Управление — стрелки/стик, Enter/OK/A.

Страницы меню на снимках:

![Меню «Z50 / Linux» на QEMU-стенде, страница System: Online CPUs 0–1, RAM 38 / 2011 MiB used, Kernel 6.1.0-50-armmp. Это стенд на ПК, не камера: ядро 6.1.0-50-armmp сообщает пакет Debian, на камере исполняется 6.1.176.](../out/desktop.png)

![Предпросмотр страницы Input меню «Z50 / Linux», 720x480: выбрана вкладка Input, «Input devices: 0», подсказки «D-pad / stick: move pointer» и «OK / Enter / A: click. Tab: next page.». Это `preview.png` из папки комплекта `linux-r49-native720` (2026-11-27) — раскладка страницы меню, свёрстанная на ПК, не снимок с камеры; проверка на железе по манифесту комплекта ещё не выполнялась.](../out/menu-input-preview.png)

## 5. Выпуск комплекта на карту

```sh
python3 build_lcd_release.py --ddr2g --kernel-dir <каталог с ядром> out/linux-rXXX
python3 verify_kit.py out/linux-rXXX
```

`build_lcd_release.py` (профиль `sapp2`): проверяет обязательные опции конфига
ядра, перегенерирует `lcd_sequence.txt` (`make_lcd_sequence.generate()`), собирает
карточные файлы `SAPP.BIN`/`LNXSTG.BIN`/`BOOTLOG.BIN`/`KERNLOG.BIN`/`ZIMAGE`/
`Z50.DTB`/`INITRD.GZ` (+опционально `DESK93.SFS`, `YT101.ZIP`, сплит `M22A9C5A.*`),
манифест SHA-256 и `prepare-card.ps1`. `verify_kit.py` проверяет комплект без железа.
Пример готового манифеста и release-описей — `out/kit-r102/` в этом репозитории.

`prepare-card.ps1 -CardRoot E:\` — проверяет (не форматирует): exFAT/FAT32/FAT,
MBR, первый раздел, тип раздела из белого списка загрузочного ПЗУ; бэкапит старые
загрузочные файлы; пишет новые с проверкой SHA-256. Если хочется, чтобы камера запускала Linux
с карты автоматически, без ручных действий, — архивный разбор теории автозагрузки в отдельном
документе: [autoloader.ru.md](autoloader.ru.md).

### Комплект r103-ui: build_linux2.py

Для настольного комплекта r103 сборщик — `build_linux2.py` в корне репозитория (до r102
включительно был `build_lcd_release.py`):

```
python -I -X utf8 -u build_linux2.py --src <дерево исходников> --ddr2g --bluetoothd <bluetoothd> ^
    --media-single --sd-handover-ms 1000 --kit-name linux-r103-ui <новый каталог>
```

`--bluetoothd` обязателен. Сборка занимает около 2,5 минут; выходной каталог не должен
существовать. Ядро сборщик не пересобирает — реконструирует его из файлов комплекта r102 с
проверкой хешей; сам он собирает Go-init из копии дерева, генерирует `lcd_sequence.txt`,
пересобирает загрузчики и пишет `manifest.json` с хешами и списком входов; обрезанный Go SDK
он распознаёт по отсутствию `go/src/net/http/client.go` и распаковывает `go.zip`. Часть входов
в публичных репозиториях не живёт: комплект r102 целиком (ядро `zImage` и карточный `ZIMAGE`,
`System.map`, `kernel.config`, `DESK93.SFS`, пять частей медиа-слоя, `YT101.ZIP`), `bluetoothd`
из Debian bookworm armel, утилиты Wi-Fi (soft-float armel), отчёт `WLANID.BIN`, прошивка
`BCM4345C0.hcd`, сборочные помощники fwpatch, дамп модуля EG для сборщика загрузчиков, Go SDK
и `dtc` — сборка из одних репозиториев пока не воспроизводится. Устанавливать такой комплект
только `prepare-card.ps1` из каталога комплекта: `bt_console.py install` про `MEDIA93.SFS` не
знает. Полное описание комплекта — [ui-kit-r103.ru.md](ui-kit-r103.ru.md).

## 6. Перегенерация сборочных продуктов `out/`

Сборочные продукты в git-дереве не хранятся (см.
[artifacts.ru.md](artifacts.ru.md)); команды ниже воспроизводят их локально.

| Артефакт | Как получить |
|---|---|
| `out/initramfs.cpio.gz` | `go build … -o out/z50-gui .` → `python3 pack.py` |
| `out/zImage` (стенд QEMU) | `dpkg-deb --fsys-tarfile linux-image-6.1.0-50-armmp_6.1.176-1_armhf.deb > data.tar` → `python3 pack_qemu.py data.tar` |
| `out/kit-r102/release/{kernel.config, board.dts, manifest.json}` | [`build-kernel.sh`](../build-kernel.sh) + `build_lcd_release.py --ddr2g --kernel-dir …` (двоичные файлы комплекта в дереве не хранятся; готовый комплект публикуется в GitHub Release) |
| `out/logs/lcd-*` | камера: комплект с `lcd_diagnostic`/`lcd`-командами USB-консоли, логи `bt_console.py log` |
| `out/camera-runs/*` | транскрипты USB-консоли и карты (`sapp/read_z50_card.py E:\`) с камерных прогонов |
| [`out/desktop.png`](../out/desktop.png), [`out/menu-yyuv.png`](../out/menu-yyuv.png) | снимок GUI стенда QEMU / дамп кадра с камеры (LCDREF) |
| `out/h264-stock-trace/*.NKA` | [`nka/build.py`](../nka/build.py) + [`nka/h264_trace.c`](../nka/h264_trace.c) (см. z50-sapp про сборку NKA) |

В исследовательском воркспейсе `out/` содержит ещё ~100 каталогов комплектов
`linux-r1…r102`, трассы стока (`stock-bt-start-trace*`, `stock-wifi-*`,
`stock-power-trace*`), USB-исследования и т.п. — в репозиторий не включены
(объём), см. [artifacts.ru.md](artifacts.ru.md).

## Первоисточники

workspace: [`линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102) — рабочее дерево проекта: сценарии сборки, окружение, журналы (2026-11-20 — 2026-12-05)
workspace: [`линукс/kernel`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/kernel) — патчи, конфигурации ядра и z50-stages.c, скопированы в корень репозитория (2026-11-20 — 2026-12-04)
workspace: Z:\proshivka\линукс\buildenv (только локально) — обрезанный Go 1.24.4 для linux/arm (`buildenv/z50-go-sdk/go`) — в репозиторий не входит
workspace: [`линукс/tools`](../tools/) — сценарии сборочной VM и файловой шары (`start-vm.sh`, `serve.sh`) — в репозиторий не входят
