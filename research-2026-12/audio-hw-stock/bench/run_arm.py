"""Count ARM instructions of the measured frames (between bench_mark(1) and bench_mark(2)) in Unicorn.
Static bench-arm-mN from build_bench.py. Per-function attribution by ELF symbols.
usage: run_arm.py <bench-arm-mN> [json-out]"""
import bisect
import json
import sys
from pathlib import Path

import capstone
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_BLOCK, UC_HOOK_INTR
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R7, UC_ARM_REG_CPSR


def main(path, out=None):
    data = Path(path).read_bytes()
    elf = ELFFile(open(path, 'rb'))
    u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    for seg in elf.iter_segments():
        if seg['p_type'] != 'PT_LOAD':
            continue
        lo = seg['p_vaddr'] & ~0xfff
        hi = (seg['p_vaddr'] + seg['p_memsz'] + 0xfff) & ~0xfff
        u.mem_map(lo, hi - lo)
        u.mem_write(seg['p_vaddr'], seg.data())
    syms = {}
    for s in elf.get_section_by_name('.symtab').iter_symbols():
        if s['st_info']['type'] in ('STT_FUNC', 'STT_OBJECT', 'STT_NOTYPE') and s['st_value']:
            syms.setdefault(s.name, s['st_value'])
    funcs = sorted((s['st_value'] & ~1, s.name) for s in elf.get_section_by_name('.symtab').iter_symbols()
                   if s['st_info']['type'] == 'STT_FUNC' and s['st_value'])
    starts = [a for a, _ in funcs]
    mark = syms['bench_mark']
    md_arm = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
    md_thumb = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
    cache = {}
    per = {}
    total = [0]

    def block(uc, addr, size, _):
        k = cache.get(addr)
        if k is None:
            thumb = bool(uc.reg_read(UC_ARM_REG_CPSR) & 0x20)
            code = bytes(uc.mem_read(addr, size))
            n = sum(1 for _ in (md_thumb if thumb else md_arm).disasm_lite(code, addr)) or max(1, size // 4)
            i = bisect.bisect_right(starts, addr) - 1
            k = cache[addr] = (n, funcs[i][1] if i >= 0 else '?')
        total[0] += k[0]
        per[k[1]] = per.get(k[1], 0) + k[0]

    done = []

    def intr(uc, intno, _):
        if uc.reg_read(UC_ARM_REG_R7) == 1:
            done.append(uc.reg_read(UC_ARM_REG_R0))
            uc.emu_stop()
    u.hook_add(UC_HOOK_INTR, intr)
    entry = elf['e_entry']
    # Phase 1: run until bench_mark(1) without hooks.
    u.emu_start(entry, mark, count=0)
    assert u.reg_read(UC_ARM_REG_R0) == 1
    h = u.hook_add(UC_HOOK_BLOCK, block)
    u.ctl_flush_tb()
    # Step over the bench_mark entry, then run to its second call.
    pc = u.reg_read(UC_ARM_REG_PC)
    u.emu_start(pc, mark, count=0) if False else None
    u.emu_start(pc + 0, mark + 4, count=1)  # execute first instruction of bench_mark(1)
    u.emu_start(u.reg_read(UC_ARM_REG_PC), mark, count=0)
    assert u.reg_read(UC_ARM_REG_R0) == 2, u.reg_read(UC_ARM_REG_R0)
    u.hook_del(h)
    u.emu_start(u.reg_read(UC_ARM_REG_PC), 0xfffffff0, count=0)
    text = bytes(u.mem_read(syms['bench_out_text'], 512)).split(b'\0')[0].decode()
    frames = int(text.split('frames=')[1].split()[0]) if 'frames=' in text else 0
    top = sorted(per.items(), key=lambda kv: -kv[1])[:25]
    res = dict(binary=Path(path).name, line=text, frames=frames, instructions=total[0],
               per_frame=round(total[0] / max(1, frames)), top=[(n, c, round(100 * c / total[0], 2)) for n, c in top])
    print(json.dumps(res, indent=1)[:3000])
    if out:
        Path(out).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main(*sys.argv[1:])
