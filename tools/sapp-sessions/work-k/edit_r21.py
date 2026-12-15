"""linux-r21 (camera run 20): the DWC3 RAM window 0x2aa10000 is dead under SAPP (reads 0, a write does
not stick) while on stock it holds live SRAM data -> the USB controller RAM is powered down / unclocked
on the SAPP path; that is why GEVNTADR / DEPCMDPAR (RAM-backed) never hold a value. 0x2aa21000/22000/
30000, glue, PHY, 0x2b0x blocks equal stock, so the switch is elsewhere. r21 adds a page-head scan of
the system area 0x04200000-0x042fffff (first 0x40 bytes of each 4 KiB page, abort-safe, card-log line
before every page) from 135 s, to diff against the same scan on stock (S70L)."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')
NL = '\\n'


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
if 'z50_scan042' not in s:
    s = s.rstrip('\n') + '\n' + r'''
/* linux-r21: page-head scan of 0x04200000-0x042fffff for the stock/SAPP diff (USB RAM power) */
static int scan042 = 1;
module_param(scan042, int, 0644);

static int z50_scan042(void *unused)
{
	u32 pa, j, w[16];
	bool ok;

	msleep(135000);
	if (!scan042)
		return 0;
	pr_notice("z50: scan: start 0x04200000-0x042fffff (16 words per 4 KiB page)NL");
	for (pa = 0x04200000; pa < 0x04300000; pa += 0x1000) {
		void __iomem *p;
		u32 nz = 0;

		pr_notice("z50: scan: next %#xNL", pa);
		msleep(600);
		p = ioremap(pa, 0x40);
		if (!p)
			continue;
		for (j = 0; j < 16; j++) {
			w[j] = z50_probe_readl(p + 4 * j, &ok);
			if (!ok)
				break;
			nz |= w[j];
		}
		iounmap(p);
		if (j < 16)
			pr_notice("z50: scan: %#x abort at +%#xNL", pa, 4 * j);
		else if (nz)
			pr_notice("z50: scan: %#x: %x %x %x %x %x %x %x %x %x %x %x %x %x %x %x %xNL", pa,
				  w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7], w[8], w[9], w[10], w[11], w[12], w[13],
				  w[14], w[15]);
	}
	pr_notice("z50: scan: doneNL");
	return 0;
}

static int __init z50_scan042_start(void)
{
	if (z50_on_camera())
		kthread_run(z50_scan042, NULL, "z50scan");
	return 0;
}
late_initcall(z50_scan042_start);
'''.replace('NL"', NL + '"')
    put(st, s)
print('z50-stages.c ok')

bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r20' if", "'kit': 'linux-r21' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r20'", "'out' / 'linux-r21'").replace('(out/linux-r20)', '(out/linux-r21)'))
print('kit ok')
