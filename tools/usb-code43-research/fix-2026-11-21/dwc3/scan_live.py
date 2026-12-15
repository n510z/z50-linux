import struct, glob, os, sys

BASE = r"Z:\proshivka\линукс"

def scan_usb3():
    print("=== usb-dump3: page heads (0x40B) of 0x2AA00000-0x2AA3F000, stock ===")
    for p in sorted(glob.glob(os.path.join(BASE, r"out\debug-s70l\usb-dump3\usbpg_*.bin"))):
        b = open(p, "rb").read()
        addr = int(os.path.basename(p)[6:6+8], 16)
        words = struct.unpack("<%dI" % (len(b)//4), b)
        nz = [(addr + 4*i, v) for i, v in enumerate(words) if v != 0]
        if nz:
            print("LIVE %08x: %s" % (addr, " ".join("%04x=%08x" % (a & 0xfff, v) for a, v in nz)))
        else:
            print("ZERO %08x" % addr)

def scan_pg(full=False):
    print("=== pg-dump6: full pages of USB windows, stock ===")
    for p in sorted(glob.glob(os.path.join(BASE, r"out\debug-s70l\pg-dump6\pg_2aa*.bin"))):
        b = open(p, "rb").read()
        addr = int(os.path.basename(p)[3:3+8], 16)
        if not full:
            b = b[:0x100]
        words = struct.unpack("<%dI" % (len(b)//4), b)
        nz = [(addr + 4*i, v) for i, v in enumerate(words) if v != 0]
        print("PAGE %08x nonzero_words=%d" % (addr, len(nz)))
        for a, v in nz:
            print("  %08x = %08x" % (a, v))

def scan_dump1(names):
    print("=== dump-1 dwc3 bins ===")
    for name in names:
        p = os.path.join(BASE, r"out\debug-s70l\dump-1", name)
        if not os.path.exists(p):
            print("missing", name); continue
        b = open(p, "rb").read()
        print("-- %s size=%#x" % (name, len(b)))
        for i in range(0, len(b), 4):
            v = struct.unpack_from("<I", b, i)[0]
            print("  +%03x = %08x" % (i, v))

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("all", "usb3"): scan_usb3()
    if mode in ("all", "pg"): scan_pg(full=True)
    if mode in ("all", "dump1"):
        scan_dump1(["dwc3_global.bin", "dwc3_device.bin", "usb_glue.bin", "usb_glue_800.bin", "usb_phy.bin", "usb_ctrl_2b10.bin", "exiu_2b00.bin"])
