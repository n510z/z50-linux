import json, urllib.request, urllib.parse, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def search(q, pages=3):
    out = []
    for page in range(1, pages + 1):
        url = f"https://api.github.com/search/repositories?q={urllib.parse.quote(q)}&per_page=30&page={page}"
        req = urllib.request.Request(url, headers={"User-Agent": "triage", "Accept": "application/vnd.github+json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.loads(r.read().decode("utf-8", "replace"))
        except Exception as e:
            print("ERR page", page, e)
            break
        for it in d.get("items", []):
            out.append((it["full_name"], it.get("description") or "", it.get("language"), it.get("size", 0), it.get("stargazers_count", 0)))
        time.sleep(2)
    return out

for q in ("ARMv7-A", "SC2000"):
    print("=" * 80)
    print("QUERY:", q)
    res = search(q, 3)
    print("total fetched:", len(res))
    for name, desc, lang, size, stars in res:
        print(f"  {name} | {lang} | {size}KB | *{stars} | {desc[:110]}")
