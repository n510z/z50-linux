"""Replace only the init executable in the camera's newc initramfs."""
import gzip
import io


def replace_init(initrd, transform):
    archive = gzip.decompress(initrd)
    pos = 0
    replacement = None
    name = None
    while archive[pos:pos+6] == b"070701":
        size = int(archive[pos+54:pos+62], 16)
        length = int(archive[pos+94:pos+102], 16)
        name = archive[pos+110:pos+109+length]
        start = (pos+110+length+3) & ~3
        end = (start+size+3) & ~3
        if end > len(archive):
            raise ValueError("Truncated initramfs")
        if name in (b"init", b"./init"):
            if replacement is not None:
                raise ValueError("Duplicate init")
            data = transform(archive[start:start+size])
            replacement = (archive[:pos+54] + f"{len(data):08X}".encode()
                           + archive[pos+62:start] + data + bytes(-len(data) % 4)
                           + archive[end:])
        pos = end
        if name == b"TRAILER!!!":
            break
    if replacement is None or name != b"TRAILER!!!" or any(archive[pos:]):
        raise ValueError("Expected a single newc archive")
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, filename="", mode="wb", mtime=0, compresslevel=6) as gz:
        gz.write(replacement)
    return out.getvalue()
