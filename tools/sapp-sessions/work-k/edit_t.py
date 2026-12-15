from pathlib import Path
p=Path('k/t.py'); t=p.read_text(encoding='utf-8')
def rep(old,new):
    global t
    assert t.count(old)==1,old
    t=t.replace(old,new)
rep(r"""    dtb[100] = 0x55
""",r"""    dtb[100] = 0x55
    dtb[200:200 + len(L.PLACEHOLDER)] = L.PLACEHOLDER
""")
rep(r"""LBA = 2448
""",r"""LBA = 2448
KLOG_LBA = 50000
""")
rep(r"""    def __init__(self, images=None, card_files=None, dead_ddr=False, sd_error=False, rom_read_fail=None):""",
"""    def __init__(self, images=None, card_files=None, dead_ddr=False, sd_error=False, rom_read_fail=None,
                 sdsc=False, klog_lba=lambda i: KLOG_LBA + i):""")
rep(r"""        self.files = {L.STAGE_NAME: self.stage, 'A:\\BOOTLOG.BIN': L.SEED}
""",r"""        self.files = {L.STAGE_NAME: self.stage, 'A:\\BOOTLOG.BIN': L.SEED, L.KLOG_NAME: L.kernlog_seed()}
        self.sector_lba = {'A:\\BOOTLOG.BIN': lambda i: LBA + i, L.KLOG_NAME: klog_lba}
        self.sdsc = sdsc
        self.sector_data = b''
""")
old_cb = r"""            if name.endswith('BOOTLOG.BIN') and pos == 0:
                self.pending = [uc.reg_read(x) for x in REGS]
                uc.reg_write(UC_ARM_REG_R0, 0x7f003900)
                uc.reg_write(UC_ARM_REG_R1, LBA - 2048)"""
rep(old_cb, r"""            if name in self.sector_lba and pos % 512 == 0 and pos < len(self.files[name]):
                self.sector_data = self.files[name][pos:pos + 512]
                self.pending = [uc.reg_read(x) for x in REGS]
                uc.reg_write(UC_ARM_REG_R0, 0x7f003900)
                uc.reg_write(UC_ARM_REG_R1, self.sector_lba[name](pos // 512) - 2048)""")
rep(r"""            uc.mem_write(self.r(3), self.files['A:\\BOOTLOG.BIN'])""",r"""            uc.mem_write(self.r(3), self.sector_data)""")
rep(r"""            if gate != 7 or (value == WRITE and self.sd_error):""",r"""            if self.sdsc:
                arg = None if arg % 512 else arg // 512
            if arg is None or gate != 7 or (value == WRITE and self.sd_error):""")
rep(r"""        for key, (addr, data) in m.images.items():
            self.assertEqual(bytes(m.u.mem_read(addr, len(data))), data, key)
        self.assertEqual(m.stages(), [0x20, 0x21, 0x80, 0x81, 0x82, 0x84, 0x85, 0x86, 0x88, 0x89, 0x8a,
                                      0x90, 0x91, 0x92])""",r"""        for key, (addr, data) in m.images.items():
            if key == 'dtb':
                data = data.replace(L.PLACEHOLDER, b'z50log=%08x,001,200' % KLOG_LBA)
            self.assertEqual(bytes(m.u.mem_read(addr, len(data))), data, key)
        self.assertEqual(m.stages(), [0x20, 0x21, 0x80, 0x81, 0x82, 0x84, 0x85, 0x86, 0x88, 0x89, 0x8a,
                                      0x8c, 0x90, 0x91, 0x92])
        klog = struct.unpack('<16I', m.records[11][:64])
        self.assertEqual(klog[10:14], (KLOG_LBA, L.KLOG_SECTORS, 0, KLOG_LBA))""")
rep(r"""    def test_loader_activity_led_toggles(self):""",r"""    def dtb_args(self, m):
        addr, data = m.images['dtb']
        at = L.placeholder_offset(data)
        return bytes(m.u.mem_read(addr + at, len(L.PLACEHOLDER)))

    def test_kernel_log_sdsc_byte_addresses(self):
        m = Machine(sdsc=True).run()
        self.assertEqual(m.end, 'kernel')
        self.assertEqual(self.dtb_args(m), b'z50log=%08x,200,200' % (KLOG_LBA * 512))

    def test_fragmented_kernel_log_is_not_used(self):
        m = Machine(klog_lba=lambda i: KLOG_LBA + i + (1000 if i >= 300 else 0)).run()
        self.assertEqual(m.end, 'kernel')
        self.assertEqual(self.dtb_args(m), L.PLACEHOLDER)
        self.assertIn(0x8d, m.stages())
        klog = struct.unpack('<16I', m.records[m.stages().index(0x8d)][:64])
        self.assertEqual((klog[11], klog[12]), (300, 1))

    def test_missing_kernel_log_still_boots(self):
        m = Machine(card_files={L.KLOG_NAME: None}).run()
        self.assertEqual(m.end, 'kernel')
        self.assertEqual(self.dtb_args(m), L.PLACEHOLDER)
        self.assertIn(0x8d, m.stages())

    def test_short_kernel_log_is_not_used(self):
        m = Machine(card_files={L.KLOG_NAME: L.kernlog_seed()[:512 * 100]}).run()
        self.assertEqual(m.end, 'kernel')
        self.assertEqual(self.dtb_args(m), L.PLACEHOLDER)

    def test_loader_activity_led_toggles(self):""")
p.write_text(t,encoding='utf-8')
