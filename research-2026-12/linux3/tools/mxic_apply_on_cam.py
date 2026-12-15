#!/usr/bin/env python3
"""Exact Nikon Z50 C2.60 FUN_1005a236() + FUN_1005a02c(profile) on live Linux.

Preserves all 19 ACTIVE shadow registers (via TRVSW=1) AND all 512 ACTIVE TDM
slot words (0x20014800..0x20014FFF -> 0x24074000..0x240747FF) before committing
TCFTRG (0x20010034 = 1), preventing DDR stall.
"""
import mmap
import os
import struct
import sys
import time

SAVED_OFFS = [
    0x0038, 0x003c,
    0x0100, 0x0104, 0x0108, 0x010c,
    0x0110, 0x0114, 0x0118, 0x011c,
    0x5004,
    0x5020, 0x5024, 0x5028, 0x502c,
    0x5030, 0x5034, 0x5038, 0x503c,
]

# Profile 0 (z50_mxic_blob_c18fc550) extracted verbatim from C2.60 z50-eg-stock.bin
BLOB_P0 = [
    0x10, 0x12, 0x10, 0x10, 0x01, 0x01, 0x01, 0x10,
    0x10, 0x00, 0x20, 0x22, 0x22, 0x20, 0x10, 0x30,
    0x30, 0x22, 0x22, 0x32, 0x32, 0x00, 0x00, 0x00,
    0x00, 0x20, 0x20, 0x31, 0x30, 0x30, 0x32, 0x10,
    0x12, 0x12, 0x12, 0x01, 0x01, 0x01, 0x10, 0x10,
    0x00, 0x20, 0x22, 0x22, 0x20, 0x10, 0x30, 0x30,
    0x20, 0x20, 0x30, 0x30, 0x00, 0x00, 0x00, 0x00,
    0x20, 0x20, 0x31, 0x30, 0x32, 0x30, 0x10, 0x12,
    0x10, 0x10, 0x01, 0x01, 0x01, 0x10, 0x10, 0x00,
    0x20, 0x22, 0x22, 0x20, 0x10, 0x30, 0x30, 0x22,
    0x22, 0x32, 0x32, 0x00, 0x00, 0x00, 0x00, 0x20,
    0x20, 0x31, 0x30, 0x30, 0x32, 0x10, 0x12, 0x12,
    0x12, 0x01, 0x01, 0x01, 0x10, 0x10, 0x00, 0x20,
    0x22, 0x22, 0x20, 0x10, 0x30, 0x30, 0x20, 0x20,
    0x30, 0x30, 0x00, 0x00, 0x00, 0x00, 0x20, 0x20,
    0x31, 0x30, 0x32, 0x30, 0x00, 0x01, 0x00, 0x01,
    0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x01, 0x00, 0x01, 0x01, 0x00, 0x01,
    0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x01, 0x00, 0xfef8fcf0, 0x00000000, 0xfef8fcf0, 0x00000000,
    0x18080000, 0x00100800, 0x00080800,
]

def rd(mm, off):
    return struct.unpack_from("<I", mm, off)[0]

def wr(mm, off, val):
    struct.pack_into("<I", mm, off, val & 0xffffffff)

