import json, urllib.request, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "triage-script", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "replace"))

# Get default branch and tree of m10v_mono
info = get("https://api.github.com/repos/killsmm/m10v_mono")
branch = info.get("default_branch", "main")
print("default branch:", branch, "size_kb:", info.get("size"))

tree = get(f"https://api.github.com/repos/killsmm/m10v_mono/git/trees/{branch}?recursive=1")
print("truncated:", tree.get("truncated"))
entries = tree.get("tree", [])
print("total entries:", len(entries))

# Top-level summary
from collections import defaultdict
top = defaultdict(lambda: [0, 0])
for e in entries:
    p = e["path"]
    topdir = p.split("/")[0]
    top[topdir][0] += 1
    top[topdir][1] += e.get("size", 0) or 0
for k, (cnt, sz) in sorted(top.items()):
    print(f"  {k}: {cnt} files, {sz/1e6:.1f} MB")

# Show linux-bsp structure (2 levels)
print("\n--- linux-bsp (depth<=2 dirs) ---")
seen = set()
for e in entries:
    p = e["path"]
    if p.startswith("linux-bsp"):
        parts = p.split("/")
        if len(parts) <= 2 and p not in seen:
            seen.add(p)
            print(f"  {e['type']}: {p}")

print("\n--- app (depth<=2) ---")
seen = set()
for e in entries:
    p = e["path"]
    if p.startswith("app/"):
        parts = p.split("/")
        if len(parts) <= 2 and p not in seen:
            seen.add(p)
            print(f"  {e['type']}: {p}")

# search for interesting files: dwc3, usb, clk, sapp, clkstop, boot
print("\n--- interesting matches ---")
import re
pat = re.compile(r"(dwc3|usb|clk|clock|sapp|boot|mmc|sdio|power|pmu|resets?|clkstop|ram_pd)", re.I)
hits = [e for e in entries if pat.search(e["path"])]
for e in hits[:80]:
    print(f"  {e['type']}: {e['path']} ({e.get('size',0)})")
print("hits total:", len(hits))
