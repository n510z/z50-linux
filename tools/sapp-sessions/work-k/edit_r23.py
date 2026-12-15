"""linux-r23 (camera run 22): setting the differing 0x042xxxxx registers to stock values one by one
did not bring the DWC3 RAM up (0x0426a000 bits are read-only status; 0x04287000 is the videopipe power
mailbox). All earlier compares saw only the first 0x40 bytes of each page; r23 dumps whole 4 KiB pages of
the USB / system control blocks at 100 s (abort-safe, nonzero 8-word lines only) for a full stock diff.
ramfix off (pure SAPP state)."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')
NL = chr(92) + 'n'


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


def sub(s, old, new):
    assert s.count(old) == 1, old[:90]
    return s.replace(old, new, 1)


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
if 'z50_pgdump' not in s:
    s = sub(s, 'static int ramfix = 1;', 'static int ramfix;')
    s = s.rstrip('\n') + '\n' + r'''
/* linux-r23: whole-page dump of USB / system control pages for the full stock diff */
static int pgdump = 1;
module_param(pgdump, int, 0644);

static int z50_pgdump(void *unused)
{
	static const u32 pg[] = { 0x2b000000, 0x2b100000, 0x2b200000, 0x2aa0c000, 0x2aa20000, 0x2aa21000,
				  0x2aa22000, 0x2aa23000, 0x2aa30000, 0x2aa31000, 0x2aa32000, 0x04200000, 0x04220000,
				  0x04230000, 0x04250000, 0x04251000, 0x04264000, 0x04266000, 0x04268000, 0x0426a000,
				  0x0426c000, 0x0426f000, 0x04280000 };
	u32 i, o, j, w[8];
	bool ok;

	msleep(100000);
	if (!pgdump)
		return 0;
	for (i = 0; i < ARRAY_SIZE(pg); i++) {
		void __iomem *p;

		pr_notice("z50: pg: next %#xNL", pg[i]);
		msleep(1500);
		p = ioremap(pg[i], 0x1000);
		if (!p)
			continue;
		for (o = 0; o < 0x1000; o += 0x20) {
			u32 nz = 0;

			for (j = 0; j < 8; j++) {
				w[j] = z50_probe_readl(p + o + 4 * j, &ok);
				if (!ok)
					break;
				nz |= w[j];
			}
			if (j < 8) {
				pr_notice("z50: pg: %#x abort at +%#xNL", pg[i], o + 4 * j);
				break;
			}
			if (nz)
				pr_notice("z50: pg: %08x: %x %x %x %x %x %x %x %xNL", pg[i] + o, w[0], w[1], w[2], w[3],
					  w[4], w[5], w[6], w[7]);
		}
		iounmap(p);
	}
	pr_notice("z50: pg: doneNL");
	return 0;
}

static int __init z50_pgdump_start(void)
{
	if (z50_on_camera())
		kthread_run(z50_pgdump, NULL, "z50pg");
	return 0;
}
late_initcall(z50_pgdump_start);
'''.replace('NL"', NL + '"')
    put(st, s)
print('z50-stages.c ok')

bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r22' if", "'kit': 'linux-r23' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r22'", "'out' / 'linux-r23'").replace('(out/linux-r22)', '(out/linux-r23)'))
print('kit ok')
