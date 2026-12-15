#!/usr/bin/env python3
"""Safe probe of EXPEED 6 CRG CLKSEL8 (0x04281020) + DCHREQ (0x04281024) on Nikon Z50.

Modes:
  read   Read-only dump of 0x04281000..0x04281024 + baseline CPU loop timing.
  down   Safe underclock test: switch byte0 0x11 (/2) -> 0x13 (/4) via DCHREQ,
         measure loop speed, then restore 0x11 (/2) and measure again.
  up     Overclock test: switch byte0 0x11 (/2) -> 0x10 (/1) via DCHREQ,
         measure loop speed (hangs if 800 MHz exceeds VDD-CORE; battery pull recovers).
"""
import mmap, os, sys, time

PAGE = 4096
fd = os.open(os.environ.get("Z50MEM", "/dev/mem"), os.O_RDWR | os.O_SYNC)
crg = mmap.mmap(fd, 0x1000, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE, offset=0x04281000)
w = memoryview(crg).cast("I")


def rd(off):
    return w[off >> 2]


def wr(off, val):
    w[off >> 2] = val & 0xFFFFFFFF


def bench(n=1500000):
    t0 = time.monotonic()
    s = 0
    for i in range(n):
        s += i
    dt = (time.monotonic() - t0) * 1000.0
    return dt, s


def commit_clksel(val_byte0):
    wr(0x20, 0x10 | (val_byte0 & 0x0F))
    wr(0x24, 1)
    t0 = time.monotonic()
    while rd(0x24) & 1:
        if time.monotonic() - t0 > 0.05:
            print("WARN: DCHREQ timeout (0x24=%08x)" % rd(0x24), flush=True)
            break


mode = sys.argv[1] if len(sys.argv) > 1 else "read"
print("CLKSEL0..9:", " ".join("%02x=%08x" % (o, rd(o)) for o in range(0, 0x28, 4)), flush=True)
dt0, _ = bench()
print("baseline (0x20=%08x): %.2f ms" % (rd(0x20), dt0), flush=True)

if mode == "down":
    os.sync()
    commit_clksel(3)
    dt1, _ = bench()
    r1 = rd(0x20)
    commit_clksel(1)
    dt2, _ = bench()
    r2 = rd(0x20)
    print("after /4 (0x20=%08x): %.2f ms (ratio %.2fx)" % (r1, dt1, dt1 / dt0), flush=True)
    print("restored (0x20=%08x): %.2f ms (ratio %.2fx)" % (r2, dt2, dt2 / dt0), flush=True)
elif mode == "up":
    os.sync()
    print("switching 0x04281020 byte0 -> 0x10 (/1) + DCHREQ...", flush=True)
    commit_clksel(0)
    dt1, _ = bench()
    r1 = rd(0x20)
    print("after /1 (0x20=%08x): %.2f ms (speedup %.2fx)" % (r1, dt1, dt0 / dt1), flush=True)
    if "--restore" in sys.argv:
        commit_clksel(1)
        dt2, _ = bench()
        print("restored (0x20=%08x): %.2f ms" % (rd(0x20), dt2), flush=True)
