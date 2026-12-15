# Web findings + small repos (abaeyens, Bosch, theta, Sigma fp)

[Русская версия](06-web-and-misc.ru.md)

> Archival document. Original: Z:\proshivka\mv10\tmp\usb43-fix-2026-11-21\round2\re-hw\06-web-and-misc.md.


## abaeyens_qemu-expeed (Z6II QEMU + DOOM on a live camera!)
- A QEMU model of the Z6II dual-Expeed with working live view/menu/photo (see the status-list table in the README: EVF/HDMI/AF/VR = no).
- THE MAIN THING: scripts/usb/load_doom.py — the STOCK Z6II 1.70 firmware accepts a binary upload into high DRAM 0xD0000000 via the USB/PTP vendor operations 0x94FE SERVICE_WRAP_SEND / 0x94FF SERVICE_WRAP_RECV (sub-ops 0xF001/0xF036/0xF037); then a hook of a GIC SGI slot: ISR table 0xC2B47260 + 4*n, triggered by writing 0x02000000|n into GICD_SGIR 0x04301F00 → the payload starts immediately. Without a firmware patch!
- Conclusion for the Z50: look for "service wrap" operations in EG 2.60 (PTP vendor 0x94xx, F0xx sub-ops) — a code-upload channel may exist in stock.
- DOOM port: an ordinary aarch64 cross-compiler, a binary with .bss up to 0x909d3328; on the camera you exit via DISP. USB connection in menu mode (not live view).

## ea_bosch_headunit_root (DualOS T-Kernel RTOS+Linux = the same topology as the M10V!)
- Attack surface: secret menu, firmware update, USB enumeration; the serial console is looked for via the board's pads; root via u-boot (env editing) + ssh; a non-invasive exploit via a vulnerability in a mounted USB script (creating a file on the flash drive → autostart → remount rw + sshd).
- docs/rtos_interaction.md: an inventory of RTOS processes (nor0/processes/*.out), the LibOSAL layer, a settings registry, message queues (app ID/service ID/opcodes), IPC across the OS boundary. For us: an analog of EX MCU/IPC reverse engineering.

## trolldbois_theta (Ricoh Theta S, notebooks)
- Firmware section XOR keys are recovered from zero words (XOR(0,0)=key; 10136 sections/10013 unique keys) — the Jupyter approach: iterative notebooks as a lab log.

## Sigma fp fpSup (docs 32 §7 confirmed)
- The factory shell fpSup: 77 commands (memory/registers/sensor), AutoRun.txt from the card; sources github.com/ijigen/fpSup, cined.com. Activation via a file on the card — like nx_dev.adj. Our base, for the reference book — as "class 0": a vendor shell out of the box.

## WEB sources (verified)
### OpenIPC ipctool — sensor-driver-extraction (a must-read for sensors)
- A ptrace(2) syscall interceptor (ipctool trace, ARM32): hooks open/read/write/ioctl/nanosleep + PTRACE_O_TRACECLONE; decodes /dev/i2c-*, /dev/hi_i2c, SPI, GPIO, MIPI/VI structures, MTD into the readable form sensor_write_register(addr,val).
- Pipeline: (1) cross-compilation musl+UPX (the kernel rejects plain static ELF); (2) on the camera: killall the streamer, run under trace ~35s (init+AE loop), bind-mount wrapper for soft starters, --skip=usleep against busy-poll, </dev/null against SIGTTIN, --output=PATH; (3) post-processing with 3 python scripts: trace_segment.py (phases pre_sensor/init/mode_switch/post_init/runtime by the stream-on signatures: SmartSens 0x0100, Sony IMX 0x3000, SOI/JX 0x0012), trace_to_driver.py (a HiSilicon-style C skeleton: _linear_init table + _post_init_exposure_prime + _ae_step), trace_diff.py (address/value/LCS coverage vs the reference); (4) validation (169/169 regs = 100%); (5) ipctool sensor monitor — polling the AE registers of a live sensor (there is NO gain LUT in the trace — values only).
- Portability: on our Linux on the Z50 (SAPP boot) — a ptrace tracer for the I2C drivers of buttons/touch/audio and for capturing the sensor init sequence.

### Ghidra
- Version Tracking with correlators — carrying functions between firmware versions (CHDK wiki — porting workflow); FunctionID (an analog of FLIRT) and BSim (fuzzy matching of functions against a DB) for library functions; headless analyzeHeadless (+a glitch: the processor option is ignored for ARM != v8, issue #2293); SVD-Loader (Leveldown Security) — loading CMSIS-SVD peripheral definitions into Ghidra for bare metal (an EX MCU of the STM32 class!).
### Linux debugging without a UART
- netconsole (cmdline netconsole=@ip/dst, dynamic /sys/kernel/config/netconsole), kprobes/kretprobes via /sys/kernel/tracing/kprobe_events (tracing V4L2 ioctls on a live camera), kheaders (modprobe kheaders → /sys/kernel/kheaders.tar.xz — the headers of the RUNNING kernel for building modules in place), USB gadget serial console=ttyGS0 (after the gadget driver is loaded), earlycon/earlyprintk, kgdb.
- U-Boot: gadget functions (mass storage/network), env editing = root entry (Bosch); u-boot itself does not give ttyGS0.
### GPL requests
- The Ricoh Imaging official OSS portal (ricoh-imaging.co.jp/english/products/oss) — Pentax camera sources; if the model is not there — a written request under GPL §3(b) with the cost of the medium covered (the address from the camera's license notices).
### Tools
- binwalk -e (SquashFS/JFFS2 unpacking), YARA (signature rules over the firmware tree), bingrep (grep over ELF/Mach-O/PE of different architectures), cmsis-svd (a python package + the cmsis-svd-data repo of SVD files; SVDConv), SVD-Loader-Ghidra; Qiling (emulation of Linux/Android binaries with a syscall layer, hook_syscall — for the camera's userland daemons), frida-gadget injection (APK/native, ADB+frida-server on Android cameras — for X2DII/Hasselblad).
