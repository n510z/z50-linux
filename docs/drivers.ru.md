# Драйверы и пользовательский стек (Go)

> **Уточнение к раннему отчёту.** 2,1 кадр/с — результат раннего аппаратного теста 6–7 декабря. После настройки тактов время от подачи до готовности кадра в двух сериях по 8 кадров соответствует 42,1 кадр/с без вывода. На камере под Linux плеер z50play4k вывел 117 кадров 4K за 5,488 с (21,3 кадр/с) в короткой пробе и 404 за 22,795 с (17,7 кадр/с) за полный проход того же MOV. [Замеры и логи](dec2026/4K-PLAYBACK.ru.md)

[English version](drivers.md)

Весь userland — один Go-пакет (`module z50gui`), GOARM=7,softfloat, CGO выключен.
«Драйверы» — это воркеры в пространстве пользователя, работающие с железом через
`/dev/mem`, evdev и sysfs; никаких kernel-модулей нет (`CONFIG_MODULES=n`).
Слои: `main_linux.go` — инициализация и цикл событий, ниже — специализированные
файлы. Таблица подсистем с классами доказательств — [status.ru.md](status.ru.md).

## Дисплей

| Файл | Что делает | Ключевые факты |
|---|---|---|
| [`lcd_linux.go`](../lcd_linux.go) | Подъём ЖК: реплей последовательности из [`lcd_sequence.txt`](../lcd_sequence.txt) (`//go:embed`), затем scanout | 1082 poke-записи (снята со стока, см. [`nka/`](../nka/), `out/logs/lcd-*`); scanout — mmap `/dev/mem` на зарезервированную DDR **`0xDFC00000`** (2 МиБ, no-map в DT); 720x480; после каждой записи 2 мс пауза (кандидат на оптимизацию); ожидание домена `0x04287000` и SPI TX |
| [`lcd_pixels.go`](../lcd_pixels.go) | Кодирование RGBA→YYUV | YYUV = пакетный YCbCr 4:2:2 `[Y0 Y1 Cb Cr]`, полный диапазон BT.601, хрома общая на пару пикселей; стоковый GRIPO `0x02000301`; тесты [`lcd_pixels_pair_test.go`](../lcd_pixels_pair_test.go) |
| [`lcd_diagnostic_linux.go`](../lcd_diagnostic_linux.go) | Диагностика слоёв/форматов через USB-консоль | источник логов `out/logs/lcd-r49-*` (байтовый порядок, нейтральные кадры) |
| [`video_plane_linux.go`](../video_plane_linux.go), [`video_plane_pixels.go`](../video_plane_pixels.go) | Видео-план (MAIN-слой) | NV16-подача; камерная проверка [`out/camera-runs/r102-nv16-camera.txt`](../out/camera-runs/r102-nv16-camera.txt) |
| [`menu_render_linux.go`](../menu_render_linux.go) | Рендер меню | RGBA-кадр в ОЗУ (`m.base` — кэш страницы), частичные обновления по строкам, курсор наложением (22 строки по 24 байта); счётчики `displayTiming()` (frames/cursor/max_cursor_us) |
| [`xdesktop_linux.go`](../xdesktop_linux.go) | X-десктоп | Xvfb в файл → Go читает кадр и масштабирует на scanout; скан 1/15 с (1/6 с в простое), damage-отслеживание (`frame.lastDamage`); в QEMU `x11-ready` на +45 с |
| [`desktop_hid_linux.go`](../desktop_hid_linux.go), [`pointer_motion.go`](../pointer_motion.go), [`gamepad_linux.go`](../gamepad_linux.go), [`gamepad_report.go`](../gamepad_report.go) | Ввод для десктопа и меню | evdev-события через каналы; движение интегрируется на тикере (motion.step); HID-репорты геймпада маршрутизируются в курсор (r83); тесты [`gamepad_linux_test.go`](../gamepad_linux_test.go) |

