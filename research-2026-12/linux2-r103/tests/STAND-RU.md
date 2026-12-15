# Стенд измерения UI на QEMU для Nikon Z50 (linux2)

**Даты:** 2026-12-06/07. Авторы: L-T (стенд и сборщик, раунд «быстрый UI Linux»), L-P (polish
pass), координатор (финальная интеграция: версия v3 гостевого скрипта, §9; загруженный хост, §10).
**Назначение:** сборка комплекта из дерева `linux2` без изменения оригинала и измерение скорости
стола (загрузка, «Настройки», браузер, перетаскивание окна, клик, плеер) на QEMU в одинаковых
условиях «до/после». Итоговые числа — в [`tests\COMPARE-RU.md`](COMPARE-RU.md).

## 1. Сборка комплекта: `build\build_linux2.py`

Собирает полный карточный комплект из дерева `--src` (по умолчанию [`Z:\proshivka\linux2\base`](../base/) —
чистая копия r102), НЕ изменяя его: дерево копируется в локальный scratch, Go-сборка идёт из
копии. Все большие неизменяемые входы читаются по путям из `--inputs-root` (по умолчанию
[`Z:\proshivka\линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102)) и записываются с путём/размером/sha256 в ключ `inputs` в `manifest.json`
комплекта. Ядро НЕ пересобирается: каталог сборки ядра восстанавливается из файлов r102
(`release\zImage`, `ZIMAGE` = Image, `System.map`, `kernel.config`), каждый сверяется по sha256
с manifest r102 до сборки.

Команда релиза (сборка в локальный scratch, ничего на карту не пишется; выход — НОВЫЙ каталог):
```
python -I -X utf8 -u Z:\proshivka\linux2\build\build_linux2.py ^
  --src Z:\proshivka\linux2\src --ddr2g ^
  --bluetoothd C:\tmp\z50-linux2-work\LT\inputs\bluetoothd ^
  --media-single --sd-handover-ms 1000 --kit-name linux-r103-ui ^
  <новый-каталог-вывода>
```
Без `--src` получается байт-в-байт r102 (проверено L-T: INITRD.GZ `bbc0b8ad…`); с `--media-single`
дополнительно появляется `MEDIA93.SFS` (83 763 200 Б, `22a9c5ac…`).
Опции: `--src`, `--inputs-root`, `--kernel-dir`, `--media-single`, `--sd-handover-ms N`
(bootargs, r102 = 3000, допустимо 1000..60000), `--kit-name`, `--desktop-image`, `--media-image`,
`--youtube-library`, `--wifi-report`, `--wifi-tools`, `--settings-image`. Входы и их sha256 —
в [`build\INPUTS-RU.md`](../build/INPUTS-RU.md). Сверка готового комплекта: `python -I -X utf8 -u
C:\tmp\z50-linux2-coord\verify_kit.py <кит>` (10 карточных файлов против manifest).

**Тулчейн:** обрезанный SDK не собирает проект — сборщик сам распаковывает полный SDK
`buildenv\z50-go-sdk\go.zip` (Go 1.24.4) в scratch.

**Что попадает в комплект:** `INITRD.GZ` содержит Go-`/init` и файлы рабочего стола
(`input.py`, `session.sh`, `prewarm.py`, `jwmrc`, `launch.sh`, …) в `/etc/z50-desktop/` — при
загрузке `mount.sh` копирует их в `/opt/z50/` поверх базового образа. Поэтому смена любого
скрипта стола = пересборка комплекта. `DESK93.SFS` — тот же образ r102.

### bootargs r102 (из `release\board.dts`)

`rdinit=/init loglevel=3 printk.devkmsg=on z50log=00000000,000,000 z50led=0x04282020
z50.testcpus=2 z50_stages.pgdump=0 z50_stages.sd_handover_ms=3000 z50_stages.rampd=0
z50_stages.lcd_mode=0 z50.logdev=/dev/mmcblk0p1`. Релиз отличается только `sd_handover_ms=1000`.
Стенд добавляет `console=ttyAMA0 rdinit=/web-probe panic=3` и опирается на журнальные метки init.

## 2. Стенд измерения: `tests\ui_bench.py` + `tests\guest\ui_bench_guest.py`

Один запуск = одна загрузка QEMU. Хост-скрипт строит локальную копию INITRD.GZ, запускает QEMU
`virt` (`-cpu cortex-a7,neon=off,vfp-d32=off,vfp=off -m 1450 -smp 2`), подключает DESK93.SFS
read-only на virtio-blk (`z50.desktop_test=1`), ждёт строку `Z50-UI-BENCH {json}` на консоли и
пишет `result.json`; весь вывод QEMU — в `serial.log`; предел задаёт `--timeout-s`.

**Каждый запуск — строго через блокировку QEMU (один эмулятор на хосте):**
```
python -I -X utf8 -u C:\tmp\z50-linux2-coord\qemu_slot.py run --owner ИМЯ --wait-min 240 -- ^
  python -I -X utf8 -u Z:\proshivka\linux2\tests\ui_bench.py --label <метка> ^
  --out <каталог-прогона> --kernel C:\tmp\z50-linux2-work\LT\inputs\zImage-r102 ^
  --initrd <комплект>\INITRD.GZ --squashfs <комплект>\DESK93.SFS ^
  --media-parts-dir <комплект> --with-media-parts ^
  [--desktop-dir Z:\proshivka\linux2\src\desktop] [--video <MP4>] [--card <exFAT-образ>]
```
Готовая обёртка финальной серии: `sh C:\tmp\z50-linux2-coord\final_runs.sh <r102-1|r102-2|r103-1|r103-2|card-1>`
(каталоги прогонов `C:\tmp\z50-linux2-work\LC\runs\final\<имя>`), сводка в markdown:
`python -I -B -X utf8 -u C:\tmp\z50-linux2-coord\final_summary.py <каталог-прогонов>`.

**Ядро для QEMU — именно `release\zImage` (3 275 888 Б, локально
`C:\tmp\z50-linux2-work\LT\inputs\zImage-r102`); карточный `ZIMAGE` на QEMU молча крутится в
ранней загрузке.** Копия initramfs: по умолчанию kit-cpio пересериализуется без меди-метаданных;
`--with-media-parts` — kit-cpio байт-в-байт + второй cpio (файлы стенда, медиа-части или
MEDIA93.SFS в `/run/z50-log`). Для r102-бейзлайна `--desktop-dir` не указывают (берётся
`base\desktop`); для r103 указывают `--desktop-dir Z:\proshivka\linux2\src\desktop` — файлы того
же дерева `src` перекрывают содержимое комплекта (поэтому для r103-прогонов сверяйте, что дерево
не разошлось с китом: `tree_diff.py`, см. [`KIT-FILES-RU.md`](KIT-FILES-RU.md)).

Гостевой скрипт (версия v3) запускается как `/opt/z50/smoke.py` от uid 1000 из `session.sh`.
Порядок секций и поля `result.json`:

| поле | смысл |
|---|---|
| `boot` | uptime гостя на старте + mtimes `/run/user/1000/{x-display,wm-ready,input-ready,damage}`; метки `stage=desktop.*` хост парсит из serial.log (`elapsed=`) |
| `prewarm_running_at_ready`, `prewarm` | фоновый прогрев кэша r103 (`prewarm.py`, nice 19): работает ли на старте стенда; в ключе `prewarm` — его pid и наработанное процессорное время в восьми точках прогона (у ядра нет `/proc/<pid>/io`) |
| `prewarm_hot_set` | что шаблоны `prewarm.py` реально находят в этом образе: файлы, МиБ по каждому шаблону (пустой шаблон = грел бы впустую) |
| `settings_resident` / `settings_tap_s` / `settings_cold_s` | резидентные «Настройки»: ожидание `WM_STATE = Iconic` и ещё 1,2 с, тап → подъём окна; затем процесс убивается (SIGTERM→SIGKILL, ожидание смерти) и меряется честный холодный запуск |
| `drag`, `drag_early`, `drag_steady` | перетаскивание окна «Настройки» за заголовок JWM: XTest-нажатие в текст заголовка (истинные координаты: `_NET_FRAME_EXTENTS` + XGetGeometry/XTranslateCoordinates), 15 ходов по (−2,+1) через 100 мс, отпускание. `drag` — опрос позиции каждые 20 мс (так мерила первая серия), `drag_early` — 5 мс (обратный ход (+2,−1)), `drag_steady` — 5 мс ещё через несколько секунд. Поля: `window_followed`, `positions_seen_while_held` (сколько разных позиций seen при зажатой кнопке), `move_to_move_ms_median/max` (от записи в FIFO до смены позиции), `damage_generations`, `damage_rects_while_held`, `damage_rect_sizes`, `prewarm_at_start/end` |
| `click_to_damage_ms` | 10 тапов по Gtk.ToggleButton в собственном окне стенда (GTK_CSD=0): `first_ms` — тап → первая перерисовка (отклик на нажатие), `toggled_ms` — тап → callback самой кнопки (окно печатает `time.monotonic()`, часы общесистемные), `done_ms` — конец серии перерисовок (включая CSS-переход кнопки). Медианы и `hits` |
| `settings_focus_s` | тёплый подъём свёрнутого окна по FIFO `open settings 0`, затем закрытие |
| `browser_cold_s` | `launch.sh web` до появления окна, затем закрытие |
| `idle_activity`, `prewarm_finish_s` | если прогрев ещё жив перед простоем: 10 с полного покоя — были ли команды указателя, сколько записей damage и какого размера (что прогрев считает «занятостью»); затем до 90 с ожидания, что он закончится (иначе убивается — `prewarm_finish_s = null`) |
| `idle_cpu` | 20 с без ввода (прогрев уже не работает): дельта utime+stime по `/proc`, Гц=100; топ-12 и сумма |
| `mem_available_kb` | `MemAvailable` |
| `player` | VLC/libvlc 3 (`--no-audio --avcodec-hw=none --vout=xcb_x11`) — клип 6 с играет по кругу из списка в 1 элемент: время до первого кадра, decoded/displayed/lost (пик), `damage_per_s_playback`, `click` — 5 тапов по собственному окну стенда поверх видео (always on top): `toggled_ms` = отклик приложения под нагрузкой декодера; плюс `gst_decode` (GStreamer appsink, `video_timing.py`) |
| `zombies` / `orphan_probe` | процессы в состоянии Z с ppid=1 в конце + проба «сироты» (осознанный зомби под init: r102 оставляет, r103 собирает за ≤20 с) |
| `processes_at_idle` | pid + cmdline всех процессов в простое (отличить python3-хелперы друг от друга) |
| снимки | PNG через Gdk → HTTP-POST на fixture-сервер 10.0.2.2: `1-desktop-ready`, `2-settings-open`, `3-during-drag`, `4-after-drag`. На снимках — обои из комплекта (фотография): перед публикацией в открытый репозиторий нужна приватность-проверка |

`result.json`: `ok`, `mode` (direct/card), `duration_s`, `boot.markers` (wall + `elapsed=` для
base-open / image-verified / media-ready / mount-ready / x11-ready), `bench`, `meta` (пути,
sha256, QEMU-команда), `screenshots`. Код возврата 0 — только если маркер пришёл.

**Ловушки стенда (каждая стоила загрузки QEMU):**
- `xdotool getwindowgeometry` для переподчинённого окна даёт позицию клиента **плюс рамка**
  ((46,122) вместо (44,82) при extents [2,2,40,2]) — пресс «в заголовок» попадал в клиент.
- На узком окне (220 px) центр заголовка — уже кнопка «свернуть»: press минимизировал окно.
- «Клик под видео» по damage ничего не значит: кольцо и так горячо от кадров — только отклик
  самого приложения (`toggled_ms`).
- В libvlc 3 нет `libvlc_media_player_set_playback_mode` (символ не экспортируется) — цикл
  делается через list player.
- `/proc/<pid>/io` в ядре r102 отсутствует: детектор процесса по `/proc/io` всегда говорил «не
  работает». comm у всех хелперов — `python3`, различать по cmdline.
- Первый `click`-образец всегда холодный (78–80 мс) — перед серией идёт прогревочный клик.
- Консольная команда `sh` камеры не разбирает кавычки — в тест-планах команды пишутся без кавычек.

## 3. Базлайн r102 (pristine-комплект; QEMU/TCG)

Прогоны L-T: `tests\baseline-r102\run2` (86,9 с) и `run3` (96,9 с); финальные прогоны версии v3 —
`tests\final-r102\`. Разброс x11-ready 27–37 с — TCG-джиттер; сравнивать по двум прогонам.

## 4. Ограничения эмулятора (честно)

- Абсолютные времена QEMU/TCG ≠ камера (SD нет, кэш в ОЗУ): холодные GUI-старты быстрее камерных.
  Стенд — для сравнения «до/после».
- Простои камеры не воспроизводятся (exmcu-rx, panel-touch, usb-recovery выходят на нереализованном
  железе; LCD-копия не выполняется). Измеренные 5–9 % CPU — только настольная часть.
- Скорость SD отсутствует (карта = virtio-blk в ОЗУ). Выигрыш фонового прогрева на камере (карта
  4 МБ/с) в QEMU не измерим: здесь носитель быстрый, видно только стоимость и «не мешает».
- Реального тача/радио/кнопок/подсветки/звука нет; ввод — XTest через FIFO.
- Задержка «ход → позиция окна» в QEMU — внутренняя реакция JWM; на камере кадр показывает PID 1
  (≤25 к/с), там видно только «успевает ли за кадр».
- Параллельные сборки/компиляции на хосте сильно искажают TCG-числа (пример: idle 6→31 %,
  x11-ready 29→62–80 с). Финальные прогоны — только на свободном хосте.

## 5. Перетаскивание окна: что выяснилось

- Раунд 1 (L-T): пресс в `Y-8` не схватывал заголовок — окно не двигалось. Причина: неверные
  координаты (xdotool + рамка), а не отсутствие рамки.
- Polish pass (L-P): вывод «у „Настроек“ нет рамки JWM, её рисует GTK CSD» **неверен** — рамка
  JWM у окна есть в обоих комплектах (`_NET_FRAME_EXTENTS [2,2,40,2]`); вывод «XTest-drag не тащит
  окно» тоже неверен — стенд жал не туда и в кнопку «свернуть» на узком окне.
- Итог (координатор, прогоны `C:\tmp\z50-linux2-work\LC\probe\`, drag-probe2…7): press на заголовке
  + ходы → окно следует за указателем всё время, пока кнопка зажата; конечная позиция = старт +
  сдвиг указателя; работает притяжение JWM (5 px) к краю экрана и к трею. DragTerm,
  `_NET_WM_MOVERESIZE`, watchdog убраны из стенда.
- Для камеры: код ввода шлёт только `move`, `click` (нажатие + отпускание) и `button` (USB-мышь).
  Тач-«тащить окно пальцем» в Go-коде нет — путь press-drag на камере доступен только с USB-мышью
  (пункт Н-1 в [`docs\02-UI-AND-WINDOWS-RU.md`](../docs/02-UI-AND-WINDOWS-RU.md)).

## 6. Карточный режим (`--card`)

Образ exFAT собирается офлайн (без реальной карты!): python-пакет FATtools, образец —
`C:\tmp\z50-linux2-work\L-P\make_card.py`; в корне образа `DESK93.SFS` + `MEDIA93.SFS` (хеши
финального комплекта), маркер журнала `Z50LINUX/LOG.ENABLE`. Запуск: тот же `ui_bench.py`, вместо
`--squashfs …` — `--card <образ>` (+ `--with-media-parts`: kit-cpio остаётся с меди-метаданными,
MEDIA93.SFS НЕ инжектируется — приходит с карты; `z50.logdev=/dev/vda1`). init монтирует
`/dev/vda1` → `/run/z50-log`, берёт base+media с карты и доходит до `stage=desktop.x11-ready`.
QEMU подключает образ через `snapshot=on` — образ не меняется, реальные карты и
`prepare-card.ps1` по-прежнему запрещены без решения владельца.

## 7. Дополнение r103 (фаза 2, L-T, 2026-12-07)

- Совместимость гостя с damage-кольцом 4084 Б (первое u32 = head).
- Резидентные «Настройки» до замеров (тайм-аут 45 с), `settings_tap_s`, ожидание смерти процесса
  перед холодным запуском.

## 8. Дополнение polish pass (L-P, 2026-12-07) — с поправками координатора

Сделано L-P в `src`: `GTK_CSD=0`, `reaper_linux.go` + хук в `main_linux.go`, правка гонки
prelaunch (session.sh), карточный режим стенда, проба «сироты». Гостевой скрипт L-P (DragTerm,
watchdog, `windowmove`) заменён в v3. Причина «полных прямоугольников damage» найдена координатором:
`XDamageReportNonEmpty` в input.py + дубль записи + лог на событие — исправлено
(`DeltaRectangles`, один Subtract на пачку, без логов), Go-читатель ходит по полосам строк.

## 9. Финальная интеграция (координатор, 2026-12-07): версия v3 стенда

- Перетаскивание: три прогона в одном запуске (20 мс / 5 мс / 5 мс повтор), см. §2.
- Клик: `toggled_ms` (отклик приложения) рядом с `first_ms`; под видео — 5 проб по собственному окну стенда.
- Фоновый прогрев: метки процесса + таблица «что шаблоны находят в образе»; 10 с простоя с подсчётом
  damage-записей (`idle_activity`) перед обычным замером простоя.
- `tests\prewarm_test.py` — юнит-тест `prewarm.py` на хосте (не в эмуляторе):
  `python -I -B -X utf8 -u Z:\proshivka\linux2\tests\prewarm_test.py Z:\proshivka\linux2\src\desktop\prewarm.py`
  — 26 проверок: все куски при тишине, удержание по свежему `last-input` и по кольцу, «мелкие
  перерисовки не считаются», отказ после `MAX_HOLD`, бюджет и реальный счёт байт (в том числе
  число, которое модуль сам отдаёт в `report()`), границы кусков, дедупликация имён, строка
  отчёта. Флаг `-u` обязателен: без него тест падает на проверке «экран занят» из-за
  буферизации вывода.
- `tests\launch_test.py` — юнит-тест сборки зомби запущенных программ (на хосте, без X-сервера):
  `python -I -B -X utf8 Z:\proshivka\linux2\tests\launch_test.py Z:\proshivka\linux2\src\desktop`
  — 3 проверки: `launcher.reap()` опрашивает каждую отслеживаемую программу ровно один раз и
  убирает завершившиеся, пустая таблица запусков допустима, `open()` для чужого ярлыка
  возвращается сразу (см. [`INTEGRATION-RU.md`](INTEGRATION-RU.md) §8.6).
- Прогоны: финальные серии — `tests\final-r102\`, `tests\final-r103-kit5\`,
  `tests\final-card-kit5\` (серия 2 на kit-5) и `tests\final-kit7-loaded-host\` (kit-7,
  загруженный хост, §10); первая серия (стенд v2) сохранена как `tests\final-round1\` только
  для истории. Диагностические прогоны координатора — `C:\tmp\z50-linux2-work\LC\runs\final\r103-diag*`
  (diag3 — кит `-2`, diag4 — `-3`, diag5 — `-4`).
- Юнит-тесты Go на ARM в QEMU (PID 1 = тестовый бинарник, рецепт
  `C:\tmp\z50-linux2-coord\make_test_cpio.py`): 38 PASS, 1 SKIP, 1 не запускался — лог
  `tests\go-tests-arm\tests-serial.log` (числа на момент серии 1). В kit-8 добавлен
  `TestFrameWaitEndsOneIntervalAfterRead` (`src\poll_pause_test.go`): `frameWait` перестаёт
  ждать не позже одного интервала после чтения кадра — 0/100/249 мс после чтения ещё ждёт,
  250 мс и больше — нет (страховка от залипшей линии приёмника MCU,
  [`INTEGRATION-RU.md`](INTEGRATION-RU.md) §8.5).

## 10. Загруженный хост: правило количественных серий

Прогон kit-7 на хосте, загруженном другими сессиями до 97–100 % (03:10–03:32,
`tests\final-kit7-loaded-host\{r103-1, r103-2, card-1}` + `host-load.txt`), показал:

- x11-ready 79–142 с вместо ~20 с на тихом хосте (у r103; джиттер TCG усиливается на порядки);
- два прогона из трёх упёрлись в таймаут стенда 480 с (`--timeout-s 480`, у r103-1 хватило
  321,7 с);
- функционально комплект работает: все три прогона дошли до стола, зомби 0, прогрев во всех
  трёх завершился (`prewarm: … 123 MiB … done`).

Рядом с прогонами пишется журнал нагрузки хоста — сэмплер
`C:\tmp\z50-linux2-coord\host_load.py`: `python -I -B -X utf8 -u C:\tmp\z50-linux2-coord\host_load.py
<файл> <секунды>` — раз в 2 с пишет в файл строку `ЧЧ:ММ:СС busy=<процент>` по всем ядрам
(GetSystemTimes), чтобы прогон можно было пометить «тихий хост» / «загруженный хост».

**Правило:** количественная серия (числа в [`COMPARE-RU.md`](COMPARE-RU.md)) — только при средней загрузке хоста
ниже ~50 %; на загруженном хосте допустима только функциональная проверка «доходит ли до стола».
Серия на kit-8 на тихом хосте повторяется автоматически (каталог
`C:\tmp\z50-linux2-work\LC\runs\final-quiet`, скрипт `C:\tmp\z50-linux2-coord\quiet_series.py`).
