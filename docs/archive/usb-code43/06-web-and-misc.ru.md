# Веб-находки + мелкие репо (abaeyens, Bosch, theta, Sigma fp)

[English version](06-web-and-misc.md)

> Архивный документ. Первоисточник: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\round2\re-hw\06-web-and-misc.md.


## abaeyens_qemu-expeed (Z6II QEMU + DOOM на живой камере!)
- QEMU-модель Z6II dual-Expeed с работающим live view/меню/фото (см. README таблицу статус-листа: EVF/HDMI/AF/VR = нет).
- ГЛАВНОЕ: scripts/usb/load_doom.py — СТОКОВАЯ прошивка Z6II 1.70 принимает через USB/PTP vendor-операции 0x94FE SERVICE_WRAP_SEND / 0x94FF SERVICE_WRAP_RECV (саб-опы 0xF001/0xF036/0xF037) загрузку бинарника в high DRAM 0xD0000000; затем хук GIC SGI слота: таблица ISR 0xC2B47260 + 4*n, триггер записью 0x02000000|n в GICD_SGIR 0x04301F00 → запуск payload немедленно. Без патча прошивки!
- Вывод для Z50: искать «service wrap»-операции в EG 2.60 (PTP vendor 0x94xx, F0xx-сабопы) — канал загрузки кода может существовать в стоке.
- DOOM-порт: обычный aarch64 кросс-компилятор, бинарник с .bss до 0x909d3328; на камере выходит по DISP. USB-подключение в режиме меню (не live view).

## ea_bosch_headunit_root (DualOS T-Kernel RTOS+Linux = та же топология, что M10V!)
- Атак-сёрфейс: secret menu, firmware update, enumeration USB; serial console ищут по падам платы; root через u-boot (env-редактирование) + ssh; неинвазивный эксплойт через уязвимость в примонтированном USB-скрипте (создание файла на флешке → autostart → remount rw + sshd).
- docs/rtos_interaction.md: инвентаризация RTOS-процессов (nor0/processes/*.out), LibOSAL-слой, реестр настроек, message queues (app ID/service ID/opcodes), IPC через границу OS. Для нас: аналог EX MCU/IPC-реверса.

## trolldbois_theta (Ricoh Theta S, notebooks)
- XOR-ключи секций прошивки восстанавливаются из нулевых слов (XOR(0,0)=ключ; 10136 секций/10013 уникальных ключей) — Jupyter-подход: итеративные notebooks как лабораторный журнал.

## Sigma fp fpSup (docs 32 §7 подтверждено)
- Фабричный шелл fpSup: 77 команд (память/регистры/сенсор), AutoRun.txt с карты; источники github.com/ijigen/fpSup, cined.com. Активация через файл на карте — как nx_dev.adj. Наша база, для справочника — как «класс 0»: vendor shell из коробки.

## WEB-источники (проверенные)
### OpenIPC ipctool — sensor-driver-extraction (маст-рид для сенсоров)
- ptrace(2)-перехватчик syscall'ов (ipctool trace, ARM32): хук open/read/write/ioctl/nanosleep + PTRACE_O_TRACECLONE; декодирует /dev/i2c-*, /dev/hi_i2c, SPI, GPIO, MIPI/VI-структуры, MTD в читаемый вид sensor_write_register(addr,val).
- Пайплайн: (1) кросс-компиляция musl+UPX (kernel отклоняет plain static ELF); (2) на камере: killall стример, запуск под trace ~35с (init+AE-цикл), bind-mount wrapper для софт-стартеров, --skip=usleep против busy-poll, </dev/null против SIGTTIN, --output=PATH; (3) пост-обработка 3 python-скриптами: trace_segment.py (фазы pre_sensor/init/mode_switch/post_init/runtime по сигнатурам stream-on: SmartSens 0x0100, Sony IMX 0x3000, SOI/JX 0x0012), trace_to_driver.py (C-каркас HiSilicon-вида: _linear_init таблица + _post_init_exposure_prime + _ae_step), trace_diff.py (покрытие адресов/значений/LCS vs референс); (4) валидация (169/169 regs = 100%); (5) ipctool sensor monitor — поллинг AE-регистров живого сенсора (LUT gain'ов в трейсе НЕТ — только значения).
- Переносимость: на нашем Linux на Z50 (SAPP-загрузка) — ptrace-трейсер для I2C-драйверов кнопок/тача/звука и для снятия init-последовательности сенсора.

### Ghidra
- Version Tracking с корреляторами — перенос функций между версиями прошивки (CHDK wiki — porting workflow); FunctionID (аналог FLIRT) и BSim (fuzzy-матчинг функций по БД) для библиотечных функций; headless analyzeHeadless (+глюк: опция processor игнорируется для ARM != v8, issue #2293); SVD-Loader (Leveldown Security) — загрузка CMSIS-SVD периферии в Ghidra для bare-metal (EX MCU STM32-класса!).
### Linux-отладка без UART
- netconsole (cmdline netconsole=@ip/dst, dynamic /sys/kernel/config/netconsole), kprobes/kretprobes через /sys/kernel/tracing/kprobe_events (трассировка ioctl'ов V4L2 на живой камере), kheaders (modprobe kheaders → /sys/kernel/kheaders.tar.xz — хедеры РАБОТАЮЩЕГО ядра для сборки модулей на месте), USB gadget serial console=ttyGS0 (после загрузки gadget-драйвера), earlycon/earlyprintk, kgdb.
- U-Boot: gadget-функции (mass storage/network), env-редактирование = root-вход (Bosch); u-boot сам не даёт ttyGS0.
### GPL-запросы
- Ricoh Imaging официальный OSS-портал (ricoh-imaging.co.jp/english/products/oss) — исходники Pentax-камер; если модели нет — письменный запрос по GPL §3(b) с оплатой носителя (адрес из лицензионных notice камеры).
### Инструменты
- binwalk -e (распаковка SquashFS/JFFS2), YARA (правила-сигнатуры по дереву прошивки), bingrep (grep по ELF/Mach-O/PE разных архитектур), cmsis-svd (python-пакет + cmsis-svd-data репо SVD-файлов; SVDConv), SVD-Loader-Ghidra; Qiling (эмуляция Linux/Android бинарей со syscall-слоем, hook_syscall — для юзерленд-демонов камеры), frida-gadget injection (APK/native, ADB+frida-server на Android-камерах — для X2DII/Hasselblad).
