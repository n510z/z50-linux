"""linux-r20 (camera run 19 + stock S70L read): on stock the DWC3 DMA-address registers hold values
(GEVNTADR 0xc95c8c00, DEPCMDPAR 0xc95c7420...), under SAPP they read 0 for any write. The M10V SDK
(EXSTOP RAM_PD bit USB3: 'RAMCELL power-down') suggests the DWC3 internal RAM is powered down.
Stock page heads: 0x2aa10000-0x2aa1ffff look like live SRAM (random data, mirrored per 4 KiB),
0x2aa21000 = 1, 0x2aa22000 = 0x20002, 0x2aa30000 = 1.
r20: drops the r19 matrix (its GCTL soft reset broke the core), probes those pages abort-safe under
SAPP with a card-log line before each, and tests whether the 0x2aa10000 RAM window takes a write."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')
NL = '\\n'


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


def sub(s, old, new):
    assert s.count(old) == 1, old[:90]
    return s.replace(old, new, 1)


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
if 'z50_usb_map20' not in s:
    FN = r'''/* linux-r20: USB-area pages that hold values on stock (S70L read) - probe them under SAPP */
static void z50_usb_map20(void)
{
	static const u32 pg[] = { 0x2aa00000, 0x2aa10000, 0x2aa11000, 0x2aa21000, 0x2aa22000, 0x2aa23000,
				  0x2aa30000, 0x2aa32000 };
	u32 i, j, w[16];
	bool ok;

	for (i = 0; i < ARRAY_SIZE(pg); i++) {
		void __iomem *p;

		Z50_USB_STEP("r20 next: probe %#x (stock: 2aa10000 SRAM-like, 2aa21000 1, 2aa22000 0x20002, 2aa30000 1)", pg[i]);
		p = ioremap(pg[i], 0x1000);
		if (!p)
			continue;
		for (j = 0; j < 16; j++) {
			w[j] = z50_probe_readl(p + 4 * j, &ok);
			if (!ok)
				break;
		}
		if (j < 16)
			pr_notice("z50: usb: r20 %#x: abort at +%#x" NL, pg[i], 4 * j);
		else
			pr_notice("z50: usb: r20 %#x: %08x %08x %08x %08x %08x %08x %08x %08x %08x %08x %08x %08x %08x %08x %08x %08x" NL,
				  pg[i], w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7], w[8], w[9], w[10], w[11],
				  w[12], w[13], w[14], w[15]);
		if (pg[i] == 0x2aa10000 && j == 16) {
			u32 old = readl(p + 0x40), got;

			writel(0x5a5aa5a5, p + 0x40);
			got = readl(p + 0x40);
			writel(old, p + 0x40);
			pr_notice("z50: usb: r20 RAM window 0x2aa10040: was %#x, wrote 0x5a5aa5a5, reads %#x (%s)" NL,
				  old, got, got == 0x5a5aa5a5 ? "RAM alive" : "RAM dead");
		}
		iounmap(p);
	}
}

static int z50_usb_bringup(void *data)
{'''.replace('" NL', NL + '"')
    s = sub(s, 'static int z50_usb_bringup(void *data)\n{', FN)
    s = sub(s, '\tz50_usb_regtest(core);\n', '\tz50_usb_map20();\n')
    s = sub(s, 'static void z50_usb_regtest(void __iomem *core)', 'static void __maybe_unused z50_usb_regtest(void __iomem *core)')
    put(st, s)
print('z50-stages.c ok')

bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r19' if", "'kit': 'linux-r20' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r19'", "'out' / 'linux-r20'").replace('(out/linux-r19)', '(out/linux-r20)'))
print('kit ok')
