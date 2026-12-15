# Pitfalls: hardware and environment safety

[Русская версия](pitfalls.ru.md)

Everything below cost camera reboots or false leads; verified on the live
camera or against the stock decompilation. Classes: [CAM] — camera, [STATIC] —
firmware statics, [QEMU] — QEMU, [CODE] — source code (kernel and tools), [HYP] — hypothesis.

## Hardware: what can kill a session

1. **RAM_PD hangs the camera hard.** The registers `0x04281058`/`0x0428105C`
   have nothing to do with Bluetooth (the BSP domains are SD/NF/USB/NETSEC/PCIe
   only). Writing `0` to both at once → green screen, USB gone; only a battery
   pull helped [CAM]. **Never write RAM_PD wholesale.**
2. **Reading un-clocked blocks hangs the system.** The HDMI blocks `0x2016C000`
   / `0x2017F800` / `0x20160600` are parked under Linux (domains `0x04281038`
   bit 17 and `0x04281040` bit 13): reading before un-parking freezes the
   camera [CAM]. Order: first the domain write aliases (`0x04281238 ←
   0x00020000`, `0x04281240 ← 0x00002000`), then reads of
   `0x20160414`/`0x20160600`.
3. **Neighboring domain bits kill the system.** Bits 1/4/6 of `0x0428103C`
   crashed the camera in r44 — do not touch neighboring bits while un-parking [CAM].
4. **GPIO data writes need the pin mask.** The data registers
   `0x04282000 + 4·port` only change pins named in the upper half of the word:
   `0x00080008` sets P11.3, `0x00000008` does nothing. DDR/EPCR/pull-ups and
   `0x04280088` are plain registers [CAM].
5. **P9.0 is the BT module-power indicator.** In the stock firmware it reads 1
   (module off) and drops to 0 about 100 ms after the power request. If P9.0
   stays 1 after `bt power on` — the module is unpowered; look at the MCU
   side, not the UART [CAM].
6. **The MCU is silent on family 0x11 under Linux.** The stock WDC sends
   `{3,1}` (listener, wait ≤1 s) and only then the `{1,1}` prepare; the MCU
   answers `{0x11, 2, 8, code 4}`. Under Linux there is no reply to prepare or
   power, although family 1 is answered. The `0x11` handler inside the EX MCU
   firmware (`ex1630_021000.bi`, Cortex-M4) is not found: the tables
   `0x2000d308`/`0x2000ef08` hold weak stubs, no static initializer exists.
   Open question: what makes the controller honour prepare/power [CAM]+[STATIC].
7. **P8.13 is not the module's "power button".** With BT on it stays an input;
   writing 1 to its latch 10 ms after prepare outputs nothing [CAM]+[STATIC].
8. **The EX MCU has no "SoC went silent" timeout** — Linux lives > 20 min
   without keep-alive [CAM]. The rails are set at POWER-ON before the SoC loads.
   Good news; but there is **no battery indicator in Linux** — watch the
   charge manually.
9. **The stock EG firmware never runs under Linux** (the `SAPP*.BIN` ROM
   gate): sensor, ISP, sound are all dead without separate effort; do not
   expect a "half-camera".
10. **VFP/NEON are absent from the silicon.** Everything is built soft-float
    (armel); armhf binaries die with SIGILL. `CONFIG_NEON=y` in the kernel
    config is a trap: once NEON paths appear (cryptography), that code will
    execute and crash.
