p = r'Z:\proshivka\линукс\sapp\run_kernel_unicorn.py'
s = open(p, encoding='utf-8').read()
old = """    try:
        b.u.emu_start(0xA2000000, 0, count=limit)
    except UcError as e:
        err = e
"""
new = """    start = 0xA2000000
    b.nsacr_skips = []
    while True:
        try:
            b.u.emu_start(start, 0, count=limit)
        except UcError as e:
            pc = b.u.reg_read(UC_ARM_REG_PC)
            insn = struct.unpack('<I', bytes(b.u.mem_read(pc, 4)))[0]
            # NSACR write (linux-r6 VFP unlock): on the camera an UNDEF goes to the kernel's undef hook,
            # which skips it; Unicorn stops instead, so skip it the same way and go on
            if (insn & 0xffff0fff) == 0xee010f51 and len(b.nsacr_skips) < 8:
                b.nsacr_skips.append(hex(pc))
                start = pc + 4
                continue
            err = e
        break
"""
assert s.count(old) == 1
s = s.replace(old, new, 1)
s = s.replace("    print('USB accesses:'", "    print('NSACR writes skipped (undef on Unicorn):', b.nsacr_skips)\n    print('USB accesses:'", 1)
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
