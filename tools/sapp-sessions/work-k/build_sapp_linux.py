"""SAPP linux-r3: load zImage + DTB + initramfs from the card and enter Linux on CPU0.

Builds on the camera-proven SAPP pieces in mv10/apps/fwpatch:
  * bootstrap SAPP.BIN (< 512 bytes): loader card re-init, mount, stage-two read in 128-byte
    requests (filelog-r3, resume-r1..r12 on camera); here it reads A:\\LNXSTG.BIN;
  * BOOTLOG.BIN single-sector PIO journal (filelog-r3 on camera);
  * light deinit before the jump: TLBIALL, 0x6ec, 0x5bc(1) (GIC off), 0x854 - the order resume-r8..r12
    ran on camera, with log writes after 0x854 through the temporary [0x28000000]=7 gate.

Unlike resume-rN the loader's own DDR set-up is kept (no 0xa838, no 0x10020394, no window writes):
resume-r4 jumped with it, resume-r5 measured that it serves exactly 0xA0000000-0xDFFFFFFF, so Linux
gets that 1 GiB window (DT memory node) and nothing else. Core 1 stays in the loader's ROM park loop.

Files are read with the ROM FAT API in 128-byte requests (never a full-sector direct transfer), straight
into DDR, then checked with CRC32 against values compiled into this stage. Entry: ARM state, SVC,
A/I/F masked, MMU and D-cache off, r0=0, r1=~0, r2=DTB, pc=zImage (Documentation/arm/booting.rst).

LED (LED-off pulses, as in all SAPP kits): 1 runs | 2 card init | 3 mounted | 4 LNXSTG ok |
5 BOOTLOG located | flicker = reading files (toggles every 64 KiB) | steady on = jump done, the kernel
takes over (its own marks: 1 decompressor, 2 kernel entry, 3 cmdline, 4 setup_arch, 5 IRQ, 6 timer,
7 exec /init, then /init: 8 pulses and LED off). Repeating group N = loader error N:
1 card init, 2 mount, 3 LNXSTG, 4 BOOTLOG open/read, 5 sector unseen, 6 PIO read != file,
7 PIO write, 9 file open, 10 read error/short, 11 file too long, 12 CRC32, 13 DDR window check.

linux-r2 (after linux-r1 on camera, 2026-11-21: loader reached 0x92, the kernel never wrote the card):
when KERNLOG.BIN is usable the loader installs the early boot-mark service (z50_service.py) at
0xA0002000, its mailbox at 0xA0001000, sets VBAR to it, writes the first record itself (id 0x0F) and
BOOTLOG 0x93. The kernel calls the service from the decompressor's first instruction on, so the card
shows how far it got even before Linux has a console; exceptions until the kernel's own vectors are
recorded as well.

linux-r3 (after linux-r2 on camera, 2026-11-21: marks up to 0x32, then nothing; all marks at the same
counter value): ROM 0x6b4 restarts the system counter that 0x6ec stopped (CNTCR at [0x7f000004]),
right after the 0x92 entry; the service cleans its mailbox cache lines after every record.
"""
import argparse
import hashlib
import json
import struct
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
FWPATCH = HERE.parents[1] / 'mv10' / 'apps' / 'fwpatch'
sys.path.insert(0, str(FWPATCH))
import build_sapp_filelog as fl  # noqa: E402
from sapp_pio_log import PIO_ASM  # noqa: E402
import z50_service as svc  # noqa: E402

STAGE_NAME = 'A:\\LNXSTG.BIN'
WINDOW = (0xA0000000, 0xE0000000)          # resume-r5 DDR scan under the loader's own set-up
FILES = (('zImage', 'A:\\ZIMAGE'), ('dtb', 'A:\\Z50.DTB'), ('initramfs', 'A:\\INITRD.GZ'))
STAGE_BASE = {'zImage': 0x80, 'dtb': 0x84, 'initramfs': 0x88}
ERR_OPEN, ERR_READ, ERR_LONG, ERR_CRC, ERR_DDR = 9, 10, 11, 12, 13
# Kernel card log (kernel/src/arch/arm/mach-milbeaut/z50-stages.c): KERNLOG.BIN, KLOG_SECTORS sectors,
# each with a trailer at +480: magic, index, sequence, 0, nonce. The loader proves the file is
# contiguous on the card (every sector's absolute LBA seen by the ROM read = first + index) and
# writes "z50log=<arg0>,<step>,<count>" into the DTB placeholder; otherwise Linux boots without it.
KLOG_NAME = 'A:\\KERNLOG.BIN'
KLOG_SECTORS = 512
KLOG_MAGIC = 0x474f4c4b
KLOG_NONCE = (0x5a3c9e21, 0x0b7d4f66, 0xd2e81a93, 0x6c45b0f7)
PLACEHOLDER = b'z50log=00000000,000,000'
LED_REG = 0x04282020
SEED = (struct.pack('<I', 0x31474c53) + bytes(492) +
        struct.pack('<4I', 0xc7461e9a, 0x40d258b3, 0xb9a17562, 0x8ec034df))
