"""Unicorn emulation of FUN_103314b4 (NIC-400 apply) with recording MMIO stubs.
Config struct filled with marker values: byte fields get 0xA0+offset, word fields get 0xB0000000+offset."""
import struct
from unicorn import *
from unicorn.arm_const import *
from pathlib import Path
src = Path(r'Z:\proshivka\линукс\usbtrace\reference\EG1630WI.BIN').read_bytes()
BASE = 0x10020000
FN = 0x103314b4
CODE_SZ = 0x103316c8 - FN
uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
uc.mem_map(0x10330000, 0x10000)
uc.mem_write(FN, src[FN - BASE:FN - BASE + CODE_SZ])
# stack
uc.mem_map(0x90000000, 0x10000)
uc.reg_write(UC_ARM_REG_SP, 0x9000f000)
uc.reg_write(UC_ARM_REG_LR, 0x10000001)  # halt window
uc.mem_map(0x10000000, 0x1000)
uc.mem_write(0x10000f00, b'\x00\xbf')  # nop; lr returns here? we stop on access instead
# config struct
CFG = 0x90005000
cfg = bytearray(0x154)
for i in range(0x154):
    cfg[i] = (0x10 + i) & 0xFF
# word fields distinct
for off in (0x00, 0x58, 0xf8, 0x100, 0x10c, 0x114, 0x120, 0x128, 0x134, 0x13c, 0x148, 0x150):
    struct.pack_into('<I', cfg, off, 0xB0000000 + off)
pass
uc.mem_write(CFG, bytes(cfg))
# MMIO region 0x28000000-0x28100000
uc.mem_map(0x28000000, 0x100000)
writes = []
def hook_mem(uc, access, address, size, value, user_data):
    if access == UC_MEM_WRITE:
        writes.append((address, size, value, uc.reg_read(UC_ARM_REG_PC) - 1))
uc.hook_add(UC_HOOK_MEM_WRITE, hook_mem, begin=0x28000000, end=0x28100000)
uc.hook_add(UC_HOOK_MEM_READ_UNMAPPED | UC_HOOK_MEM_WRITE_UNMAPPED,
            lambda u, a, s, v, d: None)
uc.reg_write(UC_ARM_REG_R0, 0xDEAD0000)  # unused (overwritten by mov.w)
uc.reg_write(UC_ARM_REG_R1, CFG)
try:
    uc.emu_start(FN | 1, 0x10000000, count=10000)
except UcError as e:
    print('UC error:', e, 'pc', hex(uc.reg_read(UC_ARM_REG_PC) - 1))
print(f'{len(writes)} MMIO writes:')
for a, sz, v, pc in writes:
    print(f'  pc={pc:#x}  [{a:#010x}] <= {v:#010x} ({sz}B)')
