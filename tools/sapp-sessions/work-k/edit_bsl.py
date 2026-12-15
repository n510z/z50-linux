from pathlib import Path
p=Path('k/bsl.py'); t=p.read_text(encoding='utf-8')
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt,(old,t.count(old))
    t=t.replace(old,new)
rep('''ERR_OPEN, ERR_READ, ERR_LONG, ERR_CRC, ERR_DDR = 9, 10, 11, 12, 13
''','''ERR_OPEN, ERR_READ, ERR_LONG, ERR_CRC, ERR_DDR = 9, 10, 11, 12, 13
# Kernel card log (kernel/src/arch/arm/mach-milbeaut/z50-stages.c): KERNLOG.BIN, KLOG_SECTORS sectors,
# each with a trailer at +480: magic, index, sequence, 0, nonce. The loader proves the file is
# contiguous on the card (every sector's absolute LBA seen by the ROM read = first + index) and
# writes "z50log=<arg0>,<step>,<count>" into the DTB placeholder; otherwise Linux boots without it.
KLOG_NAME = 'A:\\KERNLOG.BIN'
KLOG_SECTORS = 512
KLOG_MAGIC = 0x474f4c4b
KLOG_NONCE = (0x5a3c9e21, 0x0b7d4f66, 0xd2e81a93, 0x6c45b0f7)
PLACEHOLDER = b'z50log=00000000,000,000'
''')
rep('''call = fl.call
''','''call = fl.call


def kernlog_seed():
    sectors = []
    for i in range(KLOG_SECTORS):
        text = b'Z50 KERNLOG v1\nempty: the kernel has not written here yet\n' if i == 0 else b''
        sectors.append(text.ljust(480, b'\0') + struct.pack('<4I', KLOG_MAGIC, i, 0, 0) +
                       struct.pack('<4I', *KLOG_NONCE))
    return b''.join(sectors)


def placeholder_offset(dtb):
    at = dtb.find(PLACEHOLDER)
    if at < 0 or dtb.find(PLACEHOLDER, at + 1) >= 0:
        raise ValueError('DTB bootargs need exactly one z50log placeholder')
    return at
''')
rep('''    dtb, zimage = images['dtb'][0], images['zImage'][0]
''','''    dtb, zimage = images['dtb'][0], images['zImage'][0]
    hole = dtb + placeholder_offset(images['dtb'][1])
''')
rep('''        movs r1,#0x90
        bl checkpoint
''','''        bl klog_locate
        movs r1,#0x8c
        add r1,r0
        bl checkpoint
        movs r1,#0x90
        bl checkpoint
''')
rep('''    @ r0 = file record (path, dst, size, crc, stage).''','''    @ KERNLOG.BIN: read it all (128-byte requests into klog_buf) while klog_watch checks every sector;
    @ on success fill the DTB placeholder. r0 = 0 ok, 1 not usable. Report [40] first LBA, [44] sectors
    @ seen in order, [48] bad flag, [52] SD argument of sector 0.
    klog_locate:
        push {{r4-r6,lr}}
        movs r0,#0
        str r0,[r7,#40]
        str r0,[r7,#44]
        str r0,[r7,#48]
        str r0,[r7,#52]
        adr.w r0, klog_name
        movs r1,#0
        movs r2,#0x20
        {call(0xd2f5)}
        cmp r0,#0
        blt kl_fail
        mov r4,r0
        movw r5,#{KLOG_SECTORS * 4}
        sub sp,#8
    kl_read:
        mov r0,r4
        adr.w r1, klog_buf
        movs r2,#128
        mov r3,sp
        movw r12,#0xd38f
        blx r12
        cmp r0,#0
        bne kl_close
        ldr r0,[sp]
        cmp r0,#128
        bne kl_close
        subs r5,#1
        bne kl_read
    kl_close:
        add sp,#8
        mov r0,r4
        {call(0xd4e1)}
        adr.w r1, klog_state
        ldr r0,[r1]
        ldr r2,[r1,#4]
        ldr r3,[r1,#8]
        str r2,[r7,#40]
        str r0,[r7,#44]
        str r3,[r7,#48]
        cmp r5,#0
        bne kl_fail
        cmp r3,#0
        bne kl_fail
        movw r3,#{KLOG_SECTORS}
        cmp r0,r3
        bne kl_fail
        adr.w r3, captured
        ldr r6,[r3,#4]
        ldr r0,[r3,#8]
        cmp r6,r0
        ite eq
        moveq r6,#1
        movne.w r6,#0x200
        mul r0,r2,r6
        str r0,[r7,#52]
        ldr r1,={hole + 7:#x}
        movs r2,#8
        bl hexput
        mov r0,r6
        ldr r1,={hole + 16:#x}
        movs r2,#3
        bl hexput
        movw r0,#{KLOG_SECTORS}
        ldr r1,={hole + 20:#x}
        movs r2,#3
        bl hexput
        dsb sy
        movs r0,#0
        pop {{r4-r6,pc}}
    kl_fail:
        movs r0,#1
        pop {{r4-r6,pc}}

    @ r0 value, r1 destination, r2 hex digits (most significant first, lower case)
    hexput:
        add r1,r2
    hp_loop:
        and r3,r0,#15
        cmp r3,#10
        ite lo
        addlo r3,#48
        addhs r3,#87
        strb r3,[r1,#-1]!
        lsrs r0,r0,#4
        subs r2,#1
        bne hp_loop
        bx lr

    @ ROM sector-read callback: read_watch (BOOTLOG.BIN) first, then the KERNLOG.BIN sector check.
    @ r0 = volume (word 0 = partition LBA), r1 = sector in volume, r2 = count, r3 = buffer.
    klog_watch:
        push {{r4-r8,lr}}
        mov r4,r0
        mov r5,r1
        mov r6,r2
        mov r7,r3
        bl read_watch
        mov r8,r0
        cmp r0,#0
        bne kw_end
        cmp r6,#1
        bne kw_end
        ldr r0,[r4]
        add r5,r0
        ldr r0,[r7,#480]
        ldr r1,={KLOG_MAGIC:#x}
        cmp r0,r1
        bne kw_end
        add r0,r7,#496
        adr.w r1, klog_nonce
        movs r2,#4
    kw_cmp:
        ldr r3,[r0],#4
        ldr r6,[r1],#4
        cmp r3,r6
        bne kw_end
        subs r2,#1
        bne kw_cmp
        ldr r2,[r7,#484]
        adr.w r3, klog_state
        ldr r0,[r3]
        ldr r1,[r3,#4]
        add r1,r2
        cmp r2,r0
        beq kw_new
        adds r6,r2,#1
        cmp r6,r0
        bne kw_bad
        cmp r1,r5
        bne kw_bad
        b kw_end
    kw_new:
        cbnz r2, kw_check
        str r5,[r3,#4]
        b kw_next
    kw_check:
        cmp r1,r5
        bne kw_bad
    kw_next:
        adds r0,#1
        str r0,[r3]
        b kw_end
    kw_bad:
        movs r0,#1
        str r0,[r3,#8]
    kw_end:
        mov r0,r8
        pop {{r4-r8,pc}}

    @ r0 = file record (path, dst, size, crc, stage).''')
rep('''        .word read_watch+1
''','''        .word klog_watch+1
''')
rep('''    captured:
        .word 0,0,0
''','''    captured:
        .word 0,0,0
    klog_state:
        .word 0,0,0
    klog_nonce:
        .word ''' + "' + ','.join(f'{v:#x}' for v in KLOG_NONCE) + '''" + '''
    klog_buf:
        .space 128
''')
rep('''+ fl.string('drive_name', 'A:') + paths + ''','''+ fl.string('drive_name', 'A:') + fl.string('klog_name', KLOG_NAME) + paths + ''')
rep("""    card = {'SAPP.BIN': stub, 'LNXSTG.BIN': stage, 'BOOTLOG.BIN': SEED,""","""    card = {'SAPP.BIN': stub, 'LNXSTG.BIN': stage, 'BOOTLOG.BIN': SEED, 'KERNLOG.BIN': kernlog_seed(),""")
p.write_text(t,encoding='utf-8')
