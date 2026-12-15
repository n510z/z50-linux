"""Host unit test for the idle-gated page cache warm-up (desktop/prewarm.py).

Usage: python -I -X utf8 -u prewarm_test.py <path to prewarm.py>

The module is imported by path with a temporary XDG_RUNTIME_DIR, its knobs
are shrunk, and os.posix_fadvise (absent on Windows) is replaced by a
recorder. Checks: it reads every piece when quiet, holds while the pointer
was just used, starts only after the screen was still, gives up when held
too long, and skips missing files.
"""
import importlib.util
import os
import struct
import sys
import tempfile
import threading
import time
from pathlib import Path

source = Path(sys.argv[1]).resolve()
FAILURES = []


def check(name, ok, detail=""):
    print("%s %s %s" % ("PASS" if ok else "FAIL", name, detail))
    if not ok:
        FAILURES.append(name)


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    runtime = tmp / "runtime"
    runtime.mkdir()
    os.environ["XDG_RUNTIME_DIR"] = str(runtime)
    spec = importlib.util.spec_from_file_location("prewarm_under_test", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # guarded by __main__: nothing runs on import

    calls = []
    fd_paths = {}

    def fake_fadvise(fd, offset, length, advice):
        calls.append((fd_paths.get(fd), offset, length, time.monotonic()))

    os.posix_fadvise = fake_fadvise
    os.POSIX_FADV_WILLNEED = 3  # both are Linux-only; the fallback path reads instead
    real_open = os.open

    def recording_open(path, *args, **kwargs):
        fd = real_open(path, *args, **kwargs)
        fd_paths[fd] = str(path)
        return fd

    os.open = recording_open
    real_report = module.report
    reports = []  # (bytes the module believes it warmed, outcome)

    hot = tmp / "hot"
    hot.mkdir()
    sizes = {"a.bin": 10 * 1024, "b.bin": 2500, "c.bin": 100}
    for name, size in sizes.items():
        (hot / name).write_bytes(bytes(size))
    total = sum(sizes.values())

    def reset(**knobs):
        module.PATTERNS = ((hot / "*.bin").as_posix(), (hot / "missing.bin").as_posix())
        module.PIECE = 1024
        module.QUIET = 0.3
        module.POLL = 0.05
        module.PAUSE = 1 << 30
        module.BUDGET = 1 << 30
        module.MAX_HOLD = 10.0
        module._held = 0.0
        module._screen[:] = [None, 0.0]
        for key, value in knobs.items():
            setattr(module, key, value)
        calls.clear()
        reports.clear()
        module.report = lambda warmed, outcome: reports.append((warmed, outcome))
        for path in (module.RING, module.LAST_INPUT, module.LAST_LAUNCH):
            if Path(path).exists():
                Path(path).unlink()

    def run_main():
        thread = threading.Thread(target=module.main)
        thread.start()
        return thread

    pieces = sum((size + 1023) // 1024 for size in sizes.values())

    def ring_write(head, rects):
        # Rewrite the damage ring the way input.py does: u32 head, then one
        # 16-byte record (seq, x, y, w, h, pad, pad) per sequence number.
        data = bytearray(4 + 16 * 255)
        for seq, rect in zip(range(head - len(rects) + 1, head + 1), rects):
            struct.pack_into("<IHHHHHH", data, 4 + 16 * ((seq - 1) % 255), seq, *rect, 0, 0)
        struct.pack_into("<I", data, 0, head)
        Path(module.RING).write_bytes(data)

    # 1. Quiet machine: every piece of every file, missing file skipped.
    reset()
    started = time.monotonic()
    run_main().join(10)
    check("quiet: all pieces read", len(calls) == pieces, "%d of %d in %.2f s" % (len(calls), pieces, time.monotonic() - started))
    check("quiet: no start delay", time.monotonic() - started < module.QUIET)

    # 2. The pointer was just used: hold, then go on once it has been quiet.
    reset(QUIET=1.0)
    Path(module.LAST_INPUT).write_bytes(b"")
    started = time.monotonic()
    thread = run_main()
    time.sleep(0.6)
    fresh_calls = len(calls)
    held = not calls
    old = time.time() - 60
    os.utime(module.LAST_INPUT, (old, old))
    thread.join(10)
    check("input: held while last-input is fresh", held, "calls while fresh: %d" % fresh_calls)
    check("input: proceeds once quiet", len(calls) == pieces)
    check("input: first piece only after the pointer went quiet",
          bool(calls) and calls[0][3] - started >= 0.6, "%.2f s" % (calls[0][3] - started if calls else -1))

    # 2b. A program has just started (launch.sh touched last-launch): stay off
    # the card much longer than after a plain tap - the program reads it itself.
    reset(QUIET=0.3, LAUNCH_HOLD=1.0)
    Path(module.LAST_LAUNCH).write_bytes(b"")
    started = time.monotonic()
    thread = run_main()
    time.sleep(0.6)
    fresh = len(calls)
    old = time.time() - 60
    os.utime(module.LAST_LAUNCH, (old, old))
    thread.join(10)
    check("launch: nothing warmed while a program has just started", fresh == 0 and len(calls) == pieces,
          "%d calls at 0.6 s, %d at the end" % (fresh, len(calls)))
    check("launch: first piece only after the launch hold",
          bool(calls) and calls[0][3] - started >= 0.6, "%.2f s" % (calls[0][3] - started if calls else -1))

    # 3. The screen changed just now (ring head moved): wait for QUIET first.
    reset()
    Path(module.RING).write_bytes((1).to_bytes(4, "little"))
    started = time.monotonic()
    run_main().join(10)
    first = calls[0][3] if calls else started
    check("screen: started no earlier than QUIET", first - started >= module.QUIET,
          "%.2f s" % (first - started))
    check("screen: all pieces read after the wait", len(calls) == pieces)

    # 3b. A screen that keeps changing holds the warm-up.
    reset(MAX_HOLD=1.0)
    ring = Path(module.RING)
    head = [0]

    def churn():
        while not stop[0]:
            head[0] += 1
            ring.write_bytes(head[0].to_bytes(4, "little"))
            time.sleep(0.05)

    stop = [False]
    ring.write_bytes((0).to_bytes(4, "little"))
    churner = threading.Thread(target=churn)
    churner.start()
    started = time.monotonic()
    run_main().join(10)
    elapsed = time.monotonic() - started
    stop[0] = True
    churner.join()
    check("screen busy: nothing read and gave up after MAX_HOLD", not calls and 1.0 <= elapsed < 3.0,
          "calls %d in %.2f s" % (len(calls), elapsed))

    # 3c. Small periodic repaints (the tray clock every second) are not busy:
    # the warm-up must go through on an idle desktop.
    reset()
    ring = Path(module.RING)
    head = [0]
    stop[0] = False

    def ticking_clock():
        while not stop[0]:
            head[0] += 1
            ring_write(head[0], [(600, 460, 50, 20)])
            time.sleep(0.2)

    ticker = threading.Thread(target=ticking_clock)
    ticker.start()
    started = time.monotonic()
    run_main().join(10)
    elapsed = time.monotonic() - started
    stop[0] = True
    ticker.join()
    check("clock ticks: all pieces read despite repaints", len(calls) == pieces and elapsed < 3,
          "%d calls in %.2f s" % (len(calls), elapsed))

    # 3d. What counts as busy: one big repaint, or small ones that add up.
    reset()
    ring_write(5, [(0, 0, 10, 10)])
    first = module.screen_quiet_seconds()
    time.sleep(0.12)
    ring_write(6, [(600, 460, 50, 20)])
    small = module.screen_quiet_seconds()
    ring_write(7, [(0, 0, 640, 360)])
    big = module.screen_quiet_seconds()
    ring_write(20, [(0, 0, 60, 60)] * 13)
    many = module.screen_quiet_seconds()
    check("ring: first poll counts as busy", first == 0)
    check("ring: a small repaint is not busy", 0.1 < small < 0.3, "%.2f s" % small)
    check("ring: a big repaint is busy", big == 0)
    check("ring: small repaints add up to busy", many == 0)

    # 4. Held too long by input alone: the rest is given up.
    reset(MAX_HOLD=0.6)
    last_input = Path(module.LAST_INPUT)
    stop[0] = False

    def tapping():
        while not stop[0]:
            last_input.write_bytes(b"")
            time.sleep(0.05)

    tapper = threading.Thread(target=tapping)
    tapper.start()
    started = time.monotonic()
    run_main().join(10)
    elapsed = time.monotonic() - started
    stop[0] = True
    tapper.join()
    check("input busy: gave up after MAX_HOLD", not calls and 0.6 <= elapsed < 3.0,
          "calls %d in %.2f s" % (len(calls), elapsed))

    # 5. Budget: stop early once BUDGET bytes are warmed, counted in real
    # bytes (a first build rounded every small file up to a whole piece, so
    # 150 icon files ate the whole budget and WebKit was never reached).
    reset(BUDGET=10 * 1024 + 2500)
    run_main().join(10)
    warmed = sum(min(length, sizes[Path(path).name] - offset) for path, offset, length, _ in calls if path)
    check("budget: stops at the budget", warmed == 10 * 1024 + 2500, "warmed %d" % warmed)
    check("budget: the module counts real bytes", reports[-1] == (10 * 1024 + 2500, "budget reached"), str(reports[-1:]))

    # 6. Piece boundaries: the last piece of an odd-sized file is not lost
    # nor rounded up.
    reset()
    run_main().join(10)
    b_calls = [(offset, length) for path, offset, length, _ in calls if path and Path(path).name == "b.bin"]
    check("pieces: 3 pieces for 2500 bytes", b_calls == [(0, 1024), (1024, 1024), (2048, 452)], str(b_calls))
    check("pieces: reports the real total", reports == [(total, "done")], str(reports))

    # 7. Two names for one file (soname symlink): warmed once, counted once.
    os.link(hot / "a.bin", hot / "a2.bin")
    reset()
    run_main().join(10)
    a_calls = [path for path, _, _, _ in calls if path and Path(path).name in ("a.bin", "a2.bin")]
    check("dedupe: one inode warmed once", len(a_calls) == 10 and len(calls) == pieces,
          "%d calls for a.bin/a2.bin, %d total" % (len(a_calls), len(calls)))
    check("dedupe: reports the real total", reports == [(total, "done")], str(reports))
    reset(BUDGET=10 * 1024 + 2500)
    run_main().join(10)
    check("dedupe: second name does not use the budget", len(calls) == 13, "%d calls (10 for a.bin + 3 for b.bin)" % len(calls))
    (hot / "a2.bin").unlink()

    # 8. One line to the journal says how it ended.
    import io
    for name, knobs, needle in (("budget", {"BUDGET": 4096}, "budget reached"), ("hold", {"MAX_HOLD": 0.3}, "gave up")):
        reset(**knobs)
        module.report = real_report
        Path(module.LAST_INPUT).write_bytes(b"")
        os.utime(module.LAST_INPUT, (time.time(), time.time()))
        buffer = io.StringIO()
        stderr, sys.stderr = sys.stderr, buffer
        try:
            run_main().join(10)
        finally:
            sys.stderr = stderr
        check("report: %s case" % name, needle in buffer.getvalue() and buffer.getvalue().startswith("prewarm: "),
              buffer.getvalue().strip())
        if name == "budget":
            check("report: budget line carries real bytes", buffer.getvalue().startswith("prewarm: 0 MiB"), buffer.getvalue().strip())

print("RESULT", "PASS" if not FAILURES else "FAIL %s" % FAILURES)
sys.exit(1 if FAILURES else 0)
