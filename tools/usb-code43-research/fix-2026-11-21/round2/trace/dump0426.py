#!/usr/bin/env python
import struct
BASE = "Z:/proshivka/\u043b\u0438\u043d\u0443\u043a\u0441/out/debug-s70l/"
files = [
    "pg-dump6/pg_04264000.bin", "pg-dump6/pg_04266000.bin", "pg-dump6/pg_04268000.bin",
    "pg-dump6/pg_0426a000.bin", "pg-dump6/pg_0426c000.bin", "pg-dump6/pg_0426f000.bin",
    "pg-dump6/pg_04280000.bin",
    "dump-1/sys_04264.bin", "dump-1/sys_04266.bin", "dump-1/sys_0426c.bin", "dump-1/sys_0426f.bin",
    "pg-dump6/pg_2aa20000.bin", "pg-dump6/pg_2aa30000.bin", "pg-dump6/pg_2b000000.bin", "pg-dump6/pg_2b100000.bin",
]
for f in files:
    try:
        b = open(BASE + f, "rb").read()
    except Exception as e:
        print("== %s: ERR %s" % (f, e))
        continue
    print("== %s (len %d) ==" % (f, len(b)))
    for off in range(0, min(len(b), 160), 16):
        row = " ".join("%08x" % int.from_bytes(b[off + i*4:off + i*4 + 4], "little") for i in range(4))
        print("%06x: %s" % (off, row))
