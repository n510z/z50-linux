import sys, struct, binascii
from pathlib import Path
sys.path.insert(0, r"Z:\proshivka\emulator\tools")
import build_nka
src = Path(r"Z:\proshivka\linux3\nka\z50_iip_regs.c")
build_nka.APPS["iipregs"] = ([src], "iip_regs_main", "IIPREGS")
data, info = build_nka.build_app("iipregs")
magic, offset, _, size, *rest = struct.unpack_from(build_nka.HEADER, data)
assert magic == build_nka.MAGIC and size == len(data) - offset and binascii.crc_hqx(data[offset:], 0) == rest[-2]
out = Path(r"Z:\proshivka\linux3\nka\iipregs\SNAKE.NKA"); out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(data)
print(info, len(data))

