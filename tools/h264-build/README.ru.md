# tools/h264-build — сборочная цепочка ядра с драйвером декодера H.264

[English version](README.md)

Исторические скрипты цепочки, собравшей ядро с тестовым драйвером декодера H.264 (блок
0x24070000) и доведшей его до камеры: первый кадр 3840×2160 — 2026-12-06, восемь кадров
подряд с совпавшими контрольными пробами — к утру 2026-12-07 [CAM]. История, устройство
драйвера и результаты — в документе
[h264-decoder-on-camera](../../docs/h264-decoder-on-camera.ru.md); исходники драйвера и
камерные тесты живут по соседству, в [tools/kernel](../kernel/README.ru.md). Состав: разбор
дампа модуля EG штатной прошивки (callrefs.py, slice.py, workscan.py, workrefs.py,
local_slice.py); сверка верификатора контрольных проб с программным декодированием
(series_ref.py); сборка ядра в Alpine-VM под QEMU — одним скриптом (pd_build_complete.py)
или связкой drain_vm.py → drain_setup.py → drain_compile.py → drain_build.py/drain_export.py
с транспортом guest.py; проверка в QEMU, сборка комплекта и установка по USB
(drain_verify_install.py); ожидание камеры и запуск теста (drain_wait_camera.py); склейка с
настольным комплектом r103-ui и установка на карту (install_combined_r103.py).

| Метка | Значение |
|---|---|
| `[STATIC]` | прочитано в исходниках, не исполнялось |
| `[QEMU]` | исполнено в эмуляторе — не на камере |
| `[CAM]` | подтверждено на физической камере |

## Файлы

| Файл | Назначение |
|---|---|
| [`guest.py`](guest.py) | Транспорт к сборочной VM: посылает команду shell на консоль VM (TCP 127.0.0.1:4655) и возвращает вывод; режим zimage выгружает zImage из VM как base64 со сверкой sha256 и сохраняет h264-zImage рядом с собой |
| [`callrefs.py`](callrefs.py) | Ищет в дампе модуля EG вызовы BL на заданный адрес и слова-указатели вида «адрес|1»; аргумент — адрес назначения |
| [`slice.py`](slice.py) | Дизассемблирует capstone (Thumb) заданный диапазон того же дампа с распечаткой PC-относительных литералов; аргументы — начало и конец |
| [`workrefs.py`](workrefs.py) | Печатает адреса 4-байтовых слов дампа, значения которых попадают в фиксированное окно 0xc1d770c0–0xc1d77150 |
| [`workscan.py`](workscan.py) | Дизассемблирует два зашитых диапазона дампа: 0x10518880–0x10518b60 и 0x10518ba0–0x10518d80 |
| [`local_slice.py`](local_slice.py) | То же, что slice.py, но по локальной копии дампа eg-video.bin из рабочей папки цепочки; аргументы — начало и конец |
| [`series_ref.py`](series_ref.py) | Программно декодирует HC06TEST.264 через PyAV (восемь кадров 3840×2160), строит записи контрольных проб (по четыре точки на кадр, 128 байт) и сверяет их верификатором из tools/kernel; затем убеждается, что верификатор отвергает укороченную серию, испорченные пиксели, повтор времени и повтор пикселей |
| [`pd_build_complete.py`](pd_build_complete.py) | Разовая сборка «всё в одном»: HTTP-сервер 127.0.0.1:8464 раздаёт три исходника драйвера, ждёт приглашение логина в журнале pd-final-serial.log, входит по серийному сокету, монтирует /dev/vda с деревом сборки в /w, ставит кросс-тулчейн через apk, кладёт исходники в drivers/soc дерева r76, bind-mount поверх них файл r87-версии sdhci-milbeaut.c, собирает make O=/w/r85-wifi-out -j3 zImage (arm-none-eabi, зашитая метка сборки), принимает Image/zImage обратно по HTTP POST со сверкой sha256 и маркером work_banks=2x12MiB; пишет completed-Image.bin и completed-zImage.bin |
| [`pd_export.py`](pd_export.py) | Только выгрузка: узнаёт в VM размер и sha256, принимает Image/zImage по TCP 8465 (гость сам шлёт через nc), сверяет размер, хеш и маркер work_banks=2x12MiB; пишет те же completed-файлы |
| [`drain_vm.py`](drain_vm.py) | Регенерирует drain_setup.py, drain_build.py и drain_export.py из pd-скриптов текстовыми подстановками (журнал drain1-serial.log, маркер first-frame, префикс drain-), поднимает в QEMU Alpine x86_64 netboot VM (TCG, 3 vCPU, 4096 МиБ, диск pd-build.qcow2, serial на TCP 4655, QMP 4656) и запускает drain_setup.py; VM продолжает работать для сборки |
| [`drain_setup.py`](drain_setup.py) | Ждёт приглашение логина в drain1-serial.log, входит по серийному сокету, монтирует /dev/vda в /w, подключает community-репозиторий Alpine и ставит пакеты сборки: build-base, gcc-arm-none-eabi, binutils-arm-none-eabi, bc, bison, flex, perl, openssl-dev, elfutils-dev, patch |
| [`drain_build.py`](drain_build.py) | Сборочная половина pd_build_complete.py: HTTP-сервер 8464, загрузка трёх исходников в drivers/soc, bind-mount sdhci-milbeaut.c, make zImage, проверка символа z50_codec_pd1_submit в System.map, sync |
| [`drain_compile.py`](drain_compile.py) | Ждёт в drain1-serial.log конца установки пакетов (READY и «OK: … MiB in»), затем запускает drain_build.py и drain_export.py по очереди |
| [`drain_export.py`](drain_export.py) | Вариант pd_export.py: тот же перенос по TCP 8465, вместо work_banks требует маркер first-frame; пишет drain-Image.bin и drain-zImage.bin |
| [`drain_verify_install.py`](drain_verify_install.py) | Ждёт drain-Image.bin/drain-zImage.bin, проверяет маркер output drain в несжатом Image, параллельно гоняет test_h264_pool_arm.py (QEMU-проверка пула и серии на ядре с драйвером) и build_h264_memory_probe.py (сборка SD-комплекта из r102 с новым ядром в out/h264-linux-drain8), требует Z50_SEQUENCE_IDLE_PASS в qemu-pool-test.log, копирует журнал и zImage в комплект и ставит комплект на камеру через bt_console.py install |
| [`drain_wait_camera.py`](drain_wait_camera.py) | До 180 с ждёт USB-serial порт камеры с Linux (VID 0x0525, PID 0xa4a7), открывает консоль bt_console, читает boot_id, проверяет наличие sequence_samples у устройства кодека и метку lcd-init PASS в /run/lcd.log, пропускает зашитый boot_id прежнего прогона и запускает серийный тест декодера из test_h264_power_usb |
| [`install_combined_r103.py`](install_combined_r103.py) | Склеивает манифесты настольного комплекта r103-ui-7 и combined-комплекта r103+drain8 в общий комплект (проверка размера и sha256 каждого файла), затем ставит загрузочные файлы на карту по зашитой букве диска: проверка «той ли это карты» (HC06TEST.264 и H09TABLE.BIN по хешам), отказ при staged-остатках и лишних SAPP*.BIN, резервная копия с меткой времени, поэтапная замена через staging с откатом при сбое, финальная сверка; пишет card-install.json |

