p = r'Z:\proshivka\линукс\sapp\run_kernel_unicorn.py'
s = open(p, encoding='utf-8').read()
old = "            insn = struct.unpack('<I', bytes(b.u.mem_read(pc, 4)))[0]\n"
new = ("            pa = pc - 0x20000000 if pc >= 0xc0000000 else pc   # kernel linear map: PAGE_OFFSET 0xC0000000 = DDR 0xA0000000\n"
       "            insn = struct.unpack('<I', bytes(b.u.mem_read(pa, 4)))[0]\n")
assert s.count(old) == 1
open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))
print('ok')
