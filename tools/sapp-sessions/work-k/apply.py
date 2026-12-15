"""Apply the Z50 LED stage marks to a Linux 6.1.176 tree that already has kernel-stages.patch.

python3 apply_z50_stage_led.py LINUX_TREE   (copies kernel/src/* and edits six files)
The result is kept as z50-stage-led.patch (git diff) next to this script.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def edit(path, old, new, count=1):
    text = path.read_text()
    if text.count(old) < count:
        raise SystemExit(f"{path}: anchor not found: {old!r}")
    path.write_text(text.replace(old, new, count))


def main(tree):
    for src in (HERE / "src").rglob("*"):
        if src.is_file():
            dst = tree / src.relative_to(HERE / "src")
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
    m = tree / "arch/arm/mach-milbeaut"
    edit(m / "Kconfig", "\nendif\n", """
config Z50_STAGE_LED
	bool "Nikon Z50 bring-up: boot stage marks on the card LED"
	depends on ARCH_MILBEAUT_M10V
	help
	  Pulse the Z50 card LED at early boot stages and blink it on panic.
	  Physical marks run only on a CPU whose CBAR is 0x04300000; the
	  C marks need z50led=<phys> on the command line.

endif
""")
    edit(m / "Makefile", "obj-$(CONFIG_SMP) += platsmp.o\n",
         "obj-$(CONFIG_SMP) += platsmp.o\nobj-$(CONFIG_Z50_STAGE_LED) += z50-stages.o\n")
    c = tree / "arch/arm/boot/compressed/head.S"
    edit(c, "#include <asm/assembler.h>\n", "#include <asm/assembler.h>\n#include <asm/z50-stage.h>\n")
    edit(c, "\t\tmsr\tspsr_cxsf, r9\t\t@ Save the CPU boot mode in\n\t\t\t\t\t\t@ SPSR\n#endif\n",
         "\t\tmsr\tspsr_cxsf, r9\t\t@ Save the CPU boot mode in\n\t\t\t\t\t\t@ SPSR\n#endif\n"
         "\t\tz50_mark_phys 1, r0, r1, r2, r3\t@ r7/r8/r9 hold the boot arguments\n")
    h = tree / "arch/arm/kernel/head.S"
    edit(h, "#include <asm/assembler.h>\n", "#include <asm/assembler.h>\n#include <asm/z50-stage.h>\n")
    text = h.read_text()
    at = text.index("ENTRY(stext)")
    anchor = "\tsafe_svcmode_maskall r9\n"
    pos = text.index(anchor, at) + len(anchor)
    h.write_text(text[:pos] + "\tz50_mark_phys 2, r3, r4, r5, r6\t@ r0-r2 are the boot arguments\n" + text[pos:])
    edit(tree / "arch/arm/include/asm/fixmap.h", "\tFIX_EARLYCON_MEM_BASE,\n",
         "\tFIX_EARLYCON_MEM_BASE,\n#ifdef CONFIG_Z50_STAGE_LED\n\tFIX_Z50_SD,\n\tFIX_Z50_GATE,\n#endif\n")
    i = tree / "init/main.c"
    edit(i, "#include <linux/init.h>\n", "#include <linux/init.h>\n#include <linux/z50-stage.h>\n")
    edit(i, '\tpr_notice("stage=kernel.arch-ready\\n");\n',
         '\tpr_notice("stage=kernel.arch-ready\\n");\n\tz50_boot_stage(4);\n')
    edit(i, '\tpr_notice("stage=kernel.irq-init-returned\\n");\n',
         '\tpr_notice("stage=kernel.irq-init-returned\\n");\n\tz50_boot_stage(5);\n')
    edit(i, '\tpr_notice("stage=kernel.time-init-returned\\n");\n',
         '\tpr_notice("stage=kernel.time-init-returned\\n");\n\tz50_boot_stage(6);\n')
    edit(i, "\tif (ramdisk_execute_command) {\n\t\tret = run_init_process(ramdisk_execute_command);\n",
         "\tif (ramdisk_execute_command) {\n\t\tpr_notice(\"stage=kernel.exec-init\\n\");\n"
         "\t\tz50_boot_stage(7);\n\t\tret = run_init_process(ramdisk_execute_command);\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
