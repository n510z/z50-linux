# 03. Сводная аппаратная карта Nikon Z50 (EXPEED 6) в сопоставлении с M-8M (`mb86s27`) и M10V (`sc2000`)

Этот справочник объединяет проверенные адреса реального железа Nikon Z50 (`[HW]`), статику C2.60 (`[S]`) и референсные драйверы из `Z:\proshivka\mv10\sources\{m10v_mono,m10v_ca7_rtos,linux-mainline-milbeaut}` (`[SDK]`).

---

## 1. Архитектурное родство EXPEED 6

EXPEED 6 — заказной ASIC Socionext:
- **CPU-кластер и GIC:** как у двухъядерной платформы **MB86S73** (`2× Cortex-A7`, без FPU/NEON, без L2; на Z50 GIC-400 на `0x04301000`/`0x04302000` `[HW]`, в QEMU-модели `0x2C000000`).
- **Периферийная карта и ISP/кодек:** поколение **M-8M (`MB86S27`)** — H.264 4Kp30 (без HEVC), USIO UART на **`0x2C090000`**, дисплей JDSDISP, DMA XDMAC/HDMAC, JP7 JPEG.
- **Связной сопроцессор:** **ARM926EJ-S** (`0xC1000000` в ОЗУ, вектора `0x04008000`, ремап-окно `0x04280074`, `RAM_PD` `0x0428105C` бит 0) — в Linux держится в сбросе.
- **Внешний МК:** **EX MCU** (Cortex-M4, `ex1630_021000.bi`, база `0x08000000`) — питание рельсов, кнопки, BT/Wi-Fi power handshake.

---

## 2. Проверенная карта MMIO и прерываний Nikon Z50

