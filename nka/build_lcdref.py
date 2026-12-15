"""Build the LCD reference capture for the existing Z50 NKA menu."""
import os
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
# build_nka.py (the NKA builder) is a workspace-only dependency and is not included here:
# the default expects the workspace layout; Z50_EMULATOR_TOOLS overrides the folder.
sys.path.insert(0, os.environ.get("Z50_EMULATOR_TOOLS", str(here.parents[1] / "emulator/tools")))
import build_nka

if __name__ == "__main__":
    build_nka.APPS["lcdref"] = ([here / "lcdref.c"], "lcdref_main", "LCDREF")
    image, _ = build_nka.build_app("lcdref")
    dest = here.parent / "out/lcdref/SNAKE.NKA"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(image)
    print(dest, len(image))
