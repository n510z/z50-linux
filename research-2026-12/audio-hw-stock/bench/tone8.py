"""Original diagnostic LoROM for audio cost: 8 looping BRR voices with echo.
Derived from linux4/tools/audio31/tone32.py (same IPL upload method). No game data.
Writes rom8.c (embedded byte array) and TONE8.SFC next to this file."""
import sys
from pathlib import Path


def tone8():
    rom = bytearray([0xea]) * 32768
    # SPC700 program at $0280: copy (reg, value) pairs from a table to the DSP, then loop.
    dsp = [(0x6c, 0x20), (0x5d, 4), (0x0c, 90), (0x1c, 90)]
    pitches = [0x0400, 0x0480, 0x0500, 0x0600, 0x0680, 0x0720, 0x0800, 0x0980]
    for v, p in enumerate(pitches):
        b = v << 4
        dsp += [(b, 40), (b + 1, 40), (b + 2, p & 255), (b + 3, p >> 8), (b + 4, 0), (b + 5, 0), (b + 7, 112)]
    dsp += [(0x2c, 40), (0x3c, 40), (0x0d, 60), (0x4d, 0xff), (0x6d, 0x40), (0x7d, 4), (0x0f, 0x7f)]
    dsp += [(0x1f + 16 * i, 0) for i in range(7)]
    dsp += [(0x6c, 0x00), (0x4c, 0xff)]
    table = bytes(x for pair in dsp for x in pair)
    org = 0x0280
    assert len(table) < 256
    # mov x,#0 ; L: mov a,!tab+x ; mov $f2,a ; inc x ; mov a,!tab+x ; mov $f3,a ; inc x ;
    # cmp x,#len ; bne L ; bra $.  bne at offset 16, target offset 2: rel = 2 - 18 = -16.
    code = bytes([0xcd, 0x00,
                  0xf5, 0, 0, 0xc4, 0xf2, 0x3d,
                  0xf5, 0, 0, 0xc4, 0xf3, 0x3d,
                  0xc8, len(table), 0xd0, 0x100 - 16, 0x2f, 0xfe])
    tab = org + len(code)
    code = bytearray(code)
    code[3:5] = bytes([tab & 255, tab >> 8])
    code[9:11] = bytes([tab & 255, tab >> 8])
    payload = bytes(code) + table
    assert org + len(payload) <= 0x0400, hex(org + len(payload))
    payload = payload.ljust(0x0400 - org, b'\0')
    # Directory at $0400 (DIR=4): start $0410, loop $0410; one looping BRR block.
    payload += bytes.fromhex('10 04 10 04').ljust(16, b'\0') + bytes.fromhex('a3 02 45 66 42 0e cb aa ce')
    assert (len(payload) + 1) & 255
    out = bytearray([0x78])

    def send(reg, v):
        out.extend([0xa9, v & 255, 0x8d, reg, 0x21])

    def wait(v):
        out.extend([0xad, 0x40, 0x21, 0xc9, v & 255, 0xd0, 0xf9])
    wait(0xaa)
    send(0x42, org & 255); send(0x43, org >> 8); send(0x41, 1); send(0x40, 0xcc); wait(0xcc)
    for i, b in enumerate(payload):
        send(0x41, b); send(0x40, i); wait(i)
    send(0x42, org & 255); send(0x43, org >> 8); send(0x41, 0); send(0x40, len(payload) + 1)
    out.extend([0x80, 0xfe])
    assert len(out) < 0x7fc0
    rom[:len(out)] = out
    rom[0x7fc0:0x7fd5] = b'Z50 AUDIO COST TEST'.ljust(21, b' ')
    rom[0x7fd5:0x7fe0] = bytes([0x20, 0, 5, 0, 2, 1, 0, 255, 255, 0, 0])
    for off in range(0x7fe0, 0x8000, 2):
        rom[off:off + 2] = bytes([0, 128])
    return bytes(rom)


if __name__ == '__main__':
    here = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
    rom = tone8()
    (here / 'TONE8.SFC').write_bytes(rom)
    body = ','.join(str(b) for b in rom)
    (here / 'rom8.c').write_text('const unsigned char rom8[]={' + body + '};\nconst unsigned rom8_len=sizeof rom8;\n')
    print('rom8', len(rom))
