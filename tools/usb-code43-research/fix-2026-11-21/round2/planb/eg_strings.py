#!/usr/bin/env python3
# ASCII string search in EG: USB-related tokens, with VA and context.
import re, struct

EG = r"Z:/proshivka/emulator/firmware/extracted/eg1630_026000.bi"
BASE = 0x10020000

pats = [b"f_usb20", b"usb20", b"usb2", b"USB2", b"usb30", b"USB30", b"udc", b"UDC",
        b"dwc", b"DWC", b"otg", b"OTG", b"usbd", b"hdc", b"HDC", b"ehci", b"EHCI",
        b"ohci", b"OHCI", b"usb3", b"USB3", b"peripheral", b"gadget", b"RAM_PD",
        b"gpv", b"GPV", b"rib", b"RIb", b"RIB"]
data = open(EG, "rb").read()
n = len(data)

for p in pats:
    res = []
    off = 0
    while True:
        i = data.find(p, off)
        if i < 0: break
        # extend to printable string bounds
        s = i
        while s > 0 and 0x20 <= data[s-1] < 0x7f: s -= 1
        e = i
        while e < n and 0x20 <= data[e] < 0x7f: e += 1
        tok = data[s:e]
        if 3 <= len(tok) <= 120:
            res.append((BASE + s, tok.decode()))
        off = i + 1
    if res:
        # dedup
        seen = set(); uniq = []
        for va, t in res:
            if (va, t) not in seen:
                seen.add((va, t)); uniq.append((va, t))
        print(f"== '{p.decode()}' : {len(uniq)} ==")
        for va, t in uniq[:40]:
            print(f"  0x{va:08X}: {t!r}")
        if len(uniq) > 40:
            print(f"  ... (+{len(uniq)-40})")