| Подсистема | База MMIO (Z50) | GIC SPI / INTID | Статус в Linux | Референсный драйвер ([`mv10/sources`](https://github.com/n510z/z50-open-gate/blob/main/collection/nikon-research-landscape/docs/sources-mirror-index.ru.md)) |
|---|---|---|---|---|
| **GIC-400** | `0x04301000` (Dist), `0x04302000` (CPU) | — | Работает `[HW]` | mainline `irq-gic.c` |
| **Generic Timer** | `0x04266000` (48 МГц CNTFRQ) | PPI 10/11/13/14 | Работает `[HW]` | mainline `arm_arch_timer.c` |
| **Early PLL/Delay** | `0x04264000` (8 зеркал), `0x0426A000` (статус `0x0F`/`0x1F`) | — | Прочитано `[HW]` | Nikon-специфично |
| **CLKSTOP / Pinmux / GPIO** | `0x04280000` (`+0x74` ARM926 remap, `+0x78..88` CLKSTOP), `0x04282000` (GPIO) | — | Частично `[HW]` | `pinctrl-milbeaut.c`, `clk-m8m.c` |
| **Resource Lines / RAM_PD** | `0x04281000` (`+0x38..4C` status, `+0x138..14C` park, `+0x238..24C` unpark, `+0x58/5C` `RAM_PD`) | — | Частично `[HW]` | `pm_domains.c` (M-8M) |
| **PMU Power Islands** | `0x04287000` (`+0x00` sel, `+0x04` ack, `+0x0C` status, `+0x10` `0xA1`) | INTID 250 (`0xFA`) | Работает (`PD1` H.264) `[HW]` | `dd_pmu.c` (аналог) |
| **MXIC DDR Arbiter** | **`0x20010000`** (`+0x34/38/44/60`, `+0x100..11C`, `+0x2000..33FF`, `+0x4800..4FFF` rd, `+0x5000..503C`, `+0x6A00..6A7F`) + **`0x24074000..47FF`** (wr TDM slots) | INTID `0x31..0x40`, `0x80` | **НЕ настроен в Linux!** *(Топ-подозреваемый 4K 2,14 fps)* `[S]` | `im_mxic.c`, `bus_arb.c`, [`linux3/kernel/z50_mxic_profiles.h`](../kernel/z50_mxic_profiles.h) |
| **H.264 Codec (4Kp30)** | `0x24070000` (4 КиБ), `h264_pool` `0xA9000000` (320 МБ) | SPI 78 / INTID 110 (`0x6E`) | Работает в sysfs (2,14 fps 4K) `[HW]` | [`linux3/kernel/z50_h264_irq_v4l2.c`](../kernel/z50_h264_irq_v4l2.c) |
| **JP7 JPEG Codec** | **`0x24072000`** (`FUN_1018dd9e/e118`), **`0x24073000`** (`FUN_1018d6f2/da38`) | SPI 73/74 / INTID `0x69`/`0x6A` | **Локализован сегодня `[S]`**, не запущен | `im_jpeg.c` (`_f_jpg7c_wrap1a.h`) |
| **GEVG 2D Vector GPU** | `0x20180000` (`+0x58` busy bit 26, `+0x10D0/E0` doorbells), `gevg_pool` `0xCD000000` (8 МБ) | SPI 97/98/99 / INTID `0x81..83` | **Работает на камере (`r104`, 16 draws OK)** `[HW]` | [`linux3/kernel/z50_gevg_blit.c`](../kernel/z50_gevg_blit.c) |
| **JDSDISP LCD (Inst 1)** | `0x20144000` (`LCH` +0, `DCORE` +0x1000, `GRCH0` +0x2000, `GRCH1` +0x3000), FB `0xDFC00000` (4 МБ) | `INTF.VF` (`0x20145214` bit 16) | Работает YYUV 720×480@59.9Hz `[HW]` | `disp8m-fb.c`, `im_disp.c`, [`linux3/userspace/lcd_fast_linux.go`](../userspace/lcd_fast_linux.go) |
| **HDMI TX** | `0x2016C000`, `0x20160414/5C0/600`, `0x2017F800` (EDID) | SPI 100/101, INTID 132/133 | Запаркован (`0x04281038` b17, `0x04281040` b13) | `f_hdmi_tx14.c` (1367 строк) |
| **SDHCI (SD Card)** | `0x2A100000` (Milbeaut F_SDH30/SDXC31) | SPI 198 / INTID 230 | Работает @ 25 МГц (11,4 МБ/с) `[HW]` | [`sdhci-milbeaut.c`](../runs/v4/sdhci-milbeaut.c), [`clk-milbeaut.c`](../../../tools/sapp-sessions/work-k/clk-milbeaut.c) |
| **SDIO (Wi-Fi BCM43455)** | `0x2A200000` | SPI 201 / INTID 233 | Работает (`brcmfmac`) `[HW]` | [`z50-wifi-sdhci.patch`](../../../z50-wifi-sdhci.patch) |
| **USB DWC3** | `0x2AA00000` (+ EXIU `0x2B000004` bit 3) | SPI 204 / INTID 236 | Работает (`ttyGS0`) `[HW]` | mainline `dwc3` |
| **BT UART (USIO ch2)** | `0x2C090020` (100 МГц) | SPI 158/159 | Работает (BCM43455 H4) `[HW]` | mainline `milbeaut_usio.c` |
| **XDMAC / HDMAC** | В M-8M: `0x2B050000`, `0x2C020000`, `0x2C030000` (у Z50 `0x2C02/03` подтверждены в `nikon-z50-display.c:498`!) | XDMAC SPI 13–16; HDMAC SPI 110–125 | `CONFIG_DMADEVICES=n` | [`milbeaut-xdmac.c`](../../../tools/sapp-sessions/work-k/milbeaut-xdmac.c), `milbeaut-hdmac.c` |
| **Audio (`AUDIO_IF_0/1`)** | Требует read-only дампа стока | SPI 135/136 | Не начат | `m10v_mono` ALSA + `HDMAC0` |
| **CEVA Vision DSP** | Нет в стоке Z50 (`FUN_101aee86` лишь включает заглушки всех IRQ) | SPI 195–197, 215–216 | **Не используется / бесполезен для UI и 4K** | — |

---

## 3. Опасные регистры (СТРОГО НЕ ТРОГАТЬ вслепую)

1. **`0x04281058` / `0x0428105C` (`RAM_PD`) целиком в 0:** вешает камеру / ломает распаковщик (`r29`, `r36`, `r44`). Чистить только по одному проверенному биту с RMW (`bit 6` = USB уже безопасен).
2. **`0x0428103C` биты 1, 4, 6:** бит 4 убивает SD-карту (`r33`).
3. **Чтение нетактированных/запаркованных окон** (`0x2016xxxx` HDMI, `0x2018xxxx` GEVG, `0x2407xxxx` H.264 до снятия парковки/клоков/PD1, `0x41000000` DSP): вешает шину AXI без data abort (требуется вынуть батарею).
4. **`0x20016000` (MXIC OTP/special window) и `0x20014800` (MXIC slot readback) без `0x20010044=1`:** соблюдать протокол `FUN_101bc7c6`/`FUN_1005a236` (`0x20010060=1` перед записью `0x24074000`, `0x20010044=1` перед чтением `0x20014800`).
5. **Живая перестройка DDR-PLL (`0x04264020`):** мгновенный крах ОЗУ (проверено 2026-12-09: в `r109` там уже стоит стоковое `0x153b0803`).
6. **Живые записи в `MXIC` (`0x20010034 = 1` `TCFTRG` и `0x20012000..0x20012164` `TLVL`) под работающим Linux [HW 2026-12-09]:** вешают шину LPDDR3 (отвал USB, лечится передёргиванием АКБ). При этом **безопасное чтение активного банка MXIC** делается через `0x20010044 = 1` (`TRVSW = 1`) → `peek` → `0x20010044 = 0` ([diag-03-mxic-active.txt](../runs/diag-03-mxic-active.txt): доказано, что BootROM уже поднял `TACPT=0x00080808`, `TMARLP`, `TLVL=17050200/00100700/00080800`, 144/512 TDM-слотов).
7. **`RAM_PD` (`0x04281058` vs `0x0428105C`) [HW 2026-12-09]:** очистка битов 19, 22, 23, 24, 30 в `0x04281058` (`0x61c80000 → 0x20000000`) проходит безопасно без зависания и не меняет `0x0426a000` (`0x0f`); бит 0 в `0x0428105C` трогать нельзя (будит незагруженный ARM926).
