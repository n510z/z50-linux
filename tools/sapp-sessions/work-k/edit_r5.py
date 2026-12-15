"""linux-r5 source edits: global (physical) counter for timekeeping + per-CPU counter diagnostics."""
from pathlib import Path
import re

L = Path(r'Z:\proshivka\линукс')
NL = chr(92) + 'n'


def sub(path, old, new):
    s = path.read_text(encoding='utf-8')
    if new in s:
        print('already', path.name)
        return
    assert s.count(old) == 1, (path, old)
    path.write_text(s.replace(old, new), encoding='utf-8', newline='\n')
    print('edited', path.name)


# 1. apply script: r5 edit of arm_arch_timer.c
ap = L / 'kernel' / 'apply_z50_stage_led.py'
R5 = '''

def r5(tree):
    """linux-r5 (camera run 4): core 1 has its own CNTVOFF (about 8513 s apart from core 0), so a virtual
    counter clocksource jumps when a task migrates. DT "nikon,z50-global-counter" makes the clocksource,
    sched_clock and delay loop read CNTPCT (one system counter for both cores); timer events stay per-CPU."""
    t = tree / "drivers/clocksource/arm_arch_timer.c"
    edit(t, "static enum vdso_clock_mode vdso_default = VDSO_CLOCKMODE_NONE;\\n#endif\\n",
         "static enum vdso_clock_mode vdso_default = VDSO_CLOCKMODE_NONE;\\n#endif\\n\\n"
         "static bool arch_timer_z50_cntpct __ro_after_init;\\n")
    edit(t, "\\t\\tif ((IS_ENABLED(CONFIG_ARM64) && !is_hyp_mode_available()) ||\\n",
         "\\t\\tif (arch_timer_z50_cntpct) {\\n\\t\\t\\trd = arch_counter_get_cntpct;\\n"
         "\\t\\t} else if ((IS_ENABLED(CONFIG_ARM64) && !is_hyp_mode_available()) ||\\n")
    edit(t, "\\t\\tarch_timer_read_counter = rd;\\n\\t\\tclocksource_counter.vdso_clock_mode = vdso_default;\\n",
         "\\t\\tarch_timer_read_counter = rd;\\n\\t\\tclocksource_counter.vdso_clock_mode = vdso_default;\\n"
         "\\t\\tif (arch_timer_z50_cntpct) {\\n\\t\\t\\tclocksource_counter.vdso_clock_mode = VDSO_CLOCKMODE_NONE;\\n"
         "\\t\\t\\tpr_notice(\\"z50: clocksource reads CNTPCT (counter shared by all cores)\\\\n\\");\\n\\t\\t}\\n")
    edit(t, '\\tarch_timer_c3stop = !of_property_read_bool(np, "always-on");\\n',
         '\\tarch_timer_c3stop = !of_property_read_bool(np, "always-on");\\n'
         '\\tarch_timer_z50_cntpct = of_property_read_bool(np, "nikon,z50-global-counter");\\n')
'''
s = ap.read_text(encoding='utf-8')
if 'def r5(tree)' not in s:
    s = s.replace('\n\ndef main(tree):', R5 + '\n\ndef main(tree):', 1)
    s = s.replace('    r2(tree)\n\n\nif __name__', '    r2(tree)\n    r5(tree)\n\n\nif __name__', 1)
    s = s.replace('    if sys.argv[2:] == ["--r2"]:', '    if sys.argv[2:] == ["--r5"]:\n        copy_src(Path(sys.argv[1]))\n'
                  '        r5(Path(sys.argv[1]))\n    elif sys.argv[2:] == ["--r2"]:', 1)
    s = s.replace('python3 apply_z50_stage_led.py LINUX_TREE --r2', 'python3 apply_z50_stage_led.py LINUX_TREE --r5     (tree has r1-r4: copy src, r5 edits)\n'
                  'python3 apply_z50_stage_led.py LINUX_TREE --r2', 1)
    ap.write_text(s, encoding='utf-8', newline='\n')
    print('edited apply')

