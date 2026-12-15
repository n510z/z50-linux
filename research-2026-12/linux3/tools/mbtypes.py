"""Count macroblock types per frame (ffmpeg -debug mb_type). usage: python -I mbtypes.py file.264 [frames]"""
import re
import subprocess
import sys

frames = sys.argv[2] if len(sys.argv) > 2 else '30'
p = subprocess.run(['ffmpeg', '-hide_banner', '-threads', '1', '-debug', 'mb_type', '-i', sys.argv[1],
                    '-frames:v', frames, '-f', 'null', '-'], capture_output=True, text=True, errors='replace')
cur = None
rows = []
for line in p.stderr.splitlines():
    m = re.search(r'New frame, type: (\w)', line)
    if m:
        cur = {'type': m.group(1), 'I16': 0, 'I4/8': 0, 'skip': 0, 'inter': 0, 'other': 0}
        rows.append(cur)
        continue
    m = re.match(r'^\[h264 @ [0-9a-f]+\]\s+\d+\s(.*)$', line)
    if cur and m:
        r = m.group(1)
        for j in range(0, len(r), 3):
            c = r[j]
            if c == 'I':
                cur['I16'] += 1
            elif c == 'i':
                cur['I4/8'] += 1
            elif c == 'S':
                cur['skip'] += 1
            elif c in '>':
                cur['inter'] += 1
            elif c != ' ':
                cur['other'] += 1
for k, r in enumerate(rows):
    print(k, r)
