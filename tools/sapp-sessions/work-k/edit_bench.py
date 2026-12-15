import shutil
src = r'Z:\proshivka\линукс\sapp\run_kernel_unicorn.py'
p = r'%USERPROFILE%\AppData\Local\Temp\claude\88b31bbebdeb2369\8f7ba43e-ccce-40ee-af40-24d125673a68\scratchpad\k\run_kernel_unicorn.py'
shutil.copyfile(src, p)
s = open(p, encoding='utf-8').read()


def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)


sub('''"""Run the real Z50 zImage + DTB + initramfs in Unicorn exactly as SAPP linux-r1 leaves the CPU.''',
    '''"""Run the real Z50 zImage + DTB + initramfs in Unicorn exactly as SAPP linux-r2 leaves the CPU.''')
sub('''python run_kernel_unicorn.py KIT_DIR [max_instructions]
"""''', '''linux-r2: the boot-mark service, its mailbox and VBAR are set up as the loader does
(z50_service.py), and the record sector (last KERNLOG sector) is decoded at the end. Unicorn's
Cortex-A7 reads CBAR as 0, so every "mrc p15, 4, Rt, c15, c0, 0" is replaced by
"mov Rt, #0x04300000" (the camera's value): in the zImage before the run and in the decompressed
kernel when the decompressor jumps to it.

python run_kernel_unicorn.py KIT_DIR [max_instructions]
"""''')
sub('import klog_v2  # noqa: E402\n', '''import klog_v2  # noqa: E402
import z50_service as svc  # noqa: E402
''')
sub('''READ, WRITE = 0x113a0010, 0x183a0000
''', '''READ, WRITE = 0x113a0010, 0x183a0000
KERNEL = 0xA0008000


def patch_cbar(blob):
    """mrc p15,4,Rt,c15,c0,0 -> mov Rt,#0x04300000 (ARM encodings, word aligned)."""
    out = bytearray(blob)
    n = 0
    for at in range(0, len(out) - 3, 4):
        w = struct.unpack_from('<I', out, at)[0]
        if w & 0xffff0fff == 0xee9f0f10:
            struct.pack_into('<I', out, at, 0xe3a00643 | (w & 0xf000))
            n += 1
    return bytes(out), n
''')
sub('''        self.z = (kit / 'ZIMAGE').read_bytes()''', '''        self.z, self.cbar_patches = patch_cbar((kit / 'ZIMAGE').read_bytes())''')
sub('''        u.mem_write(0xA8100000, self.initrd)
''', '''        u.mem_write(0xA8100000, self.initrd)
        # what service_install in the loader leaves (build_sapp_linux.py)
        boot = 0x12345671
        u.mem_write(svc.SERVICE, svc.build_service())
        mb = struct.pack('<9I', svc.MAGIC, KLOG_LBA + 511, KLOG_LBA, 1, 512, svc.ASM_ENTRY, 0, 0, boot)
        u.mem_write(svc.MAILBOX, mb)
        u.mem_write(svc.RECORD, svc.record_template(boot))
        u.cpr_write(15, 0, 12, 0, 0, 0, False, svc.SERVICE)
        u.hook_add(UC_HOOK_CODE, self.kernel_entry, begin=KERNEL, end=KERNEL)
        self.entered_kernel = 0
''')
sub('''    def rd(self, uc, off, size, d):''', '''    def kernel_entry(self, uc, pc, size, d):
        if self.entered_kernel:
            return
        image = bytes(uc.mem_read(KERNEL, 0x800000))
        patched, n = patch_cbar(image)
        uc.mem_write(KERNEL, patched)
        uc.ctl_remove_cache(KERNEL, KERNEL + 0x800000)
        self.entered_kernel = n

    def rd(self, uc, off, size, d):''')
sub('''    print('card sectors written:', len(b.sectors), 'KERNLOG header:', head)''', '''    print('CBAR reads patched: zImage', b.cbar_patches, 'kernel', b.entered_kernel)
    print('card sectors written:', len(b.sectors), 'KERNLOG header:', head)
    lines, _ = svc.decode_record(b.sectors.get(KLOG_LBA + 511, bytes(512)))
    print('\\n'.join(lines or ['no early-mark record']))''')
open(p, 'w', encoding='utf-8', newline='\n').write(s)
shutil.copyfile(p, src)
print('ok')