# 2. z50-stages.c: counters per CPU, early report before SMP, secondary report
st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
old_report = st.read_text(encoding='utf-8')
a = old_report.index('/* what the CPU allows: VFP')
new_tail = '''/* what the CPU allows: VFP needs CPACR cp10/cp11, which Non-secure code only gets via NSACR */
static void z50_cpu_regs(const char *when)
{
	u32 nsacr, cpacr, pfr1, actlr, mpidr, cntkctl;
	u64 vct, pct;

	asm volatile("mrc p15, 0, %0, c1, c1, 2" : "=r" (nsacr));
	asm volatile("mrc p15, 0, %0, c1, c0, 2" : "=r" (cpacr));
	asm volatile("mrc p15, 0, %0, c0, c1, 1" : "=r" (pfr1));
	asm volatile("mrc p15, 0, %0, c1, c0, 1" : "=r" (actlr));
	asm volatile("mrc p15, 0, %0, c0, c0, 5" : "=r" (mpidr));
	asm volatile("mrc p15, 0, %0, c14, c1, 0" : "=r" (cntkctl));
	isb();
	asm volatile("mrrc p15, 1, %Q0, %R0, c14" : "=r" (vct));
	asm volatile("mrrc p15, 0, %Q0, %R0, c14" : "=r" (pct));
	pr_notice("z50: cpu regs (%s) NSACR=%#x CPACR=%#x ID_PFR1=%#x ACTLR=%#x MPIDR=%#x CNTKCTL=%#x"
		  " CNTVCT=%#llx CNTPCT=%#llx virt-phys=%lld s online=%u\\n",
		  when, nsacr, cpacr, pfr1, actlr, mpidr, cntkctl, vct, pct,
		  (long long)div_s64((s64)(vct - pct), 48000000), num_online_cpus());
}

static void z50_secondary_init(unsigned int cpu)
{
	if (z50_on_camera())
		z50_cpu_regs("secondary");
}

static int __init z50_cpu_report_early(void)
{
	if (z50_on_camera())
		z50_cpu_regs("boot cpu, before smp");
	return 0;
}
early_initcall(z50_cpu_report_early);

static int __init z50_cpu_report(void)
{
	if (z50_on_camera())
		z50_cpu_regs("late");
	return 0;
}
late_initcall(z50_cpu_report);
'''
s = old_report[:a] + new_tail
if '#include <linux/math64.h>' not in s:
    s = s.replace('#include <linux/smp.h>\n', '#include <linux/smp.h>\n#include <linux/math64.h>\n', 1)
s = s.replace('\t.smp_boot_secondary\t= z50_boot_secondary,\n', '\t.smp_boot_secondary\t= z50_boot_secondary,\n\t.smp_secondary_init\t= z50_secondary_init,\n', 1)
# z50_secondary_init must be declared before the ops table
if 'static void z50_secondary_init(unsigned int cpu);' not in s:
    s = s.replace('static const struct smp_operations z50_smp_ops __initconst = {',
                  'static void z50_secondary_init(unsigned int cpu);\n\nstatic const struct smp_operations z50_smp_ops __initconst = {', 1)
st.write_text(s, encoding='utf-8', newline='\n')
print('edited z50-stages.c')

# 3. release.py: DT property for sapp2
rp = L / 'release.py'
sub(rp, '        dts = dts.replace("0x108","0x308")\n    elif cpus==2:',
    '        dts = dts.replace("0x108","0x308")\n'
    '        dts = dts.replace("clock-frequency = <48000000>;", "clock-frequency = <48000000>; nikon,z50-global-counter;", 1)\n'
    '    elif cpus==2:')

# 4. kit name
bp = L / 'sapp/build_sapp_linux.py'
sub(bp, "'kit': 'linux-r4' if manifest['profile'] == 'sapp2'", "'kit': 'linux-r5' if manifest['profile'] == 'sapp2'")
tp = L / 'sapp/test_sapp_linux.py'
t = tp.read_text(encoding='utf-8').replace("'out' / 'linux-r4'", "'out' / 'linux-r5'").replace('(out/linux-r4)', '(out/linux-r5)')
tp.write_text(t, encoding='utf-8', newline='\n')
print('done')
