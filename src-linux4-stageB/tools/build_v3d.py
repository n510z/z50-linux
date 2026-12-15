"""Package the local ARM init plus the verified LZ4 layers. No SD writes."""
import hashlib, gzip, json, shutil, struct, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOT = ROOT / "boot"
LAB = ROOT / "runs/v3d"
OLD = BOOT / "backup-v2"
OUT = LAB / "release"
SRC = ROOT / "initrd-src"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def records(blob):
    pos = 0
    while True:
        h = blob[pos:pos+110]
        if h[:6] != b"070701":
            raise ValueError(f"bad newc at {pos}")
        length, namesize = int(h[54:62], 16), int(h[94:102], 16)
        name = blob[pos+110:pos+109+namesize].decode()
        start = (pos + 110 + namesize + 3) & ~3
        yield name, blob[pos:start], blob[start:start+length]
        pos = (start + length + 3) & ~3
        if name == "TRAILER!!!":
            if any(blob[pos:]):
                raise ValueError("trailing cpio data")
            break


def pack(base, changes):
    dst, seen = bytearray(), set()
    for name, head, body in records(gzip.decompress(base)):
        if name in changes:
            body = changes[name]
            head = head[:54]+b"%08X"%len(body)+head[62:]
            seen.add(name)
        dst.extend(head)
        dst.extend(body)
        dst.extend(bytes(-len(dst)%4))
    if seen != changes.keys():
        raise ValueError(changes.keys()-seen)
    dst.extend(bytes(-len(dst)%512))
    result = gzip.compress(dst, compresslevel=6, mtime=0)
    files = {k:v for k,_,v in records(gzip.decompress(result))}
    if any(files[k]!=v for k,v in changes.items()):
        raise ValueError("initrd round-trip error")
    return result


def u32(data, pos):
    return struct.unpack_from("<I",data,pos)[0]


def patch_chain(dtb, ram, stage, sapp):
    for offset, mirror, body in [(0x87c,0x1b74,dtb),(0x890,0x1b88,ram)]:
        struct.pack_into("<II",stage,offset,len(body),zlib.crc32(body))
        struct.pack_into("<I",stage,mirror,len(body))
    total = sum(v for v, in struct.iter_unpack("<I", stage)) & 0xffffffff
    struct.pack_into("<I",sapp,0x180,total)


def verify(folder):
    load = lambda name: (folder/name).read_bytes()
    ram, dtb, stage, sapp = map(load,["INITRD.GZ","Z50.DTB","LNXSTG.BIN","SAPP.BIN"])
    kernel = (BOOT/"ZIMAGE").read_bytes()
    if sha(kernel) != "c4503ec338fcb0ba8580dc190bfc548dcce99717bd796b605c85595c2721c17e":
        raise ValueError("unexpected kernel")
    if struct.unpack_from(">I",dtb,0xf0)[0] != 0xa8100000+len(ram) or len(ram)>0xf00000:
        raise ValueError("DTB bounds")
    for off, mirror, body in [(0x868,0x1b38,kernel),(0x87c,0x1b74,dtb),(0x890,0x1b88,ram)]:
        if (u32(stage,off),u32(stage,mirror),u32(stage,off+4)) != (len(body),len(body),zlib.crc32(body)):
            raise ValueError(f"stage mismatch {off:x}")
    if u32(sapp,0x180) != sum(x for x, in struct.iter_unpack("<I",stage)) & 0xffffffff:
        raise ValueError("SAPP sum")
    print("OK",folder,"end",hex(0xa8100000+len(ram)),"sum",hex(u32(sapp,0x180)))


def check_init(binary, *, drawn_splash=False):
    # Go 1.24 arm: the lab stub SDK silently builds an unusable PID 1.
    # Check the splash entry points independently of the artwork decoder.
    graphics = (b"main.drawLoading", b"main.splashCanvas", b"main.serveMovies") if drawn_splash else (b"image/jpeg.(*decoder)",)
    for marker in (*graphics, b"net.(*sysListener).listenUnix",
                   b"net/http.(*Client).do", b"crypto/internal/fips140/pbkdf2"):
        if marker not in binary:
            raise ValueError(f"missing {marker!r}: rebuild with the full Go SDK")


def main():
    verify(OLD)
    OUT.mkdir(exist_ok=True)
    changes = {"init":(SRC/"init").read_bytes()}
    check_init(changes["init"])
    prefix = "etc/z50-desktop/"
    for name in ["input.py","mount.sh","bluetooth-store.sh","session.sh"]:
        changes[prefix+name] = (SRC/name).read_text(encoding="utf-8").encode()
    for tag,name in [("image","DESK3D.SFS"),("media","MEDIA3D.SFS")]:
        data = (LAB/name).read_bytes()
        if data[:4]!=b"hsqs" or data[20:22]!=b"\x05\x00" or sha(data).encode()+b"  packed" not in (LAB/"layers.log").read_bytes():
            raise ValueError(name)
        changes[prefix+tag+".bytes"] = str(len(data)).encode()
        changes[prefix+tag+".sha256"] = sha(data).encode()
        changes[prefix+tag+".blocks"] = b"".join(hashlib.sha256(data[i:i+1048576]).digest() for i in range(0,len(data),1048576))
        if not (OUT/name).exists() or sha((OUT/name).read_bytes())!=sha(data):
            shutil.copyfile(LAB/name,OUT/name)
    base = (LAB/"original/INITRD.GZ").read_bytes()
    if sha(base)!="d381e3eb3177f2d62c3c95a0d00e50cba61e5b34a42bf74e4f6f2eb89e8fb8fe":
        raise ValueError("unexpected v3c archive")
    ram = pack(base,changes)
    dtb = bytearray((OLD/"Z50.DTB").read_bytes())
    struct.pack_into(">I",dtb,0xf0,0xa8100000+len(ram))
    (OUT/"INITRD.GZ").write_bytes(ram)
    (OUT/"Z50.DTB").write_bytes(dtb)
    for suffix in ["","_BASE"]:
        st,sp = "LNXSTG"+suffix+".BIN","SAPP"+suffix+".BIN"
        a,b = bytearray((OLD/st).read_bytes()),bytearray((OLD/sp).read_bytes())
        patch_chain(dtb,ram,a,b)
        (OUT/st).write_bytes(a)
        (OUT/sp).write_bytes(b)
    verify(OUT)
    info = {"version":"v3d","Image_bytes":(BOOT/"ZIMAGE").stat().st_size,"Image_sha256":sha((BOOT/"ZIMAGE").read_bytes())}
    for f in sorted(OUT.iterdir()):
        if f.suffix==".json": continue
        tag = "DTB" if f.name=="Z50.DTB" else f.stem
        info[tag+"_bytes"],info[tag+"_sha256"] = f.stat().st_size,sha(f.read_bytes())
    (OUT/"boot_info.json").write_text(json.dumps(info,indent=2)+"\n")
    print(info)


if __name__=="__main__":
    main()

