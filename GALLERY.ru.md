# z50-linux · галерея: Linux на Z50

[English](GALLERY.md) · инструкция — [GUIDE.ru.md](GUIDE.ru.md)

Экран Linux на камере и на стенде QEMU.

Метки: `[CAM]` — снято или измерено на камере, `[QEMU]` — настоящая прошивка в эмуляторе, `[UNI]` — настоящий ARM-код на стенде Unicorn/ПК, `[STATIC]` — расчёт, модель или макет без запуска. Картинки лежат в репозитории, здесь только ссылки на них.

## 1. `[CAM]` Плеер под Linux на камере

<img src="research-2026-12/linux3/runs/gevg-lab/player_lch_live.png" width="640" alt="player_lch_live.png">

Кадр плеера под Linux, снятый из буфера экрана камеры: 720×405, цвета верные; 3 круга по 8 кадров без ошибок (журнал linux3, док 04).

## 2. `[QEMU]` Рабочий стол r103 с «Настройками»

<img src="out/ui-bench/r103-1/2-settings-open.png" width="640" alt="2-settings-open.png">

Рабочий стол r103: открыты «Настройки» (стенд `tools/ui-bench`, числа эмулятора, не камеры).

## 3. `[QEMU]` Перетаскивание окна

<img src="out/ui-bench/r103-1/3-during-drag.png" width="640" alt="3-during-drag.png">

Тот же стенд: окно во время перетаскивания.

## 4. `[STATIC]` Меню «Z50 / Linux» с вкладкой Bluetooth

<img src="out/menu-input-preview.png" width="640" alt="menu-input-preview.png">

Меню «Z50 / Linux»: вкладки System, Input, Bluetooth. Это макет страницы, свёрстанный на ПК (комплект linux-r49-native720), не снимок с камеры.

---

Ещё: `out/ui-bench/` (прогоны r102/r103), `research-2026-12/linux3/runs/` (лаборатория вывода видео). Снимков игр (NES/SNES/Sega) и подключения Wi-Fi с экрана камеры в коллекции нет — их стоит добавить при следующем прогоне на камере.
