"""Compare the route from the public Z6II port with Z50 C2.60 offline.
No vendor code is shipped. No MMIO, camera access, audio output or actual DMA.
"""
import argparse
import json
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_PROT_READ, UC_PROT_EXEC
from unicorn.arm_const import (UC_ARM_REG_SP, UC_ARM_REG_PC, UC_ARM_REG_LR,
                               UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2)
from z50_audio_evidence import BASE, ROOT, EG_HASH, verified

RAM = 0x20000000
END = RAM + 0x100
REC = 0xc1d4954c
SCRIPT, LOOKUP, QUEUE = 0x10117f4e, 0x1018e87c, 0x100d80c4

def check(eg):
    cpu = Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    for a,n in ((0x100d8000,0x4000),(0x10117000,8192),(0x1018e000,4096),
                (0x10632000,4096),(0x1062e000,4096)):
        cpu.mem_map(a,n,UC_PROT_READ|UC_PROT_EXEC)
        cpu.mem_write(a,eg[a-BASE:a-BASE+n])
    cpu.mem_map(0x10173000,4096,UC_PROT_READ|UC_PROT_EXEC)  # OS stub
    for a in (RAM,0xc1d49000,0xc1808000):
        cpu.mem_map(a,4096)
    scripts = []
    queued = []
    def event(u,pc,size,user):
        if pc not in (SCRIPT,QUEUE,0x10173180):
            return
        args = tuple(u.reg_read(r) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2))
        if pc == SCRIPT:
            scripts.append(args[:2])
        elif pc == QUEUE:
            queued.append(args[1:])
        u.reg_write(UC_ARM_REG_R0,0)
        u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    cpu.hook_add(UC_HOOK_CODE,event)
    def call(addr,x=0,y=0,z=0):
        for reg,val in ((UC_ARM_REG_SP,RAM+0xff0),(UC_ARM_REG_LR,END|1),
                        (UC_ARM_REG_R0,x),(UC_ARM_REG_R1,y),(UC_ARM_REG_R2,z)):
            cpu.reg_write(reg,val)
        cpu.emu_start(addr|1,END,count=512)
        if cpu.reg_read(UC_ARM_REG_PC)!=END:
            raise RuntimeError(hex(addr))
        return cpu.reg_read(UC_ARM_REG_R0)
    def translate(func,index):
        if call(func,index,RAM+4):
            raise ValueError('invalid route or gain')
        return cpu.mem_read(RAM+4,1)[0]
    records = ROOT.parent/'emulator/reports/s141/audio-playback-2/audio.jsonl'
    samples = [r for r in map(json.loads,records.read_bytes().splitlines()) if r['driver'][16]>>8&255==3]
    settings = {(r['paths'][0],r['buffers'][80]&255,r['buffers'][80]>>8&255) for r in samples}
    if settings!={(5,21,21)}:
        raise ValueError(settings)
    path,left,right = next(iter(settings))
    route = translate(0x100dbb44,path)
    gains = [translate(0x100dbb9e,i) for i in (left,right)]
    print('S141 playback samples',len(samples),'input route',route,'gains',gains)
    for pc,args in ((0x1011810e,()),(0x101183b4,(route,)),(0x1011818a,(route,*gains))):
        if call(pc,*args):
            raise ValueError('wrapper failed')
    if scripts!=[(0,0),(8,3),(7,3)]:
        raise ValueError(scripts)
    # The sequence is supplied by the experiment, not a captured boot trace.
    for pair in scripts:
        off=call(LOOKUP,*pair)
        if not off:
            raise ValueError(pair)
        print('Z50 selection',pair,'offset',hex(off),'S141 inferred',hex(0xc994f040+off))
    scripts.clear()
    call(0x101183b4,4)
    if scripts==[(8,3)]:
        raise ValueError('control route did not differ')
    print('control 4 ->',scripts)
    for frames,slots in ((512,8),(24024,4)):
        length=frames*4
        queued.clear()
        cpu.mem_write(REC,struct.pack('<14I',RAM,length,slots,0,1,*([0]*9)))
        for _ in range(2*slots+1):
            call(0x100daf4e,0,0)
        if queued!=[(RAM+(i%slots)*length,length) for i in range(2*slots+1)]:
            raise ValueError(queued)
        cpu.mem_write(REC+48,struct.pack('<I',1))
        call(0x100daf4e,0,0)
        if len(queued)!=2*slots+1:
            raise ValueError('halt failed')
        print('synthetic stream0',slots,'x',length,'byte descriptors, two wraps + stop OK')
    print('PASS offline control flow only. No codec scripts, hardware or OS executed.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stock',type=Path)
    check(verified(p.parse_args().stock,EG_HASH))
