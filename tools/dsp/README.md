# tools/dsp — DSP capture and trace analysis tools for the emulator

[Русская версия](README.ru.md)

The folder answers the question about the DSP block of the SC2000/M10V-generation SoC: does
the Z50 stock firmware touch it. `dsp_capture.py` boots the stock firmware (EG1630WO.BIN) in
the project emulator with maximal tracing — the full MMIO trace, the QEMU debug log, optional
GIC trace events, periodic GDB snapshots of the GIC distributor — and can analyze the
captures (the analyze subcommand). `watch_dsp_irq.py` arms a GDB hardware write watchpoint on
the GICD_ISENABLER7 word to catch the code that enables the DSP interrupt lines.
`dsp_regions.json` is the classification table of the address windows and the list of the
INTIDs of interest (DSP_0/1/2 = 227–229, TL4_0/1 = 247–248). Everything these tools produce
is emulator-level evidence [QEMU], not camera evidence. Dates: 2026-12-06.

| Tag | Meaning |
|---|---|
| `[STATIC]` | read from sources, not executed |
| `[QEMU]` | executed in the emulator — not on the camera |

## Files

| File | Purpose |
|---|---|
| [`dsp_capture.py`](dsp_capture.py) | Two subcommands. `run`: following the S167 recipe (the lens acknowledgement, the calibration NOR, the paired TG, the SD snapshot) it boots the stock firmware up to the 0x10035708 checkpoint, removes Z50_MMIO_QUIET (the full MMIO trace), injects -d guest_errors,unimp -D and optionally -trace enable=gic_* into the emulator's argv (inside its own process only — the shared trees stay untouched), samples the boot state every --sample seconds and takes a GDB snapshot of the GIC distributor every second sample; the menu scenario opens the stock menu about 30 s after the checkpoint; it refuses to start when another QEMU is running; the log is compressed into the capture directory (devices.log.gz, qemu-debug.log, gic_snapshots.jsonl, run-report.json, the session boot.json/audit.json, one screen frame). `analyze`: classifies a capture directory or a single trace file (--trace: devices.log[.gz], static-scan JSONL, a Z50_CAPTURE_TRACE log) against dsp_regions.json (the smallest window wins), resolves the PCs via INDEX.csv, marks the GICD words that touch the INTIDs of interest, writes events.jsonl (DSP events only) and summary.json and prints a text summary: events per class and window, unmodeled accesses, invalid accesses, the final IRQ state, the top PCs |
| [`watch_dsp_irq.py`](watch_dsp_irq.py) | The same boot up to the checkpoint (without the MMIO trace: the writer PCs are needed, not the trace itself), then a GDB hardware write watchpoint on GICD_ISENABLER7 (0x2C00111C, INTIDs 224–255) and resume; it records up to 14 stops: the PC, the LR, r0–r3 and the new value of the word, the PCs resolved via INDEX.csv; after the series the watchpoint is removed and watch-report.json is written; it also refuses to start when another QEMU is running |
| [`dsp_regions.json`](dsp_regions.json) | The classification table of the windows with confidence levels: the DSP window 0x41000000, the XM6/DSP block 0x1D000000, the DTCM/PTCM and IPCU windows are candidates from sibling silicon of the same M10V generation (Ricoh GR IV, GoPro GP2), never probed on the Z50; the CRG fields 0x1D021xxx (CLKSEL8/DSPCLK, CLKSTOP1/DSPCK+DSPAX, CRRRS/DSPSR) are verified against the SC2000 RTOS SDK; the Nikon power/clock page 0x04280000 is Z50-verified (the h264 gates 0x04280078/0x04280080 live there); GICD 0x2C001000 and GICC 0x2C002000 come from the emulator model; the same file holds the INTIDs of interest, the emulator trace line prefixes and the GDB-safe list of GICD reads (IAR reads have side effects, the snapshots avoid them) |

## How to use it

Both executable parts need the project emulator tree, the stock firmware image and the lab
SD image — their default paths point into the workspace, as does the INDEX.csv used to
resolve the PCs (if the index is unavailable, analyze still runs but the function names are
not filled in); the default scratch directory is in the workspace tmp. They run under the
QEMU slot wrapper; the scripts check the QEMU process list themselves and refuse to start
when another QEMU is running:

```
qemu_slot.py run --owner DX1 --wait-min 60 -- \
  python -I -B -X utf8 -u dsp_capture.py run --scenario boot --seconds 120
qemu_slot.py run --owner DX1 --wait-min 60 -- python -I -B -X utf8 -u watch_dsp_irq.py
```

The analysis needs no emulator:

```
python -I -B -X utf8 -u dsp_capture.py analyze <capture directory>
python -I -B -X utf8 -u dsp_capture.py analyze --trace devices.log.gz --outdir out
```

run options: --scenario {boot,menu} (boot by default), --seconds (120 s of observation after
the checkpoint), --sample (5 s), --out (captures next to the script), --scratch, --regions,
--no-gic-trace, --keep-raw; analyze options: a capture directory or --trace FILE, --outdir,
--regions, --index.

## Safety

The camera, COM ports and USB devices are not touched by the folder: only QEMU on the host
and text processing run. To avoid a collision with someone else's live session, both
executable scripts check the QEMU process list themselves and refuse to start; they are meant
to run under the QEMU slot coordination wrapper. analyze reads journals and writes only its
own reports.

## What is verified and what is not

- The window table splits its sources honestly: the DSP, DTCM/PTCM and IPCU windows are
  candidates from sibling silicon, never probed on the Z50; only the CRG fields are
  SDK-verified; GICD/GICC come from the emulator model [STATIC].
- The built-in caveat of analyze: the emulator has no DSP model; an access to a DSP window
  would stop the guest (Z50_LAB_UNMODELED), and a zero event count proves the absence of
  access only on the traced paths [STATIC].
- The premise of watch_dsp_irq.py comes from its own docstring: the stock firmware enables
  the DSP interrupt lines, and the script hunts for the code that writes the enable word
  [STATIC].
- The folder itself keeps only the tools: neither the captures nor their analysis are in the
  repository, the results stay in the workspace [STATIC].

## License and rights

No file of the folder carries a license header; all are covered by the repository license —
GNU GPL v3.0 or later (the [LICENSE](../../LICENSE) file in the repository root).

## Provenance

workspace: [`linux2/dsp`](../../research-2026-12/linux2-r103/dsp/) — DSP capture tools (2026-12-06)
