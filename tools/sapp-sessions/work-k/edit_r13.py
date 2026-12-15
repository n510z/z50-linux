"""linux-r13: r12 (USB) + LCD bring-up attempt.
Stock dump (S70L, 2026-11-21, screen showing the UI): display controller 0x20140000, sub-blocks per 0x1000:
0x20145000 LCD output (720x480 active, 858x525 total), 0x20146000 UI layer (fmt 0x00030006, 720x480,
colour 0xECEE7000 stride 1440, alpha 0xED1CFC00 stride 720), 0x20144000 live-view layer (YUV 720x404).
Linux: 4 MiB no-map at 0xDFC00000 = colour (simple-framebuffer r5g6b5 720x480 -> /dev/fb0), alpha (+1 MiB),
live view Y/UV (+2/+2.5 MiB). 75 s after late init a kthread logs the SAPP state of the block and, if it
answers, writes the stock register values with the buffer addresses replaced."""
import struct, glob, os, json
from pathlib import Path
L = Path(r'Z:\proshivka\линукс')
D = Path(r'Z:\proshivka\линукс\out\debug-s70l\dump-1')
def put(p, s): p.write_text(s, encoding='utf-8', newline='\n')

FB = 0xdfc00000
over = {0x20146440: FB, 0x201464c0: FB + 0x100000, 0x20144210: FB + 0x200000, 0x20144220: FB + 0x280000}
regs = []
for page in list(range(0x20140000, 0x20148000, 0x1000)) + [0x2014d000]:
    d = (D / ('lcd_%08x.bin' % page)).read_bytes()
    for o in range(0, len(d), 4):
        v = struct.unpack_from('<I', d, o)[0]
        a = page + o
        if v or a in over:
            regs.append((a, over.get(a, v)))
late = [r for r in regs if (r[0] & 0xfff) == 0x100]
early = [r for r in regs if (r[0] & 0xfff) != 0x100]
rows = ',\n'.join('\t{ %#010x, %#010x }' % r for r in early + late)
print('registers', len(regs), 'late', len(late))

st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
LCD = r'''
/*
 * linux-r13: LCD. Register values from the S70L stock dump with the screen on (see the r13 edit
 * script); buffer addresses point into the 4 MiB no-map region at 0xDFC00000 that the DT also hands
 * to simple-framebuffer (/dev/fb0, r5g6b5 720x480, stride 1440). Enable-like +0x100 words go last.
 */
#define Z50_FB_PHYS	0xdfc00000
static const u32 z50_lcd_regs[][2] = {
@ROWS@
};

static int z50_lcd_bringup(void *unused)
{
	void __iomem *lcd, *fb;
	u32 i, x, y, c0, c1;
	bool ok;
	static const u16 bars[8] = { 0xffff, 0xffe0, 0x07ff, 0x07e0, 0xf81f, 0xf800, 0x001f, 0x0000 };

	msleep(75000);
	pr_notice("z50: lcd: SAPP state of the display controller 0x20140000:\n");
	msleep(400);
	for (i = 0; i < 8; i++)
		z50_dump_region(0x20140000 + i * 0x1000, 0x1000);
	z50_dump_region(0x2014c000, 0x100);
	lcd = ioremap(0x20140000, 0x10000);
	if (!lcd)
		return -ENOMEM;
	z50_probe_readl(lcd + 0x5300, &ok);
	if (!ok) {
		pr_notice("z50: lcd: controller aborts on the SAPP path, LCD skipped\n");
		return 0;
	}
	fb = ioremap_wc(Z50_FB_PHYS, 0x400000);
	if (fb) {
		for (y = 0; y < 480; y++)
			for (x = 0; x < 720; x++)
				writew(bars[x / 90], fb + (y * 720 + x) * 2);
		memset_io(fb + 0x100000, 0xff, 720 * 480);	/* alpha: opaque */
		memset_io(fb + 0x200000, 0x10, 0x80000);	/* live view Y: black */
		memset_io(fb + 0x280000, 0x80, 0x40000);	/* live view UV: neutral */
		wmb();
		pr_notice("z50: lcd: colour bars in the framebuffer at %#x, alpha opaque\n", Z50_FB_PHYS);
	}
	msleep(400);
	c0 = readl(lcd + 0xc0ac);
	for (i = 0; i < ARRAY_SIZE(z50_lcd_regs); i++)
		writel(z50_lcd_regs[i][1], lcd + (z50_lcd_regs[i][0] - 0x20140000));
	dsb(sy);
	pr_notice("z50: lcd: %u stock registers written\n", (u32)ARRAY_SIZE(z50_lcd_regs));
	msleep(1000);
	c1 = readl(lcd + 0xc0ac);
	pr_notice("z50: lcd: out 0x20145300 %#x %#x %#x, ui 0x20146200 %#x 0x20146440 %#x, +100s %#x %#x %#x, c0ac %#x -> %#x\n",
		  readl(lcd + 0x5300), readl(lcd + 0x5308), readl(lcd + 0x530c), readl(lcd + 0x6200),
		  readl(lcd + 0x6440), readl(lcd + 0x5100), readl(lcd + 0x6100), readl(lcd + 0x4100), c0, c1);
	msleep(1000);
	for (i = 0; i < 3; i++) {
		pr_notice("z50: lcd: t+%us 0x2014c0ac %#x 0x2014c0a4 %#x 0x20145224 %#x 0x20145228 %#x\n", i * 2,
			  readl(lcd + 0xc0ac), readl(lcd + 0xc0a4), readl(lcd + 0x5224), readl(lcd + 0x5228));
		msleep(2000);
	}
	return 0;
}

static int __init z50_lcd_start(void)
{
	if (z50_on_camera())
		kthread_run(z50_lcd_bringup, NULL, "z50lcd");
	return 0;
}
late_initcall(z50_lcd_start);
'''.replace('@ROWS@', rows)
if 'z50_lcd_bringup' not in s:
    s = s.rstrip('\n') + '\n' + LCD
    put(st, s)
print('z50-stages.c ok')

lay = L / 'sapp/sapp1-layout.json'
j = json.loads(lay.read_text(encoding='utf-8-sig'))
if not j['reserved']:
    j['reserved'] = [{"base": "0xdfc00000", "size": "0x400000",
                      "owner": "linux-r13 LCD planes: UI colour (simple-framebuffer), alpha, live-view Y/UV",
                      "evidence": "S70L stock dump 2026-11-21: UI layer 0x20146000 fmt 0x00030006 720x480 stride 1440, alpha stride 720"}]
    put(lay, json.dumps(j, indent=2) + '\n')
rp = L / 'release.py'
r = rp.read_text(encoding='utf-8')
anchor = "        # no console=ttyGS0: while USB is not up it leaves init without /dev/console (camera run 7)\n"
assert anchor in r
if 'simple-framebuffer' not in r:
    r = r.replace(anchor, anchor + "        root += ('framebuffer@dfc00000 { compatible = \"simple-framebuffer\"; reg = <0xdfc00000 0xa8c00>; '\n"
                  "                 'width = <720>; height = <480>; stride = <1440>; format = \"r5g6b5\"; };')\n")
    put(rp, r)
print('release ok')
bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r12' if", "'kit': 'linux-r13' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r12'", "'out' / 'linux-r13'").replace('(out/linux-r12)', '(out/linux-r13)'))
print('kit ok')
