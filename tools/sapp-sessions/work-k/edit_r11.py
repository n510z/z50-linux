"""linux-r11: before the USB attempt, dump (abort-safe) the blocks the S70L stock-firmware dump reads,
so the two can be diffed: USB control 0x2B10/0x2B00/0x2B20, system/GPIO 0x0425/0x0426/0x0428, SD."""
from pathlib import Path
L = Path(r'Z:\proshivka\линукс')
def put(p, s): p.write_text(s, encoding='utf-8', newline='\n')
st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
DUMP = r'''
/* linux-r11: abort-safe register dump for the diff against the S70L stock-firmware dump */
static void z50_dump_region(phys_addr_t pa, u32 len)
{
	void __iomem *p = ioremap(pa, len);
	char line[128];
	u32 off, i, v, zero_rows = 0;
	bool ok;

	if (!p) {
		pr_notice("z50: dump %#llx: ioremap failed\n", (unsigned long long)pa);
		return;
	}
	for (off = 0; off < len; off += 32) {
		int n = scnprintf(line, sizeof(line), "z50: dump %08llx:", (unsigned long long)(pa + off));
		bool any = false;

		for (i = 0; i < 32 && off + i < len; i += 4) {
			v = z50_probe_readl(p + off + i, &ok);
			if (!ok)
				n += scnprintf(line + n, sizeof(line) - n, " ABORT---");
			else
				n += scnprintf(line + n, sizeof(line) - n, " %08x", v);
			any |= !ok || v;
		}
		if (any) {
			pr_notice("%s\n", line);
		} else {
			zero_rows++;
		}
	}
	pr_notice("z50: dump %08llx +%#x done (%u all-zero rows skipped)\n", (unsigned long long)pa, len, zero_rows);
	iounmap(p);
	msleep(600);
}

static void z50_dump_sapp_state(void)
{
	static const u32 r[][2] = {
		{ 0x2b100000, 0x40 }, { 0x2b000000, 0x40 }, { 0x2b200000, 0x300 },
		{ 0x04281000, 0x1000 }, { 0x04282000, 0x100 }, { 0x28000000, 0x40 }, { 0x2a100200, 0x40 },
		{ 0x04250000, 0x1000 }, { 0x04264000, 0x1000 }, { 0x04266000, 0x100 }, { 0x0426c000, 0x1000 },
		{ 0x0426f000, 0x100 }, { 0x04280000, 0x100 }, { 0x04287000, 0x100 },
	};
	int i;

	for (i = 0; i < ARRAY_SIZE(r); i++) {
		pr_notice("z50: dump next %08x +%#x\n", r[i][0], r[i][1]);
		msleep(400);
		z50_dump_region(r[i][0], r[i][1]);
	}
}

'''
if 'z50_dump_sapp_state' not in s:
    anchor = 'static int z50_usb_bringup(void *data)\n'
    assert s.count(anchor) == 1
    s = s.replace(anchor, DUMP.lstrip('\n') + anchor, 1)
    old = '\tmsleep(35000);\n\tglue = z50_map(0x2aa20000);\n'
    assert s.count(old) == 1
    s = s.replace(old, '\tmsleep(35000);\n\tz50_dump_sapp_state();\n\tglue = z50_map(0x2aa20000);\n', 1)
    put(st, s)
print('z50-stages.c ok')
bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r10' if", "'kit': 'linux-r11' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r10'", "'out' / 'linux-r11'").replace('(out/linux-r10)', '(out/linux-r11)'))
print('kit ok')
