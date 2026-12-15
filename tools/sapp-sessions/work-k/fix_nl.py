p = r'Z:\proshivka\линукс\kernel\src\arch\arm\mach-milbeaut\z50-stages.c'
s = open(p, encoding='utf-8').read()
n = 0
for tail in ('entry %#lx', 'online=%u'):
    bad = tail + '\n"'
    if bad in s:
        s = s.replace(bad, tail + '\\n"')
        n += 1
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('fixed', n)
for line in s.splitlines():
    if 'entry %#lx' in line or 'online=%u' in line:
        print(line)
