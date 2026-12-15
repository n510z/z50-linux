# SD-карта: почему 3,9–4,5 МБ/с и как поднять до High Speed (50 МГц / 25 МБ/с теор.)

Дата: 2026-12-06. Агент SD1 («SD card speed»). Объект: SD-хост Nikon Z50 на 0x2A100000
(Milbeaut F_SDH30/SDXC31, INTID 230 = SPI 198), наш Linux 6.1.176 через SAPP/LNXSTG.
Замер владельца: 3,9–4,5 МБ/с на чтении (DESK93.SFS, drop_caches + sha256/dd), карта
заявляет 200 Мбит/с = 25 МБ/с в High Speed (50 МГц × 4 бита).

Классы доказательств: **[К]** камера/журналы, **[S]** статика наших образов,
**[SDK]** вендорские исходники (путь:строки), **[В]** веб (mainline 6.1),
**[Г]** гипотеза/оценка.

## §0. Причинная цепочка (5 строк)

1. SDHCI CAPS (0x2A100040) у Z50 = **0x21EA0000**: поле «base clock frequency» биты [13:8] = **0**,
   поле timeout clock биты [5:0] = 0 — железо не сообщает ядру базовый такт хоста.
2. Mainline-ядро 6.1 при caps=0 требует op `get_max_clock` (иначе probe = -ENODEV,
   sdhci.c:4438-4447); в дереве кита sdhci-milbeaut.c несёт вендорский `get_max_clock`
   (порт из дерева GoPro 4.19.124, там sdhci-milbeaut.c:278-292) → **max_clk = clk_get_rate(core)/4**.
3. Опора «core» — фиктивная: `z50_sd_clocks()` (z50-stages.c:1616-1638) при handover (~3 c,
   bootargs `z50_stages.sd_handover_ms=3000`) читает CR_SET (0x2A100220) = **0x0** (никто не
   программировал мост при SAPP-загрузке: ROM читает карту своим драйвером, до записи CR_SET
   дело не доходит) и CAPS-поле = 0 → **угадывает 50 МГц** и регистрирует fixed-clock
   «z50-sd-core» = 50 МГц (журнал «CR_SET 0x0 CAPS 0x21ea0000 … -> core clock 50000000 Hz»).
4. Итог: **max_clk = 50 МГц / 4 = 12,5 МГц**; DT `max-frequency = <25000000>` (release.py:73)
   не поднимает, а только зажимает сверху (`if (!mmc->f_max || mmc->f_max > max_clk) mmc->f_max = max_clk;`
   — sdhci.c:4482-4483). SD-шина 12,5 МГц × 4 бита = 6,25 МБ/с теор., 3,9–4,5 МБ/с факт [К].
   Карта остаётся в Default Speed: HS-переключение ядро делает только при запросе > 25 МГц,
   а запрос не бывает выше f_max = 12,5 МГц.
5. Настоящая база (школа SC2000/M10V): BCLK хоста = **uhs1clk0**, parent PLL7 = 1600 МГц,
   делитель CLKSEL1 биты [7:3] коды 0..4 = /2,/3,/4,/8,/16 → **800/533/400/200/100 МГц**
   [SDK clk-milbeaut.c:172-176, 265 + sc2000-clk.h]. Её никто в нашей цепочке не трогает —
   стоит в положении загрузчика (≥ 100 МГц), но ядро об этом не знает: опора угадана.

## §1. Разбор цепочки по источникам

### 1.1 Наше дерево: драйвер и DT

