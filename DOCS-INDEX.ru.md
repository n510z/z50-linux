# z50-linux · каталог документов (16.12.2026)

[English](DOCS-INDEX.md)

Документы Linux на Nikon Z50 после 07.12.2026. Ранние документы — в [docs/](docs). Установка — [GUIDE.ru.md](GUIDE.ru.md).

Всего документов: **54**. Заголовки приведены так, как они написаны в файлах (документы на русском).

## Разделы

- [Сборки и обновления](#rel) (13)
- [Звук](#audio) (5)
- [Скорость, 4K и железо](#perf) (7)
- [Журнал экспериментов и источники](#log) (2)
- [Линия v3d/v4 (12–13.12)](#v4) (12)
- [Ретро-эмуляторы и питание](#retro) (15)

<a id="rel"></a>
## Сборки и обновления

README деревьев v32, 33B, 33B.2, линия обновлений 27…32, r103

| Документ | Заголовок |
|---|---|
| [README-RU.md](research-2026-12/linux3/README-RU.md) | Z50 Linux 3 ([`Z:\proshivka\linux3`](research-2026-12/linux3/)) — ускорение Linux и полноценное воспроизведение 4K H.264 на Nikon Z50 |
| [POWER-26-RU.md](src-linux4-v32/POWER-26-RU.md) | Выключение Z50 из Linux • 14 декабря 2026 г. |
| [README-RU.md](src-linux4-v32/README-RU.md) | Linux4 • сборка для Nikon Z50 |
| [RETRO-24-RU.md](src-linux4-v32/RETRO-24-RU.md) | Retro 24 для Nikon Z50 |
| [RETRO-25-RU.md](src-linux4-v32/RETRO-25-RU.md) | Retro 25 и ранний экран early4 для Z50 |
| [UPDATE-27-RU.md](src-linux4-v32/UPDATE-27-RU.md) | Z50 Linux 4 • обновление 27 от 14 декабря 2026 |
| [UPDATE-28-RU.md](src-linux4-v32/UPDATE-28-RU.md) | Linux 4 • Retro 28 для Z50 |
| [UPDATE-29-RU.md](src-linux4-v32/UPDATE-29-RU.md) | Linux 4 для Nikon Z50 • Retro 29 |
| [UPDATE-32-RU.md](src-linux4-v32/UPDATE-32-RU.md) | Z50 Linux • Retro 32 • кандидат с выводом на динамик |
| [README-RU.md](src-linux4-stageB2/README-RU.md) | Nikon Z50 · Linux 6.1.176 · Retro 33B.2 |
| [README-RU.md](src-linux4-stageB/README-RU.md) | README-RU |
| [README-RU.md](research-2026-12/linux2-r103/README-RU.md) | Nikon Z50: Linux-комплект linux-r103-ui — что это, установка, проверка |
| [UPDATE-2026-12-16.ru.md](UPDATE-2026-12-16.ru.md) | z50-linux · что добавлено 16.12.2026 (github2) |

<a id="audio"></a>
## Звук

WM8962 через SIO6, штатный аудиотракт, передача 31

| Документ | Заголовок |
|---|---|
| [21-EARLY1-LCD-AUDIO-RU.md](research-2026-12/linux3/docs/21-EARLY1-LCD-AUDIO-RU.md) | Z50 C 2.60 • ранняя заставка и звук • 13.12.2026 |
| [27-SNES-USB-AUDIO-RU.md](research-2026-12/linux3/docs/27-SNES-USB-AUDIO-RU.md) | Z50 Linux • SNES, питание, язык и звук • 14 декабря 2026 |
| [30-AUDIO-SIO6-RU.md](research-2026-12/linux3/docs/30-AUDIO-SIO6-RU.md) | Z50 C2.60 · встроенный динамик, GPIO и SIO6 · 14.12.2026 |
| [31-HANDOFF-Z50-LINUX-AUDIO-CPU-RU.md](research-2026-12/linux3/docs/31-HANDOFF-Z50-LINUX-AUDIO-CPU-RU.md) | Передача проекта Nikon Z50 Linux • 15 декабря 2026 |
| [24-Z50-AUDIO-HW-RU.md](docs/dec2026/24-Z50-AUDIO-HW-RU.md) | Z50 Linux: звук без «слайд-шоу» |

<a id="perf"></a>
## Скорость, 4K и железо

ускорение, 4K-воспроизведение, карта SoC, IIP, такты

| Документ | Заголовок |
|---|---|
| [01-LINUX-SPEEDUP-RU.md](research-2026-12/linux3/docs/01-LINUX-SPEEDUP-RU.md) | 01. Почему Linux на Nikon Z50 тормозит и как максимально его ускорить |
| [02-4K-VIDEO-PLAYBACK-RU.md](research-2026-12/linux3/docs/02-4K-VIDEO-PLAYBACK-RU.md) | 02. Воспроизведение 4K-видео в Linux на Nikon Z50: что мешает прямо сейчас и как получить 4K @ 30 fps |
| [03-SOC-HARDWARE-MAP-RU.md](research-2026-12/linux3/docs/03-SOC-HARDWARE-MAP-RU.md) | 03. Сводная аппаратная карта Nikon Z50 (EXPEED 6) в сопоставлении с M-8M (mb86s27) и M10V (sc2000) |
| [06-IIP-STOCK-PLAYBACK-2026-12-11-RU.md](research-2026-12/linux3/docs/06-IIP-STOCK-PLAYBACK-2026-12-11-RU.md) | Как сток Z50 уменьшает 4K-ролик для экрана (IIP), 2026-12-11 |
| [07-HANDOFF-IIP-2026-12-12-RU.md](research-2026-12/linux3/docs/07-HANDOFF-IIP-2026-12-12-RU.md) | Передача работы: IIP-ресайз 4K → экран на Nikon Z50 под Linux (состояние на 2026-12-12) |
| [08-HANDOFF-DESKTOP-SPEED-CLOCKS-2026-12-12-RU.md](research-2026-12/linux3/docs/08-HANDOFF-DESKTOP-SPEED-CLOCKS-2026-12-12-RU.md) | Z50 Linux 3 — Итоги сессии и handoff (отзывчивый рабочий стол, ускорение загрузки, разгон CPU и SD UHS-I) |
| [10-LIVE-V3D-PERFORMANCE-RU.md](research-2026-12/linux3/docs/10-LIVE-V3D-PERFORMANCE-RU.md) | Z50 linux3 v3d. Замеры на камере 12 декабря 2026 |

<a id="log"></a>
## Журнал экспериментов и источники

проверенные факты, тупики, чужие исходники

| Документ | Заголовок |
|---|---|
| [04-EXPERIMENT-LOG-AND-LESSONS-RU.md](research-2026-12/linux3/docs/04-EXPERIMENT-LOG-AND-LESSONS-RU.md) | Журнал экспериментов, проверенных фактов, тупиков и инструкций сборки (linux3 v1 → v2) |
| [05-SOURCES-RESEARCH-2026-12-11-RU.md](research-2026-12/linux3/docs/05-SOURCES-RESEARCH-2026-12-11-RU.md) | Разбор чужих исходников и репозиториев (2026-12-11) |

<a id="v4"></a>
## Линия v3d/v4 (12–13.12)

загрузка, CRC, SD, рабочий стол, касания, сеть, плеер, 4K-банки

| Документ | Заголовок |
|---|---|
| [09-BOOT-RECOVERY-V3D-RU.md](research-2026-12/linux3/docs/09-BOOT-RECOVERY-V3D-RU.md) | Z50 linux3 v3d. Восстановление загрузки и управление, 12 декабря 2026 |
| [11-V4-RU.md](research-2026-12/linux3/docs/11-V4-RU.md) | Z50 Linux v4 • 12 декабря 2026 |
| [12-V4R-BOOT-CRC-RU.md](research-2026-12/linux3/docs/12-V4R-BOOT-CRC-RU.md) | Z50 Linux 3 • v4r • остановка с постоянным светодиодом, 13 декабря 2026 |
| [13-V4S-SD-BOOT-RU.md](research-2026-12/linux3/docs/13-V4S-SD-BOOT-RU.md) | 13 декабря 2026 • v4s • Возвращаем рабочий стол Z50 |
| [14-V4T-MOV-DESKTOP-RU.md](research-2026-12/linux3/docs/14-V4T-MOV-DESKTOP-RU.md) | 13 декабря 2026. Z50 Linux v4t. Видео и интерфейс |
| [15-V4U-TOUCH-BOOT-VIDEO-RU.md](research-2026-12/linux3/docs/15-V4U-TOUCH-BOOT-VIDEO-RU.md) | 13 декабря 2026 · Z50 Linux v4u |
| [16-V4V-NET-BOOT-RU.md](research-2026-12/linux3/docs/16-V4V-NET-BOOT-RU.md) | Z50 Linux 3 · 13 декабря 2026 · v4v |
| [17-V4W-PLAYER-LOADER-RU.md](research-2026-12/linux3/docs/17-V4W-PLAYER-LOADER-RU.md) | Nikon Z50 • v4w • плеер и ускорение до первого кадра |
| [18-V4X-SINTEL-BOOT-RU.md](research-2026-12/linux3/docs/18-V4X-SINTEL-BOOT-RU.md) | Nikon Z50 • v4x • цвет при смене фрагмента и время до Linux |
| [19-V4Y-TOUCH-MOTION-RU.md](research-2026-12/linux3/docs/19-V4Y-TOUCH-MOTION-RU.md) | Nikon Z50 · v4y · сенсор, видео и загрузка |
| [20-V4Z-4K-BANKS-RU.md](research-2026-12/linux3/docs/20-V4Z-4K-BANKS-RU.md) | Nikon Z50 v4z · Два входных буфера 4K |
| [23-BUILD-APPS-014306-RU.md](research-2026-12/linux3/docs/23-BUILD-APPS-014306-RU.md) | 13 декабря 2026 • Установка BUILD_APPS 20261214-014306 на Nikon Z50 |

<a id="retro"></a>
## Ретро-эмуляторы и питание

NES/SNES/Sega, геймпад, выключение через EX-MCU

| Документ | Заголовок |
|---|---|
| [EARLY.md](EARLY.md) | Early Linux evidence recovered from the workspace |
| [EARLY.ru.md](EARLY.ru.md) | Ранние опыты Linux из рабочих каталогов |
| [22-RETRO-EARLY2-RU.md](research-2026-12/linux3/docs/22-RETRO-EARLY2-RU.md) | 13 декабря 2026 • Nikon Z50 C 2.60 • Retro и early2 |
| [24-RETRO-CONTROLS-EARLY3-RU.md](research-2026-12/linux3/docs/24-RETRO-CONTROLS-EARLY3-RU.md) | Retro 24 для Nikon Z50 |
| [25-RETRO-SNES-EARLY4-RU.md](research-2026-12/linux3/docs/25-RETRO-SNES-EARLY4-RU.md) | Z50 • 14 декабря 2026 • Retro 25, early4 и замеры видео |
| [26-POWER-EXMCU-OFF-RU.md](research-2026-12/linux3/docs/26-POWER-EXMCU-OFF-RU.md) | Z50 • Power 26 • 14 декабря 2026 г. |
| [28-PAD-SNES-A7-RU.md](research-2026-12/linux3/docs/28-PAD-SNES-A7-RU.md) | Z50 Linux 4 • управление и время кадров • 14 декабря 2026 |
| [29-SNES-LCH-RU.md](research-2026-12/linux3/docs/29-SNES-LCH-RU.md) | Nikon Z50 • время кадров v28 и подготовка v29 |
| [4K-PLAYBACK.md](docs/dec2026/4K-PLAYBACK.md) | MOV playback on a Nikon Z50 running Linux |
| [4K-PLAYBACK.ru.md](docs/dec2026/4K-PLAYBACK.ru.md) | Воспроизведение MOV на Nikon Z50 под Linux |
| [Linux2-LA-CHANGES-RU.md](docs/dec2026/Linux2-LA-CHANGES-RU.md) | L-A («idle load»): адаптивные паузы опросных циклов — CHANGES (финал) |
| [Linux2-LB-CHANGES-RU.md](docs/dec2026/Linux2-LB-CHANGES-RU.md) | L-B: каркас кадра + порядок загрузки (итог) |
| [Linux2-LC-CHANGES-RU.md](docs/dec2026/Linux2-LC-CHANGES-RU.md) | CHANGES-RU.md — агент L-C (desktop-сессия и программы) |
| [SAPP-README-r2-RU.md](docs/dec2026/SAPP-README-r2-RU.md) | SAPP linux-r2 — Linux на Nikon Z50 с карты, журнал с первой инструкции ядра |
| [SAPP-README-r4-RU.md](docs/dec2026/SAPP-README-r4-RU.md) | SAPP linux-r4 — Linux на Z50: второе ядро процессора |