VSYNC отсутствует: один буфер, записи не привязаны к кадру; флаг кадра
`DCORE.INTF` (`0x20145214` бит 16) и теневые регистры RPGEN (`0x20145224`)
не используются — это главный пункт плана «плавности» ([roadmap.ru.md](roadmap.ru.md)).

## Ввод с камеры (EX MCU)

| Файл | Что делает | Ключевые факты |
|---|---|---|
| [`exmcu_linux.go`](../exmcu_linux.go) | Клиент EX MCU (Cortex-M4) через UART | кадры семейств: `{3,1}` слушатель → `{1,1}` prepare (ожидание ≤1 с) → `{2,1}` питание; рукопожатие `{4,статус}`→`{6,0}`/`{5,0}`, `{6,…}`→`{8,0}`; стоп `{2,0}` +60 мс `{1,0}`; семейство `0x11` (питание BT-модуля) в Linux **без ответа** — см. [pitfalls.ru.md](pitfalls.ru.md); лог `/run/exmcu.log` |
| [`exmcu_keys.go`](../exmcu_keys.go), [`classic_events.go`](../classic_events.go) | Кнопки камеры → события UI | тесты [`exmcu_keys_test.go`](../exmcu_keys_test.go), [`classic_events_test.go`](../classic_events_test.go) |

## Bluetooth (BCM43455 по HCI-UART)

| Файл | Что делает | Ключевые факты |
|---|---|---|
| [`bt_uart_linux.go`](../bt_uart_linux.go) | UART_2 блока USIO, регистры `0x2C090020` (SMR/SCR/ESCR/SSR/DR/BGR/FCR/FBYTE) | тактирование 100 МГц (бит 16 в `0x04281020`), прерывания UART_2_RX/TX = SPI 158/159; DT-узел `bt-uart@2c090020` с fixed-clock; скорость через CBAUD-биты (обрезанный Go SDK); подтверждено 115200 c RTS/CTS (r82) |
| [`bt_hci.go`](../bt_hci.go) (+ `_test.go`) | H4-фрейминг, HCI-команды | TCFLSH передаётся значением (ioctl с Errno(0) раньше ломал `bt open` — r80) |
| [`bluetooth_linux.go`](../bluetooth_linux.go) | Питание/подготовка модуля | порядок стока: prepare → +10 мс защёлка P8.13 → +539 мс очистка `0x44` в `0x04280088` → +541 мс power-on (через EX MCU `0x11`) → +557 мс мукс → +657 мс UART; P9.0 = индикатор питания модуля; P11.3 ставится с маской `0x00080008` (запись данных GPIO без маски в старших 16 битах игнорируется) |
| [`bt_shell_linux.go`](../bt_shell_linux.go) | Консольные команды `bt …` | `bt power on/off`, `bt open`, `bt speed`, `bt x HEX`, `bt patch`, `bt attach` (hci0), `bt scan`, `bt pins`, `bt mcu CODE ARG`, `bt frame FAMILY ROUTE HEX` |
| [`extract_bt_patch.py`](../extract_bt_patch.py) | Патч-реестр чипа | BCM4345C0_003.001.025.0187.0364, 328 записей, извлекается из штатного образа (сам файл `.hcd` в дерево не входит, см. [firmware/README.ru.md](../firmware/README.ru.md)); грузится в userspace (`btPatchram`) до подключения H4-линии ядра |

Итог: `hci0` поднимается, HID-спаривание клавиатуры/мыши/геймпада проверено
(r83/r94 в QEMU); сам модуль на камере в настоящий момент не запитывается
(семейство `0x11` молчит) — открытый пункт.

## Радио-домен и Wi-Fi