| Факт | Источник |
|---|---|
| DT-узел карты: `socionext,milbeaut-m10v-sdhci-3.0`, reg 0x2A100000, `bus-width=<4>`, `non-removable`, **`no-1-8-v`**, **`cap-sd-highspeed`**, **`max-frequency=<25000000>`**, `disable-wp`, `no-sdio`, `no-mmc`, свойства `clocks` **НЕТ** | [S] `линукс\out\linux-r102\release\board.dts:14`; генератор `линукс\release.py:72-73` |
| `z50_sd_clocks()` при handover: гейт [0x28000000]\|=7 (тень gate_keep), читает CR_SET/CAPS/CDR/WP_CD, rate = BCLKFREQ×4МГц → CAPS×1МГц → **50 МГц (угадывание)**, регистрирует «z50-sd-core»/«z50-sd-iface» (100 МГц) на «2a100000.mmc» | [S] `линукс\kernel\src\arch\arm\mach-milbeaut\z50-stages.c:1616-1638`; handover-kthread :1640-1670; bootargs board.dts:9 (`sd_handover_ms=3000`) |
| Журнал камеры: `z50: sd: CR_SET 0x0 CAPS 0x21ea0000 CDR … WP_CD … -> core clock 50000000 Hz` | [К] CO-03 в `linux2\docs\_raw\ex3-perf-overclock-cpu.md:14` |
| Ядро 6.1: caps-поле base clock = 0 и нет `get_max_clock` → `pr_err("Hardware doesn't specify base clock frequency")`, probe -ENODEV; есть op → `max_clk = get_max_clock()`; затем `mmc->f_max` зажимается только вниз | [В] sdhci.c 6.1.176:4433-4447, 4482-4483 (копия: C:\tmp\z50-linux2-work\SD1\sdhci-6.1.c) |
| Mainline sdhci-milbeaut.c НЕ имеет `get_max_clock`/`get_timeout_clock` (только get_min_clock); наш рабочий кит имеет (probe прошёл при caps-поле 0, mmcblk0 работает) ⇒ в дереве кита р-правка с вендорским get_max_clock | [SDK] `mv10\sources\linux-mainline-milbeaut\sdhci-milbeaut.c:80-83,124-132`; [К] работающий SD с r8 |
| Вендорский `sdhci_milbeaut_get_max_clock`: `max_clk = clk_get_rate(priv->clk) / 4` (ветка не-M20V); `MLB_SD_BCLK_I_DIV = 4`, `MLB_CAL_BCLKFREQ(rate) = rate/4/1e6` | [SDK] `mv10\sources\hypoxic_GP2-linux-4.19.124\drivers\mmc\host\sdhci-milbeaut.c:278-292`; mainline-копия :45-48 |
| При probe драйвер переписывает CR_SET из clk_get_rate(core): BCLKFREQ = rate/4МГц (12 при 50 МГц), TOCLKUNIT=1, TOCLKFREQ = rate/16 (3 при 50 МГц); значение CR_SET=0x0 в журнале — ДО probe (состояние ROM/загрузчика), не драйвера | [SDK] mainline sdhci-milbeaut.c:143-174 (bridge_init) |
| Патч z50-wifi-sdhci.patch (Wi-Fi SDIO 0x2A200000): для «nikon,z50-wifi-sdio» CR_SET.BCLKFREQ = rate/1МГц (=50), сигналинг 1,8 В; «core» Wi-Fi = fixed-clock `sdio1_clk` 50 МГц из DT, от нашей правки карты не зависит | [S] [`линукс\kernel\z50-wifi-sdhci.patch`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/kernel/z50-wifi-sdhci.patch); board.dts:31-45 |

Вывод §1.1: **лимит = `get_max_clock` = core/4 = 12,5 МГц**; «угаданные 50 МГц» — это опора
драйвера (то, от чего считается /4), не такт шины. Старая запись «max-frequency — не
ограничитель» подтверждена с уточнением: он зажимает сверху, но 25 МГц > 12,5 МГц, поэтому
активен именно /4.

### 1.2 Настоящее тактовое дерево SD-хоста (школа SC2000/M10V)

