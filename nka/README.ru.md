# nka — трассировщики для штатной прошивки

[English version](README.md)

NKA — формат нативных приложений штатной прошивки EXPEED 6 (карточное
приложение, диспетчеризуемое штатной ОС). Эти небольшие программы на C
выполняются **внутри штатной прошивки** (не под Linux) и записывают
последовательности железа на SD-карту; именно эти записи Linux потом реплеит
(`lcd_sequence.txt`, порядок питания BT в `bluetooth_linux.go`, SDIO-задержки
Wi-Fi, трасса регистров H.264).

| Файл | Назначение |
|---|---|
| [`build.py`](build.py) | сборщик NKA (заголовки/CRC); полная обвязка — в соседнем репозитории `z50-sapp` |
| [`card.c`](card.c), [`test_card.py`](test_card.py) | базовый карточный инструмент |
| [`bt_start_trace.c`](bt_start_trace.c) | порядок старта Bluetooth в стоке (питание, мукс, открытие UART) |
| [`test_bt_trace_ui.py`](test_bt_trace_ui.py) | сверка трассы с ожиданиями UI |
| [`power_trace.c`](power_trace.c) | домены питания / гейты тактирования |
| [`lcdref.c`](lcdref.c), [`build_lcdref.py`](build_lcdref.py) | эталонный кадр ЖК (источник [`out/menu-yyuv.png`](../out/menu-yyuv.png) и дампов `lcd_reference.bin`/`font.bin` в воркспейсе) |
| [`input_capture.c`](input_capture.c) / [`input_capture.py`](input_capture.py), [`touch_capture.c`](touch_capture.c), [`touch_radio.c`](touch_radio.c) | ввод/тач/инвентаризация радио |
| [`wifi_trace.c`](wifi_trace.c), [`wifi_snapshot.c`](wifi_snapshot.c), [`wifi_sample.h`](wifi_sample.h), [`wifi_snapshot.py`](wifi_snapshot.py) | старт Wi-Fi и снимки SDIO (источник задержек r86/r87) |
| [`h264_trace.c`](h264_trace.c), [`h264_trace.py`](h264_trace.py) | трасса регистров аппаратного кодека `0x24070000` |

Дампы-результаты остаются в исследовательском воркспейсе (см.
«Первоисточники»); декодеры — в корне репозитория (`btup_decode.py`,
`extract_wifi.py`, `extract_bt_patch.py`). Связь записей с Linux-драйверами —
[docs/drivers.ru.md](../docs/drivers.ru.md).

## Первоисточники

workspace: [`линукс/nka`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/nka) — исходная папка трассировщиков, скопирована в репозиторий (2026-11-20 — 2026-12-05)
workspace: [`линукс/out`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out) — дампы-результаты прогонов: `out\stock-*-trace*`, `out\camera-runs\stock-*.bin` (в репозиторий не входят)