## Как пользоваться

Скрипты — запись одной конкретной цепочки прогонов: в них зашиты пути воркспейса (копия
дерева ядра, рабочие каталоги tmp, каталоги выходов), порты 4655/4656/8464/8465 и буква
диска карты, поэтому вне исследовательской среды они требуют правки [STATIC]. Порядок работы
цепочки — по документу и по тексту скриптов:

```
# разбор дампов и эталон (хост, только чтение)
python callrefs.py 0x<адрес>            # вызовы BL и указатели на адрес в дампе EG
python slice.py 0x<начало> 0x<конец>    # дизассемблировка диапазона дампа EG
python workscan.py                      # два зашитых диапазона
python workrefs.py                      # слова из фиксированного окна
python series_ref.py                    # сверка верификатора проб с PyAV

# сборка ядра в VM
python drain_vm.py                      # VM Alpine x86_64 + пакеты (+ регенерация drain-скриптов)
python drain_compile.py                 # make zImage, выгрузка drain-Image.bin / drain-zImage.bin
python drain_verify_install.py          # QEMU-проверка пула, сборка комплекта, установка по USB
python drain_wait_camera.py             # ждать камеру и запустить серийный тест декодера

# альтернативы
python pd_build_complete.py             # разовая сборка «всё в одном» (VM с журналом pd-final-serial.log)
python install_combined_r103.py         # склейка с r103-ui и установка на карту
```

Сверочные маркеры цепочки: work_banks=2x12MiB у pd-версии, first-frame у drain_export.py,
output drain у drain_verify_install.py, Z50_SEQUENCE_IDLE_PASS в журнале QEMU-проверки пула,
z50_codec_pd1_submit в System.map. Из сторонних зависимостей: capstone (дизассемблировка),
PyAV (series_ref.py), pyserial (drain_wait_camera.py); цепочка вызывает инструменты
tools/kernel (test_h264_pool_arm.py, build_h264_memory_probe.py, test_h264_power_usb.py) и
bt_console.py из корня репозитория — по их копиям в воркспейсе.

## Безопасность

- `drain_wait_camera.py` открывает USB-serial консоль камеры (VID 0x0525, PID 0xa4a7) и
  запускает тест декодера: тот циклит домен питания PD1, открывает гейты тактов, сбрасывает
  блок и подаёт кадры — записи в регистры железа камеры; по документу, чтение обесточенного
  блока вешало камеру.
- `drain_verify_install.py` ставит комплект на камеру через USB-консоль: bt_console.py
  install записывает загрузочные файлы на карту камеры с пофайловой сверкой sha256.
- `install_combined_r103.py` пишет загрузочные файлы прямо на карту по зашитой букве диска —
  с резервной копией, поэтапной заменой через staging и откатом при сбое.
- Остальные скрипты папки касаются только локальной VM QEMU, дампов и файлов хоста.
- Любой шаг, трогающий камеру или её карту, — решение владельца.

## Что проверено, а что нет

- Цепочка отработала до конца: ядро с драйвером собрано, QEMU-проверка пула и серии прошла
  (Z50_SEQUENCE_IDLE_PASS) [QEMU], на камере получены первый кадр и серия из восьми кадров
  3840×2160 в правильном порядке с совпавшими пробами [CAM]; журналы и детали — в документе.
- Декодера в QEMU нет: корректность декодирования проверяется только на камере [QEMU].
- workscan.py, workrefs.py и boot_id-фильтр drain_wait_camera.py — фиксации одного
  расследования (зашитые адреса и идентификаторы прогона), не переиспользуемые инструменты
  [STATIC].
- Свежие исходники драйвера — в tools/kernel; эта папка хранит конвейер сборки, проверки и
  установки [STATIC].

## Лицензия и права

Ни один файл папки не несёт заголовка лицензии; все покрыты лицензией репозитория — GNU GPL
v3.0 или новее (файл [LICENSE](../../LICENSE) в корне репозитория).

## Первоисточники

tmp: C:\tmp\z50-h264-build — скрипты сборочной цепочки декодера (2026-12-05 — 2026-12-07)