| Файл | Что делает | Ключевые факты |
|---|---|---|
| [`radio_boot_linux.go`](../radio_boot_linux.go) | Парковка ARM926, старт радио-домена | ARM926 (стек связи стока) держится в сбросе; A7 общается с чипами напрямую |
| [`radio_pins_linux.go`](../radio_pins_linux.go), [`radio_config_linux.go`](../radio_config_linux.go), [`radio_ipcu_linux.go`](../radio_ipcu_linux.go), [`radio_probe_linux.go`](../radio_probe_linux.go) | Пины/конфигурация/IPCU/пробы радио | |
| [`wifi_linux.go`](../wifi_linux.go) | SDIO1 для BCM43455 | DT: `mmc@2a200000`, IRQ 201, 50 МГц cap, `fujitsu,cmd-dat-delay-select` (задержки из стоковой WT03), 1.8 В signaling с самого старта (r87); чип `brcm,bcm4329-fmac` → brcmfmac; ID `02D0:A9BF` |
| [`wifi_client_linux.go`](../wifi_client_linux.go) | wpa_supplicant/wpa_cli | приватный runtime-dir для сокетов (r91); kuser helpers включены для armel-тулз (r90) |
| [`wifi_http_linux_test.go`](../wifi_http_linux_test.go) | Проверка DNS/HTTP Go-клиентом | та же проверка, что прошла на камере в r92 (`out/camera-runs/r92-wifi-internet.txt`) |

## Декодер H.264 (платформенный драйвер ядра)

В ядре появился и первый собственный драйвер — драйвер доводки декодера H.264 `z50-h264`
(compatible `nikon,z50-h264`): `tools/kernel/z50_h264_platform.c` и регистровый слой
`z50_h264_regs.c`/`z50_h264_regs.h` по декомпиляции прошивки C2.60 (сборка ядра с драйвером —
[build.ru.md](build.ru.md)). Device tree добавляет устройству `video-codec@24070000` пул
`reserved-memory` на 320 МиБ (`no-map`: два входных банка по 64 МиБ, тринадцать банков кадра
3840×2160, рабочие области) и `interrupts = <0 78 4>`. Драйвер включает линии ресурса, такты,
домен PD1, сбрасывает блок, загружает таблицу-патч (4096 байт, читается из данных штатной
прошивки и не публикуется), открывает сеанс и подаёт кадры штатным «рукопожатием». Готовность
опрашивается чтением регистра состояния с паузой `usleep_range(50, 100)`; `request_irq` пока
нет. Управление и диагностика — узлы sysfs на устройстве: `dma_probe`, `test_4k`, `test_pd1`,
`test_core`, `frame_samples`, `sequence_samples`. На камере получено восемь кадров 3840×2160 в
правильном порядке с совпавшими контрольными пикселями, но со скоростью около 2,14 кадра/с
против 29,97 кадра/с у штатной прошивки; скорость — открытая проблема, главный кандидат — такт
декодера. Хронология, устройство драйвера, результаты и воспроизведение — в отдельном документе:
[h264-decoder-on-camera.ru.md](h264-decoder-on-camera.ru.md). Без драйверов остаются: GEVG,
контроллер дисплея (DRM/KMS), stateful-API декодера V4L2, звук, JPEG, сенсор, HDMI.

## Службы

| Файл | Что делает |
|---|---|
| [`journal_linux.go`](../journal_linux.go) | Журнал на карту: `KERNLOG.BIN` (кольцевой, синхронные записи), `z50log`-bootargs, `z50.logdev=/dev/mmcblk0p1` |
| [`debugshell_linux.go`](../debugshell_linux.go) | USB-консоль CDC ACM (ttyGS0, COM3 115200): `peek/poke/cat/ls/dmesg/reboot/sha256/upload`, `bt …`, `wifi …`, `mcu` |
| [`led_linux.go`](../led_linux.go) | LED-метки (запасной канал диагностики, `z50led=0x04282020`) |
| [`modules_linux.go`](../modules_linux.go) | Загрузка `/modules/order` (в комплектах модулей нет — `CONFIG_MODULES=n`) |
| `usb_recovery_linux.go` | **Не входит в этот репозиторий** — живёт в соседнем `z50-sapp` |
| [`ui.go`](../ui.go) | Общие типы UI/событий; [`acceptance_linux.go`](../acceptance_linux.go) — приёмочные воркеры (selftest CPU, карточное испытание, soak) |
| [`main_linux.go`](../main_linux.go) | Инициализация: монтирования → LCD-реплей → LED → журнал → (X-десктоп) → модули → BT → GUI 60 Гц; детект Z50 (`isZ50()`) — на ПК тот же код работает через `/dev/fb0` |