call = fl.call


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


def file_table(images):
    """images: name -> (address, bytes). Checks the layout this stage can promise."""
    spans = []
    for name, _ in FILES:
        addr, data = images[name]
        if addr % 8 or not WINDOW[0] <= addr < addr + len(data) <= WINDOW[1] or not data:
            raise ValueError(f'{name}: outside the loader DDR window')
        for other, lo, hi in spans:
            if addr < hi and lo < addr + len(data):
                raise ValueError(f'{name} overlaps {other}')
        spans.append((name, addr, addr + len(data)))
    for name, lo, hi in spans:
        if lo < svc.SERVICE + 0x1000 and svc.MAILBOX < hi:
            raise ValueError(f'{name} overlaps the boot-mark service')
    z = images['zImage'][1]
    if z[36:40] != bytes.fromhex('18286f01'):
        raise ValueError('not an ARM zImage')
    d = images['dtb'][1]
    if d[:4] != bytes.fromhex('d00dfeed') or struct.unpack_from('>I', d, 4)[0] != len(d):
        raise ValueError('not a flattened device tree')
    return spans


def stage2_asm(images, timing=fl.LED_TIMING):
    SVC = svc.build_service()
    SVC += bytes(-len(SVC) % 4)
    SVC_WORDS = '.word ' + ','.join(f'{w:#x}' for w in struct.unpack(f'<{len(SVC) // 4}I', SVC))
    rows = []
    for i, (name, path) in enumerate(FILES):
        addr, data = images[name]
        rows.append(f'.word path{i}, {addr:#x}, {len(data)}, {zlib.crc32(data):#x}, {STAGE_BASE[name]:#x}')
    paths = ''.join(fl.string(f'path{i}', p) for i, (_, p) in enumerate(FILES))
    dtb, zimage = images['dtb'][0], images['zImage'][0]
    hole = dtb + placeholder_offset(images['dtb'][1])
    return f'''
        bl locate_log
        cmp r0,#0
        bne fail_code
        movs r0,#5
        bl led_group
        adr.w r7, report
        mrc p15,0,r0,c1,c0,0
        str r0,[r7,#8]
        mrc p15,0,r0,c14,c0,0
        str r0,[r7,#12]
        mrs r0,cpsr
        str r0,[r7,#16]
        mrc p15,4,r0,c15,c0,0
        str r0,[r7,#20]
        movs r1,#0x20
        bl checkpoint

        @ the two ends of the window answer with distinct values (resume-r5 scanned 32 points)
        ldr r4,={WINDOW[0] + 0x100:#x}
        ldr r5,={WINDOW[1] - 0x100:#x}
        ldr r0,=0x5a5aa5a5
        eors r0,r4
        mvns r1,r0
        str r0,[r4]
        str r1,[r5]
        dsb sy
        ldr r2,[r4]
        ldr r3,[r5]
        cmp r2,r0
        it eq
        cmpeq r3,r1
        beq ddr_ok
        str r2,[r7,#48]
        str r3,[r7,#52]
        movs r1,#0xee
        bl checkpoint
        movs r0,#{ERR_DDR}
        b fail_code
    ddr_ok:
        movs r1,#0x21
        bl checkpoint

        adr.w r10, files
        movs r11,#{len(FILES)}
    next_file:
        mov r0,r10
        bl load_file
        cmp r0,#0
        bne load_failed
        add r10,#20
        subs r11,#1
        bne next_file
        bl klog_locate
        adr.w r1, klog_args
        str r0,[r1,#8]
        movs r1,#0x8c
        add r1,r0
        bl checkpoint
        movs r1,#0x90
        bl checkpoint

        @ hand-over: the resume-r8..r12 light deinit, card stays powered for Linux
        cpsid if
        movs r0,#0
        mcr p15,0,r0,c8,c7,0
        dsb sy
        isb sy
        {call(0x6ec)}
        movs r0,#1
        {call(0x5bc)}
        cpsid if
        movs r1,#0x91
        bl checkpoint_soft
        {call(0x854)}
        movs r1,#0x92
        bl checkpoint_soft
        @ 0x6ec stopped and zeroed the system counter (CNTCR at [0x7f000004]); Linux needs it running
        {call(0x6b4)}
        bl service_install
        movw r2,#{LED_REG & 0xffff:#x}
        movt r2,#{LED_REG >> 16:#x}
        movw r3,#0x200
        movt r3,#0x200
        str r3,[r2]
        dsb sy
        mrc p15,0,r0,c1,c0,0
        bic r0,r0,#5
        bic r0,r0,#0x2000
        mcr p15,0,r0,c1,c0,0
        isb sy
        movs r0,#0
        mcr p15,0,r0,c7,c5,0
        mcr p15,0,r0,c7,c5,6
        dsb sy
        isb sy
        movs r0,#0
        mov.w r1,#-1
        ldr r2,={dtb:#x}
        ldr r3,={zimage:#x}
        bx r3

    @ linux-r2: early boot-mark service for the kernel (z50_service.py); only with a usable KERNLOG.BIN
    service_install:
        push {{r4-r6,lr}}
        adr.w r1, klog_args
        ldr r0,[r1,#8]
        cmp r0,#0
        bne si_done
        adr.w r2, svc_blob
        ldr r3,={svc.SERVICE:#x}
        movw r4,#{len(SVC) // 4}
    si_copy:
        ldr r0,[r2],#4
        str r0,[r3],#4
        subs r4,#1
        bne si_copy
        ldr r3,={svc.MAILBOX:#x}
        movs r0,#0
        movw r4,#0x200
    si_zero:
        str r0,[r3],#4
        subs r4,#1
        bne si_zero
        ldr r3,={svc.MAILBOX:#x}
        ldr r0,[r1]
        str r0,[r3,#{svc.MB_ARG0}]
        ldr r2,[r1,#4]
        str r2,[r3,#{svc.MB_STEP}]
        movw r4,#{KLOG_SECTORS}
        str r4,[r3,#{svc.MB_COUNT}]
        subs r4,#1
        mla r0,r2,r4,r0
        str r0,[r3,#{svc.MB_ARG}]
        ldr r0,={svc.ASM_ENTRY:#x}
        str r0,[r3,#{svc.MB_ENTRY}]
        mrrc p15,0,r0,r2,c14
        lsrs r0,r0,#4
        orr r0,r0,#1
        str r0,[r3,#{svc.MB_BOOT}]
        add r5,r3,#0x200
        ldr r2,={svc.RECORD_MAGIC:#x}
        str r2,[r5]
        str r0,[r5,#12]
        add r6,r5,#480
        ldr r2,={KLOG_MAGIC:#x}
        str r2,[r6]
        movw r2,#{KLOG_SECTORS - 1}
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
        ldr r2,={svc.MAGIC:#x}
        str r2,[r3]
        dsb sy
        ldr r0,={svc.SERVICE:#x}
        mcr p15,0,r0,c12,c0,0
        isb sy
        movs r0,#0x0f
        ldr r1,={images['zImage'][0]:#x}
        ldr r3,={svc.C_ENTRY:#x}
        blx r3
        movs r1,#0x93
        bl checkpoint_soft
    si_done:
        pop {{r4-r6,pc}}

    load_failed:
        mov r4,r0
        movs r1,#0xee
        bl checkpoint
        mov r0,r4
        b fail_code

    @ KERNLOG.BIN: read it all (128-byte requests into klog_buf) while klog_watch checks every sector;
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
        adr.w r3, klog_args
        str r0,[r3]
        str r6,[r3,#4]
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

    @ r0 = file record (path, dst, size, crc, stage). Returns 0 or the LED error code.
    @ Report: [40] stage of this file, [44] bytes read, [48] CRC32 computed, [52] ROM result / detail.
    load_file:
        push {{r4-r11,lr}}
        mov r4,r0
        ldr r1,[r4,#16]
        str r1,[r7,#40]
        movs r0,#0
        str r0,[r7,#44]
        str r0,[r7,#48]
        str r0,[r7,#52]
        bl checkpoint
        ldr r0,[r4]
        movs r1,#0
        movs r2,#0x20
        {call(0xd2f5)}
        str r0,[r7,#52]
        cmp r0,#0
        blt lf_open_bad
        mov r8,r0
        ldr r5,[r4,#4]
        ldr r6,[r4,#8]
        sub sp,#8
    lf_read:
        mov r0,r8
        mov r1,r5
        movs r2,#128
        cmp r6,#128
        it lo
        movlo r2,r6
        mov r9,r2
        mov r3,sp
        movw r12,#0xd38f
        blx r12
        cmp r0,#0
        bne lf_read_bad
        ldr r0,[sp]
        cmp r0,r9
        bne lf_read_bad
        add r5,r0
        subs r6,r0
        lsls r0,r5,#16
        bne lf_no_toggle
        movw r2,#{LED_REG & 0xffff:#x}
        movt r2,#{LED_REG >> 16:#x}
        ubfx r3,r5,#16,#1
        lsls r3,r3,#9
        orr r3,r3,#0x2000000
        str r3,[r2]
    lf_no_toggle:
        cmp r6,#0
        bne lf_read
        @ the file must end here: one more byte reads as zero bytes
        mov r0,r8
        add r1,sp,#4
        movs r2,#1
        mov r3,sp
        movw r12,#0xd38f
        blx r12
        str r0,[r7,#52]
        ldr r1,[sp]
        cmp r0,#0
        it eq
        cmpeq r1,#0
        bne lf_long
        add sp,#8
        mov r0,r8
        {call(0xd4e1)}
        ldr r1,[r4,#8]
        str r1,[r7,#44]
        ldr r1,[r4,#16]
        adds r1,#1
        bl checkpoint
        ldr r0,[r4,#4]
        ldr r1,[r4,#8]
        bl crc32
        str r0,[r7,#48]
        ldr r1,[r4,#12]
        cmp r0,r1
        bne lf_crc_bad
        ldr r1,[r4,#16]
        adds r1,#2
        bl checkpoint
        movs r0,#0
        pop {{r4-r11,pc}}
    lf_open_bad:
        movs r0,#{ERR_OPEN}
        pop {{r4-r11,pc}}
    lf_read_bad:
        str r0,[r7,#52]
        ldr r1,[r4,#8]
        subs r1,r1,r6
        str r1,[r7,#44]
        add sp,#8
        mov r0,r8
        {call(0xd4e1)}
        movs r0,#{ERR_READ}
        pop {{r4-r11,pc}}
    lf_long:
        add sp,#8
        mov r0,r8
        {call(0xd4e1)}
        movs r0,#{ERR_LONG}
        pop {{r4-r11,pc}}
    lf_crc_bad:
        movs r0,#{ERR_CRC}
        pop {{r4-r11,pc}}

    @ r0 = data, r1 = bytes (> 0); returns the IEEE CRC32 (zlib.crc32)
    crc32:
        push {{r4-r6,lr}}
        mov r2,r0
        mov.w r0,#-1
        ldr r6,=0xedb88320
    crc_byte:
        ldrb r3,[r2],#1
        eors r0,r3
        movs r4,#8
    crc_bit:
        lsrs r0,r0,#1
        it cs
        eorcs r0,r6
        subs r4,#1
        bne crc_bit
        subs r1,#1
        bne crc_byte
        mvns r0,r0
        pop {{r4-r6,pc}}

    @ r1 = stage; [56] = generic counter (low word) at the write; failure -> LED code 7
    checkpoint:
        push {{r4,lr}}
        str r1,[r7,#4]
        mrrc p15,0,r0,r1,c14
        str r0,[r7,#56]
        mov r0,r7
        movs r2,#15
        movs r3,#0
    report_sum:
        ldr r1,[r0],#4
        add r3,r1
        subs r2,#1
        bne report_sum
        rsbs r3,r3,#0
        str r3,[r7,#60]
        mov r0,r7
        bl pio_write
        cmp r0,#0
        bne write_failed
        pop {{r4,pc}}
    write_failed:
        movs r0,#7
        b fail_code
''' + fl.CHECKPOINT_SOFT + fl.led_asm(timing) + PIO_ASM + f'''
        .align 2
        .ltorg
    files:
        {chr(10).join(rows)}
    report:
        .word 0x31474c53
        .space 492
    nonce:
        .word 0xc7461e9a,0x40d258b3,0xb9a17562,0x8ec034df
    captured:
        .word 0,0,0
    klog_state:
        .word 0,0,0
    klog_nonce:
        .word 0x5a3c9e21,0xb7d4f66,0xd2e81a93,0x6c45b0f7
    klog_args:
        .word 0,0,1
    klog_buf:
        .space 128
        .align 2
    svc_blob:
        {SVC_WORDS}
    callbacks:
        .word 0x9b14
        .word klog_watch+1
        .word 0x9b8c
''' + fl.string('bin_name', 'A:\\BOOTLOG.BIN') + fl.string('drive_name', 'A:') + fl.string('klog_name', KLOG_NAME) + paths + '''
        .word 0x534d5953, locate_log, led_pulses, fail_code, report, captured
'''


