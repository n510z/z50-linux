import sys, struct, binascii
from pathlib import Path
sys.path.insert(0, r"Z:\proshivka\emulator\tools")
import build_nka
src = Path(r"Z:\proshivka\linux3\nka\z50_play_meter.c")
build_nka.APPS["pmeter"] = ([src], "play_meter_main", "PLAYMETER")
data, info = build_nka.build_app("pmeter")
magic, offset, _, size, *rest = struct.unpack_from(build_nka.HEADER, data)
assert magic == build_nka.MAGIC and size == len(data) - offset and binascii.crc_hqx(data[offset:], 0) == rest[-2]
out = Path(r"Z:\proshivka\linux3\nka\pmeter\SNAKE.NKA"); out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(data)
print(info, len(data))