## Хелперы на ПК (Python)

| Файл | Назначение |
|---|---|
| [`bt_console.py`](../bt_console.py) | Консоль поверх USB (`cmd`, `log`, `install` — обновление файлов комплекта без перестановки карты) |
| [`bt_probe.py`](../bt_probe.py) | Диагностика BT с ПК: P9.0 до/после питания, регистры, `rxd`-режим (модуль ведёт свою TX?) |
| [`btup_decode.py`](../btup_decode.py) | Декодер трасс BT стока (сами файлы трасс остаются в рабочем дереве) |
| [`extract_bt_patch.py`](../extract_bt_patch.py) | Извлечение BCM4345C0.hcd из штатного образа |
| [`extract_wifi.py`](../extract_wifi.py) | Извлечение Wi-Fi-прошивок из стока (результат остаётся в рабочем дереве и не публикуется) |
| [`wifi_connect.py`](../wifi_connect.py), [`smoke_wifi.py`](../smoke_wifi.py), [`wifi-dhcp.sh`](../wifi-dhcp.sh) | Проверка Wi-Fi (DHCP/DNS/HTTP) |
| [`build_lcd_release.py`](../build_lcd_release.py) | Главная сборка комплекта (см. [build.ru.md](build.ru.md)) |
| [`build_wifi_armel.py`](../build_wifi_armel.py), [`build-wifi-tools.sh`](../build-wifi-tools.sh) | armel-тулзы Wi-Fi |
| [`build-bluez.sh`](../build-bluez.sh) | Buildroot-профиль с BlueZ |
| [`linux_stage.py`](../linux_stage.py), [`test_linux_stage.py`](../test_linux_stage.py) | Генерация/тест stage-раскладки |
| [`pack.py`](../pack.py), [`pack_qemu.py`](../pack_qemu.py), [`release.py`](../release.py), [`verify_kit.py`](../verify_kit.py) | initramfs, стенд QEMU, манифесты, офлайн-проверка |
| [`smoke.py`](../smoke.py), [`test_layout.py`](../test_layout.py), [`test_lcd_release.py`](../test_lcd_release.py), [`make_test_card.py`](../make_test_card.py) | Smoke-тесты и тесты сборки |
| [`make_lcd_sequence.py`](../make_lcd_sequence.py) | Генератор [`lcd_sequence.txt`](../lcd_sequence.txt) (его продукт — встроен в бинарник) |
| [`sd_ddr_probe.py`](../sd_ddr_probe.py), [`test_sd_ddr_probe.py`](../test_sd_ddr_probe.py) | Проба DDR через карту (ранние исследования) |

## NKA-трассировщики (`nka/`)

Приложения, запускаемые **внутри штатной прошивки** (формат NKA), которые снимают
последовательности железа; их дампы Linux потом реплеит:

- `bt_start_trace.c` — порядок старта BT стока (источник последовательности
  питания/mux, расшифрован `btup_decode.py`);
- `wifi_trace.c` / `wifi_snapshot.c` / `wifi_sample.h` — старт и снимки Wi-Fi
  (источник SDIO-задержек r86);
- `power_trace.c` — питание/гейты;
- `lcdref.c` (`build_lcdref.py`) — эталонный кадр ЖК (фото-дамп
  `out/menu-yyuv.png`; бинарные `font.bin`/`lcd_reference.bin` в дерево не
  входят — см. «Быстрый старт» в README);
- `input_capture.c`, `touch_capture.c`, `touch_radio.c` — ввод/тач/радио;
- `h264_trace.c` — трасса аппаратного кодека `0x24070000` (см. соседний
  `z50-h264-codec`);
- `card.c` (`build.py`) — базовый NKA-карточный инструмент; тесты `test_*.py`.

## Первоисточники

workspace: [`линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102) — рабочее дерево проекта: исходники пользовательского стека, сценарии и журналы, скопированы в корень репозитория (2026-11-20 — 2026-12-05)
