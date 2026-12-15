p = r'Z:\proshivka\линукс\sapp\run_kernel_unicorn.py'
s = open(p, encoding='utf-8').read()
old = "        self.park = {}\n"
new = ("        self.park = {}\n"
       "        # linux-r6 USB bring-up (DWC3 0x2AA00000 + glue 0x2AA20000 + PHY 0x2AA31000, reset 0x2B100000):\n"
       "        # every access is logged; GSNPSID reads 0 here, so the kernel must stop before creating dwc3\n"
       "        self.usb = []\n"
       "        u.mmio_map(0x2aa00000, 0x40000, self.rd_usb, 0x2aa00000, self.wr_usb, 0x2aa00000)\n"
       "        u.mmio_map(0x2b100000, 0x1000, self.rd_usb, 0x2b100000, self.wr_usb, 0x2b100000)\n")
assert s.count(old) == 1
s = s.replace(old, new, 1)
old2 = "    def rd_park(self, uc, off, size, d):\n"
new2 = ("    def rd_usb(self, uc, off, size, base):\n"
        "        self.usb.append(('r', base + off))\n"
        "        return 0\n\n"
        "    def wr_usb(self, uc, off, size, value, base):\n"
        "        self.usb.append(('w', base + off, value))\n\n"
        + old2)
s = s.replace(old2, new2, 1)
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
