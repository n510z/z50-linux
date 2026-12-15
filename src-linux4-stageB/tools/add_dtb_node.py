"""Add the z50-pcm-dma node (z50-pcm-dma.dtsi) to a prebuilt Z50.DTB without dtc.

usage: python -B add_dtb_node.py <in Z50.DTB> <out.dtb> [--no-irq]
The node goes last in the root node, so earlier offsets (initrd-end at 0xf0, which
build_v4z.py patches) do not move. Refuses a DTB that already has the node.
"""
import struct
import sys
from pathlib import Path

BEGIN, END, PROP, NOP, FDT_END = 1, 2, 3, 4, 9


def pad4(b):
    return b + b'\0' * (-len(b) % 4)


def walk(struct_blk, strings):
    """Yield (offset, token, name, value) and check that the tree is well formed."""
    i, depth = 0, 0
    while True:
        tok, = struct.unpack_from('>I', struct_blk, i)
        if tok == BEGIN:
            end = struct_blk.index(b'\0', i + 4)
            yield i, tok, struct_blk[i + 4:end].decode(), depth
            depth += 1
            i = (end + 4) & ~3
        elif tok == END:
            depth -= 1
            yield i, tok, None, depth
            i += 4
        elif tok == PROP:
            ln, off = struct.unpack_from('>II', struct_blk, i + 4)
            name = strings[off:strings.index(b'\0', off)].decode()
            yield i, tok, name, struct_blk[i + 12:i + 12 + ln]
            i += 12 + ((ln + 3) & ~3)
        elif tok == NOP:
            i += 4
        elif tok == FDT_END:
            yield i, tok, None, depth
            return
        else:
            raise ValueError(f'bad token {tok} at {i:#x}')


def main(src, dst, *opts):
    d = Path(src).read_bytes()
    magic, total, o_struct, o_strings, o_rsv, ver, last, cpu, s_strings, s_struct = struct.unpack_from('>10I', d)
    assert magic == 0xd00dfeed and ver >= 17 and o_rsv < o_struct < o_strings, 'not an FDT v17 blob'
    assert o_struct + s_struct <= o_strings and o_strings + s_strings <= total <= len(d)
    sb, strs = d[o_struct:o_struct + s_struct], bytearray(d[o_strings:o_strings + s_strings])
    toks = list(walk(sb, bytes(strs)))
    if any(t == BEGIN and n.startswith('pcm-dma@') for _, t, n, _ in toks):
        raise SystemExit('node already present')
    root_end = [o for o, t, n, dep in toks if t == END and dep == 0]
    assert len(root_end) == 1, 'expected one root node'

    def name_off(name):
        key = name.encode() + b'\0'
        pos = bytes(strs).find(key)
        while pos > 0 and strs[pos - 1] != 0:  # must start a string, not be a suffix
            pos = bytes(strs).find(key, pos + 1)
        if pos < 0:
            pos = len(strs)
            strs.extend(key)
        return pos

    def prop(name, value):
        return struct.pack('>III', PROP, len(value), name_off(name)) + pad4(value)

    cells = lambda *v: struct.pack('>%dI' % len(v), *v)
    node = struct.pack('>I', BEGIN) + pad4(b'pcm-dma@2c030000\0')
    node += prop('compatible', b'nikon,z50-pcm-dma\0')
    node += prop('reg', cells(0x2c030000, 0x30, 0x2c080100, 0x50))
    node += prop('reg-names', b'hdmac\0if0\0')
    if '--no-irq' not in opts:
        node += prop('interrupts', cells(0, 110, 4, 0, 111, 4))
    node += struct.pack('>I', END)
    at = root_end[0]
    nsb = sb[:at] + node + sb[at:]
    strs_b = bytes(strs)
    head = bytearray(d[:o_struct])
    n_strings = o_struct + len(nsb)
    n_total = n_strings + len(strs_b)
    struct.pack_into('>10I', head, 0, magic, n_total, o_struct, n_strings, o_rsv, ver, last, cpu,
                     len(strs_b), len(nsb))
    out = bytes(head) + nsb + strs_b
    # read back
    toks2 = list(walk(out[o_struct:o_struct + len(nsb)], strs_b))
    props = {}
    inside = False
    for _, t, n, v in toks2:
        if t == BEGIN and n == 'pcm-dma@2c030000':
            inside = True
        elif inside and t == PROP:
            props[n] = v
        elif inside and t == END:
            break
    assert props['compatible'] == b'nikon,z50-pcm-dma\0' and len(props['reg']) == 16
    assert out[0xf0:0xf4] == d[0xf0:0xf4], 'initrd-end moved'
    Path(dst).write_bytes(out)
    print('DTB-PCM-NODE-PASS', len(d), '->', len(out), {k: v.hex() for k, v in props.items()})


if __name__ == '__main__':
    main(*sys.argv[1:])
