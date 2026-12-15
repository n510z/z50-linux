p = r'Z:\proshivka\линукс\sapp\run_kernel_unicorn.py'
s = open(p, encoding='utf-8').read()
old = "    print('SD read with the gate closed (camera bus hang):', b.gate_violation)\n"
new = old + "    print('USB accesses:', [tuple(hex(x) if isinstance(x, int) else x for x in a) for a in b.usb])\n"
if 'USB accesses' not in s:
    s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
