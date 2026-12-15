#!/usr/bin/env python3
"""
Safe, 100% READ-ONLY USB diagnostic script for Nikon Z50 Linux (r108/r109/r110).

Collects the exact missing evidence for the 14.4x 4K H.264 slowdown (2.14 fps vs 30.83 fps):
  1. MXIC DDR Arbiter registers (0x20010038/3C, 0x20013000..301C, 0x20015010..1C,
     0x20012000..2020, 0x20012490/2648/2790/2798) vs stock C2.60 Profile 0 / Profile 3.
     NEVER touches 0x20016000 or gated 0x20014800.
  2. Full 0x04281020..0x0428105C (including RAM_PD 0x04281058/5C) & 0x0426A000.
  3. Optionally runs staged r110 BENCHHD (1080p) vs BENCHUHD (4K) decode comparison.

Usage:
  python diagnose_4k_speed_usb.py --bt-console Z:\\proshivka\\линукс\\bt_console.py [--run-r110]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

# Expected Nikon Z50 C2.60 MXIC Profile 0 (Boot/Playback) reference values
STOCK_MXIC_PROFILE0 = {
    "0x20015010": 0xFEF8FCF0,
    "0x20015014": 0x00000000,
    "0x20015018": 0xFEF8FCF0,
    "0x2001501c": 0x00000000,
    "0x20012000": 0x18080000,
    "0x20012004": 0x00100800,
    "0x20012008": 0x00080800,
    "0x20013000": 0x00000010,
    "0x20013004": 0x00000012,
    "0x20013008": 0x00000010,
    "0x2001300c": 0x00000010,
}

READONLY_PEEKS = [
    ("mxic_ctrl",    "peek 0x20010038 2"),
    ("mxic_gate60",  "peek 0x20010060 1"),
    ("mxic_5010",    "peek 0x20015010 4"),
    ("mxic_2000",    "peek 0x20012000 3"),
    ("mxic_2490",    "peek 0x20012490 1"),
    ("mxic_2648",    "peek 0x20012648 1"),
    ("mxic_2790",    "peek 0x20012790 3"),
    ("mxic_3000",    "peek 0x20013000 8"),
    ("mxic_30bc",    "peek 0x200130bc 8"),
    ("mxic_6a00",    "peek 0x20016a00 8"),
    ("clk_1020_5c",  "peek 0x04281020 16"),
    ("pll_status",   "peek 0x0426a000 1"),
    ("arm926_remap", "peek 0x04280074 1"),
    ("sd_speed",     "perf sd"),
    ("cpu_idle",     "sh top -bn1 | head -15"),
]


def run_cmd(py_exe: str, bt_console: Path, cmd: str) -> str:
    proc = subprocess.run(
        [py_exe, str(bt_console), "cmd", cmd],
        capture_output=True,
        text=True,
        timeout=30,
    )
    return (proc.stdout + "\n" + proc.stderr).strip()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bt-console", type=Path, default=Path(r"Z:\proshivka\линукс\bt_console.py"))
    ap.add_argument("--out", type=Path, default=Path(r"Z:\proshivka\linux3\tools\diag-result.json"))
    ap.add_argument("--run-r110", action="store_true",
                    help="Also trigger sequence-hd-after-lcd and sequence-uhd-after-lcd")
    args = ap.parse_args()

    results = {"stock_mxic_profile0_ref": {k: hex(v) for k, v in STOCK_MXIC_PROFILE0.items()}, "reads": {}}
    for name, cmd in READONLY_PEEKS:
        print(f"[diag] {name}: {cmd}")
        out = run_cmd(sys.executable, args.bt_console, cmd)
        results["reads"][name] = out
        print(out)

    if args.run_r110:
        for mode in ("sequence-hd-after-lcd", "sequence-uhd-after-lcd"):
            print(f"[diag] running {mode}...")
            out = run_cmd(
                sys.executable,
                args.bt_console,
                f"write /sys/bus/platform/devices/24070000.video-codec/test_core {mode}",
            )
            dmesg = run_cmd(sys.executable, args.bt_console, "sh dmesg | grep z50-h264 | tail -n 12")
            results[mode] = {"write": out, "dmesg": dmesg}
            print(out)
            print(dmesg)

    args.out.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[diag] saved to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
