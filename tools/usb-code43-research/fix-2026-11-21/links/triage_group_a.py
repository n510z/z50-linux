import json, urllib.request, sys

REPOS = [
    "killsmm/m10v_multimedia_server",
    "zhaoo/m10v",
    "killsmm/m10v_mono",
    "JustineVSK/M10Volledig",
    "ddsyarif-com/M10Versi1",
    "killsmm/m10v_qt_host_controller",
    "nguyentientuanh/M10vsCR7",
    "n10v/dotfiles",
]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "triage-script", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "replace"))

for repo in REPOS:
    print("=" * 70)
    print("REPO:", repo)
    try:
        info = get(f"https://api.github.com/repos/{repo}")
        print("  desc:", info.get("description"))
        print("  size_kb:", info.get("size"), " lang:", info.get("language"),
              " default_branch:", info.get("default_branch"),
              " pushed_at:", info.get("pushed_at"),
              " fork:", info.get("fork"), " stars:", info.get("stargazers_count"))
        print("  head_sha:", info.get("pushed_at"), info.get("created_at"))
    except Exception as e:
        print("  INFO-ERR:", e)
        continue
    try:
        tree = get(f"https://api.github.com/repos/{repo}/contents/")
        names = []
        for t in tree:
            names.append(f"{t['type'][:1]}:{t['name']}({t.get('size',0)})")
        print("  ROOT:", ", ".join(names[:40]))
    except Exception as e:
        print("  TREE-ERR:", e)
    # try README
    try:
        readme = get(f"https://api.github.com/repos/{repo}/readme")
        import base64
        txt = base64.b64decode(readme.get("content", "")).decode("utf-8", "replace")
        snippet = " ".join(txt.split())[:400]
        print("  README:", snippet)
    except Exception as e:
        print("  README-ERR:", e)
