# SPDX-License-Identifier: GPL-3.0-or-later
"""Scan S70L stock dumps (usb-dump2/3, pg-dump6, s70l-dump) for nonzero words.
Builds a live-register map. python -I scan_dumps.py OUTDIR"""
import json, sys
from pathlib import Path

BASE = Path(r'Z:/proshivka/линукс/out/debug-s70l')

# DWC3 v2.90a register names, offsets relative to core base 0x2AA0C000
NAMES = {}
def N(off, name):
    NAMES[0x2AA0C000 + off] = name

for i in range(8):
    N(0xC100 + 4*i, 'GCTL+')  # 0xC100 GCTL
NAMES[0x2AA0C100] = 'GSBUSCFG0'
NAMES[0x2AA0C104] = 'GSBUSCFG1'
NAMES[0x2AA0C108] = 'GTXTHRCFG'
NAMES[0x2AA0C10C] = 'GRXTHRCFG'
NAMES[0x2AA0C110] = 'GCTL'
NAMES[0x2AA0C114] = 'GCTL+4'
NAMES[0x2AA0C120] = 'GSNPSID'
NAMES[0x2AA0C124] = 'GGPIO'
NAMES[0x2AA0C128] = 'GUID'
NAMES[0x2AA0C130] = 'GUCTL'
NAMES[0x2AA0C134] = 'GBUSERRADDR0'
NAMES[0x2AA0C138] = 'GBUSERRADDR1'
NAMES[0x2AA0C13C] = 'GBUSERRADDR2'
for i in range(4):
    NAMES[0x2AA0C140 + 4*i] = 'GHWPARAMS%d' % i
for i in range(4, 8):
    NAMES[0x2AA0C1C0 + 4*(i-4)] = 'GHWPARAMS%d' % i
NAMES[0x2AA0C150] = 'GDBGFIFOSPACE'
NAMES[0x2AA0C154] = 'GDBGLTSSM'
NAMES[0x2AA0C160] = 'GPRTBIMAP0'
NAMES[0x2AA0C164] = 'GPRTBIMAP1'
NAMES[0x2AA0C170] = 'GUSB2PHYCFG?'
NAMES[0x2AA0C180] = 'GUSB2I2CCTL0'
NAMES[0x2AA0C190] = 'GUSB2PHYULPI'
NAMES[0x2AA0C200] = 'GUSB2PHYCFG(0)'
NAMES[0x2AA0C204] = 'GUSB2PHYCFG(1)'
NAMES[0x2AA0C240] = 'GUSB2TXADJ?(0)'
NAMES[0x2AA0C2C0] = 'GUSB3PIPECTL(0)'
NAMES[0x2AA0C2D0] = 'GEVNTADRLO(0)'
NAMES[0x2AA0C2D4] = 'GEVNTADRHI(0)'
NAMES[0x2AA0C2D8] = 'GEVNTSIZ(0)'
NAMES[0x2AA0C2DC] = 'GEVNTCNT(0)'
NAMES[0x2AA0C2E0] = 'GEVNTADRLO(1)'
NAMES[0x2AA0C2E4] = 'GEVNTADRHI(1)'
NAMES[0x2AA0C2E8] = 'GEVNTSIZ(1)'
NAMES[0x2AA0C2EC] = 'GEVNTCNT(1)'
NAMES[0x2AA0C2F0] = 'GEVNTADRLO(2)'
NAMES[0x2AA0C2F4] = 'GEVNTADRHI(2)'
NAMES[0x2AA0C2F8] = 'GEVNTSIZ(2)'
NAMES[0x2AA0C2FC] = 'GEVNTCNT(2)'
NAMES[0x2AA0C400] = 'HCHOST? xHCI 0x400'
NAMES[0x2AA0C700] = 'DCTL'
NAMES[0x2AA0C704] = 'DCFG'
NAMES[0x2AA0C708] = 'DSTS'
NAMES[0x2AA0C70C] = 'DSTS+'
NAMES[0x2AA0C710] = 'DCTL2?'
NAMES[0x2AA0C714] = 'DCTL2?+'
NAMES[0x2AA0C718] = 'DGUCTL1?'
NAMES[0x2AA0C71C] = 'DREF?'
NAMES[0x2AA0C720] = 'DALEPENA'
NAMES[0x2AA0C724] = 'DALEPENA+'
NAMES[0x2AA0C728] = 'DUSB2?'
NAMES[0x2AA0C72C] = 'DUSB2?+'
NAMES[0x2AA0C730] = 'DCFG2?'
NAMES[0x2AA0C734] = 'DDBGCMND?'
NAMES[0x2AA0C740] = 'DEVTEN'
NAMES[0x2AA0C744] = 'EVBUFHI?'
NAMES[0x2AA0C748] = 'DSTR?'
NAMES[0x2AA0C750] = 'DLEPEN?'
for n in range(4):
    NAMES[0x2AA0C780 + 4*n] = 'DBGTST?+'
