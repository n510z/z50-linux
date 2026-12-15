"""Read-only ELF check of initramfs /init: e_flags + .ARM.attributes (VFP args tag)."""
import struct, sys

PATHS = [
    "Z:/proshivka/mv10/tmp/usb43-fix-2026-11-21/input-power/initramfs-unpacked/init",
    "Z:/proshivka/линукс/out/z50-gui",
]
EF_ARM_EABI_VER5 = 0x05000000
EF_ARM_ABI_FLOAT_SOFT = 0x00000200
EF_ARM_ABI_FLOAT_HARD = 0x00000400

TAGS = {4: "CPU_arch", 5: "CPU_arch_profile", 6: "ARM_ISA_use", 7: "THUMB_ISA_use",
        8: "FP_arch", 10: "CPU_unaligned_access", 12: "CPU_VFP_arch", 14: "HardFP_use?/"}
VALS_CPU = {0:"Pre-v4",1:"v4",2:"v4T",3:"v5T",4:"v5TE",5:"v5TEJ",6:"v6",7:"v6-KZ/MZ",8:"v6KZ",9:"v6K",10:"v7",11:"v6-M",12:"v6S-M",13:"v7E-M",14:"v8",15:"v8-M Mainline",16:"v8-R"}
VALS_FP = {0:"No FP",1:"VFPv1",2:"VFPv2 (obsoleted)",3:"VFPv3",4:"VFPv3-D16",5:"VFPv4",6:"VFPv4-D16",7:"FPv3/ASIMD (NEON)",65:"FP for ARMv8",66:"FPv5/FP16 for ARMv8"}
VALS_ARCHPROFILE = {0:"Application",65:"Realtime profile",66:"Microcontroller profile",67:"Reserved"}

def parse(path):
    d = open(path, "rb").read()
    if d[:4] != b"\x7fELF":
        print(path, "not ELF"); return
    e_type, e_machine = struct.unpack_from("<HH", d, 16)
    e_flags = struct.unpack_from("<I", d, 36)[0]
    print("==", path)
    print("  e_type=%d e_machine=%d e_flags=0x%08x" % (e_type, e_machine, e_flags))
    flags = []
    if e_flags & 0xff000000 == EF_ARM_EABI_VER5: flags.append("EABI5")
    if e_flags & EF_ARM_ABI_FLOAT_HARD: flags.append("FLOAT_HARD (hard-float gnueabihf)")
    elif e_flags & EF_ARM_ABI_FLOAT_SOFT: flags.append("FLOAT_SOFT (soft-float)")
    else: flags.append("no float ABI tag (legacy soft)")
    print("  flags:", ", ".join(flags))
    # find .ARM.attributes via section headers
    shoff, = struct.unpack_from("<I", d, 32)
    shentsize, shnum, shstrndx = struct.unpack_from("<HHH", d, 46)
    strh = shoff + shstrndx*shentsize
    stroff, = struct.unpack_from("<I", d, strh+16)
    for i in range(shnum):
        h = shoff + i*shentsize
        nameoff, = struct.unpack_from("<I", d, h)
        sh_type, = struct.unpack_from("<I", d, h+4)
        off, size = struct.unpack_from("<II", d, h+16)
        nm = d[stroff+nameoff:d.index(b"\0", stroff+nameoff)]
        if nm == b".ARM.attributes" and sh_type != 8:
            body = d[off:off+size]
            print("  .ARM.attributes (%d bytes):" % size)
            p = 0
            while p < len(body):
                sec_len = struct.unpack_from("<I", body, p)[0]
                sec = body[p+4:p+sec_len]
                # first byte after len is \0, then vendor name
                nul = sec.index(b"\0")
                vendor = sec[:nul].decode()
                print("    section: %s" % vendor)
                q = nul+1
                while q < len(sec):
                    tag, blen = struct.unpack_from("<BB", sec, q)
                    if tag == 1:  # Tag_File
                        chunk = sec[q+2:q+blen]
                        r = 0
                        while r < len(chunk):
                            utag, = struct.unpack_from("<B", chunk, r); r += 1
                            if utag in (32, 34, 36):  # string tags
                                e = chunk.index(b"\0", r)
                                print("      Tag %d = %s" % (utag, chunk[r:e].decode()))
                                r = e+1
                            else:
                                val, = struct.unpack_from("<B", chunk, r); r += 1
                                names = {4:"CPU_arch",5:"CPU_arch_profile",6:"ARM_ISA_use",7:"THUMB_ISA_use",8:"FP_arch",10:"CPU_unaligned_access",12:"CPU_VFP_arch",14:"CPU_NEON_arch"}
                                vs = {4:VALS_CPU, 5:VALS_ARCHPROFILE, 8:VALS_FP}
                                print("      Tag %d (%s) = %d (%s)" % (utag, names.get(utag,"?"), val, vs.get(utag,{}).get(val,"")))
                    q += blen
                p += sec_len
    # Go build info?
    if b"Go buildinf" in d[:65536]:
        idx = d.find(b"Go buildinf")
        print("  Go buildinf at 0x%x" % idx)

for p in PATHS:
    parse(p)