| Факт | Источник |
|---|---|
| uhs1clk0 = делитель PLL7 (1600 МГц): коды 0..4 → /2,/3,/4,/8,/16 = 800/533/400/200/100 МГц; поле CLKSEL1 биты [7:3] | [SDK] `linux-mainline-milbeaut\clk-milbeaut.c:172-176 (uhs1clk0_table), :265 ("uhs1clk0", M10V_PLL7, CLKSEL(1), shift 3, width 5)`; `m10v_mono\linux-bsp\linux-4.4.15\arch\arm\boot\dts\sc2000-clk.h` (bUHS1CLK0 = OFFSET_1+3) |
| Карта полей CLKSEL1: RCLK[2:0], **UHS1CLK0[7:3]**, UHS1CLK1[12:8], UHS1CLK2[17:13], UHS2CLK[21:18], NFCLK[26:22], EMMCCLK[31:28]; CLKSEL11 = DCHREQ-строб | [SDK] sc2000-clk.h:19-114 |
| Протокол записи CLKSEL: значение с write-enable = старший бит поля; для CLKSEL9/10 обязателен строб CLKSEL11 (DCHREQ) — `write_valid_reg = base + CLKSEL(11)`; для uhs1clk-семейства строб виден в Dd_Top_Set_CLKSEL* (CLKSTOP=1 → селектор → CLKSTOP=0) | [SDK] clk-milbeaut.c:430-440, 506-513; mw_user_custom.c:384-386, 546-548 |
| RTOS-SDK (вариант m10v_ca7_rtos): хост SD0 питается от UHS1CLK2-семейства: селектор 2=SDR50, 3=Base, 4=Trn, 8=SDR104; константы хоста: Base = **50 МГц** («200000/4»), SDR50 = **100 МГц** («400000/4»), SDR104 = **175 МГц** («700000/4»), Trn = 25 МГц; «/4» — делитель BCLKSELCTRL в самом хосте | [SDK] `m10v_ca7_rtos\...\media_driver\src\mw_user_custom.c:380-409, 544-548`; `...\include\mw_user_custom.h:54-60` |
| Внутри хоста SDXC31: ClockControl (SDHCI 0x2C-стиль, 10-бит чётный делитель SDCLK), BCLKSELCTRL (/1../256 от BCLK), CR_SET/CR_SET2/CDR_SET (мост), HDCLK_SEL, CLK_STOP | [SDK] `...\sdio\include\sdio1_reg_def.h:60,107-118,457-476` |
| Такт карты = BCLK / делители хоста; HS 50 МГц = база 50 МГц (Base-режим стока); «PLLs are set by bootloader» | [SDK] sdio1_reg_def.h; clk-milbeaut.c:642-645 |
| На Z50 окно CGU = 0x0428xxxx (Map A/B, слово CLKSEL1 ещё не локализовано адресом; обязательный peek-этап R2/R4 в OC-отчёте) | [S] OC-отчёт [`isledovania\2026-12-04-perf-overclock\oc-clock\REPORT-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-perf-overclock/oc-clock/REPORT-RU.md) §1.5, §4 |

Итог §1.2: сток имеет базу **≥ 50 МГц всегда** (Base 50 МГц; UHS 100–175 МГц). Наша Linux-база
по факту — uhs1clk0 в стоковом положении (≥ 100 МГц), но ядро считает опору 50 МГц и ещё делит /4.

## §2. Что делает сток: трасса эмулятора + статика

### 2.1 MMIO-трасса загрузки (capture 20261206-2152-boot, 306291 Z50_MMIO, из них 158 по окну 0x2A100000)

Фильтр: `sd\sd1_filter.py` (запуск: `python -I sd1_filter.py <devices.log.gz> <INDEX.csv> <outdir>`),
выжимки приложены: `sd\trace-sdhost-clk.txt` (все события SDHOST+CRG+GPV, 676 строк, PC → имена
по INDEX.csv, база 0x10020000), `sd\trace-summary.txt`.

Все записи стока в окно SD-хоста за всю загрузку:

| Регистр (смещение) | Значение | Функция (INDEX.csv) | Смысл |
|---|---|---|---|
| 0x2A100200 SOFT_RESET | 0x0 → 0x1 | FUN_1026adfe+0x92/+0x6a | сброс моста, снятие сброса (аналог bridge_reset mainline) |
| 0x2A100230 CDR_SET | чит.0 → **0x1** | FUN_1026adfe+0x96/+0xa0 | CDR-таймер (mainline пишет 3=CLK2POW16; сток пишет 1) |
| 0x2A100210 WP_CD_LED_SET | чит.0 → **0x2** | FUN_1026adfe+0xa4; RMW FUN_103b81f0 | WP/CD/LED-конфигурация |
| 0x2A100124 ESD_CONTROL | → **0x200** (x27) | FUN_1026aef4+0x58; RMW FUN_103b5fac | per-command ESD/карта-контроль |
| 0x2A100204 | → 0x0 (RMW, x4) | FUN_103b5ca6 | — |
| 0x2A100100 TUNING_SETTING | → **0xF** (x43) | FUN_103b94b6+0x40 | tuning/CMD-check перед данными |

**Чего в трассе НЕТ**: записей в SDHCI-регистры 0x00–0xFF (в т.ч. ClockControl 0x2C,
HostControl 0x28, PowerControl 0x29, preset 0x6A), в CR_SET 0x220, и записей CLKSEL1-семейства
(ни одно слово 0x0426xxxx/0x0428xxxx не совпадает с записью поля uhs1clk*/протоколом
write-enable+DCHREQ). Из клок-блока сток при загрузке пишет только: PLL-блок 0x04264000=0x21,
0x04264020=0x153B0803 (DDR-домен), 0x04266000=0x3, счётчик 0x04266010=48000000 (48 МГц
Generic Timer), CLKSTOP-слова 0x04280078-88 (полный список — trace-summary.txt).

Интерпретация: (а) boot-трасса показывает только **медленную init/монтирование**, не путь
записи видео; (б) модель эмулятора перехватывает карту на уровне вендорских регистров
(перехват-лист `nikon-z50-display.c:3879-3884`: 0x2a100124/0x204/0x100/0x210/0x230/0x200;
SD-инстансы маппятся `sysbus_mmio_map(sd,0,0x2a100000+i*0x100000)`, :4744) — значения 0x124/
0x100/0x210/0x230 — реальные решения firmware, но отсутствие SDHCI/CLKSEL-записей —
**артефакт модели** (карту кормит модель на вендор-регистрах); (в) тактирование сток ставит
**раньше** начала трассы (ROM/IPL) — в окно трассы не попало.

### 2.2 Статический ответ (RTOS SDK): такт стока при записи/воспроизведении видео

Цепочка стока (SDK mw_user_custom.c + sdio1_reg_def.h):

```
PLL7 (1600 МГц) → uhs1clk0 (CLKSEL1[7:3], коды /2../16)  = BCLK хоста
  BCLK → BCLKSELCTRL (хост, /1../256) = база SDHCI-делителя
  база → ClockControl (10-бит чётный делитель) = такт карты
```

- Селекторы режима (RTOS-вариант, mw_user_custom.c:397-409): 2=SDR50 (BCLK 400 МГц→/4=100 МГц),
  **3=Base (200 МГц→/4=50 МГц)**, 4=Trn (100 МГц→/4=25 МГц), 8=SDR104 (700 МГц→/4=175 МГц);
  переключение = CLKSTOP2_UHS1CK2(1) → CLKSEL → (0) (строб, :384-386).
- Сток минимум Base = **50 МГц база** (HS-диапазон), для UHS-карт — SDR50/SDR104 с базой
  100–175 МГц; 1,8 В-переключение и tuning в SDK есть (D_SD_SMP_CLK_TUNED, IO_CONTROL2
  MSEL_O_1_8, XCLK18OE).
- Z50 пишет 4K на UHS-I ⇒ сток ведёт карту минимум в HS 50 МГц, вероятно SDR50/SDR104 с
  1,8 В [Г, по совокупности: SDK-константы + возможности хоста].

**Ответ на вопрос №1 (быстрый путь стока)**: emulator-boot показывает только init; точный режим
стока при записи видео из трассы не виден. Статический ответ: карта у стока работает с базой
50 МГц (Base) или выше (SDR50 100 МГц / SDR104 175 МГц) — минимум HS 50 МГц, шина 4-бит,
режим переключается программированием CLKSEL1-поля (uhs1clk-семейство, write-enable + строб
CLKSTOP/CLKSEL11) и делителями внутри хоста (BCLKSELCTRL, ClockControl).

### 2.3 Что наследует загрузчик (вопрос №2)

- SAPP/LNXSTG читает комплект через ROM FAT API (`lf_read`/`kl_read`, ROM-вызовы 0x6b4/0x6ec,
  `sapp\build_sapp_linux.py:1593-1603,1726-1739,1887-1902`); 0x6b4/0x6ec трогают только счётчик
  CNTCR 0x7F000004, не SD [S §5 OC-отчёта].
- ROM-драйвер SD тактами CLKSEL не управляет (в трассе ROM-фазы записей CR_SET/CLKSEL нет);
  карта читается на такте, оставшемся от IPL.
- 18 МБ комплекта при 128-байтовых ROM-запросах упирается в **накладные расходы ROM-протокола**,
  а не в такт карты. Фаза лоадера от фиксации такта почти не зависит [Г].

### 2.4 «Прописать в SAPP» — сработает ли (вопрос №3)

**Нет, ядро всё перепрограммирует.** При handover `z50_sd_clocks()` (~3 с) читает CR_SET — и даже
если лоадер туда что-то записал (улучшив «угадывание»), probe драйвера **перезаписывает CR_SET**
из clk_get_rate(core) (bridge_init), а max_clk задаёт `get_max_clock` = core/4. Т.е. лоадер может
только подделать опору (записать CR_SET BCLKFREQ=50, чтобы ядро угадало 200 МГц) — хрупко, и
зачем, если та же цифра ставится одной строкой в z50-stages.c. Правильное место правки — ядро
(опора + DT). SAPP-шаг нужен только если мы захотим **изменить сам uhs1clk0** (поднять базу выше
стоковой) — это этап T4 OC-отчёта и не требуется для цели 25 МБ/с: HS 50 МГц достижим при
любой реальной базе из школы (все ≥ 100 МГц).

## §3. Исправление: ранжированные варианты и готовые файлы

Цель: SD-шина ≥ 25 МГц, цель 50 МГц (High Speed = 200 Мбит/с владельца). DT уже имеет
`cap-sd-highspeed` и `no-1-8-v` (3,3 В ⇒ только DS/HS, UHS-I отключён — безопасно).

### Вариант 1 (РЕКОМЕНДУЕМЫЙ, готов в sd-clock.patch): опора 200 МГц + DT 50 МГц

- **Hunk A**: `линукс\kernel\src\arch\arm\mach-milbeaut\z50-stages.c:1629` — угаданная опора
  `rate = 50000000` → `200000000`. Формулу вендора `get_max_clock` НЕ трогаем →
  max_clk = 200/4 = **50 МГц**. Побочные поля CR_SET в допусках: BCLKFREQ = 200/4 = 50 (<255),
  TOCLKFREQ = 200/16 = 12 (<63).
- **Hunk B**: `линукс\release.py:73` — `max-frequency = <25000000>` → `<50000000>`
  (board.dts перегенерируется; в собранном виде то же в board.dts:14).
- Эффект: f_max = min(50,50) = 50 МГц → ядро выполняет HS-переключение (cap-sd-highspeed есть);
  такт карты 50 МГц достижим при любой реальной базе (все коды uhs1clk0 ≥ 100 МГц; при базе
  100 МГц SDCLK-делитель даст ровно 50). Ожидаемо 15–22 МБ/с [Г].
- Безопасность: реальный такт карты всегда ≤ реальной базы; если база вдруг окажется ниже
  ожидаемой, делитель даст меньше — ядро запишет фактическую частоту (actual_clock), ошибок не
  будет, будет просто медленнее.

### Вариант 1а (первый шаг, тоже в патче): только Hunk A

DT остаётся 25 МГц: max_clk = 50, f_max = 25 → шина 25 МГц (Default Speed), теор. 12,5 МБ/с,
~2,5× к текущему. Без HS-переключения — максимально безопасно по сигналингу.

### Вариант 2 (чистка семантики, опционально, НЕ включён в патч): правка get_max_clock в драйвере

В дереве кита `sdhci-milbeaut.c` (в build.qcow2, /w/linux-6.1.176 + rN-коммиты):
`sdhci_milbeaut_get_max_clock` должен вернуть `clk_get_rate(priv->clk)` (без /4) — для карты.
**Осторожно**: функция общая с Wi-Fi SDIO («core» = sdio1_clk 50 МГц): без /4 Wi-Fi получит
max_clk = 50 МГц вместо 12,5 МГц — поднимет и его скорость; если это нежелательно, оградить по
compatible «nikon,z50-wifi-sdio». Численно для карты эквивалентен Варианту 1 при DT 50 МГц;
делать при следующей пересборке, когда файл доступен для контроля контекста.

### Вариант 3 (перспективный, отдельный раунд): поднять uhs1clk0

RMW поля CLKSEL1[7:3] с write-enable + строб (CLKSTOP/DCHREQ) — база 400–800 МГц → возможность
SDR50/SDR104; требует снятия `no-1-8-v`, 1,8 В-переключения и tuning. Адрес слова CLKSEL1 на Z50
не локализован (OC-отчёт §4 R2-R4). Не для цели «25 МБ/с».

### Только DT (без правки опоры) — НЕ работает, задокументировано чтобы не повторять

`max-frequency` зажимает f_max только вниз (sdhci.c:4482-4483); при max_clk=12,5 МГц поднять
f_max выше 12,5 нельзя.

Риски Варианта 1 (все откатываемы, откат = возврат двух слов в состояние r102):
- **Ошибки чтения CRC/таймауты на 50 МГц** (3,3 В): лечится откатом на 1а (25 МГц) или
  перетыканием карты; железу не вредит.
- **Wi-Fi SDIO**: не затронут — его «core» это fixed-clock из DT (sdio1_clk 50 МГц), а не наша
  z50-опора; его max_clk остаётся 50/4 = 12,5 МГц, как в r102. Проверить Wi-Fi в тесте (план §2).
- **Ранний PIO-логгер `sd_handover_ms`**: PIO-консоль живёт до handover (~3 c в r102) и от
  max_clk не зависит; если карта на новом такте не заведётся, KERNLOG после handover остаётся
  в RAM-тени (z50-stages.c:1592) — диагностика сохраняется.
- **ROM/лоадер читают карту до ядра** — не затрагиваются.

## §4. Проверка на камере

[`TEST-PLAN-RU.md`](TEST-PLAN-RU.md) в этой папке: базовый замер r102 → Шаг 1 (25 МГц) → Шаг 2 (50 МГц HS),
строки журнала, ожидаемые числа, матрица исходов, откат.

## Файлы и источники

- Эта папка [`Z:\proshivka\linux2\sd\`](./): `REPORT-RU.md`, `sd-clock.patch`, [`TEST-PLAN-RU.md`](TEST-PLAN-RU.md),
  `sd1_filter.py`, `trace-sdhost-clk.txt`, `trace-summary.txt`.
- Рабочие материалы: `C:\tmp\z50-linux2-work\SD1\` (sd_trace.txt — полный фильтрованный след,
  sdhci-6.1.c — локальная копия mainline 6.1.176 sdhci.c).
- [SDK] mv10\sources\linux-mainline-milbeaut\{sdhci-milbeaut.c, clk-milbeaut.c};
  mv10\sources\hypoxic_GP2-linux-4.19.124\drivers\mmc\host\sdhci-milbeaut.c (вендор get_max_clock);
  mv10\sources\m10v_mono\linux-bsp\linux-4.4.15 (BSP-дерево 4.4.15, sc2000-clk.h — карта полей CLKSEL1);
  mv10\sources\m10v_ca7_rtos\...\media_driver\{src\mw_user_custom.c, include\mw_user_custom.h,
  sdio\include\sdio1_reg_def.h} (стоковый такт/регистры SDXC31).
- [S] линукс\kernel\z50-wifi-sdhci.patch; линукс\kernel\src\arch\arm\mach-milbeaut\z50-stages.c
  (z50_sd_clocks :1616-1638, handover :1640-1670); линукс\release.py:72-73 (генератор DT);
  линукс\out\linux-r102\release\board.dts:9,14,31-45; линукс\sapp\build_sapp_linux.py (ROM 0x6b4/0x6ec,
  lf_read/kl_read); модель SD эмулятора: emulator\emulator\qemu\nikon-z50-display.c:3879-3884, :4744.
- [К] linux2\dsp\captures\20261206-2152-boot\devices.log.gz (трасса; 158 событий SDHOST);
  firewere\firmware\INDEX.csv (имена функций); CO-03/CO-21/OC-04/OC-05 в linux2\docs\_raw\ex3-perf-overclock-cpu.md;
  isledovania\2026-12-04-perf-overclock\oc-clock\REPORT-RU.md (§1.2/§1.4/§1.5: uhs1clk0, CLKSEL1,
  окна Z50, write-enable/DCHREQ).
- [В] mainline 6.1.176 sdhci.c:4433-4447 (caps=0 → обязателен get_max_clock), :4482-4483 (f_max вниз),
  sdhci_calc_clk (чётный делитель, «host->max_clk <= clock → div=1»); git.kernel.org.

## §5. Поправки координатора (2026-12-07)

**Проверено мной по исходникам (не по отчёту агента):**

| Факт | Где |
|---|---|
| `z50_sd_clocks()`: опора = CR_SET→CAPS→иначе 50 МГц, регистрируется как «core» для 2a100000.mmc | [`линукс\kernel\src\arch\arm\mach-milbeaut\z50-stages.c`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/linux-r1-r102/kernel/src/arch/arm/mach-milbeaut/z50-stages.c), `static void z50_sd_clocks(void)` — код совпадает с §0 п.3 |
| DT карты: `no-1-8-v; cap-sd-highspeed; max-frequency = <25000000>; disable-wp; no-sdio; no-mmc` | `линукс\out\linux-r102\release\board.dts:14`, генератор `линукс\release.py:72-73` |
| Ядро требует `get_max_clock`, если поле опоры в CAPS = 0; `mmc->f_max` гнётся только вниз | sdhci.c 6.1.176:4432-4447, 4482-4483 (локальная копия `C:\tmp\z50-linux2-work\SD1\sdhci-6.1.c`) |
| ADMA у хоста нет: CAPS 0x21EA0000 → биты ADMA2 (16) и ADMA1 (15) = 0; SDMA — бит 0 **старшего** слова CAPS (0x2A100044), на камере его ещё не читали; внешнего DMA в ядре нет (`CONFIG_DMADEVICES` не задан) | sdhci.c:4319-4334; `release\kernel.config:1579` |
| Ядро печатает режим передачи при старте: `mmc0: SDHCI controller on … using PIO` / `using DMA` | sdhci.c:4894-4899 |

**Не проверено никем:** (1) текст `get_max_clock` в дереве кита — файл драйвера лежит только в сборочной
VM (в `C:\tmp\z50-r76-build` исходников mmc/host нет; есть только контекстные строки
`z50-wifi-sdhci.patch`, они согласуются с вендорским `bridge_init`); (2) **реальная опора хоста** на
камере; (3) PIO или SDMA. Пункты 2 и 3 решают, даст ли патч выигрыш.

**Что из этого следует.**

1. Делитель считается от *воображаемой* опоры (200 МГц после патча), а делится *реальная*
   (sdhci.c:1954-1966, 1983: «max_clk <= clock → делитель 1»; `actual_clock` тоже считается от
   воображаемой, поэтому `mmc0/ios` показывает 12500000 всегда). Если реальная опора выше
   воображаемой, такт карты выйдет выше заказанного. Сегодня при делителе 1 карта работает, значит
   реальная опора не выше ~50 МГц [О]; кандидаты 12,5 / 25 / 50 МГц:

   | Реальная опора | Что даёт патч (шаг 2) |
   |---|---|
   | 12,5 МГц | такт растёт до 50 МГц — полный выигрыш, если успевает процессор/DMA |
   | 25 МГц | такт растёт до 25 МГц (делитель 1), не до 50 |
   | 50 МГц | такт уже 50 МГц (Default Speed поверх спецификации); патч такт не меняет, выигрыш ≈ 0 |

2. Если журнал скажет `using PIO`, каждые 4 байта тащит процессор (MMIO-чтение FIFO). Тогда
   15–22 МБ/с — верхняя граница, реалистичнее ≈8–12 МБ/с [О], и на цифру сильно влияет чужая нагрузка:
   в r102 два ядра заняты циклами опроса (≈200 %), поток чтения недополучает время. Патч такта это
   не лечит; лечят разгрузка простоя (кит `linux-r103-ui`) и, дальше, DMA.

3. Поэтому сначала **Шаг 0 тест-плана** — считывание фактов на камере без всякой пересборки
   (консоль r102/r103: `dmesg`, `perf sd`, `peek`). Две минуты работы владельца отвечают на вопрос
   «будет ли ×4, ×2 или ничего» до того, как займут сборочную VM.

## §6. Замер на камере 2026-12-07 (поправка к §3)

USB-консоль, 03:10–03:40; на карте камеры kit-7 в связке с ядром другой сессии
(`h264-linux-drain8`, cmdline содержит `z50_stages.sd_handover_ms=1000`). Это и есть Шаг 0
из §5: вопрос «будет ли ×4, ×2 или ничего» закрыт — для Варианта 1 ответ **ничего**.

| Факт | Класс | Как получено |
|---|---|---|
| Сырое чтение карты (`perf sd`): 11 100 КиБ/с ≈ 11,1 МБ/с | [К] | чтение 16 МиБ с карты, O_DIRECT (для сравнения: 3,9–4,5 МБ/с из шапки — холодное чтение с drop_caches через sha256/dd, другая методика) |
| Clock Control = 0x0007 — делитель 1 | [К] | `peek` окна 0x2A100000 |
| Host Control = 0x16 — ADMA2, шина 4 бита, High Speed включён | [К] | `peek` |
| CR_SET = 0x01030c00 — BCLKFREQ=12: ядро считает опору 50 МГц и максимум 12,5 МГц | [К] | `peek`; формула — §1.1 (12×4 МГц опора, /4 максимум) |
| CAPS = 0x21ea0c83 | [К] | `peek` |
| Журнал: «new high speed SDXC card» — HS-переключение выполнено | [К] | dmesg |

**Вывод.** Ядро «думает», что шина 12,5 МГц (опора 50 МГц, делитель 1), но сырое чтение
11,1 МБ/с выше потолка 12,5 МГц (6,25 МБ/с теор. при 4 битах) — физическая шина 25 МГц.
При делителе 1 физический такт равен реальной базе под SDHCI-делителем; 25 МГц = uhs1clk0
100 МГц / 4 (режим Trn по SDK, §2.2). Значит **реальная опора хоста — 100 МГц, а не ≥ 200 МГц**
(таблица кандидатов из §5 закрыта: база под делителем 25 МГц).

**Следствия для §3.**

1. Вариант 1 (опора 200 МГц + DT 50 МГц) такт физически **не поднимет**: делитель уже 1, а
   реальная база под ним 25 МГц — ядро запишет тот же Clock Control, и шина останется на
   25 МГц (`actual_clock` по-прежнему считается от воображаемой опоры). Вариант 1а (f_max
   остаётся 25 МГц при воображаемом max_clk 50 МГц) и того хуже: ядро попросит делитель 2 —
   физически 12,5 МГц, вдвое медленнее сегодняшнего; как «первый шаг» применять нельзя.
2. До 50 МГц (HS, 25 МБ/с теор.) — только **Вариант 3**: переключить uhs1clk0 100 → 200 МГц
   (поле CLKSEL1[7:3], запись с write-enable + строб, §1.2) — тогда база под делителем станет
   50 МГц при текущем состоянии BCLKSELCTRL. Адрес слова CLKSEL1 на Z50 ещё не локализован —
   этап R2/R4 из OC-отчёта ([`isledovania\2026-12-04-perf-overclock\oc-clock\REPORT-RU.md`](https://github.com/n510z/z50-open-gate/blob/main/collection/workspace-archive/isledovania/2026-12-04-perf-overclock/oc-clock/REPORT-RU.md)).

Замер сделан на чужой для этой ветки цепочке (ядро `h264-linux-drain8`); локализация CLKSEL1 и
переключение uhs1clk0 — на камере, по плану OC-отчёта.
