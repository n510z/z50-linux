p = r'%USERPROFILE%\AppData\Local\Temp\claude\88b31bbebdeb2369\8f7ba43e-ccce-40ee-af40-24d125673a68\scratchpad\k\build_sapp_linux.py'
s = open(p, encoding='utf-8').read()


def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)


sub('"""SAPP linux-r1: load zImage', '"""SAPP linux-r2: load zImage')
sub('7 PIO write, 9 file open, 10 read error/short, 11 file too long, 12 CRC32, 13 DDR window check.\n"""',
    '''7 PIO write, 9 file open, 10 read error/short, 11 file too long, 12 CRC32, 13 DDR window check.

linux-r2 (after linux-r1 on camera, 2026-11-21: loader reached 0x92, the kernel never wrote the card):
when KERNLOG.BIN is usable the loader installs the early boot-mark service (z50_service.py) at
0xA0002000, its mailbox at 0xA0001000, sets VBAR to it, writes the first record itself (id 0x0F) and
BOOTLOG 0x93. The kernel calls the service from the decompressor's first instruction on, so the card
shows how far it got even before Linux has a console; exceptions until the kernel's own vectors are
recorded as well.
"""''')
sub('from sapp_pio_log import PIO_ASM  # noqa: E402\n',
    'from sapp_pio_log import PIO_ASM  # noqa: E402\nimport z50_service as svc  # noqa: E402\n')
sub('''    z = images['zImage'][1]
    if z[36:40]''', '''    for name, lo, hi in spans:
        if lo < svc.SERVICE + 0x1000 and svc.MAILBOX < hi:
            raise ValueError(f'{name} overlaps the boot-mark service')
    z = images['zImage'][1]
    if z[36:40]''')

# remember the klog result and geometry
sub('''        bl klog_locate
        movs r1,#0x8c
        add r1,r0
        bl checkpoint''', '''        bl klog_locate
        adr.w r1, klog_args
        str r0,[r1,#8]
        movs r1,#0x8c
        add r1,r0
        bl checkpoint''')
sub('''        mul r0,r2,r6
        str r0,[r7,#52]''', '''        mul r0,r2,r6
        str r0,[r7,#52]
        adr.w r3, klog_args
        str r0,[r3]
        str r6,[r3,#4]''')

# install the service after the last loader journal entry
sub('''        movs r1,#0x92
        bl checkpoint_soft
        movw r2,#{LED_REG & 0xffff:#x}''', '''        movs r1,#0x92
        bl checkpoint_soft
        bl service_install
        movw r2,#{LED_REG & 0xffff:#x}''')
sub('''        mrc p15,0,r0,c1,c0,0
        bic r0,r0,#5
        mcr p15,0,r0,c1,c0,0''', '''        mrc p15,0,r0,c1,c0,0
        bic r0,r0,#5
        bic r0,r0,#0x2000
        mcr p15,0,r0,c1,c0,0''')

sub('''    load_failed:
        mov r4,r0''', f'''    @ linux-r2: early boot-mark service for the kernel (z50_service.py); only with a usable KERNLOG.BIN
    service_install:
        push {{{{r4-r6,lr}}}}
        adr.w r1, klog_args
        ldr r0,[r1,#8]
        cmp r0,#0
        bne si_done
        adr.w r2, svc_blob
        ldr r3,={{svc.SERVICE:#x}}
        movw r4,#{{len(SVC) // 4}}
    si_copy:
        ldr r0,[r2],#4
        str r0,[r3],#4
        subs r4,#1
        bne si_copy
        ldr r3,={{svc.MAILBOX:#x}}
        movs r0,#0
        movw r4,#0x200
    si_zero:
        str r0,[r3],#4
        subs r4,#1
        bne si_zero
        ldr r3,={{svc.MAILBOX:#x}}
        ldr r0,[r1]
        str r0,[r3,#{{svc.MB_ARG0}}]
        ldr r2,[r1,#4]
        str r2,[r3,#{{svc.MB_STEP}}]
        movw r4,#{{KLOG_SECTORS}}
        str r4,[r3,#{{svc.MB_COUNT}}]
        subs r4,#1
        mla r0,r2,r4,r0
        str r0,[r3,#{{svc.MB_ARG}}]
        ldr r0,={{svc.ASM_ENTRY:#x}}
        str r0,[r3,#{{svc.MB_ENTRY}}]
        mrrc p15,0,r0,r2,c14
        lsrs r0,r0,#4
        orr r0,r0,#1
        str r0,[r3,#{{svc.MB_BOOT}}]
        add r5,r3,#0x200
        ldr r2,={{svc.RECORD_MAGIC:#x}}
        str r2,[r5]
        str r0,[r5,#12]
        add r6,r5,#480
        ldr r2,={{KLOG_MAGIC:#x}}
        str r2,[r6]
        movw r2,#{{KLOG_SECTORS - 1}}
        str r2,[r6,#4]
        str r0,[r6,#12]
        adr.w r2, klog_nonce
        add r6,r5,#496
        movs r4,#4
    si_nonce:
        ldr r0,[r2],#4
        str r0,[r6],#4
        subs r4,#1
        bne si_nonce
        ldr r2,={{svc.MAGIC:#x}}
        str r2,[r3]
        dsb sy
        ldr r0,={{svc.SERVICE:#x}}
        mcr p15,0,r0,c12,c0,0
        isb sy
        movs r0,#0x0f
        ldr r1,={{images['zImage'][0]:#x}}
        ldr r3,={{svc.C_ENTRY:#x}}
        blx r3
        movs r1,#0x93
        bl checkpoint_soft
    si_done:
        pop {{{{r4-r6,pc}}}}

    load_failed:
        mov r4,r0''')
sub('''    klog_buf:
        .space 128''', '''    klog_args:
        .word 0,0,1
    klog_buf:
        .space 128
        .align 2
    svc_blob:
        {SVC_WORDS}''')
sub("def stage2_asm(images, timing=fl.LED_TIMING):\n", "def stage2_asm(images, timing=fl.LED_TIMING):\n    SVC = svc.build_service()\n    SVC += bytes(-len(SVC) % 4)\n    SVC_WORDS = '.word ' + ','.join(f'{w:#x}' for w in struct.unpack(f'<{len(SVC) // 4}I', SVC))\n")
sub("'kit': 'linux-r1'", "'kit': 'linux-r2'")
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
