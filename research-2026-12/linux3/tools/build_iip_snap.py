import sys, struct, binascii
from pathlib import Path
sys.path.insert(0, r"Z:\proshivka\emulator\tools")
import build_nka
src = Path(r"Z:\proshivka\linux3\nka\z50_iip_snap.c")
build_nka.APPS["iipsnap"] = ([src], "iip_snap_main", "IIPSNAP")
data, info = build_nka.build_app("iipsnap")
magic, offset, _, size, *rest = struct.unpack_from(build_nka.HEADER, data)
assert magic == build_nka.MAGIC and size == len(data) - offset and binascii.crc_hqx(data[offset:], 0) == rest[-2]
out = Path(r"Z:\proshivka\linux3\nka\iipsnap\SNAKE.NKA"); out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(data)
print(info, len(data))
