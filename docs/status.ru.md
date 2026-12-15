# Статус: проверено против планируемого

> Архив r75–r103, кроме отдельно отмеченных новых замеров. Более поздние опыты с динамиком, DMA, геймпадом и браузером собраны в [README](../README.ru.md).

[English version](status.md)

Каждый факт помечен классом доказательств. Сводная таблица без адресов — в [README](../README.ru.md).

| Метка | Значение |
|---|---|
| `[CAM]` | подтверждено на физической камере (строки журналов, файлы, показания регистров) |
| `[QEMU]` | исполнено настоящим кодом прошивки или ядром в QEMU — не на камере |
| `[UNI]` | исполнено в Unicorn / на стенде с подставными сервисами |
| `[STATIC]` | получено из байтов образа, дизассемблирования, декомпилированного C, исходников и конфигов — не исполнялось |
| `[HYP]` | гипотеза, не проверена |
| `[PLANNED]` | запланировано, не сделано |
| `[SDK]` | документация или исходники вендора того же IP (семейство M10V) |

## Аппаратная база

- CPU: 2 × Cortex-A7 r0p5 @ 400 МГц (постоянно; PLL не найдена ни в загрузчике, ни в EG — скан
  констант CGU, дамп DSC BootLoader и чтение TOP-регистров HWPROBE-4 дали ноль кандидатов)
  `[CAM]` `[STATIC]`.
- Кэши: L1 32K I + 32K D на ядро; **L2 нет**. Предвыборка L1 под Linux включена: ACTLR = `0x6040`
  (L1PCTL=3 + SMP) на обоих ядрах во всех журналах (memcpy 139→398 МБ/с); штатная EG, наоборот,
  обнуляет L1PCTL (`0x1002BCE0`) `[CAM]`.
- **VFP/NEON отсутствуют** (CPACR/NSACR cp10/cp11 RAZ/WI; единственная процедура EG, пишущая CPACR,
  — запрет `0x10035708`); KERNLOG: «VFP support v0.3: not present» (`out/camera-runs/run43-KERNLOG.TXT`)
  `[CAM]` `[STATIC]`. Всё userland — armel soft-float.
