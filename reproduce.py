"""Check the public desktop ZIP or reproduce the RETRO3 update. No SD card access."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

from build_retro3 import FIXED, CHANGE, finish

ROOT = Path(__file__).resolve().parent
BASE = "https://github.com/n510z/z50-linux/releases/download/retro3-33b2/"
DESKTOP = "Z50-Linux-33B2-RETRO3-desktop.zip"
SOURCES = "RETRO3-sources.zip"
INPUTS = "RETRO3-build-inputs.zip"
ZIG = "zig.whl"
ZIG_URL = ("https://files.pythonhosted.org/packages/e0/0c/"
           "66f4710aedf5544e15779ff9c6e770322986e15daf9299b1a4df0be19e09/"
           "ziglang-0.13.0-py3-none-win_amd64.whl")
HASHES = {
    DESKTOP: "7316dc237d790ba74ee497cadbba34fca40ba060568cd7b5ec466e2189bfafb6",
    INPUTS: "63ae49a5c20c5a72f372214cffe7347a90b4ff81b6e04b43853981def8abf665",
    SOURCES: "c8fe0f8f2be7fc07a66f5db53d2e0464fafca478be55a659c32b6fa704f6fec2",
    ZIG: "b64b2aa936ebbfeecfbb2611df331a5474edebe1246b98c2f56d6ae4d58b71fc",
}


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fetch(cache, name, offline):
    path = cache / name
    if not path.exists():
        if offline:
            raise SystemExit(f"Missing {path}. Run once without --offline.")
        url = ZIG_URL if name == ZIG else BASE + name
        print("Downloading", url, flush=True)
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=cache) as folder:
            temp = Path(folder) / "download"
            with urllib.request.urlopen(url, timeout=120) as response, temp.open("xb") as stream:
                shutil.copyfileobj(response, stream)
            if sha(temp) != HASHES[name]:
                raise SystemExit(f"Download SHA-256 mismatch: {name}")
            temp.replace(path)
    if sha(path) != HASHES[name]:
        raise SystemExit(f"SHA-256 mismatch: {path}. Use a fresh --cache directory.")
    return path


def verify(archive):
    expected = {}
    for line in (ROOT / "RETRO3-SHA256.txt").read_text(encoding="ascii").splitlines():
        digest, name = line.split()
        expected[name] = digest
    if set(expected) != set(FIXED + CHANGE + ("DESK3D.SFS", "MEDIA3D.SFS")):
        raise SystemExit("Invalid release manifest")
    with zipfile.ZipFile(archive) as z:
        if sorted(z.namelist()) != sorted(expected):
            raise SystemExit("Expected exactly 11 files including RETRO/PLAYER.TGZ and both desktop layers")
        for name, digest in expected.items():
            with z.open(name) as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                    raise SystemExit(f"Incorrect file: {name}")
            print("OK", name)
    print("RETRO3-ZIP-PASS 11/11", flush=True)
    return expected


def rebuild(args, desktop, expected):
    assets = {key: fetch(args.cache, key, args.offline) for key in (INPUTS, SOURCES, ZIG)}
    with tempfile.TemporaryDirectory(prefix="retro3-") as tmp:
        work = Path(tmp)
        # Only the six unchanged files are used from the desktop ZIP.
        with zipfile.ZipFile(desktop) as z:
            for name in FIXED:
                z.extract(name, work / "runs/v4z/release")
            for name in ("DESK3D.SFS", "MEDIA3D.SFS"):
                z.extract(name, work / "layers")
        shutil.copyfile(work / "runs/v4z/release/ZIMAGE", work / "runs/v4z/Image")
        for name in ("tools", "userspace"):
            shutil.copytree(ROOT / "src-linux4-stageB2" / name, work / name)
        shutil.copytree(ROOT / "research-2026-12/stageB2-runs/v4", work / "runs/v4")
        with zipfile.ZipFile(assets[INPUTS]) as z:
            z.extractall(work)
        with zipfile.ZipFile(assets[SOURCES]) as z:
            for name in ("tools/nes/fceumm.tar.gz", "tools/sega/emu2413.tar.gz", "tools/sega/picodrive.tar.gz"):
                z.extract(name, work)
        shutil.copyfile(assets[ZIG], work / "runs/v4/zig.whl")
        env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
        for key in ("PYTHONPATH", "PYTHONOPTIMIZE", "PYTHONHOME"):
            env.pop(key, None)
        subprocess.run([sys.executable, "tools/sega/build.py"], cwd=work, env=env, check=True)
        update, = (work / "sega-builds").glob("*/Z50-RETRO3-from-33B2.zip")
        with zipfile.ZipFile(update) as z:
            if sorted(z.namelist()) != sorted(CHANGE):
                raise SystemExit("Expected five newly built files")
            for name in CHANGE:
                if hashlib.sha256(z.read(name)).hexdigest() != expected[name]:
                    raise SystemExit(f"Build differs from the release: {name}")
            args.out.mkdir(parents=True, exist_ok=False)
            z.extractall(args.out / "card")
        for name in FIXED:
            shutil.copyfile(work / "runs/v4z/release" / name, args.out / "card" / name)
        layers = {n: (work / "layers" / n, expected[n]) for n in ("DESK3D.SFS", "MEDIA3D.SFS")}
        finish(args.out, expected, layers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=ROOT / ".retro3-cache")
    parser.add_argument("--offline", action="store_true", help="Use local archives only")
    parser.add_argument("--zip", type=Path, help="Check a local desktop ZIP instead of downloading")
    parser.add_argument("--rebuild", action="store_true", help="Compile the RETRO3 changes for 33B.2")
    parser.add_argument("--out", type=Path, default=ROOT / "out-retro3")
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        parser.error("Use Python 3.12")
    if args.rebuild:
        if sys.platform != "win32" or sys.version_info[:2] != (3, 12) or sys.maxsize <= 2**32:
            parser.error("The exact rebuild requires 64-bit CPython 3.12 on Windows x64")
        if args.out.exists():
            parser.error("Choose a new --out directory")
        try:
            import unicorn, capstone, keystone
        except ImportError:
            parser.error("Install requirements-retro3.txt with this Python first")
    archive = args.zip or fetch(args.cache, DESKTOP, args.offline)
    expected = verify(archive)
    if args.rebuild:
        rebuild(args, archive, expected)


if __name__ == "__main__":
    main()