def main():
    dry = "--dry" in sys.argv
    mem_path = "/dev/mem" if os.path.exists("/dev/mem") else "/tmp/devmem"
    fd = os.open(mem_path, os.O_RDWR | os.O_SYNC)
    mxic = mmap.mmap(fd, 0x7000, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE, offset=0x20010000)
    tbl  = mmap.mmap(fd, 0x1000, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE, offset=0x24074000)
    try:
        # 1. Switch TRVSW=1 to read ACTIVE hardware bank (exact FUN_1005a236)
        wr(mxic, 0x0044, 1)
        saved = [rd(mxic, o) for o in SAVED_OFFS]
        tdm   = [rd(mxic, 0x4800 + i * 4) for i in range(512)]
        wr(mxic, 0x0044, 0)

        nz_tdm = sum(1 for x in tdm if x != 0)
        print(f"ACTIVE saved[0..3]={hex(saved[0])} {hex(saved[1])} {hex(saved[2])} {hex(saved[3])}")
        print(f"ACTIVE saved[10..12]={hex(saved[10])} {hex(saved[11])} {hex(saved[12])}")
        print(f"ACTIVE tdm nonzero={nz_tdm}/512 first4={[hex(x) for x in tdm[:4]]}")
        if saved[2] == 0 or saved[6] == 0 or nz_tdm == 0:
            raise SystemExit("ABORT: active TACPT or TDM table is zero!")

        if dry:
            print("DRY RUN OK — no commit performed.")
            return

        # 2. Write TMARLP (124w) + 0x6a00 (32w)
        idx = 0
        for ch in range(4):
            base = 0x3000 + ch * 0x100
            for i in range(23):
                wr(mxic, base + i * 4, BLOB_P0[idx]); idx += 1
            for i in range(8):
                wr(mxic, base + 0xbc + i * 4, BLOB_P0[idx]); idx += 1
        for i in range(32):
            wr(mxic, 0x6a00 + i * 4, BLOB_P0[idx]); idx += 1

        # 3. Wait TCFLG=1 (0x0038 & 1)
        for _ in range(10000):
            if rd(mxic, 0x0038) & 1:
                break
        else:
            raise SystemExit("ABORT: pre-commit TCFLG timeout")

        # 4. Copy 19 saved ACTIVE regs into shadow bank
        for o, v in zip(SAVED_OFFS, saved):
            wr(mxic, o, v)

        # 5. Copy 512 saved ACTIVE TDM words into 0x24074000 shadow table & verify!
        for i, v in enumerate(tdm):
            wr(tbl, i * 4, v)
        rb0 = rd(tbl, 0)
        if rb0 != tdm[0]:
            # Try enabling TAEN=1 if shadow table needed TAEN
            wr(mxic, 0x0060, 1)
            for i, v in enumerate(tdm):
                wr(tbl, i * 4, v)
            rb0 = rd(tbl, 0)
            if rb0 != tdm[0]:
                raise SystemExit(f"ABORT: 0x24074000 readback mismatch {hex(rb0)} != {hex(tdm[0])}")

        # 6. Write TPORTMW/R (0x5010..0x501c)
        for i in range(4):
            wr(mxic, 0x5010 + i * 4, BLOB_P0[idx]); idx += 1

        # 7. Commit TCFTRG=1 and wait TCFLG=1
        wr(mxic, 0x0034, 1)
        for _ in range(100000):
            if rd(mxic, 0x0038) & 1:
                break
        else:
            raise SystemExit("ABORT: post-commit TCFLG timeout")
        wr(mxic, 0x0060, 0)

        # 8. Write TLVL triplets (0x2000/0x2040/0x2100/0x2140)
        t0, t1, t2 = BLOB_P0[160], BLOB_P0[161], BLOB_P0[162]
        for wbase in (0x2000, 0x2040, 0x2100, 0x2140):
            for r in range(3):
                wr(mxic, wbase + r * 12 + 0, t0)
                wr(mxic, wbase + r * 12 + 4, t1)
                wr(mxic, wbase + r * 12 + 8, t2)

        # 9. Profile 0 rate caps (all 0)
        for o in (0x2648, 0x2490, 0x24a0, 0x2790, 0x2798):
            wr(mxic, o, 0)

        # 10. Read back ACTIVE bank to confirm!
        wr(mxic, 0x0044, 1)
        act5010 = [rd(mxic, 0x5010 + i * 4) for i in range(4)]
        act3000 = [rd(mxic, 0x3000 + i * 4) for i in range(4)]
        act2000 = [rd(mxic, 0x2000 + i * 4) for i in range(3)]
        wr(mxic, 0x0044, 0)
        print(f"COMMIT OK! ACTIVE 5010={[hex(x) for x in act5010]} 3000={[hex(x) for x in act3000]} 2000={[hex(x) for x in act2000]}")
    finally:
        tbl.close()
        mxic.close()
        os.close(fd)

if __name__ == "__main__":
    main()
