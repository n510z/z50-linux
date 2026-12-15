"""Offline Z50 C2.60 proof. Run isolated Thumb message builders up to the RTOS queue.
No card, serial port, MMIO, ROM patching or user audio files required.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_PROT_READ, UC_PROT_EXEC
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC

ROOT = Path(__file__).resolve().parents[1]
BASE = 0x10020000
RAM = 0x20000000
SP = RAM+0x9000
CTX = RAM+0x10000
SIZE = 16000  # synthetic 1 second, 8 kHz, mono s16
EG_HASH = '57e834fac8f921c18c99abe0b1469edbaca71cb1957794bb9f138bd223d30fc1'
WL_HASH = 'e9cdea982b156f03eda1a124de93d902ccb0a695d623228beacfc873bd754c7d'

def verified(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'unknown image: {path.name}')
    return data

def build_msg(eg, wl, start, target, expected, words):
    # Map only the original builders, a fragment of the patch, and scratch RAM.
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for src, addr in ((eg, 0x10072000), (wl, 0x11e13000)):
        cpu.mem_map(addr, 0x1000, UC_PROT_READ | UC_PROT_EXEC)
        cpu.mem_write(addr, src[addr-BASE:addr-BASE+4096])
    for addr in (0x10172000, 0x10173000, 0x100e5000):
        cpu.mem_map(addr, 0x1000, UC_PROT_READ | UC_PROT_EXEC)
    cpu.mem_map(RAM, 0x20000)
    cpu.reg_write(UC_ARM_REG_SP, SP)
    cpu.reg_write(UC_ARM_REG_R0, CTX)
    cpu.mem_write(CTX+0x28, struct.pack('<I', SIZE))
    seen = []
    def step(u, pc, size, unused):
        r0, r1, r2 = (u.reg_read(reg) for reg in (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2))
        if pc == target:
            seen.append(pc)
        if pc == 0x100e58de:
            op, arg = struct.unpack('<II', u.mem_read(r0+16, 8))
            vals = struct.unpack(f'<{len(words)}I', u.mem_read(arg, len(words)*4))
            if (op, vals) != (expected, words):
                raise ValueError((hex(op), vals))
            print(f'Z50 builder={target:#x} msg={op:#x} args=', *(hex(v) for v in vals))
            seen.append(op)
            u.emu_stop()
        elif pc in (0x10172fb4, 0x10173186):
            if pc == 0x10172fb4:
                if r2 != 24:
                    raise ValueError('unexpected copy')
                u.mem_write(r0, bytes(u.mem_read(r1, r2)))
            # Skip the OS event primitive, no task or hardware is run.
            u.reg_write(UC_ARM_REG_R0, 1)
            u.reg_write(UC_ARM_REG_PC, u.reg_read(UC_ARM_REG_LR))
    cpu.hook_add(UC_HOOK_CODE, step)
    cpu.emu_start(start | 1, 0, count=128)
    if seen != [target, expected]:
        raise ValueError(('unexpected path', seen))

def trace_codec(eg):
    # Recover the stock pointer via the second reference from 0x100dc382..38c.
    refs = [json.loads(line)['driver'][33]
            for f in sorted((ROOT.parent/'emulator/reports/s141').glob('*/audio.jsonl'))
            for line in f.read_bytes().splitlines()]
    if not refs or len(set(refs)) != 1:
        raise ValueError('inconsistent S141 pointers')
    table = refs[0] - 0x5acb + 0x40
    offsets = struct.unpack_from('<57I',eg,0x10632dd0-BASE)
    if offsets[:2] != (12,332):
        raise ValueError('unknown offsets')
    print(f'S141 {len(refs)} pointers at 0xc1808b94 = {refs[0]:#x}, inferred codec table {table:#x}')
    # Isolate the real lookup/decoder. Pass one synthetic dummy entry.
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for addr in (0x10117000,0x10118000,0x1018e000,0x10632000,0x100db000):
        cpu.mem_map(addr,4096,UC_PROT_READ | UC_PROT_EXEC)
        cpu.mem_write(addr, eg[addr-BASE:addr-BASE+4096])
    cpu.mem_map(RAM,0x20000)
    cpu.mem_map(0xc1808000,4096)
    cpu.mem_write(0xc1808abc,struct.pack('<I',CTX))
    cpu.mem_write(CTX+12,struct.pack('<BHHBHH',0xf0,0,1,0,0x1234,0x5678))
    cpu.reg_write(UC_ARM_REG_SP,SP)
    cpu.reg_write(UC_ARM_REG_LR,RAM|1)
    cpu.reg_write(UC_ARM_REG_R0,0)
    cpu.reg_write(UC_ARM_REG_R1,0)
    events = []
    def intercept(u,pc,size,unused):
        if pc == 0x10117c56:
            events.append((u.reg_read(UC_ARM_REG_R0),u.reg_read(UC_ARM_REG_R1)))
        if pc in (0x10117c56,0x100dbd16):
            u.reg_write(UC_ARM_REG_R0,0)
            u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    cpu.hook_add(UC_HOOK_CODE,intercept)
    cpu.emu_start(0x10117f4f,RAM,count=256)
    if events != [(0x1234,0x5678)] or cpu.reg_read(UC_ARM_REG_PC)!=RAM:
        raise ValueError(('codec path',events))
    print('Synthetic F0 header and five-byte register write decoded. Stopped before hardware.')
    return offsets

def find_tables(data, offsets):
    # Screen for the first seven expected headers. Report candidates only.
    pos = 0
    while True:
        idx = data.find(b'\xf0',pos)
        if idx < 0:
            break
        pos = idx + 1
        base = idx-offsets[0]
        if base < 0 or base + offsets[7] > len(data):
            continue
        if not all(data[base+off] == 0xf0 for off in offsets[:7]):
            continue
        counts = [struct.unpack_from('<H',data,base+off+3)[0] for off in offsets[:7]]
        if all((n+1)*5 <= v-u for n,u,v in zip(counts,offsets,offsets[1:])):
            yield base, counts

def run(stock, dumps):
    eg = verified(stock, EG_HASH)
    wl = verified(ROOT.parent/'mv10/sources/wonder-lantern-z50-firmware/eg1630_026000_patch.bin', WL_HASH)
    for name, code in ((b'BAudioService',4), (b'CSoundService',20)):
        addr = eg.index(name+b'\0')
        if eg[addr-1] != code:
            raise ValueError('wrong service')
        print(name.decode(), hex(BASE+addr), 'service', hex(code))
    for begin, end in ((0x10072c34,0x10072c7c), (0x10072dea,0x10072e30)):
        if eg[begin-BASE:end-BASE] != wl[begin-BASE:end-BASE]:
            raise ValueError('builder modified')
    build_msg(eg,wl,0x11e13dca,0x10072c34,0x43140014,(0x01010502,SIZE,0))
    build_msg(eg,wl,0x11e13f0c,0x10072dea,0x4314001a,(CTX+0x4440,SIZE,1,0,0,0))
    data = (ROOT.parent/'emulator/reports/s141/audio-playback-2/audio.jsonl').read_bytes().splitlines()
    count = 0
    for row in map(json.loads, data):
        drv = row['driver']
        if (drv[16]>>8)&255 != 3:
            continue
        raw = struct.pack(f'<{len(drv)}I', *drv)
        if tuple(raw[59:62]+raw[64:65]) != (5,1,5,0) or row['buffers'][63:68] != [4,96096,0,24024,1]:
            raise ValueError('unexpected playback format/ring')
        count += 1
    if count == 0:
        raise ValueError('no playback state')
    print(f'S141 playback {count}/{len(data)} output=5,1,5,0 ring=4 x 96096 bytes')
    offsets = trace_codec(eg)
    for f in dumps:
        hits = list(find_tables(f.read_bytes(),offsets))
        print(f.name,'candidate tables (file offset, counts)',hits[:8])
    print('PASS: offline messages and recorded state only. No speaker test.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stock',type=Path)
    parser.add_argument('dumps',nargs='*',type=Path,help='optional offline binary samples')
    args = parser.parse_args()
    run(args.stock, args.dumps)
