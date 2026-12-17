# z50-linux — порт Linux на Nikon Z50 (EXPEED 6 / Socionext Milbeaut M-10V)

[English version](README.md)

<!-- quick-start -->
**RU**  Проект переносит Linux 6.1 на Nikon Z50. В комплект для SD-карты входят рабочий стол и эмуляторы NES, SNES и Sega Mega Drive. Для запуска [скачайте готовый комплект](https://github.com/n510z/z50-linux/releases/download/retro3-33b2/Z50-Linux-33B2-RETRO3-desktop.zip). Компилировать его не нужно.

**EN**  This project ports Linux 6.1 to the Nikon Z50. The SD kit includes a desktop and NES, SNES and Sega Mega Drive emulators. [Download the ready-to-use kit](https://github.com/n510z/z50-linux/releases/download/retro3-33b2/Z50-Linux-33B2-RETRO3-desktop.zip) to start without compiling.

## Проверить комплект · Verify the kit

| Русский | English |
|---|---|
| Для проверки нужен Python 3.12. Команда скачает архив (444 МБ) в `.retro3-cache/` из [Releases](https://github.com/n510z/z50-linux/releases/tag/retro3-33b2) и сверит контрольные суммы. | Use Python 3.12. The command saves the 444 MB [release ZIP](https://github.com/n510z/z50-linux/releases/tag/retro3-33b2) in `.retro3-cache/` and checks its contents. |
| Ожидайте `RETRO3-ZIP-PASS 11/11`. Холодный запуск всего выпуска на физической Z50 ещё не подтверждён. | Expect `RETRO3-ZIP-PASS 11/11`. A complete cold boot of this release on a physical Z50 remains unconfirmed. |

**Code → Download ZIP** · Распакуйте проект и откройте PowerShell в папке с [reproduce.py](reproduce.py). / Extract the project and open PowerShell in the folder containing [reproduce.py](reproduce.py).

```powershell
py -3.12 -B reproduce.py
```

**RU**  **Карта.** Сохраните данные. Перенесите 11 файлов из архива на отдельную SD с сохранением папок. Скопируйте `SAPP.BIN` последним. При OFF удерживайте **▶ + MENU + OK** и включите камеру. [Видео с 00:22](https://youtu.be/uACvmyoeXV8?t=22).

**EN**  **SD card.** Back up your files. Copy the 11 files to a separate card, preserving folders. Copy `SAPP.BIN` last. With power OFF, hold **▶ + MENU + OK** and switch ON. [Video at 00:22](https://youtu.be/uACvmyoeXV8?t=22).

### Пересобрать RETRO3 · Rebuild RETRO3

**RU**  Windows x64, Python 3.12 x64. Скрипт скачивает зависимости и собирает меню, NES и Sega на базе 33B.2. Выходная папка — `out-retro3/card/`. Ядро Linux и SNES берутся готовыми. Успех — `RETRO3-CARD-PASS 11/11`.

**EN**  Windows x64 and Python 3.12 x64. The script downloads the inputs and builds the menu, NES and Sega on 33B.2. Output goes in `out-retro3/card/`. The Linux kernel and SNES are prebuilt. Expect `RETRO3-CARD-PASS 11/11`.

```powershell
py -3.12 -m pip install -r requirements-retro3.txt
py -3.12 -B reproduce.py --rebuild
```

**RU** · [Установка, управление и откат](GUIDE.ru.md) · [Снимки экрана](GALLERY.ru.md)

**EN** · [Setup, controls and rollback](GUIDE.md) · [Screenshots](GALLERY.md)

[Опыты по теме / Related tests (reports in Russian)](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-06-linux-gevg-accel/README.ru.md) · [Все 12 серий / All 12 series](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/README.ru.md)

<!-- /quick-start -->

> **[Поддержать проект](https://donatr.ee/zondst/)** · Разработка заняла почти два месяца. Ваша поддержка поможет продолжить исследования Nikon Z50, тестировать новые функции на камере и выпускать обновления.

**[Скачать Linux 33B.2 + RETRO3 и SHA-256](https://github.com/n510z/z50-linux/releases/tag/retro3-33b2)** · 11 файлов для карты. Выберите ZIP с окончанием `-desktop.zip`.

## Запуск Linux на Nikon Z50 через SAPP

1. [Подготовьте SD-карту](GUIDE.ru.md) с комплектом из 11 файлов. Сохраните структуру папок и скопируйте `SAPP.BIN` в корень карты последним. Вставьте карту в выключенную камеру.
2. Зажмите одновременно **▶ (просмотр) + MENU + OK**. Удерживая все три кнопки, переведите выключатель в **ON**. Дождитесь загрузки рабочего стола.
3. Чтобы вернуться к съёмке, сохраните работу, переведите выключатель в **OFF** и дождитесь завершения записи на карту. Затем включите камеру без нажатия кнопок.

[![Запуск Linux на Nikon Z50 через SAPP](images/z50-linux-boot.jpg)](https://youtu.be/uACvmyoeXV8?t=22)

**[Смотреть запуск на YouTube с 00:22](https://youtu.be/uACvmyoeXV8?t=22)**

[00:57 Рабочий стол](https://youtu.be/uACvmyoeXV8?t=57) · [01:12 Bluetooth и геймпад](https://youtu.be/uACvmyoeXV8?t=72) · [01:35 Super Nintendo](https://youtu.be/uACvmyoeXV8?t=95) · [01:59 Видеоплеер](https://youtu.be/uACvmyoeXV8?t=119) · [02:29 Возврат к Nikon](https://youtu.be/uACvmyoeXV8?t=149)

## Кадры с экрана Nikon Z50

Кадры показывают интерфейс камеры в ролике. Полный комплект RETRO3 ещё требует проверки на Z50.

| Рабочий стол | Настройки Bluetooth и Wi-Fi | Воспроизведение MOV |
| --- | --- | --- |
| [![Рабочий стол](images/demo-desktop.jpg)](https://youtu.be/uACvmyoeXV8?t=60) | [![Настройки Bluetooth и Wi-Fi](images/demo-settings.jpg)](https://youtu.be/uACvmyoeXV8?t=75) | [![Воспроизведение MOV](images/demo-player.jpg)](https://youtu.be/uACvmyoeXV8?t=130) |

[Исходники RETRO3](https://github.com/n510z/z50-linux/releases/download/retro3-33b2/RETRO3-sources.zip)

## Linux 6.1.176 · 33B.2 + RETRO3 · 16 декабря 2026

[Установка и откат](GUIDE.ru.md) · [Пересборка RETRO3](reproduce.py) · [Слои рабочего стола](https://github.com/n510z/z50-open-gate/blob/main/collection/releases/linux/desktop-layers-33B2/README.ru.md) · [Происхождение 9 файлов](https://github.com/n510z/z50-open-gate/blob/main/collection/releases/linux/Z50-Linux-33B2-RETRO3-FULL/README-RU.md)

Linux загружается с SD-карты по служебному пути `SAPP.BIN`. Как запустить Linux и вернуться к обычной съёмке, описано в [инструкции](GUIDE.ru.md).

### Из чего собирается RETRO3

Сценарий [reproduce.py](reproduce.py) берёт из готового ZIP только шесть неизменяемых файлов. Он компилирует из этого репозитория меню и ядра NES и Mega Drive, а затем заново создаёт пять файлов. Загруженные архивы сверяются по SHA-256 до использования.

- [Рабочий стол](https://github.com/n510z/z50-linux/releases/download/retro3-33b2/Z50-Linux-33B2-RETRO3-desktop.zip) даёт ZIMAGE, WIFI4V.BIN, SURF4V.TGZ, APPS4Z.BIN, DESK3D.SFS и MEDIA3D.SFS.
- [База 33B.2, заголовки и библиотеки ARM](https://github.com/n510z/z50-linux/releases/download/retro3-33b2/RETRO3-build-inputs.zip) нужны для компоновки и упаковки. SNES и служба звука входят в базу.
- [Исходные архивы](https://github.com/n510z/z50-linux/releases/download/retro3-33b2/RETRO3-sources.zip) дают FCEUmm, PicoDrive и emu2413. Для компиляции загружается Zig 0.13.0 win_amd64 с PyPI.
- Сценарий создаёт RETRO/PLAYER.TGZ, INITRD.GZ, Z50.DTB, LNXSTG.BIN и SAPP.BIN, проверяет загрузчик в Unicorn и сравнивает каждый из 11 файлов с [эталоном](RETRO3-SHA256.txt).

Готовый результат лежит в `out-retro3/card/`. Рядом находятся ZIP и его суммы. При повторе задайте новую папку через `--out out-retro3-2`. Скачанные файлы остаются в `.retro3-cache/`. После первой сборки можно добавить `--offline`. Для уже скачанного выпуска используйте `--zip путь_к_архиву`. Время упаковки может изменить хеш ZIP при одинаковом содержимом.

Старый [build_retro3.py](build_retro3.py) рассчитан на рабочую коллекцию разработчика. Для обычной пересборки достаточно команд в начале страницы. Сборка ядра Linux с нуля и тесты звука с QEMU в эту проверку не входят.

### SNES и Sega в RETRO3

Первоначальный тест сборки `20261216-005907` в QEMU. Значения рассчитаны по сумме интервалов `ms`. Колонка `frames` считает игровые такты, `displayed` — передачи изображения. В статичном тесте повторные кадры передаются редко.

| Журнал | Тактов/с | Передано кадров/с | Потери в очереди PCM |
|---|---:|---:|---:|
| [NES, тест смены фона](research-2026-12/sega-builds-logs/20261216-005907/QEMU-AUDIO.log) | 60,16 | 55,7 | 0 |
| [SNES PAL, статичный экран](research-2026-12/sega-builds-logs/20261216-005907/QEMU-AUDIO.log) | 50,07 | 6,0 | 0 |
| [SNES NTSC, смена фона](research-2026-12/sega-builds-logs/20261216-005907/QEMU-NTSC.log) | 60,15 | 37,5 | 0 |
| [Sega Mega Drive, Sonic 1991](research-2026-12/sega-builds-logs/20261216-005907/QEMU-SEGA.log) | 59,46 | 38,5 | 0 |

Для Sega учитывается раздел после `MEASURED`. [Snes9x](src-linux4-stageB2/tools/retro1/snes/pacing34.h) и [PicoDrive](src-linux4-stageB2/tools/sega/md.c) при задержке сокращают отрисовку, продолжая обработку управления и звука. Нулевой `dropped` означает отсутствие потерь в измеряемой очереди. Тест с приёмником PCM не измеряет искажения динамика.

**Повтор на другом ПК.** В первом прогоне NES не успела к проверке запуска, SNES PAL зарегистрировала потери. [Во втором прогоне](research-2026-12/sega-builds-logs/retro3-recheck-20261216/README.ru.md) у NES и SNES PAL `MODE=4` и `dropped=0` во всех пяти интервалах. Проверка MOV не прошла. Sega и SNES NTSC в этом повторе не измерялись.

### Что проверялось

- `[QEMU]` В быстрых ядрах NES, SNES и Sega есть выход PCM. В тесте Sega приёмник получил 562 933 отсчёта, из них 450 990 ненулевых. Запасной Mednafen без ALSA работает без звука. Весь RETRO3 на физической Z50 не подтверждён. [Тесты RETRO3](research-2026-12/sega-builds-logs/20261216-005907).
- `[CAM]` [Первый запуск](research-2026-12/linux3/runs/audio32/live-vol2.txt) звука в игре на v32 закончился с кодом 4. С временным `pcm33` владелец услышал встроенный динамик. Логика Snes9x дала 22,8–28,0 такта/с, в отдельном интервале на LCD передано 70 кадров за 5,027 с (13,9 кадра/с). [Журнал звука и LCD](research-2026-12/linux3/runs/audio32/live-display33.txt).
- `[CAM]` В 33B временный процесс работал через DMA. Зафиксировано 3933 нехватки данных за 31 066 завершений. Плавность и громкость после холодной загрузки 33B.2 требуют проверки. [Отчёт 33B.2](https://github.com/n510z/z50-open-gate/blob/main/collection/releases/linux/Z50-Linux-33B2-RETRO3-FULL/notes-33B2/CARD-33B2-RU.md).
- `[CAM]` [Wi-Fi и WebKit](research-2026-12/linux3/docs/16-V4V-NET-BOOT-RU.md) проверены на v4v. Владелец подтвердил управление через [8BitDo](research-2026-12/linux3/docs/28-PAD-SNES-A7-RU.md) после временного исправления в памяти v27. [Касания](research-2026-12/linux3/docs/19-V4Y-TOUCH-MOTION-RU.md) и [Питание](research-2026-12/linux3/docs/27-SNES-USB-AUDIO-RU.md) описаны в отдельных отчётах.

На камере под Linux плеер z50play4k вывел 117 кадров 4K за 5,488 с (21,3 кадр/с) в короткой пробе и 404 за 22,795 с (17,7 кадр/с) за полный проход того же MOV. [Замеры и логи](docs/dec2026/4K-PLAYBACK.ru.md)

> **Безопасность — прочтите до опытов.**
>
> - Все эксперименты выполняются с загрузкой **только с карты**; штатная прошивка не изменяется.
>   Тем не менее записи в регистры питания и тактирования могут повесить камеру: известный случай —
>   запись `0` в оба регистра `RAM_PD` (`0x04281058`/`0x0428105C`) даёт зелёный экран, после которого
>   помогает только вынимание батареи. Полный список — [docs/pitfalls.ru.md](docs/pitfalls.ru.md).
> - Не читайте незатактованные блоки (HDMI `0x2016xxxx` до распарковки доменов): чтение без такта
>   вешало систему.
> - Используйте отдельную SD-карту. Установщик `prepare-card.ps1` не форматирует её и сохраняет
>   прежние загрузочные файлы, но за остальное отвечаете вы.

## Результаты по версиям и подсистемам

В таблице указан выпуск каждого опыта. Актуальные данные по звуку, Bluetooth и браузеру приведены выше. Съёмка с сенсора и HDMI в этом комплекте не подтверждены.

| Подсистема | Состояние | Доказательство |
|---|---|---|
| Загрузка с карты (FAT/exFAT, MBR, первый раздел) | работает | файлы r102 доставлены на карту камеры по USB и сверены по хешам — [`out/camera-runs/r102-usb-install.txt`](out/camera-runs/r102-usb-install.txt) `[CAM]` |
| SMP, оба ядра | работает | r75 `stage=selftest.pass cpus=2` — [`out/camera-runs/r75-boot.log`](out/camera-runs/r75-boot.log) `[CAM]` |
| ОЗУ 2 ГиБ | работает | r75 «Linux RAM: 58 / 2001 MiB used» `[CAM]` |
| ЖК: картинка | работает: YYUV 720x480, scanout из зарезервированного окна DDR `0xDFC00000` | r75 `stage=lcd.scanout-ready`, r102 `lcd-init PASS` — `out/logs/lcd-*`, [`out/camera-runs/r102-nv16-camera.txt`](out/camera-runs/r102-nv16-camera.txt) `[CAM]` |
| USB-консоль CDC ACM (ttyGS0) | работает | через неё получены журналы ранних сборок `[CAM]` |
| Wi-Fi BCM43455 (SDIO, brcmfmac) | работает: wlan0, DHCP, DNS, HTTP (проверка Go-клиентом) | `out/camera-runs/r92-wifi-internet.txt` (журнал не опубликован) (2026-12-04) `[CAM]` |
| Кнопки камеры (EX MCU) | работают | r75 `stage=radio.wait-for-input-and-usb` `[CAM]` |
| Журнал на карту, монтирование карты | работает | run43 [`out/camera-runs/run43-Z50REPORT.TXT`](out/camera-runs/run43-Z50REPORT.TXT); r75 `stage=sd.journal-attached` `[CAM]` |
| Установка файлов комплекта по USB | работает (sha256 каждого файла) | [`out/camera-runs/r102-usb-install.txt`](out/camera-runs/r102-usb-install.txt) `[CAM]` |
| Вывод видео на ЖК (программный декодер) | работает с пропусками кадров | r100: VLC, 192 кадра за 33,6 с; r102 `NV16-PASS` — [`out/camera-runs/r100-hardware-local-video.txt`](out/camera-runs/r100-hardware-local-video.txt), [`r102-nv16-camera.txt`](out/camera-runs/r102-nv16-camera.txt) `[CAM]` |
| H.264 | 2,1 кадр/с — результат раннего аппаратного теста 6–7 декабря. После настройки тактов время от подачи до готовности кадра в двух сериях по 8 кадров соответствует 42,1 кадр/с без вывода. | [Замеры и логи](docs/dec2026/4K-PLAYBACK.ru.md) `[CAM]` |
| Комплект рабочего стола linux-r103-ui | собран и сверен по хешам; в QEMU стол готов на 6–7 с раньше, клик вдвое быстрее; на камере как комплект не принимался | [docs/ui-kit-r103.ru.md](docs/ui-kit-r103.ru.md) `[QEMU]` `[STATIC]` |
| Скорость SD-карты | холодное чтение 3,9–4,5 МБ/с (r98–r100); в прогоне 2026-12-07 — ≈11 МиБ/с, расхождение не объяснено; патч такта готов, не проверен | [docs/sd-card-speed.ru.md](docs/sd-card-speed.ru.md) `[CAM]` `[HYP]` |
| Рабочий стол X (Xvfb, JWM) на камере | запускается, медленно: r98 — `desktop.x11-ready` на ≈2 мин 06 с после включения; прогон 2026-12-07 (прежний init r102 на ядре с драйвером декодера) — `desktop.x11-ready` на 133,7 с от старта ядра (1 мин 57 с от начала этапа рабочего стола) | [`out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt`](out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt); хронология r98 — [z50-cpu-perf](https://github.com/n510z/z50-cpu-perf/blob/main/docs/sd-card-bottleneck.ru.md) `[CAM]` |
| WebKit | r83, r93–r99 проверялись в QEMU. На v4v в сеансе JWM загружена страница Google и получен ответ JavaScript. | [v4v](research-2026-12/linux3/docs/16-V4V-NET-BOOT-RU.md) `[CAM]` |
| Интернет из программ десктопа, YouTube на камере | не подтверждено | r100: три HTTP-запроса ушли в таймаут, YouTube-тест упал с ошибкой Python — [`out/camera-runs/r100-hardware-*.txt`](out/camera-runs/) `[CAM]` |
| Bluetooth | В r82 подтверждена линия UART. На v27 проверено управление с 8BitDo Pro 2 после временной правки в RAM. | [v27](research-2026-12/linux3/docs/28-PAD-SNES-A7-RU.md) `[CAM]` |
| HDMI | не работает: домены запаркованы | [docs/roadmap.ru.md](docs/roadmap.ru.md) `[STATIC]` |
| Звук в r102 | без драйвера | в [`out/kit-r102/release/kernel.config`](out/kit-r102/release/kernel.config) и DT нет звуковых опций `[STATIC]` |
| ШИМ-подсветка ЖК | нет | [docs/pitfalls.ru.md](docs/pitfalls.ru.md) `[CAM]` |
| Захват сенсора из Linux | ничего; четыре стратегии A–D описаны | [docs/roadmap.ru.md](docs/roadmap.ru.md) `[PLANNED]` |
| Сенсорный экран | после тайм-аута I²C и временного перезапуска службы в RAM владелец закрыл плеер и открыл Files касанием | [v4y](research-2026-12/linux3/docs/19-V4Y-TOUCH-MOTION-RU.md) `[CAM]` |
| VFP/NEON | не обнаружены ядром Linux (всё собирается soft-float armel) | run43 «VFP support v0.3: not present» `[CAM]` |

Полная таблица с адресами и источниками — в [docs/status.ru.md](docs/status.ru.md). Полного тайминга
загрузки комплектов r9x на камере с временами printk в репозитории нет; хронологии r98–r100 по меткам
`/init` — в [z50-cpu-perf](https://github.com/n510z/z50-cpu-perf/blob/main/docs/sd-card-bottleneck.ru.md), прогон с метками
(2026-12-07) — [`out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt`](out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt), бюджет фаз и теории
ускорения — в [docs/theories.ru.md](docs/theories.ru.md).

## Легенда статусов

| Метка | Значение |
|---|---|
| `[CAM]` | подтверждено на физической камере (строки журналов, файлы, показания регистров) |
| `[QEMU]` | исполнено настоящим кодом прошивки или ядром в QEMU — не на камере |
| `[UNI]` | исполнено в Unicorn / на стенде с подставными сервисами |
| `[STATIC]` | получено из байтов образа, дизассемблирования, декомпилированного C, исходников и конфигов — не исполнялось |
| `[HYP]` | гипотеза, не проверена |
| `[PLANNED]` | запланировано, не сделано |
| `[SDK]` | документация или исходники вендора того же IP |
| `[CODE]` | прочитано в коде или файлах внешнего проекта |
| `[CALC]` | расчёт или вывод из зафиксированных фактов |
| `[EXT]` | заявление авторов сторонних проектов (здесь не проверялось) |
| `[NEW]` | новый результат серии исследований |

## Карта репозитория

Подкаталоги [`tools/`](tools/) — исследовательские скрипты серий экспериментов: по ним видно, как строился
и проверялся каждый комплект; описание — в README каждого каталога.

| Раздел | Содержимое |
|---|---|
| `*.go` в корне | Пользовательский Linux-стек камеры (один пакет `z50gui`, GOARM=7,softfloat, без CGO): ЖК, EX MCU и кнопки, Bluetooth HCI-UART, Wi-Fi SDIO, геймпад и HID, X-десктоп, журнал на карту, USB-консоль. Инвентарь — [docs/drivers.ru.md](docs/drivers.ru.md) |
| `*.py`, `*.sh`, `*.ps1` в корне | Сборка ядра и комплектов, упаковка, smoke-тесты, извлечение прошивок радиомодуля. Описание — [docs/build.ru.md](docs/build.ru.md) |
| `*.patch`, [`z50-sapp.config`](z50-sapp.config), [`z50-wifi.config`](z50-wifi.config), [`bluetooth.config`](bluetooth.config), [`z50-stages.c`](z50-stages.c), [`z50-bringup.dts`](z50-bringup.dts) | Патчи ядра, конфигурации ядра и платформенный клей [`z50-stages.c`](z50-stages.c) — [docs/build.ru.md](docs/build.ru.md), раздел 1 |
| [nka/](nka/README.ru.md) | NKA-приложения для **штатной** прошивки: трассировщики BT/Wi-Fi/H264/питания/LCD — источник последовательностей, которые Linux реплеит |
| [desktop/](desktop/README.ru.md) | Слой X-десктопа: JWM, браузер WebKit, вывод видео, HID, скрипты сборки rootfs |
| [usbtrace/](usbtrace/README.ru.md) | Трассировщики USB (поколения 2–4) для реверса USB-стека штатной прошивки |
| [tools/sapp-sessions/](tools/sapp-sessions/README.ru.md) | Сценарии сборки и камерных прогонов Linux r5–r48 через SAPP-путь: session-каталоги, [`work-k/`](tools/sapp-sessions/work-k/), [`work-share/`](tools/sapp-sessions/work-share/) |
| [tools/usb-code43-research/](tools/usb-code43-research/README.ru.md) | Серия исследований USB «code 43» (2026-11-21/23): клоки/ресеты, DWC3, реверс EG, сравнение с ZV-E10 |
| [tools/research/](tools/research/README.ru.md) | Серии исследований ЖК-тракта (2026-11-24) и производительности/разгона (2026-12-04) |
| [tools/kernel/](tools/kernel/README.ru.md) | Драйвер доводки декодера H.264 и его тесты (r99–r102 и декодерные комплекты 2026-12-06/07), LED-стадия ядра, интерфейс GEVG, сборочная VM |
| [tools/h264-build/](tools/h264-build/README.ru.md) | Скрипты цепочки доводки декодера: статический разбор прошивки, программный эталон, сборка декодерных ядер и комплектов, установка на камеру (2026-12-05 — 2026-12-07) |
| [tools/sd-clock/](tools/sd-clock/README.ru.md) | Патч такта SD-хоста, разбор трассы эмулятора и сводка (2026-12-06/07) |
| [tools/ui-bench/](tools/ui-bench/README.ru.md) | Стенд рабочего стола в QEMU: хост-скрипт, гостевой скрипт, тесты фоновой подготовки кэша (2026-12-06/07) |
| [tools/dsp/](tools/dsp/README.ru.md) | Захват обращений к DSP и его линиям прерываний в эмуляторе (2026-12-06) |
| [firmware/](firmware/README.ru.md) | Прошивки радиомодуля Broadcom: где берутся и почему их нет в дереве |
| [release/](release/README.ru.md) | GitHub Release: полный комплект для SD-карты, установщик, [`make_release.py`](release/make_release.py) |
| [`out/`](out/) | Доказательства и метаданные: журналы камерных прогонов, диагностика ЖК, метаданные комплекта r102 ([`out/kit-r102/`](out/kit-r102/)), снимки, метаданные комплекта r103 ([`out/kit-r103-ui/`](out/kit-r103-ui/)), декодерных комплектов ([`out/h264-kits/`](out/h264-kits/)), трасса штатного воспроизведения ([`out/h264-stock-trace/`](out/h264-stock-trace/)), прогоны стенда ([`out/ui-bench/`](out/ui-bench/)) — [docs/artifacts.ru.md](docs/artifacts.ru.md) |
| [docs/](docs/) · [описание](docs/status.ru.md) | Статус, драйверы, сборка, загрузка на камере, грабли, дорожная карта, артефакты, теории ускорения, декодер на камере, скорость SD-карты, комплект r103-ui (RU + EN) |
| [docs/theories](docs/theories.ru.md) | Теории ускорения: пять причин медленной работы, карта ускорителей SoC, загрузка, ядро, видеотракт, DSP, опасные операции, решения владельца |
| [docs/h264-decoder-on-camera](docs/h264-decoder-on-camera.ru.md) | Аппаратный декодер H.264 под Linux на камере: от питания до восьми кадров 4K, теории низкой скорости |
| [docs/sd-card-speed](docs/sd-card-speed.ru.md) | Скорость SD-карты: цепочка причин, патч такта, что показала камера |
| [docs/ui-kit-r103](docs/ui-kit-r103.ru.md) | Комплект linux-r103-ui: изменения, числа QEMU, состояние проверок, файлы комплекта |
| [docs/autoloader](docs/autoloader.ru.md) | «Разгон, Linux вместо T-Kernel, SD-автолоадер и 4:2:2/10 бит/HEVC» — архивная теоретическая работа от 2026-11-15 (RU + EN) |
| [docs/archive/](docs/archive/README.ru.md) | архив исходных отчётов исследований: дословные русские оригиналы и полные английские переводы (адреса, журналы экспериментов, пробы) |

## Как это работает (цепь загрузки)

1. **ПЗУ / DSC BootLoader** (NOR `0x10000000`): если в корне карты (MBR, первый раздел,
   FAT12/16/32 или exFAT) лежит `SAPP*.BIN`, он загружается вместо прошивки. Условия гейта и
   правило кнопок — в репозитории z50-sapp: [what-is-sapp.ru.md](https://github.com/n510z/z50-sapp/blob/main/docs/what-is-sapp.ru.md).
2. **SAPP.BIN** (448 Б) — читает `LNXSTG.BIN` и заводит журнал `BOOTLOG.BIN`.
3. **LNXSTG.BIN** (8 408 Б) — читает `ZIMAGE`/`Z50.DTB`/`INITRD.GZ` через ROM FAT API с CRC32,
   поднимает питание и такты набором `stocknopd` (та же последовательность, что у штатной прошивки
   при старте), стробит клок-домен дисплея (`0x04281030 ← 0x09032C00`, селектор 9 = ЖК), ставит
   службу ранних меток (`0xA0002000`), переключает DDR на 2 ГиБ. Собирается
   `build_sapp_linux.py` из репозитория [z50-sapp](https://github.com/n510z/z50-sapp/blob/main/tools/README.ru.md).
4. **Ядро** Linux 6.1.176 (ревизия `fdb6fcb41cc7…`) входит напрямую — несжатый `Image` без
   распаковщика (сэкономлено ≈8 с), DTB в r2. Ядро 1 выпускается из ROM-парковки `0x04008FF0`
   (метка BABEBABE).
5. **/init (Go)** — монтирует devtmpfs/proc/sys, реплеит последовательность ЖК (1082 записи из
   [`lcd_sequence.txt`](lcd_sequence.txt)), пишет журнал на карту, при наличии `DESK93.SFS` поднимает X-десктоп, затем
   запускает цикл GUI 60 Гц.

Подробно: [docs/boot-on-camera.ru.md](docs/boot-on-camera.ru.md).

Первый кадр на ЖК до подъёма X — заставка рабочего стола (обои [`desktop/wallpaper.jpg`](desktop/wallpaper.jpg)):

![Обои рабочего стола (`wallpaper.jpg`): средневековый воин с мечом и щитом — заставка, которую слой десктопа показывает первым кадром на ЖК до подъёма X (хронология r98 — в z50-cpu-perf).](desktop/wallpaper.jpg)

## Тайминг загрузки

Последний полный замер с метками — run43 (2026-11-23),
[`out/camera-runs/run43-Z50REPORT.TXT`](out/camera-runs/run43-Z50REPORT.TXT) и [`run43-KERNLOG.TXT`](out/camera-runs/run43-KERNLOG.TXT) `[CAM]`:

| Этап | Время | Примечание |
|---|---|---|
| распаковщик: первая инструкция → кэш включён | +7814 мс | устранён прямым `Image` в текущих комплектах |
| kernel.enter → exec /init | 4,50 с | то же ядро в QEMU: 1,15 с (разница ≈ консоль на карту) |
| exec /init → Run /init | 4,66 с | разрыв без строк журнала, не объяснён |
| Run /init → готовность /init | 5,57 с | стартап Go, монтирования |
| первый кадр UI | 15,57 с от kernel.enter | ЖК в r43 ещё не поднимался |
| журнальная PIO-консоль → sdhci | ≈24,5 с | ядро передаёт карту драйверу sdhci-milbeaut |

Поток r75 ([`out/camera-runs/r75-boot.log`](out/camera-runs/r75-boot.log), [`r75-kernel.log`](out/camera-runs/r75-kernel.log)): `init.enter` на +5 с от старта ядра
по журналу `/init`, `lcd.scanout-ready` следующей строкой, selftest двух ядер проходит, USB-консоль
поднимается. В комплекте r102 задержка передачи карты драйверу сокращена параметром
`z50_stages.sd_handover_ms=3000` ([`out/kit-r102/release/board.dts`](out/kit-r102/release/board.dts)) `[STATIC]`; в сводке выше приведён замер r102 init с другим ядром. Для исходного комплекта r102 отдельного замера здесь нет. До r98 карта появлялась в ядре на 25-й секунде
и рабочий стол был готов примерно через 2:10 после включения — разбор — в
[z50-cpu-perf](https://github.com/n510z/z50-cpu-perf/blob/main/docs/sd-card-bottleneck.ru.md) `[CAM]`. План ускорения —
[docs/roadmap.ru.md](docs/roadmap.ru.md).

Бюджет r99–r100 по меткам `/init` `[CAM]`: ядро → `/init` 6,0 с; проверка базового слоя 215 МиБ —
46,6 с; сборка медиа-слоя — 21,5 с; монтирование 3,9 с; старт X — 42,7 с; `x11-ready` ≈ +122 с от
входа в ядро. Комплект r103-ui меняет порядок (образы монтируются до проверки, медиа-слой одним
файлом) — оценка `x11-ready` ≈ 55 с, на камере не измерено; подробности — в
[docs/theories.ru.md](docs/theories.ru.md), раздел 6.

## Быстрый старт для ранних комплектов

### QEMU-стенд (ПК, без железа)

Нужны `qemu-system-arm`, Go 1.22+ (собиралось Go 1.24), Python 3 и пакет Debian
[`linux-image-6.1.0-50-armmp_6.1.176-1_armhf.deb`](https://deb.debian.org/debian/pool/main/l/linux/linux-image-6.1.0-50-armmp_6.1.176-1_armhf.deb)
(SHA-256 `ddd1d8dd0c6beabb9eb96bcfab26549eb30c63331bae31de481ffae4af0e982a`). Ядро и образ
стенда в репозитории не хранятся — они собираются из корня репозитория:

```sh
GOOS=linux GOARCH=arm GOARM=7,softfloat CGO_ENABLED=0 go build -trimpath \
  -ldflags='-s -w' -o out/z50-gui .
python3 pack.py
dpkg-deb --fsys-tarfile linux-image-6.1.0-50-armmp_6.1.176-1_armhf.deb > data.tar
python3 pack_qemu.py data.tar
python3 smoke.py "$(command -v qemu-system-arm)" --profile single
python3 smoke.py "$(command -v qemu-system-arm)" --profile smp
python3 smoke.py "$(command -v qemu-system-arm)" --profile full --card
```

Или [`./run-qemu.ps1`](run-qemu.ps1) (PowerShell): собирает и запускает стенд (два Cortex-A7, 512 МиБ), где тот же
Go-код работает через `/dev/fb0` и evdev.

![Go-оболочка на QEMU-стенде: вкладки System/Input/Bluetooth, «Online CPUs: 0-1», «RAM 38 / 2011 MiB used». Это стенд на ПК, не камера: версию ядра 6.1.0-50-armmp сообщает пакет Debian, на камере исполняется 6.1.176.](out/desktop.png)

*Снимок стенда: оболочка `z50-gui` под ядром Debian на эмуляторе. Снимка экрана камеры с Linux в
репозитории нет.*

Страница Input той же оболочки — в предпросмотре раскладки, свёрстанном на ПК:

![Предпросмотр страницы Input меню «Z50 / Linux», 720x480: выбрана вкладка Input, «Input devices: 0», подсказки «D-pad / stick: move pointer» и «OK / Enter / A: click. Tab: next page.». Это `preview.png` из папки комплекта `linux-r49-native720` (2026-11-27) — раскладка страницы меню, свёрстанная на ПК, не снимок с камеры; проверка на железе по манифесту комплекта ещё не выполнялась.](out/menu-input-preview.png)

**Сборка Go-пакета требует трёх файлов, которых в репозитории нет.** Без них `go build` останавливается
с ошибкой (нет `font.bin`):

- `usb_recovery_linux.go` — сторож USB-гаджета, который вызывает [`main_linux.go`](main_linux.go); единственная копия
  лежит в соседнем репозитории: [`../z50-sapp/usb_recovery_linux.go`](https://github.com/n510z/z50-sapp/blob/main/usb_recovery_linux.go);
- `font.bin` (182 020 Б) и `lcd_reference.bin` (1 036 800 Б) — растровый шрифт и эталонный кадр,
  снятые NKA-приложением [`nka/lcdref.c`](nka/lcdref.c) с работающей штатной прошивки; они внедряются в бинарник
  директивами `//go:embed` в [`ui.go`](ui.go) и [`lcd_diagnostic_linux.go`](lcd_diagnostic_linux.go).

### Ядро и комплект для камеры

Ядро собирается в отдельной Linux-машине с кросс-компилятором `arm-none-eabi-`: чистое дерево Linux
6.1.176 плюс патчи, конфигурация и [`z50-stages.c`](z50-stages.c) из этого репозитория. Комплект для карты собирает
[`build_lcd_release.py`](build_lcd_release.py), но для него нужны файлы, которых в публичных репозиториях нет (образ штатной
прошивки, базовая сборка r48, слой десктопа). Поэтому сборка из исходников пока не воспроизводится
из одних репозиториев; готовый комплект берётся из GitHub Release. Полное описание входов и шагов —
[docs/build.ru.md](docs/build.ru.md).

Комплект r103-ui и декодерные комплекты собирает вариант того же сборщика — [`build_linux2.py`](build_linux2.py)
(в корне репозитория); команда и входы — в [docs/build.ru.md](docs/build.ru.md) и
[docs/ui-kit-r103.ru.md](docs/ui-kit-r103.ru.md), раздел 7.2.

## Родственные репозитории

- [z50-open-gate](https://github.com/n510z/z50-open-gate/blob/main/README.ru.md) — «open gate», хуки и таблицы LUT
- [z50-linux](README.ru.md) — этот репозиторий: Linux на камере
- [z50-qemu-emulator](https://github.com/n510z/z50-qemu-emulator/blob/main/README.ru.md) — эмулятор камеры (Unicorn/QEMU-модель Z50)
- [z50-sapp](https://github.com/n510z/z50-sapp/blob/main/README.ru.md) — SAPP-загрузчик (`SAPP.BIN`, `LNXSTG.BIN`), карточный путь ПЗУ, спасение камеры, `usb_recovery_linux.go`
- [z50-firmware-re](https://github.com/n510z/z50-firmware-re/blob/main/README.ru.md) — реверс прошивки: контейнер, модули, отладка USB
- [z50-ghidra](https://github.com/n510z/z50-firmware-re/blob/main/z50-ghidra/README.ru.md) — проект Ghidra, символы, скрипты анализа
- [z50-apps-menu](https://github.com/n510z/z50-apps-menu/blob/main/README.ru.md) — платформа NKA-приложений и меню приложений штатной прошивки
- [z50-h264-codec](https://github.com/n510z/z50-h264-codec/blob/main/README.ru.md) — аппаратный кодек H.264
- [z50-cpu-perf](https://github.com/n510z/z50-cpu-perf/blob/main/README.ru.md) — производительность CPU и SD-карты, разгон
- [nikon-research-landscape](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/README.ru.md) — обзор ландшафта исследований Nikon
- [z50-firmware-reconstruction](https://github.com/n510z/z50-firmware-reconstruction/blob/main/README.ru.md) — реконструкция модуля EG на читаемом C по проверенным контрактам, карта символов с классами доказательности, образ EG-RECON с самотестами

## Благодарности

Проект стоит на свободном ПО: ядро Linux (включая поддержку Milbeaut M10V в mainline), Go, QEMU,
Unicorn Engine, Debian GNU/Linux, Buildroot, BlueZ, dtc. Метод карточного пути SAPP изучен по работам
WonderLantern (z5-sapp-rescue, z30-sapp); см. благодарности в [z50-sapp](https://github.com/n510z/z50-sapp/blob/main/README.ru.md).

## Лицензия и права

Репозиторий публикуется под свободной лицензией **GNU GPL v3.0 или новее**
(`GPL-3.0-or-later`); текст лицензии — файл [LICENSE](LICENSE) в корне репозитория.
Лицензия покрывает собственные материалы: Go-код, сценарии Python и shell, патчи к
ядру, исходники [`desktop/`](desktop/) и обои рабочего стола, документацию и данные стендов.
Файлы без собственного SPDX-заголовка покрыты лицензией репозитория.

- Файлы с явным заголовком лицензии сохраняют его: [`usbtrace/`](usbtrace/) — SPDX
  `GPL-3.0-or-later` (24 файла); заголовок совпадает с лицензией репозитория.

Файлы, несущие другую лицензию, сохраняют её и не переквалифицируются:

| Файлы | Лицензия | Происхождение |
| --- | --- | --- |
| 19 файлов с заголовком `GPL-2.0`: [`z50-stages.c`](z50-stages.c) и [`z50-stage-led.patch`](z50-stage-led.patch) в корне, [`tools/kernel/z50-stage-led.patch`](tools/kernel/z50-stage-led.patch),
  [`tools/kernel/z50_h264_platform.c`](tools/kernel/z50_h264_platform.c), [`tools/kernel/src/include/linux/z50-stage.h`](tools/kernel/src/include/linux/z50-stage.h), [`tools/research/socionext-lcd/a5-lcd-controller/src/nikon-z50-fb.c`](tools/research/socionext-lcd/a5-lcd-controller/src/nikon-z50-fb.c),
  копии [`z50-stages.c`](z50-stages.c) в [`tools/sapp-sessions/session-2026-11-23-r45/`](tools/sapp-sessions/session-2026-11-23-r45/) и [`session-2026-11-23-r46/`](tools/sapp-sessions/session-2026-11-23-r46/), десять файлов [`tools/sapp-sessions/work-k/`](tools/sapp-sessions/work-k/)
  (фрагменты драйверов Milbeaut) и [`tools/usb-code43-research/fix-2026-11-21/round2/planb/dbgfs_main.c`](tools/usb-code43-research/fix-2026-11-21/round2/planb/dbgfs_main.c) | GPL-2.0 | собственный код для ядра Linux и файлы драйверов ядра; заголовки сохранены |
| [`tools/research/socionext-lcd/a2-emulator/src/encmodel.h`](tools/research/socionext-lcd/a2-emulator/src/encmodel.h), [`encmodel_test.c`](tools/research/socionext-lcd/a2-emulator/src/encmodel_test.c) | GPL-2.0-or-later | собственные файлы, заголовки сохранены |
| 12 файлов в [`tools/research/`](tools/research/), [`tools/sapp-sessions/`](tools/sapp-sessions/) и [`tools/usb-code43-research/`](tools/usb-code43-research/) | GPL-3.0-or-later | собственные файлы, заголовки сохранены |

Сторонние части сохраняют свои лицензии и в дерево не входят: [ядро Linux](https://www.kernel.org/)
(GPL-2.0) — только патчи к нему; [Debian](https://www.debian.org/license) — пакеты для стенда и
десктопа; [Buildroot](https://buildroot.org/) и [BlueZ](http://www.bluez.org/); [QEMU](https://www.qemu.org/)
(GPL-2.0); [Go](https://go.dev/LICENSE) (BSD-3-Clause); [Unicorn Engine](https://www.unicorn-engine.org/)
и [Keystone](https://www.keystone-engine.org/) (GPL-2.0) — используются тестами. Прошивки
Broadcom/Cypress для радиомодуля проприетарны и извлекаются из образа штатной прошивки —
[firmware/README.ru.md](firmware/README.ru.md).

Обои рабочего стола и кадры/иллюстрации исследования (включая кадры, на которых
виден интерьер комнаты) опубликованы под лицензией репозитория по решению
сопровождающих проекта от 2026-12-06.

При повторном использовании материалов необходимо указывать этот репозиторий,
а также оригинальные репозитории и проекты, перечисленные в разделе «Благодарности».

## Первоисточники

workspace: [`линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102) — рабочее дерево проекта: исходники, сценарии, журналы (2026-11-20 — 2026-12-07)
workspace: [`линукс/out/linux-r102`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/linux-r102) — каталог комплекта r102; текстовые метаданные скопированы в out/kit-r102/ (2026-12-05)
workspace: [`линукс/kernel`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/kernel) — патчи, конфигурации ядра и z50-stages.c, скопированы в корень репозитория (2026-11-20 — 2026-12-04)
workspace: [`linux2`](research-2026-12/linux2-r103/) — дерево исходников комплекта linux-r103-ui, стенд QEMU и документы r103 (2026-12-06 — 2026-12-07)
workspace: [`линукс/out`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out) — декодерные комплекты h264-linux-*, трасса штатного воспроизведения, журналы камеры 2026-12-06 — 2026-12-07 (скопированы в out/h264-kits, out/h264-stock-trace, out/camera-runs)
tmp: C:\tmp\z50-h264-build — скрипты цепочки доводки декодера, скопированы в tools/h264-build/ (2026-12-05 — 2026-12-07)
workspace: [`линукс/usbtrace`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/usbtrace) — документы USBTRACE2/3/4 и заметки о состоянии, скопированы в usbtrace/ (2026-11-22 — 2026-11-23)

## Обновление 16.12.2026

Что добавлено после 07.12 и где лежит — [UPDATE-2026-12-16.ru.md](UPDATE-2026-12-16.ru.md). Сводка по всей коллекции — [../GAPS-AUDIT.ru.md](https://github.com/n510z/z50-open-gate/blob/main/collection/GAPS-AUDIT.ru.md).

## Инструкции и каталог документов (16.12.2026)

[GUIDE.ru.md](GUIDE.ru.md) — установка, запуск, игры, сборка; [DOCS-INDEX.ru.md](DOCS-INDEX.ru.md) — все документы по темам.
