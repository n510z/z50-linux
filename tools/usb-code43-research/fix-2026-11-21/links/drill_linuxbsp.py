import json, urllib.request, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "triage-script", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "replace"))

BASE = "https://api.github.com/repos/killsmm/m10v_mono/contents/"

def ls(path):
    return get(BASE + path)

def show(items, label):
    print(f"--- {label} ---")
    for t in items:
        print(f"  {t['type'][:1]}: {t['name']} ({t.get('size',0)})")

# kernel root
k = ls("linux-bsp/linux-4.4.15")
show(k, "linux-4.4.15 root")

# arch/arm/mach-*
try:
    mach = ls("linux-bsp/linux-4.4.15/arch/arm")
    print("arch/arm dirs with 'mach':", [t["name"] for t in mach if "mach" in t["name"] or "milbeaut" in t["name"].lower() or "socionext" in t["name"].lower()])
except Exception as e:
    print("arch/arm err:", e)
