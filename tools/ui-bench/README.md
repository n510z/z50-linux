# tools/ui-bench — the QEMU UI bench

[Русская версия](README.ru.md)

The stand for the UI numbers: `ui_bench.py` boots the desktop kit in QEMU once (virt, two
Cortex-A7 cores without FPU, 1450 MiB, TCG) and collects one Z50-UI-BENCH result;
`ui_bench_guest.py` is the measurer the stand hooks into the guest X session; `prewarm_test.py`
holds the host checks of the idle page-cache warm-up [`desktop/prewarm.py`](../../desktop/prewarm.py). The stand shot the
r102 vs r103-ui comparison on the r102 kernel; the method, the stand's traps and the numbers
are in [ui-kit-r103](../../docs/ui-kit-r103.md) (the sections about the QEMU numbers and the
stand). The results of the series are kept in the repository —
[out/ui-bench](../../out/ui-bench/series2-summary.txt): the runs r102-1, r102-2, r103-1,
r103-2, card-1 and the summary table series2-summary.txt. Every stand number is an emulator
(TCG) number, not a camera number: absolute emulation seconds do not transfer to the camera,
relative changes are the guideline. Dates: 2026-12-06 — 2026-12-07.

| Tag | Meaning |
|---|---|
| `[STATIC]` | read from sources, not executed |
| `[QEMU]` | executed in the emulator — not on the camera |
| `[CAM]` | confirmed on the physical camera |

## Files

| File | Purpose |
|---|---|
| [`ui_bench.py`](ui_bench.py) | The host part. Builds a test initramfs from the kit INITRD.GZ: by default it re-serializes the cpio without the media layer metadata (media.sha256/bytes/blocks — they need SD parts QEMU does not have), `--with-media-parts` keeps the kit byte-identical and appends a second cpio with the stand files and the M-parts or MEDIA93.SFS under /run/z50-log; hooks the guest measurer in as /opt/z50/smoke.py with the fixture server port and the budget substituted; adds a web-probe init (mounts, the clock, user-mode networking 10.0.2.x, in card mode — an exFAT mount of the image and the fixture files laid out into DCIM); boots QEMU once: without `--card` the SquashFS is attached read-only on virtio-blk and the cmdline gets z50.desktop_test=1; with `--card` the packaged /init of the card image boots (snapshot=on, z50.logdev=/dev/vda1); watches the serial log — the stage=desktop.* markers and the Z50-UI-BENCH line; kills the VM on timeout or panic; writes result.json: the markers, the stand JSON, the input hashes, the QEMU argv, and the log tail on failure |
| [`ui_bench_guest.py`](ui_bench_guest.py) | The guest part: runs inside the X session (uid 1000), uploads screenshots to the stand's fixture server (10.0.2.2). Measures: the boot markers from the session files' mtimes; the orphan-zombie probe under PID 1; the tap on the resident "Settings" and the cold start via launch.sh; three title-bar window drags (15 moves, positions from XGetGeometry/XTranslateCoordinates, not from xdotool; 20 and 5 ms polling); the click latency on its own GTK button (the first repaint / the toggled callback / the end of the repaints), separately over VLC playback; the warm window raise through the pointer FIFO; the browser cold start; the 20 s per-process idle CPU; what a running warm-up sees (pointer commands, the damage ring) and when it finished; the free memory; the player via libvlc — looped playback, the first frame, the peak stats, the clicks over the video — and the GStreamer measurement from video_timing.py; the zombies under PID 1 at the end. Heavy steps (browser, player) are skipped once the guest budget is exhausted (850 s, rewritten by the host). Prints one Z50-UI-BENCH line with JSON |
| [`prewarm_test.py`](prewarm_test.py) | The host unit test of [`desktop/prewarm.py`](../../desktop/prewarm.py): imports the module by path with a temporary XDG_RUNTIME_DIR, shrinks its knobs, replaces os.posix_fadvise with a recorder (it is absent on Windows). Checks: when quiet, every piece of every file is read and a missing file is skipped; it holds while last-input is fresh and longer while last-launch is fresh; it starts no earlier than the screen going still; a small periodic repaint (the tray clock) does not count as busy, one big repaint does, small ones add up; it gives up on MAX_HOLD when the input stays busy; the budget is counted in real bytes and stops at it; the pieces of an odd-sized file are neither lost nor rounded up; a soname symlink is warmed once and does not spend the budget; the report line names the outcome. Prints PASS/FAIL per check and the final RESULT |

## How to use it

The host run — from the ui_bench.py docstring, under the QEMU slot wrapper:

```
qemu_slot.py run --owner L-T --wait-min 180 -- \
  python -I -X utf8 -u ui_bench.py --label baseline-r102 --out RUNDIR \
    --kernel ZIMAGE --initrd INITRD.GZ --squashfs DESK93.SFS
```

Options: --label and --out (required), --kernel, --initrd (the source is read, the test copy
is written into --out), --squashfs (required without --card), --card (an exFAT image to boot
the packaged /init from), --video (an MP4 fixture for the player probe), --desktop-dir,
--media-parts-dir, --with-media-parts, --timeout-s (900 by default), --qemu. The default
layout is the workspace one: the guest script is expected in guest/ next to ui_bench.py, the
desktop files one level above (base/desktop), QEMU is the workspace build; in the repository
the files lie side by side, so before a run the guest script goes into a guest/ subfolder and
--desktop-dir and --qemu are passed explicitly. A second run into the same directory is
refused: it already holds result.json.

The warm-up test (host; written so that it runs on Windows too — fadvise is replaced):

```
python -I -X utf8 -u prewarm_test.py <path to prewarm.py>
```

## Safety

Everything in the folder lives on the host and in the emulator: QEMU runs for the duration of
a run and is shut down; the camera, COM ports and real cards are not touched;
ui_bench_guest.py kills processes and injects pointer input only inside the emulated X
session; prewarm_test.py works in a temporary host directory. None of the scripts of the
folder writes to the camera or its card.

## What is verified and what is not

- The stand series is preserved in the repository: out/ui-bench — r102-1, r102-2, r103-1,
  r103-2, card-1, summarized in
  [series2-summary.txt](../../out/ui-bench/series2-summary.txt) [QEMU].
- The numbers of the series are emulator numbers: the polling pauses, the touch and the USB
  bus do not exist in QEMU, so their effect cannot show; the camera acceptance of r103-ui was
  not carried out [QEMU].
- The final kit-7 build has no runs: the behavior of the warm-up and the prelaunched
  "Settings" on it is not covered by runs — the caveat from the document [STATIC].
- The stand's traps — the geometry of a reparented window in xdotool, the "click under
  video", the missing /proc/<pid>/io in the r102 kernel — are accounted for in the guest
  script [STATIC].
- prewarm_test.py is listed among the checks done in the r103 document [STATIC].

## License and rights

No file of the folder carries a license header; all are covered by the repository license —
GNU GPL v3.0 or later (the [LICENSE](../../LICENSE) file in the repository root).

## Provenance

workspace: [`linux2/tests`](../../research-2026-12/linux2-r103/tests/) — the stand scripts (2026-12-06 — 2026-12-07)
