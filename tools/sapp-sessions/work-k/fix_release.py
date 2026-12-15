p = r'Z:\proshivka\линукс\release.py'
s = open(p, encoding='utf-8').read()
start = s.index('    if profile == "sapp2":\n')
end = s.index('    elif cpus==2:\n')
good = '''    if profile == "sapp2":
        nodes = ['enable-method="nikon,z50-rom-park";']
        nodes.extend(f'cpu@{v:x} {{ device_type="cpu"; compatible="arm,cortex-a7"; reg=<{v:#x}>; }};' for v in (0xf00, 0xf01))
        dts = re.sub(r'cpu@0 \\{[^}]*\\};', "\\n".join(nodes), dts, count=1)
        dts = dts.replace("0x108","0x308")
'''
s = s[:start] + good + s[end:]
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print(s[start:start + len(good)])
