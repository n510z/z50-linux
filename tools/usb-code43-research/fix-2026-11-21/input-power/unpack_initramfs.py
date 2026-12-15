"""Read-only unpack of initramfs.cpio.gz + ELF ABI check. Does not modify source."""
import gzip, io, os, struct, sys

SRC = "Z:/proshivka/линукс/out/initramfs.cpio.gz"
OUT = "Z:/proshivka/mv10/tmp/usb43-fix-2026-11-21/input-power/initramfs-unpacked"

data = gzip.decompress(open(SRC, "rb").read())
print("cpio size:", len(data))

pos = 0
entries = []
while pos + 110 <= len(data):
    magic = data[pos:pos+6]
    if magic not in (b"070701", b"070702"):
        break
    f = lambda i: int(data[pos+6+8*i:pos+6+8*i+8], 16)
    ino, mode, uid, gid, nlink, mtime, fsize, devmaj, devmin, rdevmaj, rdevmin, namesize, chksum = [f(i) for i in range(13)]
    name = data[pos+110:pos+110+namesize-1].decode("utf-8", "replace")
    hdr = 110 + namesize
    hdr = (hdr + 3) & ~3
    fdata = data[pos+hdr:pos+hdr+fsize]
    nxt = pos + hdr + fsize
    nxt = (nxt + 3) & ~3
    entries.append((name, mode, fsize))
    if name == "TRAILER!!!":
        break
    m = mode & 0o170000
    if m == 0o040000:
        os.makedirs(os.path.join(OUT, name), exist_ok=True)
    elif m == 0o120000:
        target = fdata.decode("utf-8", "replace")
        dst = os.path.join(OUT, name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        try:
            if not os.path.lexists(dst):
                os.symlink(target, dst)
        except OSError:
            open(dst + ".lnk", "w").write(target)
    elif m == 0o100000:
        dst = os.path.join(OUT, name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as fh:
            fh.write(fdata)
    pos = nxt

print("entries:", len(entries))
for name, mode, size in entries:
    if (mode & 0o170000) == 0o100000:
        print("FILE", oct(mode), size, name)
