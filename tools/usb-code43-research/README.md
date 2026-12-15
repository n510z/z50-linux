# tools/usb-code43-research — the USB "code 43" research series

[Русская версия](README.ru.md)

The research series of 2026-11-21 and 2026-11-23 on the "code 43" problem (a USB device not
recognized by the host) in the DWC3-based USB stack of the Z50: the clock and reset map, the
reverse of the DWC3 code in the EG firmware, the interconnect scans (GPV/NIC-400) and a
comparative study on the dumps of a Sony ZV-E10 camera. The results of the series went into the
r40–r48 boot research ([tools/sapp-sessions/](../sapp-sessions/README.md)) and into the USB
tracers of [usbtrace/](../../usbtrace/README.md); the related reverse of the stock firmware USB
stack is in the [z50-firmware-re](https://github.com/n510z/z50-firmware-re/blob/main/README.md) repository.

## Contents

58 files; the full list with sizes, dates and the first comment is in [FILES.tsv](FILES.tsv).

| Folder | Files | What it is |
|---|---|---|
| `fix-2026-11-21/clkmap/` | 5 | The clock/reset map: `dis.py`, `lit_scan.py`, `scan_callers.py`, `scan_callers2.py`, `scan_clkrst.py` |
| `fix-2026-11-21/dwc3/` | 5 | Analysis of the DWC3 dumps: `binmap.py`, `parse_dumps.py`, `scan_dumps.py`, `scan_live.py`, `sysregs.py` |
| `fix-2026-11-21/eg-re/` | 7 | Reverse of the EG firmware around USB: `bl_scan.py`, `egdis2.py`, `lean_sweep.py`, `resolve_arm.py`, `sweep_literals.py`, `sweep_v2.py`, `trace_refs.py` |
| `fix-2026-11-21/input-power/` | 2 | `unpack_initramfs.py`, `check_abi.py` — input/power and the initramfs analysis |
| `fix-2026-11-21/lcd/` | 1 | `parse_lcd_dump.py` — analysis of an LCD dump |
| `fix-2026-11-21/links/` | 4 | Search for external sources: `drill_linuxbsp.py`, `search_github.py`, `triage_group_a.py`, `triage_m10v_mono_tree.py` |
| `fix-2026-11-21/round2/interconnect/` | 6 | The bus/interconnect: GPV scans (`scan_eg_gpv.py`, `dis_gpv.py`), the `0x1B110000` literals (`refs_1b11.py`), the CLKSTOP decoder (`decode_clkstop.py`), `pool_dump.py`, `scan_stock_dumps.py` |
| `fix-2026-11-21/round2/planb/` | 8 | "Plan B": how the DWC3 MMIO literals look in EG — `calib_eg.py`, `scan_eg_mmio.py`, `scan_eg_movw.py`, `xref_usb30.py`, `find_loaders.py`, `eg_strings.py`, `disas.py`; `dbgfs_main.c` is a copy of the kernel DWC3 driver's `debugfs.c` kept for comparison |
| `fix-2026-11-21/round2/trace/` | 10 | Literal and xref sweeps: `sweep_literals.py`, `xref_literal.py`, `xrefs2.py`, `arm926_sweep.py`, `disasm.py`, `domtable.py`, `domtable2.py`, `dump0426.py`, `dump0426b.py`, `emu_53074.py` |
| `zve10-2026-11-23/mxic/` | 1 | `sweep_mxic.py` — an MXIC/GPV sweep over the EG and HWBOOT bases |
| `zve10-2026-11-23/nic400/` | 9 | NIC-400 scans over the full image: `blscan.py`, `callees.py`, `coderef.py`, `devmap.py` (device registrations via `0x101bbfb4`), `emu_nic.py` (Unicorn emulation of FUN_103314b4, the "NIC-400 apply", with MMIO recording), `pin_callers.py`, `ptrscan.py`, `ramscan.py`, `sweep28.py` |

## How to run

- Dependencies (the imports column of `FILES.tsv`): `capstone` (19 scripts), `unicorn` (2).
  Besides these pip packages, the folder has no other workspace dependencies.
- **Hard-coded workstation paths:** 43 of the 58 files (the USERPATH mark in `FILES.tsv`) carry
  hard-coded paths of the research machine and local dump names — edit the paths at the top of a
  script before running it. Practically all of `zve10-2026-11-23/` (10 of 10) and most of
  `fix-2026-11-21/` (33 of 48) carry such paths.
- 9 scripts mention a firmware image file (FWREF = 9, all in `zve10-2026-11-23/` — the ZV-E10
  images); the images themselves are not in the tree.

## Status

Historical research scripts: they are kept as the record of how the USB "code 43" problem was
narrowed down and which verification branches were tried (including "plan B" and the comparison
with the ZV-E10). The folder is not maintained. The topic continues in the tracers of
[usbtrace/](../../usbtrace/README.md) and the r40–r48 runs of
[tools/sapp-sessions/](../sapp-sessions/README.md).

## License and rights

Most own scripts of the folder carry no license header; the exceptions keep theirs: six
scripts of `fix-2026-11-21/` (`clkmap/dis.py`, `clkmap/lit_scan.py`, `clkmap/scan_callers.py`,
`clkmap/scan_callers2.py`, `dwc3/scan_dumps.py`, `dwc3/sysregs.py`) — `GPL-3.0-or-later`, and
`fix-2026-11-21/round2/planb/dbgfs_main.c`, a copy of a Linux kernel DWC3 driver file that keeps the
kernel license (GPL-2.0). The rest are covered by the repository license — GNU GPL v3.0 or later (the [LICENSE](../../LICENSE) file in the repository root).

## Provenance

workspace: Z:\proshivka\линукс — the USB "code 43" research (fix-2026-11-21, zve10-2026-11-23), 2026-11-21 — 2026-11-23
