"""Run the Nikon DSC BootLoader (dump 0x10000000, linked at 0) in Unicorn; log every MMIO access in order."""
import struct, sys, os, collections
from unicorn import *
from unicorn.arm_const import *

D = r'Z:\proshivka\линукс\out\debug-s70l\dump-1'
img = open(os.path.join(D, 'loader_10000000.bin'), 'rb').read()
# known stock register values (from the S70L dump) as read defaults
known = {}
for name, base in [('usb_ctrl_2b10',0x2b100000),('exiu_2b00',0x2b000000),('unit_2b20',0x2b200000),
                   ('gpio_04281_full',0x04281000),('gpio_04282',0x04282000),('sys_04280',0x04280000),
                   ('sys_04264',0x04264000),('sys_04266',0x04266000),('sys_0426f',0x0426f000),
                   ('sys_04287',0x04287000),('sd_bridge',0x2a100200)]:
    p = os.path.join(D, name + '.bin')
    if os.path.exists(p):
        b = open(p, 'rb').read()
        for i in range(0, len(b), 4):
            known[base + i] = struct.unpack_from('<I', b, i)[0]
overrides = {}
for a in sys.argv[2:]:
    k, v = a.split('='); overrides[int(k, 16)] = int(v, 16)

mu = Uc(UC_ARCH_ARM, UC_MODE_ARM)
try:
    mu.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_A7)
except Exception:
    pass
mu.mem_map(0, 0x20000); mu.mem_write(0, img)
mu.mem_map(0x10000000, 0x20000); mu.mem_write(0x10000000, img)
log = []
reads = collections.Counter()
MMIO = [(0x04200000, 0x04300000), (0x18000000, 0x30000000), (0x04300000, 0x04310000)]

def is_mmio(a):
    return any(lo <= a < hi for lo, hi in MMIO)

state = {}
def rd(uc, off, size, base):
    a = base + off
    reads[a] += 1
    v = overrides.get(a, state.get(a, known.get(a & ~3, 0)))
    log.append(('R', uc.reg_read(UC_ARM_REG_PC), a, v, size))
    return v
def wr(uc, off, size, value, base):
    a = base + off
    state[a] = value
    log.append(('W', uc.reg_read(UC_ARM_REG_PC), a, value, size))
for lo, hi in MMIO:
    pass
mu.mmio_map(0x04200000, 0x100000, rd, 0x04200000, wr, 0x04200000)
mu.mmio_map(0x04300000, 0x10000, rd, 0x04300000, wr, 0x04300000)
mu.mmio_map(0x18000000, 0x18000000, rd, 0x18000000, wr, 0x18000000)

def unmapped(uc, access, addr, size, value, data):
    page = addr & ~0xfff
    uc.mem_map(page, 0x10000 if page >= 0x80000000 else 0x1000)
    return True
mu.hook_add(UC_HOOK_MEM_UNMAPPED, unmapped)
# skip MMU enable (no page tables are emulated): mcr p15,0,r0,c1,c0,0 at 0x12724
mu.mem_write(0x12724, b'\x00\xf0\x20\xe3')   # nop
# boot status read at 0x126b8 needs bit 9
pcs = collections.Counter()
def code(uc, address, size, data):
    pcs[address] += 1
    if pcs[address] > 20000:
        uc.emu_stop()
mu.hook_add(UC_HOOK_CODE, code)
mu.reg_write(UC_ARM_REG_CPSR, 0x1d3)
try:
    mu.emu_start(0x12650, 0x127a8, count=int(sys.argv[1]) if len(sys.argv) > 1 else 5_000_000)
except UcError as e:
    print('stop', e, hex(mu.reg_read(UC_ARM_REG_PC)))
print('pc', hex(mu.reg_read(UC_ARM_REG_PC)), 'events', len(log))
hot = [a for a, n in pcs.most_common(3)]
print('hot pcs', [(hex(a), pcs[a]) for a in hot])
with open(os.path.join(D, 'loader_mmio_trace.txt'), 'w') as f:
    for k, pc, a, v, sz in log:
        f.write(f'{k} pc={pc:08x} {a:08x} {v:08x} {sz}\n')
w = [(pc, a, v) for k, pc, a, v, sz in log if k == 'W']
print('writes', len(w))
for pc, a, v in w[:400]:
    print(f'W pc={pc:05x} {a:08x} <- {v:08x}')