11. **SD limits of this chain:** the DT caps the boot card at
    `max-frequency = <25000000>` (25 MHz, controller `mmc@2a100000`) and the
    Wi-Fi SDIO (`mmc@2a200000`) at 50 MHz; these are DT caps, not bus
    measurements. The sdhci-milbeaut driver additionally divides its input
    clock by 4, so the effective card clock limit of ≈ 12.5 MHz is derived
    from the driver code, not measured; what is measured and what is derived
    is analysed in the sibling repository:
    [sd-card-bottleneck.md](https://github.com/n510z/z50-cpu-perf/blob/main/docs/sd-card-bottleneck.md).
    Early-boot journal writes go through PIO SDHCI (every printk is a PIO
    sector write, +3.4 s of initcalls versus QEMU). The loader reads the card
    with 128-byte ROM FAT API requests — a ~14 MB image takes a noticeable
    time [HYP: the main non-kernel boot limit].
12. **The camera shell has no pipes:** `dmesg | grep` dumps the whole dmesg;
    filter on the PC. `cat` of a binary file corrupts it [CAM].
13. **SAPP conflicts:** exactly one `SAPP*.BIN` must be in the card root —
    `prepare-card.ps1` checks and refuses to run with foreign SAPP files.

## Build and host environment

14. **Build VM:** a full kernel build ≈ 2 h (incremental ≈ 7 min); before
    **any** `make` export `ARCH=arm CROSS_COMPILE=arm-none-eabi-` — a bare
    `make olddefconfig` rewrites `.config` for x86 (keep a saved base `.config`
    around for restoration).
15. **Two `qemu-system-arm.exe`:** the build VM and the camera emulator share
    the process name. Tell them apart by the command line (`Get-CimInstance
    Win32_Process`). A foreign session → "another QEMU is running";
    **never kill it**.
16. **Trimmed Go SDK:** no `encoding/hex`; `syscall` for linux/arm lacks
    `Poll`/`PollFd`/`CRTSCTS`/`Termios.Speed` (raw `SYS_POLL`, the baud rate
    via the CBAUD bits of `Cflag`, B3000000 = 0x100d). Unit tests run only on
    pure file pairs. A cross-build from the network drive takes 5–10 min — run
    it in the background. `gofmt -l .` in the root recurses into
    `out/` — pass file names.
17. **QEMU and UNC paths:** QEMU on Windows cannot open `\\vmware-host\…` (the
    form `Path.resolve()` returns for files on a network drive) — use
    `os.path.abspath` + short relative names.
18. **PowerShell 5.1 reads a BOM-less .ps1 as ANSI** — a Cyrillic path (such as
    the working-tree path of the project) inside a script turns into mojibake:
    `cd` into the directory and use `(Get-Location).Path`, or pass the path as
    an argument. In a `powershell -Command "…"` one-liner from Git Bash, bash
    expands `$_` — put such logic into a script file.
19. **Git Bash:** pass `-CardRoot "E:\\"` to `prepare-card.ps1` — an unquoted
    `E:\` loses its backslash.
20. **USB install requires a power cycle:** `bt_console.py install` writes the
    files, but the new kit starts only after a camera power cycle (a reboot
    from Linux does not re-run the boot chain).
21. **Debugging silent gaps:** the `exec /init → Run /init` gap (~4.7 s in
    run43) has no journal lines and is unexplained; if Linux dies before /init
    there will be no messages — you need an external channel (the LED, the
    PIO journal up to the SD).
22. **This place's heredoc trap:** in a bash heredoc, `\\n` reaches Python as
    `\n` — Go string literals got real newlines inside them twice. Write Go
    through the Write/Edit tools, not heredocs.

## The r103 desktop, the decoder, publishing

23. **A personal card listing got into a camera log.** The `h264-clock-baseline.txt`
    log originally contained the card root listing (`ls /run/z50-log`, 456 lines of
    file names) — removed before publishing; the log is shorter than the original. A
    rule without exceptions: card listings, serial numbers and personal data never go
    into the repository — the publication rules are in [artifacts](artifacts.md) [CAM].
24. **`XDamageReportNonEmpty` reports the whole window.** Level 3 sends the whole
    window; one event per rectangle only arrives at level 1 (`DeltaRectangles`) — the
    X server 21.1.7 sources. With the old level the damage ring produced 720×480
    windows instead of rectangles [STATIC] [QEMU].
25. **X events get stuck in Xlib's internal queue.** An observer waiting in
    `select()` on a separate X connection after `XSync` never woke: the events stayed
    in the Xlib queue. Rule: the damage observer lives on the same connection as the
    pointer injector [QEMU].
26. **The stand lies if you take it at its word.** `xdotool getwindowgeometry` adds
    the frame extents for a reparented window; in a narrow test window the title-bar
    centre is the minimize button; a “click under video” measured by the damage
    counter catches the video frame, not the click; `/proc/<pid>/io` is absent from
    the r102 kernel; stand runs during a kit build on the same host give distorted
    numbers (307 s) and abort (`rc=1`). Check the measurement method on scenarios
    that are understood in advance [QEMU].
27. **The cache prewarm took three reworks to become usable.** A single
    `posix_fadvise` over the WebKit library (79.7 MiB) never yielded the CPU to the
    user; “any repaint = busy” waited forever on an empty desktop (JWM repaints a
    54×52 px square three times a second); counting each piece as a whole MiB made
    the budget counter lie (`150 MiB, budget reached` after ~150 small files).
    Rule: yield by the real load and count real bytes [QEMU].
28. **The prelaunched window's minimize was lost.** The window was found before its
    first map, the command went to a window the manager did not own yet; the second
    minimize swallowed the user's tap. Rule: look for visible windows only, minimize
    a second time only if no pointer command arrived after the first one [QEMU].
29. **`input.py` crashed on its first line** — the desktop did not start. The error
    was `'str' object has no attribute 'decode'`: the handler was written for bytes
    and called with strings. Rule: check the types at the X handler boundary before
    the desktop starts [QEMU].
30. **`bt_console.py install` does not know `MEDIA93.SFS`.** The installer can only
    write the `M……` parts and `DESK93.SFS` — with it the r103 kit cannot be put on
    the card and will not boot. Rule: install r103 only with `prepare-card.ps1` from
    the kit folder [STATIC].
31. **The decoder handshake.** The first frame attempt returned `result=-110`
    (`events=0x80 count=1 size=0x7743`) — only the slot acknowledgement arrived, no
    frame, until the “select the slot, wait for the acknowledgement, feed the frame”
    step was added; the eight-frame series reported eight completions, but all of
    them showed frame 1 in bank 0, until the slot “save” operation (`0x454=2` with
    an acknowledgement wait) was added to the step; the first frame repeated and the
    last one was lost until the buffered output drain was requested. The interrupt
    numbers are easy to mix up: `irq=28` in `dma_probe` is the Linux platform
    number, the device tree says SPI 78, `/proc/interrupts` would show 110, QEMU
    prints 29 [CAM] [QEMU].
32. **The `pm_uncertain` state blocks the driver.** If a power transition was not
    acknowledged, the driver refuses every operation on the block until a reboot and
    keeps the DMA slabs reserved, so that a late bus transaction cannot land in
    someone else's memory. Rule: after an unacknowledged transition — only a camera
    power cycle [CODE].
33. **A warm page cache pretends to be the card speed.** `perf sd` gave 10.7–11 MB/s
    with 669 MiB in the cache — that is the cache, not the card; the cold speed is
    measured only after dropping the cache. The base clock: the base clock field of
    the SD host CAPS reads zero, the boot glue guesses 50 MHz, the driver divides it
    by 4 — hence the 12.5 MHz cap [CAM].
34. **Dangerous hardware not covered by the items above.** Reading an unclocked
    block hangs the camera — to the HDMI blocks of item 2 add `0x04294000`,
    `0x04009000`, `0x2013xxxx`, `0x2021xxxx`, GEVG `0x2018xxxx`; the
    `GCTL.CORESOFTRESET` and `0x20016000` writes kill the bus/system; `CLKSEL10`
    writes are read-modify-write only (the memory fields share the word); at the
    sensor port USIO ch8 (`0x2C0A0808`) never read the TX (+0x00) and RX (+0x04)
    registers — reading RX pops the FIFO, start at +0x08; the EDID commands
    (`0x2017F810`/`0x2017F850`) are forbidden until the stock ISR `0x10268efc` is
    decoded; a DDR memory PLL retune — never; blind IPCU commands to the ARM926 and
    blind PMIC writes are forbidden [CAM] [STATIC].

## Provenance

workspace: [`линукс`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102) — the project working tree: the camera-run and experiment journals behind every item (2026-11-20 — 2026-12-05); the EX MCU firmware module `ex1630_021000.bi` is quoted from the local decompilation snapshot in the working tree
workspace: [`linux2/docs`](../research-2026-12/linux2-r103/docs/) — dangerous operations and r103 measurement traps (2026-12-06 — 2026-12-07)
workspace: [`линукс/out/camera-runs`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/out/camera-runs) — the decoder logs (2026-12-06 — 2026-12-07)
