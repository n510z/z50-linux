p = r'Z:\proshivka\линукс\kernel\apply_z50_stage_led.py'
s = open(p, encoding='utf-8').read()


def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)


sub('''python3 apply_z50_stage_led.py LINUX_TREE   (copies kernel/src/* and edits six files)
The result is kept as z50-stage-led.patch (git diff) next to this script.
"""''', '''python3 apply_z50_stage_led.py LINUX_TREE          (copies kernel/src/* and applies r1 + r2 edits)
python3 apply_z50_stage_led.py LINUX_TREE --r2     (tree already has the r1 edits: copy src, r2 edits)
The result is kept as z50-stage-led.patch (git diff) next to this script.

r2 (linux-r2): card marks through the SAPP loader's boot-mark service (asm/z50-stage.h
z50_card_mark, sapp/z50_service.py) in the decompressor and head.S, 1:1 sections for the
service in __create_page_tables, C marks and the early card console in start_kernel/setup_arch.
"""''')
sub('''def main(tree):
    for src in (HERE / "src").rglob("*"):''', '''def copy_src(tree):
    for src in (HERE / "src").rglob("*"):''')
sub('''            shutil.copyfile(src, dst)
    m = tree / "arch/arm/mach-milbeaut"''', '''            shutil.copyfile(src, dst)


IDENTITY = """#ifdef CONFIG_Z50_STAGE_LED
	/*
	 * Z50 (linux-r2): 1:1 sections for the SAPP boot-mark service until paging_init:
	 * DDR 0xA00 (mailbox + service, kernel memory flags), LED 0x042, gate 0x280, SD host 0x2a1.
	 */
	mrc	p15, 4, r0, c15, c0, 0		@ CBAR
	movw	r3, #0
	movt	r3, #0x0430
	cmp	r0, r3
	bne	9f
	ldr	r7, [r10, #PROCINFO_MM_MMUFLAGS]
	movw	r6, #0
	movt	r6, #0xa000
	orr	r6, r6, r7
	movw	r3, #(0xa00 << PMD_ENTRY_ORDER)
	str	r6, [r4, r3]
	ldr	r7, [r10, #PROCINFO_IO_MMUFLAGS]
	orr	r7, r7, #PMD_SECT_XN
	movw	r6, #0
	movt	r6, #0x0420
	orr	r6, r6, r7
	movw	r3, #(0x042 << PMD_ENTRY_ORDER)
	str	r6, [r4, r3]
	movw	r6, #0
	movt	r6, #0x2800
	orr	r6, r6, r7
	movw	r3, #(0x280 << PMD_ENTRY_ORDER)
	str	r6, [r4, r3]
	movw	r6, #0
	movt	r6, #0x2a10
	orr	r6, r6, r7
	movw	r3, #(0x2a1 << PMD_ENTRY_ORDER)
	str	r6, [r4, r3]
9:
#endif
"""


def r2(tree):
    c = tree / "arch/arm/boot/compressed/head.S"
    edit(c, "\\t\\tz50_mark_phys 1, r0, r1, r2, r3", "\\t\\tz50_card_mark 0x11\\n\\t\\tz50_mark_phys 1, r0, r1, r2, r3")
    edit(c, "\\t\\tmov\\tr0, r4\\n\\t\\tmov\\tr1, sp\\t\\t\\t@ malloc space above stack\\n",
         "\\t\\tz50_card_mark 0x12\\n\\t\\tmov\\tr0, r4\\n\\t\\tmov\\tr1, sp\\t\\t\\t@ malloc space above stack\\n")
    edit(c, "\\t\\tbl\\tdecompress_kernel\\n", "\\t\\tbl\\tdecompress_kernel\\n\\t\\tz50_card_mark 0x13\\n")
    edit(c, "__enter_kernel:\\n", "__enter_kernel:\\n\\t\\tz50_card_mark 0x14\\n")
    h = tree / "arch/arm/kernel/head.S"
    edit(h, "\\tz50_mark_phys 2, r3, r4, r5, r6", "\\tz50_card_mark 0x21\\n\\tz50_mark_phys 2, r3, r4, r5, r6")
    text = h.read_text()
    at = text.index("ENTRY(stext)")
    anchor = "\\tbeq\\t__error_p"
    pos = text.index("\\n", text.index(anchor, at)) + 1
    text = text[:pos] + "\\tz50_card_mark 0x22\\n" + text[pos:]
    text = text.replace("1:\\tb\\t__enable_mmu\\n", "1:\\tz50_card_mark 0x23\\n\\tb\\t__enable_mmu\\n", 1)
    end = text.index("ENDPROC(__create_page_tables)")
    lpae = text.rindex("#ifdef CONFIG_ARM_LPAE\\n\\tsub\\tr4, r4, #0x1000", 0, end)
    text = text[:lpae] + IDENTITY + text[lpae:]
    h.write_text(text)
    edit(tree / "arch/arm/kernel/head-common.S", "__mmap_switched:\\n", "__mmap_switched:\\n\\tz50_card_mark 0x24\\n")
    st = tree / "arch/arm/kernel/setup.c"
    edit(st, "#include <asm/setup.h>\\n", "#include <asm/setup.h>\\n#include <linux/z50-stage.h>\\n")
    edit(st, "\\tif (__atags_pointer)\\n\\t\\tatags_vaddr = FDT_VIRT_BASE(__atags_pointer);\\n\\n\\tsetup_processor();\\n",
         "\\tz50_early_mark(0x32, 0);\\n\\tz50_early_console();\\n"
         "\\tif (__atags_pointer)\\n\\t\\tatags_vaddr = FDT_VIRT_BASE(__atags_pointer);\\n\\n\\tsetup_processor();\\n"
         "\\tz50_early_mark(0x33, read_cpuid_id());\\n")
    edit(st, "\\tmachine_desc = mdesc;\\n", "\\tz50_early_mark(0x34, __atags_pointer);\\n\\tmachine_desc = mdesc;\\n")
    edit(st, "\\tearly_ioremap_init();\\n", "\\tearly_ioremap_init();\\n\\tz50_early_mark(0x35, 0);\\n\\tz50_early_fixmap();\\n")
    i = tree / "init/main.c"
    edit(i, "\\tchar *after_dashes;\\n\\n\\tset_task_stack_end_magic(&init_task);\\n",
         "\\tchar *after_dashes;\\n\\n\\tz50_early_mark(0x31, 0);\\n\\tset_task_stack_end_magic(&init_task);\\n")


def main(tree):
    copy_src(tree)
    m = tree / "arch/arm/mach-milbeaut"''')
sub('''         "\\t\\tz50_boot_stage(7);\\n\\t\\tret = run_init_process(ramdisk_execute_command);\\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))''', '''         "\\t\\tz50_boot_stage(7);\\n\\t\\tret = run_init_process(ramdisk_execute_command);\\n")
    r2(tree)


if __name__ == "__main__":
    if sys.argv[2:] == ["--r2"]:
        copy_src(Path(sys.argv[1]))
        r2(Path(sys.argv[1]))
    else:
        main(Path(sys.argv[1]))''')
open(r'%USERPROFILE%\AppData\Local\Temp\claude\88b31bbebdeb2369\8f7ba43e-ccce-40ee-af40-24d125673a68\scratchpad\k\apply_z50_stage_led.py', 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
