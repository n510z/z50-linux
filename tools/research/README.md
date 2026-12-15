# tools/research — the LCD path and performance research series

[Русская версия](README.ru.md)

Two research series. `socionext-lcd/` — the research series of 2026-11-24 on the LCD path and
booting Linux on the Socionext Milbeaut M10V SoC: five experiments (a2–a5) and the common
utilities of `main/`. Their outcomes are in the LCD and boot state
([docs/status.md](../../docs/status.md)) and in the boot chain description
([docs/boot-on-camera.md](../../docs/boot-on-camera.md)). `perf-overclock/` — the series of
2026-12-04: static analysis of the PLL overclocking registers (`0x04264xxx`) in the EG image,
candidate edits of the UI Go files based on the camera runs 91–94, and extraction of the kernel
page dump; the outcomes are in the
[z50-cpu-perf](https://github.com/n510z/z50-cpu-perf/blob/main/README.md) repository.

## Contents

64 files; the groups are by sub-folder, the full list with sizes, dates and the first comment is
in [FILES.tsv](FILES.tsv).

| Folder | Files | What it is |
|---|---|---|
| `socionext-lcd/a2-emulator/src/` | 4 | The encoder/scene model for LCD emulation: `encmodel.h` + `encmodel_test.c`, `mp4build.py`, `find_calls.py`; `emu_watch.py` and `mkscene.py` are not duplicated here — byte-identical copies live in the sibling repository [z50-open-gate](https://github.com/n510z/z50-open-gate/blob/main/README.md), [tools/round2/b4q-og-qemu/src/](https://github.com/n510z/z50-open-gate/tree/main/tools/round2/b4q-og-qemu/src) |
| `socionext-lcd/a2b-opengate/src/` | 13 | EG firmware edits for the open gate research (see [z50-open-gate](https://github.com/n510z/z50-open-gate/blob/main/README.md)): `apply_final_edits.py`…`apply_final_edits5.py`, table search (`atlas_lookup.py`, `find_mapping.py`), disassembler and xrefs (`disasm.py`, `find_callers.py`, `xrefs_range.py`, `dump_u16.py`, `dump_u32.py`), `ctx.py`; `apply_final_edits6.py`, `contract_tall.py`, `find_videotables.py`, `test_selector_unicorn.py` live only in [z50-open-gate](https://github.com/n510z/z50-open-gate/blob/main/README.md), [tools/round2/b4a-og-unicorn/src/](https://github.com/n510z/z50-open-gate/tree/main/tools/round2/b4a-og-unicorn/src) |
| `socionext-lcd/a3-lcd-power/` | 8 | LCD power and pins: the EG pin table (`pintable.py`, `pintab.py` — from the lcd-probe-20261123 journals), the EX MCU helper (`extool.py`), MMIO and branch scans (`mmioscan.py`, `bref.py`), `relib.py`, `dumpd.py`, `summ_logs.py` |
| `socionext-lcd/a4-linuxapp/src/` | 7 | The LINUXAPP NKA application — booting Linux from the running stock firmware (see [z50-apps-menu](https://github.com/n510z/z50-apps-menu/blob/main/README.md)): `linuxapp.c`, `build_linuxapp.py`, `test_linuxapp.py`, the GIC and page table scans (`gic_scan.py`, `l1table_probe.py`), `disasm_probe.py`, `park_stub.py` |
| `socionext-lcd/a5-lcd-controller/src/` | 6 | The LCD controller: the fbdev driver skeleton `nikon-z50-fb.c`, the firmware call graph (`fw_callgraph.py`), the CLKSTOP gate arguments (`clkstop_args.py`), `movwt.py`, `replay_diff.py`, `test_fb_sequence.py` |
| `socionext-lcd/main/` | 14 | Common utilities of the series: `clkstop/` (the CLKSTOP1..5 decoder at `0x04280078`, `make_replay11.py`, `list_ports.ps1`), `emu-video/` (`test_emurec.sh`, `stop_emurec.ps1`), `lcd/` (`make_lcd_tests.py`, `make_replay14.py`), `spi8/` (`find_spi_users.py`), edits of the report documents of the series (`patch_doc47_v2.py`…`patch_doc48_v3.py`, `patch_totals_v2.py` — workspace documents 47/48, not part of the repository) |
| `perf-overclock/oc-clock/` | 5 | Clock overclocking: the `0x04264xxx` PLL literals in the EG image — `disasm_pll.py`, `disasm_sites.py`, `deep_sites.py`, `scan_movt.py`, the spot check `oc_check_coord.py` |
| `perf-overclock/ui-perf/candidates/` | 6 | Candidate edits of the UI Go files from runs 91–94: `lcd_linux.go`, `lcd_pixels.go`, `journal_linux.go`, `xdesktop_linux.go` + tests (`xdesktop_linux_test.go`, `lcd_pokedelay_test.go`) |
| `perf-overclock/coord-pgdump/` | 1 | `extract_pgdump.py` — extraction of the kernel page dump (`z50_st…`) |

## How to run

- Dependencies (the imports column of `FILES.tsv`): `capstone` (15 scripts), `numpy` (2),
  `PIL`/Pillow (1), `av`/PyAV (2), `keystone` (2), `unicorn` (1). Modules of the research
  workspace that are not part of the repository: `build_nka`, `test_apps_s140`.
- **Hard-coded workstation paths:** 27 of the 64 files (the USERPATH mark in `FILES.tsv`) carry
  hard-coded paths of the research machine — edit the paths at the top of a script before running
  it: 23 in `socionext-lcd/` and 4 in `perf-overclock/`.
- 5 scripts mention a firmware image or module file (FWREF = 5 in `FILES.tsv`); the images
  themselves are not in the tree — the ready kits are published in the GitHub Release.

## Status

Historical research scripts: they are kept as the record of how each result of the 2026-11-24
series (LCD) and the 2026-12-04 series (performance/overclocking) was obtained. The folder is not
maintained. The report documents of the experiments (workspace documents 47/48) are not part of
the repository; the LCD and boot state is in [docs/status.md](../../docs/status.md) and
[docs/roadmap.md](../../docs/roadmap.md).

## License and rights

Most own scripts and sources of the folder carry no license header; the exceptions keep theirs:
`socionext-lcd/a2-emulator/src/encmodel.h` and `encmodel_test.c` — `GPL-2.0-or-later`,
`socionext-lcd/a4-linuxapp/src/linuxapp.c` — `GPL-3.0-or-later`,
`socionext-lcd/a5-lcd-controller/src/nikon-z50-fb.c` — `GPL-2.0`. The rest are covered by the
repository license — GNU GPL v3.0 or later (the [LICENSE](../../LICENSE) file in the repository root).

## Provenance

workspace: Z:\proshivka\линукс — the Socionext LCD experiments (2026-11-24) and the performance/overclocking research (2026-12-04)
