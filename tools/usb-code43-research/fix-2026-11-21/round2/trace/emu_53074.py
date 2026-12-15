#!/usr/bin/env python
# Unicorn: emulate EG clock-init functions 0x100539bc and 0x10053884 with MMIO logging.
import struct
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_MEM_UNMAPPED
from unicorn.arm_const import *

EG = r"C:/z50tmp/eg1630_026000.bi"
BASE = 0x10020000
data = open(EG, "rb").read()

log = []

def mmio_read(uc, offset, size, udata):
    base = udata
    addr = base + offset
    # special: counter 0x04266008 advances by 0x12C0 per second read (fake but bounded)
    val = 0
    if addr == 0x04266008:
        st = uc.ctx_save() if False else None
        # keep a counter in a dict passed via closure
        c = read_counter[0]
        read_counter[0] += 1
        val = (c // 2) * 0x12C0 + 0x7AB6F17F % 0x1000
    elif addr == 0x04287004:
        val = 1  # mailbox ready
    else:
        try:
            val = int.from_bytes(mem.get(addr & ~3, 4), "little")
        except Exception:
            val = 0
    log.append(("R", addr, val, uc.reg_read(UC_ARM_REG_PC)))
    return val

def mmio_write(uc, offset, size, value, udata):
    base = udata
    addr = base + offset
    log.append(("W", addr, value, uc.reg_read(UC_ARM_REG_PC)))
    # store for later reads
    mem[addr & ~3] = struct.pack("<I", value)

read_counter = [0]
mem = {}

u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
u.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_M7) if False else None
u.mem_map(0x10000000, 0x2000000)
u.mem_write(BASE, data)
u.mem_map(0x00000000, 0x100000)      # low
u.mem_map(0xC0000000, 0x1000000)     # data RAM stand-in
u.mmio_map(0x04000000, 0x1000000, mmio_read, 0x04000000, mmio_write, 0x04000000)

def hook_code(uc, addr, size, ud):
    pass

STOP = None

def run(start, end, name):
    global log
    log = []
    read_counter[0] = 0
    u.reg_write(UC_ARM_REG_SP, 0xC0100000)
    u.reg_write(UC_ARM_REG_LR, 0xC00FF000 | 1)
    try:
        u.emu_start(start | 1, 0xC00FF000, count=200000)
        print("%s: finished, %d MMIO ops" % (name, len(log)))
    except Exception as e:
        print("%s: stopped: %s after %d ops" % (name, e, len(log)))
    return log

log1 = run(0x100539BC, None, "FUN_100539bc")
log2 = run(0x10053884, None, "FUN_10053884_clkinit")

for tag, lg in (("FUN_100539bc", log1), ("FUN_10053884", log2)):
    print("==== %s ====" % tag)
    for op, addr, val, pc in lg:
        print("%s pc=%08X %08X %08X" % (op, pc, addr, val))