- ОЗУ: 2 ГиБ DDR (после `--ddr2g`); SoC — Socionext Milbeaut M-10V «EXPEED 6».
- PMU считает (`BY_PMU=4000` в HWPROBE), но `CONFIG_PERF_EVENTS` выключен `[CAM]` `[STATIC]`.
- Дальнейшие факты о CPU, тактировании и попытках разгона — в исследовании производительности:
  [proven-cpu-facts](https://github.com/n510z/z50-cpu-perf/blob/main/docs/proven-cpu-facts.ru.md),
  [overclock-dead-ends](https://github.com/n510z/z50-cpu-perf/blob/main/docs/overclock-dead-ends.ru.md).

## Проверено на камере

| Подсистема | Факт | Доказательство |
|---|---|---|
| Загрузка с карты | SAPP-гейт в ПЗУ, FAT12/16/32 + exFAT, MBR, первый раздел | r48+; файлы r102 доставлены на карту по USB и сверены — [`out/camera-runs/r102-usb-install.txt`](../out/camera-runs/r102-usb-install.txt) `[CAM]` |
| SMP | оба ядра; ядро 1 выпускается из ROM-парковки `0x04008FF0` (BABEBABE) | r75 `stage=selftest.pass cpus=2` — [`out/camera-runs/r75-boot.log`](../out/camera-runs/r75-boot.log), [`r75-kernel.log`](../out/camera-runs/r75-kernel.log) `[CAM]` |
| ОЗУ 2 ГиБ | «Linux RAM: 58 / 2001 MiB used» | r75 `[CAM]` |
| ЖК-картинка | YYUV 720x480, scanout `0xDFC00000`, реплей 1082 записи | r75 `stage=lcd.scanout-ready`; r102 `lcd-init PASS` — `out/logs/lcd-*`, [`out/camera-runs/verified-lower-map-lcd.txt`](../out/camera-runs/verified-lower-map-lcd.txt), [`r102-nv16-camera.txt`](../out/camera-runs/r102-nv16-camera.txt) `[CAM]` |
| USB-консоль | CDC ACM ttyGS0 (исправление: бит 3 в `0x2B000004` = EXIU EISRCSEL) | все декабрьские журналы; заметка r45 в [`out/kit-r102/manifest.json`](../out/kit-r102/manifest.json) `[CAM]` |
| Установка файлов по USB | `bt_console.py install`, sha256 каждого файла, затем power cycle | [`out/camera-runs/r102-usb-install.txt`](../out/camera-runs/r102-usb-install.txt) `[CAM]` |
| Wi-Fi | wlan0, DHCP, DNS, HTTP (Go-клиент) | `out/camera-runs/r92-wifi-internet.txt` (2026-12-04) `[CAM]` |
| Кнопки (EX MCU) | события клавиш, семейство 1 | r75 `stage=radio.wait-for-input-and-usb` `[CAM]` |
| SD-журнал | KERNLOG.BIN пишет само ядро через PIO SDHCI до передачи карты драйверу | run43 [`out/camera-runs/run43-Z50REPORT.TXT`](../out/camera-runs/run43-Z50REPORT.TXT) `[CAM]` |
| Локальное видео на камере | VLC с программным декодером: 192 декодированных кадра за 33,6 с, первый кадр на 12,2 с, массовые пропуски («computer too slow») | [`out/camera-runs/r100-hardware-local-video.txt`](../out/camera-runs/r100-hardware-local-video.txt) `[CAM]` |
| Вывод NV16 на ЖК | кадры тестовых клипов приняты слоем видео (`NV16-PASS`) | [`out/camera-runs/r102-nv16-camera.txt`](../out/camera-runs/r102-nv16-camera.txt) `[CAM]` |
| Рабочий стол X | запускается, медленно: r98 — `desktop.x11-ready` на ≈2 мин 06 с после включения; свежий прогон 2026-12-07 (прежний init r102 на ядре с драйвером декодера) — `desktop.x11-ready` на 133,7 с от старта ядра (1 мин 57 с от начала этапа рабочего стола) | [`out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt`](../out/camera-runs/boot-ui-sd-ed3da380-1796600576808737400.txt); хронология r98 — в [sd-card-bottleneck](https://github.com/n510z/z50-cpu-perf/blob/main/docs/sd-card-bottleneck.ru.md) `[CAM]` |
| H.264 | 2,1 кадр/с — результат раннего аппаратного теста 6–7 декабря. После настройки тактов время от подачи до готовности кадра в двух сериях по 8 кадров соответствует 42,1 кадр/с без вывода. | [Замеры и логи](dec2026/4K-PLAYBACK.ru.md) `[CAM]` |
| Хронология r99–r100 | `x11-ready` ≈ +122 с от входа в ядро: проверка базового слоя 46,6 с, сборка медиа-слоя 21,5 с, старт X 42,7 с | [theories.ru.md](theories.ru.md), раздел 6 `[CAM]` |
| Bluetooth: UART + patchram | UART_2 напрямую с A7, ARM926 в сбросе; все записи патча и запросы после запуска на 115200 с RTS/CTS (r82) | r77–r82; записи в [`out/kit-r102/manifest.json`](../out/kit-r102/manifest.json) (отдельных журналов BT в репозитории нет) `[CAM]` |
| Тайминги загрузки | run43: см. [boot-on-camera.ru.md](boot-on-camera.ru.md) | `out/camera-runs/run43-*` `[CAM]` |

![Эталонный кадр ЖК: меню штатной прошивки («MOVIE SHOOTING MENU»), 720x480. Снят NKA-приложением LCDREF внутри работающей штатной прошивки 2026-11-27 и хранится как `out/menu-yyuv.png`. Это не снимок Linux: кадр показывает формат панели (YYUV), который Linux затем реплеит. Фотографии экрана с Linux в репозитории нет.](../out/menu-yyuv.png)

Страница Input того же меню — в предпросмотре раскладки, свёрстанном на ПК:

![Предпросмотр страницы Input меню «Z50 / Linux», 720x480: выбрана вкладка Input, «Input devices: 0», подсказки «D-pad / stick: move pointer» и «OK / Enter / A: click. Tab: next page.». Это `preview.png` из папки комплекта `linux-r49-native720` (2026-11-27) — раскладка страницы меню, свёрстанная на ПК, не снимок с камеры; проверка на железе по манифесту комплекта ещё не выполнялась.](../out/menu-input-preview.png)

## Проверено в QEMU — не на камере

- X-десктоп: Xvfb + JWM + WebKit, `x11-ready` на +45 с (r93/r94) `[QEMU]`;
- HID-спаривание клавиатуры, мыши и геймпада (r83/r94) `[QEMU]`;
- VLC и видео-конвейер десктопа (r96–r99) `[QEMU]`;
- smoke-набор `smoke.py` (single/smp/full, карточное испытание, сценарии exFAT) `[QEMU]`;
- комплект linux-r103-ui: загрузка, перетаскивание окна за заголовок (15 из 15 позиций), клик,
  «Настройки» по тапу 0,24 с, сборщик зомби, 38 Go-тестов как PID 1 — серия 2 стенда на сборке
  kit-5 `[QEMU]`; окончательная сборка kit-7 без прогонов — [ui-kit-r103.ru.md](ui-kit-r103.ru.md)

## Не работает, не начато или не подтверждено

| Пункт | Состояние | Что известно |
|---|---|---|
| HDMI | не работает: домены запаркованы | блоки `0x2016C000`/`0x2017F800`/`0x20160600`, IRQ 132/133, IFS=2; план из 8 шагов — в [roadmap.ru.md](roadmap.ru.md) `[STATIC]`; открытый вопрос — свой ли экземпляр JDSDISP у HDMI |
| Звук в r102 | без драйвера. [Поздние опыты](../README.ru.md) | в [`out/kit-r102/release/kernel.config`](../out/kit-r102/release/kernel.config) и DT нет ни одной звуковой опции; IRQ 135/136 AUDIO_IF `[STATIC]` |
| ШИМ-подсветка | нет | счётчик таймера `0x2C01110C` не идёт; яркость сейчас = GPIO p9 b1 на максимум; различия канала 0 сток/Linux известны (`+0x24`, `+0x30`) `[CAM]` `[STATIC]` |
| Захват сенсора | ничего в Linux | весь тракт известен по статике (порт `0x2C0A0800`, захват `0x20060000`, IMP `0x20380000`, слоты DDR); остров 3 (захват) выключен загрузчиком; стратегии A–D — в [roadmap.ru.md](roadmap.ru.md) `[STATIC]` `[PLANNED]` |
| Сенсорная панель в r95 | воркер в дереве ([`panel_touch_linux.go`](../panel_touch_linux.go)), комплект r95 собран | на камере не подтверждён `[HYP]` |
| Интернет из программ десктопа | не подтверждён | r100: три HTTP-запроса завершились по таймауту (curl rc=28) — [`out/camera-runs/r100-hardware-internet.txt`](../out/camera-runs/r100-hardware-internet.txt); проверка Go-клиентом в r92 проходила `[CAM]` |
| YouTube на камере | не работает | r100: тест упал с `RuntimeError: field is not writable` в `browser.py` — [`out/camera-runs/r100-hardware-youtube.txt`](../out/camera-runs/r100-hardware-youtube.txt) `[CAM]` |
| VSYNC / двойной буфер | нет | один буфер, IRQ 111 не обрабатывается, RPGEN не используется `[CAM]` |
| Разгон | нет проверенного пути | CPU-PLL не найдена; см. [overclock-dead-ends](https://github.com/n510z/z50-cpu-perf/blob/main/docs/overclock-dead-ends.ru.md) `[CAM]` `[STATIC]` |
| Вывод 4K 29,97 без пропусков | В полном прогоне пропущено 97 из 501 кадров. | [Замеры и логи](dec2026/4K-PLAYBACK.ru.md) `[CAM]` |
| GEVG (2D-ускоритель) | на камере не запускался | база `0x20180000`, порты подачи `0x10D0`/`0x10E0`, IRQ SPI 97–99; регистр питания не найден; подача списков сверена в Unicorn `[UNI]` `[STATIC]` — [theories.ru.md](theories.ru.md), раздел 4.1 |
| Питание BT-модуля через EX MCU | не включается | MCU не отвечает на семейство `0x11` — [pitfalls.ru.md](pitfalls.ru.md), п. 6 `[CAM]` `[STATIC]` |

## Несовпадения конфигурации ядра

В `out/kit-r102/release/kernel.config`: `CC_OPTIMIZE_FOR_SIZE=y` (-Os), `THUMB2_KERNEL` выключен,
`PREEMPT_NONE`, `PERF_EVENTS` выключен, `VFP=y`/`NEON=y` (хотя железа нет), `MEDIA_SUPPORT`/`DRM`
выключены (план — аппаратный декодер) `[STATIC]`. Обязательные опции при сборке комплекта проверяет
`build_lcd_release.py`. Целевая конфигурация и пакет скорости — в [theories.ru.md](theories.ru.md),
раздел 8; обязательные опции при сборке комплекта проверяют `build_lcd_release.py` и `build_linux2.py`.

## Чего мы не знаем

1. Связь «такт ЖК ↔ остров захвата (группа 3)» и поля CLKSEL3/4 — только опыты `[HYP]`.
2. Источник такта канала 0 ШИМ (селектор 0x00) и регистр яркости подсветки `[HYP]`.
3. Какому PLL соответствует бит 4 слова `0x0426A000` (EG это слово не читает) `[HYP]`.
4. Смысл `+0x08` и бита 4 блока `0x04287000`; движок `0x20070000`, блок `0x20205000` `[HYP]`.
5. Базы JPEG-кодека и аудио — только имена IRQ, адреса не найдены; база декодера H.264 известна
   (`0x24070000`, SPI 78), но не найдены его домен питания в контроллере PMU и причина низкой
   скорости `[STATIC]` `[HYP]`.
6. Полный тайминг загрузки r9x на камере с временами printk (свежий прогон r95/r102 с метками).
7. Обработчик семейства `0x11` в EX MCU `[STATIC]`.
8. Как сократить пропуски при чтении 4K с SD? [Замеры и логи](dec2026/4K-PLAYBACK.ru.md)
9. Истинная опорная частота SD-хоста и причина расхождения 4,5 и 11 МБ/с —
   [sd-card-speed.ru.md](sd-card-speed.ru.md) `[HYP]`.
10. Номер прерывания кадровой развёртки дисплея: 79 или SPI 111 `[HYP]`.

## Первоисточники

workspace: [`linux2/docs`](../research-2026-12/linux2-r103/docs/) — документы r103: индекс, загрузка, ускорители, ядро, измерения и решения (2026-12-06 — 2026-12-07)