NAMES[0x2AA0C800] = 'DEPCMDPAR0 EP0'
NAMES[0x2AA0C804] = 'DEPCMDPAR1 EP0'
NAMES[0x2AA0C808] = 'DEPCMDPAR2 EP0'
NAMES[0x2AA0C80C] = 'DEPCMD EP0'
NAMES[0x2AA0C810] = 'DEPCFG? EP0'
NAMES[0x2AA0C828] = 'DEPCMDPAR0 EP0alt?'
NAMES[0x2AA0C82C] = 'DEPCMDPAR1 EP0alt?'
NAMES[0x2AA0C830] = 'DEPCMDPAR2 EP0alt?'
NAMES[0x2AA0C834] = 'DEPCMD EP0alt?'
for i in range(1, 6):
    b = 0x2AA0C800 + 0x200 * i
    NAMES[b+0] = 'DEPCMDPAR0 EP%d' % i
    NAMES[b+4] = 'DEPCMDPAR1 EP%d' % i
    NAMES[b+8] = 'DEPCMDPAR2 EP%d' % i
    NAMES[b+0xC] = 'DEPCMD EP%d' % i
# glue 0x2AA20000
GN = {0: 'CKCTL', 4: 'RCTL', 8: 'RCV_SNS', 0xC: 'FSEL', 0x10: 'RFC_CTL', 0x14: 'HO_IF', 0x18: 'JT_ADJ', 0x20: 'IDVBUSCTL'}
for off, nm in GN.items():
    NAMES[0x2AA20000 + off] = 'GLUE_' + nm

def w(d, i):
    return int.from_bytes(d[i*4:i*4+4], 'little')

def scan(name, path):
    d = path.read_bytes()
    out = []
    for i in range(0, len(d)//4):
        v = w(d, i)
        if v:
            out.append((i*4, v))
    return out

def main():
    j = json.load(open(BASE/'usb-dump3'/'dump.json', encoding='utf8'))
    print('== usb-dump3 page heads 0x2AA0-0x2AA3 nonzero words (offset within page-head 0x40)')
    for b in j['blocks']:
        p = BASE/'usb-dump3'/(b['name']+'.bin')
        if not p.exists() or not b.get('done'):
            continue
        addr = int(b['address'], 16)
        rows = scan(b['name'], p)
        if rows:
            s = '  '.join('+%x=%x' % (o, v) for o, v in rows)
            print('%s 0x%08x: %s' % (b['name'], addr, s))

    print()
    print('== usb-dump2 DWC3 focused blocks (offset from block address)')
    j = json.load(open(BASE/'usb-dump2'/'dump.json', encoding='utf8'))
    for b in j['blocks']:
        p = BASE/'usb-dump2'/(b['name']+'.bin')
        if not p.exists() or not b.get('done'):
            continue
        addr = int(b['address'], 16)
        d = p.read_bytes()
        print('--', b['name'], hex(addr))
        for i in range(len(d)//4):
            v = w(d, i)
            nm = NAMES.get(addr + i*4, '')
            mark = ' <<' + nm if nm else ''
            if v:
                print('  +0x%02x = 0x%08x%s' % (i*4, v, mark))

    print()
    print('== pg-dump6 full pages: nonzero words')
    j = json.load(open(BASE/'pg-dump6'/'dump.json', encoding='utf8'))
    for b in j['blocks']:
        p = BASE/'pg-dump6'/(b['name']+'.bin')
        if not p.exists() or not b.get('done'):
            continue
        addr = int(b['address'], 16)
        d = p.read_bytes()
        nz = [(i*4, w(d, i)) for i in range(len(d)//4) if w(d, i)]
        if not nz:
            print('--', b['name'], hex(addr), 'ALL ZERO')
            continue
        print('--', b['name'], hex(addr), '(%d nonzero)' % len(nz))
        for o, v in nz:
            nm = NAMES.get(addr + o, '')
            mark = ' <<' + nm if nm else ''
            print('  +0x%03x = 0x%08x%s' % (o, v, mark))

if __name__ == '__main__':
    main()
