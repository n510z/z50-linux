"""linux-r24 (camera run 23 + stock full-page read): whole-page diff of 23 USB / system pages shows no
USB RAM switch. Stock reads 0x04290000-0x04293000 as 0 while SAPP hangs there (block unclocked under
SAPP). r24: the r21 page-head scan moved to 0x04000000-0x041fffff (from 100 s, 350 ms per page, log line
before each page); whole-page dump off."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


def sub(s, old, new):
    assert s.count(old) == 1, old[:90]
    return s.replace(old, new, 1)


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
if 'scan: start 0x04000000' not in s:
    s = sub(s, 'static int scan042;', 'static int scan042 = 1;')
    s = sub(s, 'static int pgdump = 1;', 'static int pgdump;')
    s = sub(s, '\tmsleep(135000);\n\tif (!scan042)', '\tmsleep(100000);\n\tif (!scan042)')
    s = sub(s, 'scan: start 0x04200000-0x042fffff', 'scan: start 0x04000000-0x041fffff')
    s = sub(s, 'for (pa = 0x04200000; pa < 0x04300000; pa += 0x1000) {', 'for (pa = 0x04000000; pa < 0x04200000; pa += 0x1000) {')
    s = sub(s, '\t\tpr_notice("z50: scan: next %#x' , '\t\tpr_notice("z50: scan: next %#x')
    i = s.find('z50: scan: next %#x')
    j = s.find('msleep(600);', i)
    assert 0 < j - i < 80
    s = s[:j] + 'msleep(350);' + s[j + len('msleep(600);'):]
    put(st, s)
print('z50-stages.c ok')
bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r23' if", "'kit': 'linux-r24' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r23'", "'out' / 'linux-r24'").replace('(out/linux-r23)', '(out/linux-r24)'))
print('kit ok')