def build_stage2(images, timing=fl.LED_TIMING):
    file_table(images)
    stage = fl.assemble(stage2_asm(images, timing), fl.STAGE2)
    stage += bytes(-len(stage) % 4)
    assert len(stage) < 0x8000, hex(len(stage))
    return stage


def build_bootstrap(stage, timing=fl.LED_TIMING):
    """The camera-proven bootstrap, reading LNXSTG.BIN instead of DIAGSTG.BIN."""
    original = fl.string

    def renamed(label, text):
        return original(label, STAGE_NAME if label == 'stage_name' else text)
    fl.string = renamed
    try:
        return fl.build_bootstrap(stage, timing, progress=True)
    finally:
        fl.string = original


def load_bundle(bundle):
    """Release bundle from release.py (profile sapp1)."""
    manifest = json.loads((bundle / 'manifest.json').read_text(encoding='utf-8'))
    if manifest['target'] != 'nikon-z50' or manifest['profile'] not in ('sapp1', 'sapp2'):
        raise ValueError('expected a nikon-z50 sapp1/sapp2 release')
    regions = {name: (lo, hi) for name, lo, hi in manifest['regions_end_exclusive']}
    names = {'zImage': 'zImage', 'dtb': 'board.dtb', 'initramfs': 'initramfs.cpio.gz'}
    images = {}
    for key, filename in names.items():
        data = (bundle / filename).read_bytes()
        meta = manifest['files'][filename]
        if meta != {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}:
            raise ValueError(f'manifest mismatch for {filename}')
        lo, hi = regions[key]
        if hi - lo != len(data):
            raise ValueError(f'{filename}: region size differs from the file')
        images[key] = (lo, data)
    lo, hi = regions['kernel']
    if lo != (images['zImage'][0] & 0xf8000000) + 0x8000:
        raise ValueError('kernel region is not where AUTO_ZRELADDR decompresses')
    return images, manifest


