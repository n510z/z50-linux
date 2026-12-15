"""linux-r15 (LCD part, camera run 14): under SAPP every display page reads +0 = 1 (stock 0): the blocks
sit in soft reset, so the r13/r14 register replay was ignored (readback = reset values, c0ac 0).
EG display init FUN_10266606 / reset helper 0x102665bc / power-on 0x102666ae:
  GPIO-set  [0x04281238 + 4*port] = 1 << bit   (0x101d9250, codes 0x4002000d, 0x2000e, 0x4000a)
  GPIO-clr  [0x04281138 + 4*port] = 1 << bit   (0x101d9288)
  1. set port 2 bit 13; 2. 0 -> +0 of 0x20140000..0x20147000, 0x2014d100, 0x2014e000;
  3. clear port 2 bit 13; 4. registers; 5. power on: set port 2 bits 13, 14, port 4 bit 10."""
from pathlib import Path
L = Path(r'Z:\proshivka\линукс')
st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
NL = '\\n'
old = '\tmsleep(400);\n\tc0 = z50_lcd_rd(lcd + 0xc0ac);\n'
assert s.count(old) == 1
new = '''	msleep(400);
	gpio = z50_map(0x04281000);
	if (gpio) {	/* linux-r15: EG FUN_10266606 */
		writel(BIT(13), gpio + 0x240);
		dsb(sy);
		udelay(100);
	}
	for (i = 0; i < 8; i++)
		writel(0, lcd + i * 0x1000);
	writel(0, lcd + 0xd100);
	writel(0, lcd + 0xe000);
	dsb(sy);
	udelay(100);
	if (gpio)
		writel(BIT(13), gpio + 0x140);
	dsb(sy);
	msleep(10);
	pr_notice("z50: lcd: r15 reset released: +0 %#x %#x %#x %#x %#x %#x %#x %#x, c000 %#x, d000 %#x %#x, e000 %#xNL",
		  z50_lcd_rd(lcd), z50_lcd_rd(lcd + 0x1000), z50_lcd_rd(lcd + 0x2000), z50_lcd_rd(lcd + 0x3000),
		  z50_lcd_rd(lcd + 0x4000), z50_lcd_rd(lcd + 0x5000), z50_lcd_rd(lcd + 0x6000), z50_lcd_rd(lcd + 0x7000),
		  z50_lcd_rd(lcd + 0xc000), z50_lcd_rd(lcd + 0xd000), z50_lcd_rd(lcd + 0xd100), z50_lcd_rd(lcd + 0xe000));
	msleep(400);
	c0 = z50_lcd_rd(lcd + 0xc0ac);
'''.replace('NL"', NL + '"')
s = s.replace(old, new)
old2 = '\tpr_notice("z50: lcd: %u stock registers written' + NL + '", (u32)ARRAY_SIZE(z50_lcd_regs));\n'
assert s.count(old2) == 1
s = s.replace(old2, old2 + '''	if (gpio) {	/* linux-r15: EG power-on 0x102666ae */
		writel(BIT(13), gpio + 0x240);
		writel(BIT(14), gpio + 0x240);
		writel(BIT(10), gpio + 0x248);
		dsb(sy);
		pr_notice("z50: lcd: panel power GPIO set (port 2 bits 13 14, port 4 bit 10)NL");
	}
'''.replace('NL"', NL + '"'))
old3 = '\tvoid __iomem *lcd, *fb;\n'
assert s.count(old3) == 1
s = s.replace(old3, '\tvoid __iomem *lcd, *fb, *gpio = NULL;\n')
old4 = '\tz50_dump_region(0x2014c000, 0x100);\n\tlcd = ioremap'
assert s.count(old4) == 1
s = s.replace(old4, '\tz50_dump_region(0x2014c000, 0x100);\n\tz50_dump_region(0x2014d000, 0x200);\n'
              '\tz50_dump_region(0x2014e000, 0x100);\n\tlcd = ioremap')
st.write_text(s, encoding='utf-8', newline='\n')
print('ok')
