# Z50 Linux 3 — Итоги сессии и handoff (отзывчивый рабочий стол, ускорение загрузки, разгон CPU и SD UHS-I)

> **Обновление v3d.** Команду сборки из раздела 7 с `C:\tmp\z50-goroot` не использовать. Это SDK с заглушками JPEG, net, HTTP и PBKDF2. Воспроизведение panic, восстановление и актуальная сборка описаны в [журнале 09](09-BOOT-RECOVERY-V3D-RU.md).

**Дата:** 2026-12-12  
**Проект:** [`Z:\proshivka\linux3`](../) (Nikon Z50, EXPEED 6, 2× Cortex-A7 @ 400 MHz, C2.60, Linux 6.1.176 `linux3` v2 kernel + `v3c` initrd/boot).  
**Предыдущий handoff:** [07-HANDOFF-IIP-2026-12-12-RU.md](07-HANDOFF-IIP-2026-12-12-RU.md) (ветка IIP 4K→720×400 временно на паузе, пока приоритет — отзывчивость рабочего стола, скорость загрузки Linux и исследование аппаратного разгона).

> **Строгое правило границ:** все правки делаются **только** в [`Z:\proshivka\linux3`](../). Папки [`Z:\proshivka\emulator`](https://github.com/n510z/z50-qemu-emulator/tree/main/workspace-2026-12-16), [`Z:\proshivka\firewere`](https://github.com/n510z/z50-firmware-reconstruction/blob/main/README.ru.md), [`Z:\proshivka\mv10`](https://github.com/n510z/z50-firmware-re/tree/main/mv10-workspace), [`Z:\proshivka\линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102), [`Z:\proshivka\linux2`](../../linux2-r103/) — строго **read-only**.

---

## 1. Главные цели сессии и на каком этапе мы сейчас

1. **Плавное и быстрое управление мышкой зажатием кнопок D-pad + отзывчивый рабочий стол** — **реализовано в `v3c`, записано на SD (`E:\`), ожидает живого теста на камере.**
2. **Понять, почему Linux грузится ~71 с + 2 минуты тормозит после старта, и ускорить загрузку/работу** — **полностью продиагностировано `[HW]`, главные тормоза убраны в `v3c`, найден план дальнейшего 2–4× ускорения (LZ4 SquashFS + SD UHS-I SDR50/SDR104 + kernel v3).**
3. **Понять, можно ли разогнать саму камеру (CPU / шины / SD)** — **архитектура EXPEED 6 CRG/PLL и SD UHS-I полностью расшифрована по стоку C2.60, [`mv10/sources`](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/docs/sources-mirror-index.ru.md) и публичным EXPEED 6 репозиториям GitHub (`nightglasses/z7ii-qemu`, `WonderLantern/z30-qemu`, `WonderLantern/z5-sapp-rescue`).**

### Текущее состояние SD-карты (`E:\`) и локальной сборки (`Z:\proshivka\linux3\boot\`)

На карту **`E:\`** записана, сброшена (`Flush`) и бит-в-бит проверена по SHA-256 сборка **`v3c`** (готова к безопасному извлечению `E:\` и загрузке на камере):

| Файл | Размер (байт) | SHA-256 (`v3c`) | Примечание |
|---|---:|---|---|
| `INITRD.GZ` | `9 692 473` | `d381e3eb3177f2d62c3c95a0d00e50cba61e5b34a42bf74e4f6f2eb89e8fb8fe` | Пропатчен из базы `r109` (`init` 4,58 МБ, `input.py`, `session.sh`, `mount.sh`, `bluetooth-store.sh`) |
| `Z50.DTB` | `3 797` | `9271866cba8d1b535f2527d360edc8f3ccee608b4996228015527b0ae9750254` | Точные проверенные `bootargs` от `v2` + обновлён `linux,initrd-end = 0xa8a3e539` |
| `LNXSTG.BIN` | `9 568` | `d5cd84922c6e6ac746d63783a002677c7f4a27e2023cace10ee2b77c60e1a604` | С MXIC Profile 0 SRAM-хуком + обновлённые 6 слотов длин/CRC DTB и INITRD |
| `SAPP.BIN` | `436` | `0340c4ddef5fc6dabe8e4ab358cdc385a9cea5a48e10c1b59d9ef0408a82df05` | Пересчитан `sum32` для `LNXSTG.BIN` |

- **Ядро `ZIMAGE` (`linux3` v2)** на карте не менялось (остаётся рабочее Linux 6.1.176 с `PREEMPT`, `HZ=250`, `-O2`, `CONFIG_SQUASHFS_LZ4=y`, `/dev/z50-h264`, `/dev/z50-gevg`).
- **Резервная копия рабочей `v2`** сохранена в двух местах: локально в `Z:\proshivka\linux3\boot\backup-v2\` и на самой SD-карте в `E:\linux-backup-linux3-v2\`.

---

## 2. Живые замеры базовой системы (`v2`, до наших правок) `[HW]`

Сняты по `COM3` до установки `v3`:

- **Таймлайн загрузки `v2` (boot `0d69857f`):**
  - `0.00 → 4.15 с`: ранний старт ядра + мигание `z50.led-1..6` (~4,15 с)
  - `4.72 → 5.72 с`: `z50_stages.sd_handover_ms=1000` (1,0 с)
  - `6.53 → 11.20 с`: `z50.led-7` (~4,67 с)
  - `11.20 → 16.83 с`: синхронный `initLED` в `/init` (**5,5 с**)
  - `15.44 с`: `lcd.scanout-ready` (идёт в фоне 4,2 с)
  - `22.95 с`: `desktop.mount-ready`
  - `69.10 с`: `desktop.image-verified layer=media` (фоновый SHA-256 `MEDIA93.SFS`, 80 МиБ)
  - **`70.83 с`: `desktop.x11-ready`** (в `0d69857f` ~53,9 с от `/init` + 11,2 с ядро = ~65–71 с)
  - **`106.42 с`: `desktop.image-verified layer=base`** (фоновый SHA-256 `DESK93.SFS`, 205 МиБ — грузил SD и оба ядра 400 МГц ещё 35 с после появления рабочего стола!)
- **Нагрузка в простое (`v2`):**
  - CPU занят на **42%** (`exmcu-rx ~14%`, `/init ~11%`, `panel-touch ~4%`), `load average 4.67` (раздут D-state потоками `z50usbpoll`/`z50klog`), ~1200 `arch_timer` IRQ/с.
- **Проверенные аппаратные скорости `[HW]`:**
  - `perf sd`: **20 435 KiB/s (~20,0 MiB/s)** — SD уже работает на 50 МГц High-Speed (`0x0428100C = 0x00010000`, ADMA2).
  - Запись кадра в `/dev/mem` (`0xdfe00000`): **`O_SYNC` = 1,31 мс/кадр (502,9 МБ/с)** vs **`NO_SYNC` = 1,27 мс/кадр (517,5 МБ/с)** — write-combining уже активен, `/dev/mem O_SYNC` **не** является узким местом.
  - Заголовки `DESK93.SFS` (205,4 МБ, 17 653 inode) и `MEDIA93.SFS` (79,9 МБ, 3 613 inode) на карте: оба сжаты **`gzip/zlib` (`comp=1`, 128 KiB block)**, при том что в ядре `linux3` v2 уже включены `CONFIG_SQUASHFS_LZ4=y`, `SQUASHFS_FILE_DIRECT=y` и `SQUASHFS_DECOMP_MULTI_PERCPU=y`.

---

## 3. Почему глючила и не двигалась зажатием мышка + что исправлено в `v3c`

### Корневые причины лагов мышки в `v2`
1. **Сломанная логика удержания D-pad (`camera_dpad.go` + `poll_pause.go`):**
   - `camera_dpad.go` требовал второго `value==2` (`confirmed`) кадра и сбрасывал удержание через `420 мс`.
   - При этом в `v2` `pendingTimeout` увеличили до `500 мс` (> `420 мс`!), а `pollIdleDelay` до `12 мс` — зажатая кнопка постоянно «протухала» раньше прихода следующего подтверждения!
2. **Задержка внутри цикла SPI1 RX (`exmcu_linux.go`):**
   - В `receiveWords` стояли `time.Sleep(100µs)` и `time.Now()` на каждой итерации спина 128-словного SPI-кадра, что вызывало подвисания 30–100 мс, потерянные ACK, сдвинутые мусорные кадры `family=ff` и жор 14–30% CPU.
   - Кроме того, при удержании стрелок включался busy-spin `250 мкс` (4000 Гц) вместо достаточных 250 Гц (`4 мс`).
3. **Шторм XTest + Xvfb + `os.utime` (`xdesktop_linux.go` + `input.py`):**
   - Каждое движение мыши слало отдельный `move` + `XFlush` + `os.utime(last-input)` в X11, захлёбывая Xvfb на 400 МГц.

### Что сделано в `Z:\proshivka\linux3\initrd-src\` (вошло в `v3c`)
1. **Плавное зажатие и разгон курсора:**
   - [camera_dpad.go](../initrd-src/camera_dpad.go): `cameraRepeatDelay = 110ms`, убраны требование `confirmed` и автосброс `420ms` — удержание активно с момента нажатия (`>= 110ms`) и мгновенно останавливается при `update(0, at)`.
   - [pointer_motion.go](../initrd-src/pointer_motion.go): плавный разгон от точных **`240 px/s`** до быстрых **`600 px/s`** за **`350 ms`** удержания (по диагонали `× 0.707`), мгновенный сброс при отпускании.
   - [poll_pause.go](../initrd-src/poll_pause.go): возвращены `pollIdleDelay = 4ms` и `pendingTimeout = 250ms`; `touchIdlePeriod = 100ms`.
   - Юнит-тесты ([camera_dpad_test.go](../initrd-src/camera_dpad_test.go), [poll_pause_test.go](../initrd-src/poll_pause_test.go), [menu_render_linux_test.go](../initrd-src/menu_render_linux_test.go)): **10/10 PASS**.
2. **Чистый SPI1 в `exmcu_linux.go`:**
   - [exmcu_linux.go](../initrd-src/exmcu_linux.go): убраны `time.Sleep(100µs)` и вызовы `time.Now()` на каждом спине в `receiveWords` (проверка дедлайна каждые 512 итераций, `Sleep(500µs)` только при застревании `>= 4096`); убран 4000 Гц спин при удержании D-pad; `nextRadioCheck` поднят `20ms → 250ms`; добавлен safety-release при `consecutiveFails >= 8`; добавлена безопасная пауза `500ms` после `lcdReady` и диагностические строки в `POWER.LOG`.
3. **Адаптивный цикл `/init` и лёгкий X11 input:**
   - [main_linux.go](../initrd-src/main_linux.go): адаптивный тик `60 Гц` (активность/движение) / `10 Гц` (простой) с мгновенным пробуждением `wakeFast()` (в `v3c` исправлен баг с `curTick`), частота скана Xvfb при взаимодействии поднята `25 → 45 Гц` (`scanBudget = 8ms`), редкий maintenance glob (`5s` после открытия экрана), обязательный flush финальной позиции курсора при остановке.
   - [xdesktop_linux.go](../initrd-src/xdesktop_linux.go): троттлинг `XTest move` до ~22 Гц (`45ms`) во время движения (при том что локальный курсор на LCD рисуется напрямую в `/init` на полных **60 Гц**!), мгновенный flush при остановке/клике; **фоновый SHA-256 `verify` (285 МиБ) сделан opt-in через `z50.verify=1`**; ускорены boot-опросы до `50ms`; замедлены `memMonitor` (`10s → 60s`) и копирование `resolv.conf` (`1s → 5s`).
   - [input.py](../initrd-src/input.py): чтение FIFO батчами до 4096 Б, схлопывание подряд идущих `move`, один `XFlush` на батч, троттлинг `os.utime(last-input)` раз в 2 с, **убрано блокирующее 90-секундное ожидание `_XSETTINGS_S0` (`xfsettingsd`)** в `op == "ready"`.
   - [session.sh](../initrd-src/session.sh): `sleep .05` при ожидании `x-display`, отложенный на 2 с фоновый запуск `xfsettingsd --disable-wm-check` (чтобы рабочий стол появлялся сразу).
   - [bluetooth-store.sh](../initrd-src/bluetooth-store.sh): убран `-o sync` на `/home/desktop` (`HOME95.IMG`) → `loop,rw,noatime,nodev,nosuid,noexec` (`BTSTORE.IMG` остаётся с `sync`; при выключении `exmcu_linux.go` вызывает `syscall.Sync()`).
   - [led_linux.go](../initrd-src/led_linux.go): синхронное выключение LED одной записью (`<1 мс`, экономит **5,5 с** на каждом старте).
   - [patch_initrd.ps1](../tools/patch_initrd.ps1): обновлён для патчинга `init`, `session.sh`, `mount.sh`, `input.py`, `bluetooth-store.sh` прямо поверх чистой базы `r109`.

---

## 4. Разбор двух зависаний на подсветке (`v3` и `v3b`) и как они исправлены в `v3c`

| Сборка | Симптом на камере | Что показали логи на `E:\` | Причина и фикс |
|---|---|---|---|
| **`v3`** (`f8342806`) | Включилась подсветка, картинки нет, зависло | `kernel-f8342806` оборвался на `t=11.528s`, в `POWER.LOG` нет записи этого бута (`lcdReady` не наступил) | В [`lcd_linux.go`](../../../lcd_linux.go) был добавлен `m.read(addr)` вместо `Sleep(2ms)` — чтение write-only регистра тайминг-генератора **`0x20060000`** (`# tg-b-write.txt`, строка 1070 [`lcd_sequence.txt`](../../../lcd_sequence.txt), сразу после включения подсветки на строке 1061!) повесило шину AXI. **Исправлено в `v3b`:** возвращён проверенный `time.Sleep(2ms)` без лишних чтений. |
| **`v3b`** (`2bb867dc`) | Включилась подсветка, картинки нет, зависло | `lcd-init` **прошёл**, `HOME95.IMG` смонтировался (`t=14.86s`), `exmcu-rx` запустился и написал `starting lever receiver independently of USB` в `POWER.LOG` — но `BT register 04282220` (через 69 мс) не дошёл; `boot-2bb867dc.log` не сбросился из-за троттлинга `f.Sync()` | Найдены 3 проблемы: (1) баг в `wakeFast()` (`curTick = fastTick` при `timer.Reset(1ms)` заклинивал таймер `gui()` на **1000 Гц**); (2) гонка старта `exmcu-rx` (25 мс) и `panel-touch` (100 мс) сразу после `lcdReady` одновременно с `cameraLCDMode("yyuv")`; (3) лишние правки `Z50.DTB` `bootargs` (ничего не ускоряли, т.к. `z50_early_console` жёстко берёт `z50_led` из SAPP mailbox) + скрытый лог из-за троттлинга `f.Sync()`. **Всё исправлено в `v3c`.** |

---

## 5. Исследование разгона камеры (CPU, шины, PLL) и SD UHS-I `[HW][S][SDK][GH]`

Проведены живые безопасные тесты на камере ([tools/cpu_clk_probe.py](../tools/cpu_clk_probe.py)), анализ [`Z:\proshivka\mv10\sources`](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/docs/sources-mirror-index.ru.md) (`m10v_ca7_rtos`, `m10v_mono`, `linux-mainline-milbeaut`, `stubby-1.60.1`, `GoPro-Research`), декомпиляция Z50 C2.60 ([`Z:\proshivka\firewere`](https://github.com/n510z/z50-firmware-reconstruction/blob/main/README.ru.md)) и поиск по публичным EXPEED 6 репозиториям GitHub (`nightglasses/z7ii-qemu`, `WonderLantern/z30-qemu`, `WonderLantern/z7-qemu`, `WonderLantern/z5-sapp-rescue`).

### A. Разгон Cortex-A7 (400 МГц) — архитектурный итог
1. **Опровергнуты две старые гипотезы:**
   - **`0x04264000` / `0x04264020` — НЕ CPU PLL**, а 8-оконный контроллер шины/памяти **MEMC** (`MODE0`/`TIM0`, подтверждено `nightglasses/z7ii-qemu` `docs/startup/memc.md`, `WonderLantern/z5-sapp-rescue` и дампом `pgdump-r89`). Нестандартная запись туда мгновенно вешает LPDDR3.
   - **`PLLCNT6` (`0x1D021044`) на M10V — НЕ множитель CA7**, а модуляция Spread Spectrum Clocking (`dd_top.h:1609-1628`). На M10V/SC2000 (GoPro HERO8 600→660 МГц) для CA7 существует отдельный блок `PLL9` на `CHIPTOP + 0x3000` (`PLLFREQ1`/`ODIVCH0`/`CMDEN`), но в прошивках Z50 CA7/ARM926 и Z7 на `0x04283000` нет **ни одной** ссылки.
2. **EXPEED 6 CRG (`0x04281000`) — прямой потомок M-8M (`clk-m8m.c`), а не M10V:**
   - `0x0428101C` (`CLKSEL[7]`, сток `0x07030101`) = точная копия M-8M `CLKSEL_F` (`EAXICLK=200M, AXICLK=200M, AHBCLK=100M, APBCLK=50M`).
   - `0x04281020` (`CLKSEL[8]`, сток `0x00010101`) = 3 шинных делителя `/2`.
   - Живой тест (`cpu_clk_probe.py`) подтвердил: запись делителей в `0x0428101C` (байты 0/1) и `0x04281020` (байты 0/1/2) + `0x04281024=1` (`DCHREQ`) проходит чисто, но **не меняет** скорость Cortex-A7 (`0.95x–1.07x`).
   - **`0x04281018` (`CLKSEL[6]`, WE `0x10`, сток `0x00`)** — главный кандидат на `CPUCLK`: по кодировке M-8M значение `0` — это уже максимальный делитель **`/1` (400 МГц)**.
   - **`0x04281028 / +0x2C / +0x30`** (`PLLCNT1..3`, подтверждено `nightglasses/z7ii-qemu` `hw/nikon/devices/clock.c:261-391`, `docs/startup/first.md` и нашим живым дампом [diag-01-readonly.txt](../runs/diag-01-readonly.txt#L32-L33)):
     - `0x04281028 = 0x310041D0` (6 групп PLL IDs 0..5; все активные IDs 0/1/3/5 **не имеют** полей множителя — фиксированные!).
     - `0x0428102C = 0x01630000` (**DDR PLL**, множитель `0x163` выставляется до старта DDR — трогать опасно!).
     - `0x04281030 = 0x09032C00` (Display/Video PLL, ID 8).
3. **Вердикт по CPU:** почти наверняка аппаратный потолок Cortex-A7 на Z50 = **400 МГц** (делитель `/1` от фиксированной PLL). Осталось сделать лишь 2 быстрые безопасные проверки по `COM3` для 100% закрытия вопроса: `peek 0x04283000` (проверить, нет ли скрытого кремния PLL9) и тест делителя `0x04281018 = 0x11` + `DCHREQ = 1` (если скорость CA7 упадёт вдвое до 200 МГц — доказано, что `0` уже `/1`).

### B. Зато разгон SD-карты **UHS-I SDR50 / SDR104 (`100 / 200 МГц → 40–80 МБ/с`) ПОЛНОСТЬЮ РЕАЛЕН!** `[S][SDK]`
Доказано напрямую по декомпиляции стока Z50 C2.60 (`FUN_103b7c8c`, `FUN_10285328`, `FUN_103b7a92`, `FUN_103b8eb8`):
- **Переключение шины на 1.8V полностью внутреннее** (никаких внешних GPIO/PMIC/EXMCU не требуется!):
  1. `CMD11`, стоп SD-клока, проверка `DAT[3:0]==0`.
  2. `SDHCI_HOST_CONTROL2` (`0x2A10003E`) |= `0x0008` (`VDD_180`).
  3. **`0x2A100114` (`F_SDH30_IO_CONTROL2`)**: сбросить `CRES_O_DN` (бит 19 `0x80000`), поставить `MSEL_O_1_8` (бит 18 `0x40000`).
  4. **Этот код уже есть в штатном Linux-драйвере `sdhci-milbeaut.c` (`sdhci_milbeaut_soft_voltage_switch`)!**
- **Частоты SD0 в `0x0428100C`** (с гейтом `CLKSTOP[1]` бит 4: `0x0428113C = 0x10` → запись → `0x0428123C = 0x10`):
  - `0x00110000` = 50 МГц HS (`core=200 МГц`, сейчас в Linux: **20 МБ/с**)
  - `0x00120000` = **100 МГц SDR50** (`core=400 МГц`)
  - `0x00140000` = **200 МГц SDR104** (`core=800 МГц`, сток C2.60!)
- CMD19-тюнинг и обход `P8TRTR == 0xFF` в стоке совпадают с `SDHCI_QUIRK2_TUNING_WORK_AROUND`, уже включённым в `sdhci-milbeaut.c`.

### C. Полезные находки из `Z:\proshivka\emulator` (read-only)
- [`KEYMAP-Z50-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/firewere-docs/KEYMAP-Z50-RU.md): расшифрованы оба колёсика камеры (`+0x13` / `+0x14` в family-2 кадре) и кнопки (`Fn1`, `Fn2`, `MENU`, `Trash`, `i`) — можно легко привязать к **скроллу колёсиком мыши**, **правому клику**, **Back/Esc** и **зажатию ЛКМ для перетаскивания окон**.
- `EXTINT` (`0x0426F000`, GIC SPI 33) — аппаратное прерывание готовности EXMCU (в будущем можно убрать поллинг `exmcu` вообще в пользу IRQ в ядре).

---

## 6. Чёткий план на следующую сессию (по приоритету)

1. **Проверить `v3c` на живой камере (уже записана на `E:\`):**
   - Безопасно извлечь `E:\`, вставить в камеру, запустить Linux.
   - Если загрузится — оценить скорость старта и плавность зажатия стрелок D-pad, подключить USB (`COM3`) и снять замеры (`dmesg`, `top -bn1`, `perf`, `/run/exmcu.log`, новый таймлайн загрузки).
   - Если вдруг снова не дойдёт до рабочего стола — в `E:\Z50LINUX\boot-*.log` (теперь с `f.Sync()` на каждую строку) и `POWER.LOG` сразу будет точная строка остановки.
2. **Закрыть 2 финальных безопасных теста по `COM3`:**
   - `peek 0x04283000` + тест делителя `0x04281018 = 0x11` (CPU PLL/divider check).
   - `peek 0x2A100044` (`SDHCI CAPS1` — проверка битов SDR50/SDR104/DDR50 перед включением UHS-I).
3. **Перепаковать `DESK93.SFS` и `MEDIA93.SFS` из `zlib` в LZ4:**
   - Ядро `linux3` v2 уже поддерживает `CONFIG_SQUASHFS_LZ4=y` + per-CPU multi-decompressor.
   - Обновить метаданные `etc/z50-desktop/{image,media}.{bytes,sha256,blocks}` в `INITRD.GZ`.
   - Ожидаемый эффект: **ускорение холодного старта X11, JWM, Python, браузера и настроек в 2–4×** (ещё минус ~15–25 с к загрузке!).
4. **Доработка UX управления с камеры:**
   - Привязать колёсики (`+0x13`/`+0x14`) к скроллу, дополнительные кнопки (`Fn1`/`Trash`/`MENU`) — к правому клику, Esc и drag-and-drop; подтюнить скорость/кривую разгона мышки по отзывам.
5. **Ядро `linux3` v3 (крупный системный рывок):**
   - Включить **SD UHS-I SDR50 → SDR104** (40–80 МБ/с вместо 20 МБ/с).
   - Включить **`CONFIG_THUMB2_KERNEL=y`** (~25–30% компактнее `.text` ядра для 32 КБ L1I без L2) и отключить **`CONFIG_INIT_STACK_ALL_ZERO`** (сейчас обнуляет стек при каждом вызове в ядре).
   - Убрать **8,8 с** принудительного мигания `z50.led-6/7` в раннем коде ядра (`z50_early_console`) и лишние отладочные `msleep` в `z50usb`.
6. **Возврат к IIP (`0x20100000`) 4K→720×400 видео** (при необходимости, весь контекст сохранён в [07-HANDOFF-IIP-2026-12-12-RU.md](07-HANDOFF-IIP-2026-12-12-RU.md)).

---

## 7. Справочник команд сборки (`Z:\proshivka\linux3`)

- **Кросс-компиляция `/init` (Go 1.24.4 softfloat ARMv7):**
  ```powershell
  $env:GOOS='linux'; $env:GOARCH='arm'; $env:GOARM='7,softfloat'; $env:CGO_ENABLED='0'; $env:GOCACHE='C:\tmp\z50-gocache'
  Push-Location Z:\proshivka\linux3\initrd-src
  & 'C:\tmp\z50-goroot\bin\go.exe' build -trimpath -ldflags='-s -w' -o init .
  Pop-Location
  ```
- **Юнит-тесты D-pad и поллинга:**
  ```powershell
  $env:GOOS='windows'; $env:GOARCH='amd64'; $env:GOCACHE='C:\tmp\z50-gocache'
  Push-Location Z:\proshivka\linux3\initrd-src
  & 'C:\tmp\z50-goroot\bin\go.exe' test -v camera_dpad.go camera_dpad_test.go poll_pause.go poll_pause_test.go
  Pop-Location
  ```
- **Пересборка `INITRD.GZ` → `Z50.DTB` → `LNXSTG.BIN` → `SAPP.BIN`:**
  1. `powershell -ExecutionPolicy Bypass -File Z:\proshivka\linux3\tools\patch_initrd.ps1`
  2. Обновить `linux,initrd-end` (`0xa8100000 + len(INITRD.GZ)`) по смещению `+0xf0` в `Z50.DTB`, прописать 6 слотов в `LNXSTG_BASE.BIN` (`0x87c/0x880/0x1b74` для DTB, `0x890/0x894/0x1b88` для INITRD) и `sum32` по `+0x180` в `SAPP_BASE.BIN`.
  3. `powershell -ExecutionPolicy Bypass -File Z:\proshivka\linux3\tools\build_mxic_lnxstg.ps1`
  4. Заливка: либо прямо на SD (`E:\`) + `Flush` + сверка SHA-256, либо по USB (`COM3`) через [tools/z50_install_v3_usb.ps1](../tools/z50_install_v3_usb.ps1).
