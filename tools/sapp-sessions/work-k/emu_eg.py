"""Run the stock EG 2.60 reset path (0x1002bc88) in Unicorn, MMU off, log MMIO accesses in order."""
import struct, sys, os, collections
from unicorn import *
from unicorn.arm_const import *
K = os.path.dirname(os.path.abspath(__file__))
D = r'Z:\proshivka\линукс\out\debug-s70l\dump-1'
eg = open(os.path.join(K, '..', 'eg.bin'), 'rb').read()
known = {}
for name, base in [('usb_ctrl_2b10',0x2b100000),('exiu_2b00',0x2b000000),('unit_2b20',0x2b200000),
                   ('gpio_04281_full',0x04281000),('gpio_04282',0x04282000),('sys_04280',0x04280000),
                   ('sys_04264',0x04264000),('sys_04266',0x04266000),('sys_0426f',0x0426f000),
                   ('sys_04287',0x04287000),('sd_bridge',0x2a100200),('usb_glue',0x2aa20000),
                   ('dwc3_global',0x2aa0c100),('dwc3_device',0x2aa0c700)]:
    p = os.path.join(D, name + '.bin')
    if os.path.exists(p):
        b = open(p, 'rb').read()
        for i in range(0, len(b), 4):
            known[base + i] = struct.unpack_from('<I', b, i)[0]
mu = Uc(UC_ARCH_ARM, UC_MODE_ARM)
try: mu.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_A7)
except Exception: pass
size = (len(eg) + 0xffff) & ~0xffff
mu.mem_map(0x10020000, size); mu.mem_write(0x10020000, eg)
mu.mem_map(0x10000000, 0x20000)
log = []; state = {}
poll = {'a': None, 'n': 0}
def rd(uc, off, size, base):
    a = base + off
    poll['n'] = poll['n'] + 1 if poll['a'] == a else 0; poll['a'] = a
    v = state.get(a, known.get(a & ~3, 0))
    if poll['n'] > 30: v = 0xffffffff if (poll['n'] // 30) % 2 else 0
    if a == 0x0428201c: v = 0xe400
    log.append(('R', uc.reg_read(UC_ARM_REG_PC), a, v)); return v
def wr(uc, off, size, value, base):
    a = base + off; state[a] = value
    log.append(('W', uc.reg_read(UC_ARM_REG_PC), a, value))
mu.mmio_map(0x04000000, 0x10000, rd, 0x04000000, wr, 0x04000000)
mu.mmio_map(0x04200000, 0x100000, rd, 0x04200000, wr, 0x04200000)
mu.mmio_map(0x04300000, 0x10000, rd, 0x04300000, wr, 0x04300000)
mu.mmio_map(0x18000000, 0x18000000, rd, 0x18000000, wr, 0x18000000)
def unmapped(uc, access, addr, size, value, data):
    uc.mem_map(addr & ~0xfffff, 0x100000); return True
mu.hook_add(UC_HOOK_MEM_UNMAPPED, unmapped)
mu.mem_write(0x1002bd14, b'\x00\xf0\x20\xe3')   # skip MMU enable
mu.mem_write(0x1002bf88, bytes.fromhex('00f020e3'))   # BSS DMA status check
pcs = collections.Counter(); stuck = {}
def code(uc, address, size, data):
    pcs[address] += 1
    if pcs[address] == 3000000:
        stuck['pc'] = address; uc.emu_stop()
mu.hook_add(UC_HOOK_CODE, code)
hist = collections.deque(maxlen=40)
def block(uc, address, size, data):
    hist.append((address, uc.reg_read(UC_ARM_REG_LR)))
mu.hook_add(UC_HOOK_BLOCK, block)
mu.reg_write(UC_ARM_REG_CPSR, 0x1d3)
n = int(float(sys.argv[1])) if len(sys.argv) > 1 else 20_000_000
try:
    mu.emu_start(0x1002bc88, 0xfffffff0, count=n)
except UcError as e:
    print('stop', e)
print('pc', hex(mu.reg_read(UC_ARM_REG_PC)), 'stuck', {k: hex(v) for k, v in stuck.items()}, 'events', len(log))
with open(os.path.join(D, 'eg_boot_mmio_trace.txt'), 'w') as f:
    for k, pc, a, v in log:
        f.write(f'{k} pc={pc:08x} {a:08x} {v:08x}\n')
print('writes', sum(1 for x in log if x[0] == 'W'))
print('last blocks', [(hex(a), hex(l)) for a, l in list(hist)[-25:]])
