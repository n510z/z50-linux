"""Decode a single Z50 early1 boot sector. Without a path, read via USB."""
import argparse
import base64
from pathlib import Path
import struct
import v4u_bootlog

STATES = {0x71: 'power', 0x72: 'draw', 0x73: 'panel SPI/MMIO',
          0x74: 'two frame flags, SD', 0x75: 'display stopped before DDR',
          0x7c: 'failed or prerequisite missing', 0x7f: 'retry without early LCD'}
GUARD = 0x3144434c
HZ = 48_000_000

def decode(b):
    v4u_bootlog.report(b)  # verifies signature, length and header checksum
    stage, _, hz = struct.unpack_from('<III', b, 4)
    if hz != HZ:
        raise ValueError('unsupported frequency')
    start, stop, post, guard, state, frame, low, fault = struct.unpack_from('<3QIIQII', b, 368)
    if not any(b[392:416]):
        print('no early1 records')
        return
    if guard not in (0, GUARD) or state not in STATES:
        raise ValueError('unexpected early1 fields (outside header checksum)')
    print(f'LCD state={state:#x} {STATES[state]} guard={guard:#x} fault={fault:#x}')
    if stage == 0x7d:
        print('display stop timeout, DDR not switched')
    if state == 0x7f:
        print('previous attempt fields ignored')
        return
    if state in (0x74, 0x75) and 0 < start < frame < HZ*1200:
        print(f'frame-counter={frame/HZ:.3f}s after-entry={(frame-start)/HZ:.3f}s')
        if state == 0x75 and frame <= stop < frame + 2**32:
            end = frame + ((low-frame) & 0xffffffff)
            if end <= stop:
                print(f'early scanout={(end-frame)/HZ:.3f}s until stop')
            else:
                print('inconsistent stop stamp')
    print('Hardware flags only. Check visible LCD and wall clock independently.')

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('path', type=Path, nargs='?')
    p.add_argument('--save', type=Path, help='save a new sector copy, never overwrite')
    args = p.parse_args()
    if args.path:
        with args.path.open('rb') as f:
            b = f.read(512)
    else:
        from v4_usb import Board
        with Board() as board:
            b = base64.b64decode(board.cmd('sh dd if=/run/z50-log/BOOTLOG.BIN bs=512 count=1 2>/dev/null|base64'))
    decode(b)
    if args.save:
        with args.save.open('xb') as f:
            f.write(b)

if __name__ == '__main__':
    main()
