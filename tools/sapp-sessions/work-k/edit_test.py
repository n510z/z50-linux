import shutil
src = r'Z:\proshivka\линукс\sapp\test_sapp_linux.py'
p = r'%USERPROFILE%\AppData\Local\Temp\claude\88b31bbebdeb2369\8f7ba43e-ccce-40ee-af40-24d125673a68\scratchpad\k\test_sapp_linux.py'
shutil.copyfile(src, p)
s = open(p, encoding='utf-8').read()


def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)


sub('"""Unicorn run of SAPP linux-r1:', '"""Unicorn run of SAPP linux-r2:')
sub('import build_sapp_linux as L  # noqa: E402\n', 'import build_sapp_linux as L  # noqa: E402\nimport z50_service as svc  # noqa: E402\n')
sub('''            if value == WRITE:
                assert arg == LBA, 'write outside BOOTLOG.BIN'
                self.target = arg''', '''            if value == WRITE:
                assert arg in (LBA, self.klog_last), f'write outside BOOTLOG.BIN / the KERNLOG record: {arg}'
                self.target = arg''')
sub('''                self.card[self.target] = bytes(self.fifo)
                self.records.append(bytes(self.fifo))''', '''                self.card[self.target] = bytes(self.fifo)
                if self.target == LBA:
                    self.records.append(bytes(self.fifo))''')
sub('''        self.sdsc = sdsc
''', '''        self.sdsc = sdsc
        self.klog_last = klog_lba(L.KLOG_SECTORS - 1)
''')
sub('''        self.assertEqual(m.stages(), [0x20, 0x21, 0x80, 0x81, 0x82, 0x84, 0x85, 0x86, 0x88, 0x89, 0x8a,
                                      0x8c, 0x90, 0x91, 0x92])''', '''        self.assertEqual(m.stages(), [0x20, 0x21, 0x80, 0x81, 0x82, 0x84, 0x85, 0x86, 0x88, 0x89, 0x8a,
                                      0x8c, 0x90, 0x91, 0x92, 0x93])
        self.check_service(m, KLOG_LBA + L.KLOG_SECTORS - 1, 1)''')
sub('''    def dtb_args(self, m):''', '''    def check_service(self, m, record_lba, step):
        """linux-r2: service in DDR, mailbox filled, VBAR on it, first record (0x0F) on the card."""
        self.assertEqual(bytes(m.u.mem_read(svc.SERVICE, len(svc.build_service()))), svc.build_service())
        mb = struct.unpack('<11I', m.u.mem_read(svc.MAILBOX, 44))
        self.assertEqual(mb[0], svc.MAGIC)
        arg0 = KLOG_LBA * (1 if step == 1 else 512)
        self.assertEqual(mb[1:6], (arg0 + (L.KLOG_SECTORS - 1) * step, arg0, step, L.KLOG_SECTORS, svc.ASM_ENTRY))
        self.assertEqual(mb[6], 1, 'one record so far')
        self.assertEqual(m.u.cpr_read(15, 0, 12, 0, 0, 0, False), svc.SERVICE, 'VBAR')
        self.assertFalse(m.jump['sctlr'] & 0x2000, 'low vectors, so VBAR is used')
        rec = m.card[record_lba]
        lines, entries = svc.decode_record(rec)
        self.assertIsNotNone(lines)
        self.assertEqual([(e[0], e[1], e[3]) for e in entries], [(1, 0x0F, 0xA2000000)])
        self.assertEqual(struct.unpack_from('<2I', rec, 480), (L.KLOG_MAGIC, L.KLOG_SECTORS - 1),
                         'record keeps the KERNLOG trailer, so the next boot still accepts the file')
        self.assertEqual(rec[496:], struct.pack('<4I', *L.KLOG_NONCE))

    def dtb_args(self, m):''')
sub('''        m = Machine(sdsc=True).run()
        self.assertEqual(m.end, 'kernel')
        self.assertEqual(self.dtb_args(m), b'z50log=%08x,200,200' % (KLOG_LBA * 512))''', '''        m = Machine(sdsc=True).run()
        self.assertEqual(m.end, 'kernel')
        self.assertEqual(self.dtb_args(m), b'z50log=%08x,200,200' % (KLOG_LBA * 512))
        self.check_service(m, KLOG_LBA + L.KLOG_SECTORS - 1, 0x200)''')
sub('''        m = Machine(card_files={L.KLOG_NAME: None}).run()
        self.assertEqual(m.end, 'kernel')
        self.assertEqual(self.dtb_args(m), L.PLACEHOLDER)
        self.assertIn(0x8d, m.stages())''', '''        m = Machine(card_files={L.KLOG_NAME: None}).run()
        self.assertEqual(m.end, 'kernel')
        self.assertEqual(self.dtb_args(m), L.PLACEHOLDER)
        self.assertIn(0x8d, m.stages())
        self.assertNotIn(0x93, m.stages(), 'no card log, no service')
        self.assertNotEqual(struct.unpack('<I', m.u.mem_read(svc.MAILBOX, 4))[0], svc.MAGIC)''')
sub('The built linux-r1 files (out/linux-r1)', 'The built kit files (out/linux-r2)')
sub("/ 'out' / 'linux-r1'", "/ 'out' / 'linux-r2'")
open(p, 'w', encoding='utf-8', newline='\n').write(s)
shutil.copyfile(p, src)
print('ok')
