import json, hashlib, sys
from pathlib import Path
b = Path(sys.argv[1])
old = b'console=ttyGS0,115200 '
for n in ('board.dtb', 'board.dts'):
    p = b / n; d = p.read_bytes()
    assert d.count(old) == 1, n
    d = d.replace(old, b' ' * len(old)) if n == 'board.dtb' else d.replace(old, b'')
    p.write_bytes(d)
m = json.loads((b / 'manifest.json').read_text(encoding='utf-8'))
for n in ('board.dtb', 'board.dts'):
    d = (b / n).read_bytes()
    m['files'][n] = {'bytes': len(d), 'sha256': hashlib.sha256(d).hexdigest()}
(b / 'manifest.json').write_text(json.dumps(m, indent=2), encoding='utf-8')
print('ok')
