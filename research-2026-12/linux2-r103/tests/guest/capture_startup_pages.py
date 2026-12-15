"""Record resident file-backed pages of selected desktop processes on the camera."""
import argparse
import json
import os
from pathlib import Path
import struct

PAGE = os.sysconf("SC_PAGE_SIZE")
FILE_PRESENT = (1 << 61) | (1 << 63)


def collect(pids):
    pages = {}
    for pid in pids:
        proc = Path("/proc") / str(pid)
        with (proc / "pagemap").open("rb", buffering=0) as table:
            for line in (proc / "maps").read_text().splitlines():
                fields = line.split(maxsplit=5)
                if len(fields) != 6 or not fields[5].startswith(("/lib/", "/usr/")):
                    continue
                address, _, offset, _, inode, name = fields
                path = Path(name)
                try:
                    info = path.stat()
                except FileNotFoundError:
                    continue
                if info.st_ino != int(inode):
                    continue
                start, end = (int(v, 16) for v in address.split("-"))
                size = (end - start) // PAGE * 8
                table.seek(start // PAGE * 8)
                data = table.read(size)
                if len(data) != size:
                    raise RuntimeError(f"incomplete page table for PID {pid}")
                first = int(offset, 16) // PAGE
                resident = pages.setdefault(str(path.resolve()), set())
                for i, (bits,) in enumerate(struct.iter_unpack("=Q", data)):
                    if bits & FILE_PRESENT == FILE_PRESENT and (first+i)*PAGE < info.st_size:
                        resident.add(first+i)
    profile = []
    for name, entries in sorted(pages.items()):
        if not entries:
            continue
        ranges = []
        for page in sorted(entries):
            if ranges and sum(ranges[-1]) == page:
                ranges[-1][1] += 1
            else:
                ranges.append([page, 1])
        info = os.stat(name)
        profile.append([name, info.st_size, int(info.st_mtime), ranges])
    return profile


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("pids", type=int, nargs="+")
    args = parser.parse_args()
    profile = collect(args.pids)
    if not profile:
        raise SystemExit("No file-backed pages found")
    args.output.write_text(json.dumps({"page": PAGE, "files": profile}, separators=(",", ":")))