def write_kit(bundle, out):
    images, manifest = load_bundle(bundle)
    stage = build_stage2(images)
    stub = build_bootstrap(stage)
    out.mkdir(parents=True, exist_ok=False)
    card = {'SAPP.BIN': stub, 'LNXSTG.BIN': stage, 'BOOTLOG.BIN': SEED, 'KERNLOG.BIN': kernlog_seed(),
            'ZIMAGE': images['zImage'][1], 'Z50.DTB': images['dtb'][1], 'INITRD.GZ': images['initramfs'][1]}
    for name, data in card.items():
        (out / name).write_bytes(data)
    (out / 'manifest.json').write_text(json.dumps({
        'kit': 'linux-r4' if manifest['profile'] == 'sapp2' else 'linux-r3', 'hardware_validation': 'pending', 'release_manifest': manifest,
        'addresses': {k: f'{v[0]:#010x}' for k, v in images.items()},
        'card_root': {n: {'bytes': len(d), 'sha256': hashlib.sha256(d).hexdigest()} for n, d in card.items()}},
        indent=2) + '\n', encoding='utf-8')
    return card


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('bundle', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    for name, data in write_kit(a.bundle, a.output).items():
        print(f'{name:12} {len(data):9} {hashlib.sha256(data).hexdigest()}')
