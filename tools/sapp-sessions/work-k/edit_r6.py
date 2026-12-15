"""linux-r6 source edits: VFP unlock probe (NSACR/CPACR) + DWC3 USB gadget serial console."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')
BS = chr(92)


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
for inc in ('#include <linux/delay.h>\n', '#include <linux/of.h>\n', '#include <linux/of_platform.h>\n',
            '#include <asm/traps.h>\n', '#include <asm/ptrace.h>\n'):
    if inc not in s:
        s = s.replace('#include <linux/math64.h>\n', '#include <linux/math64.h>\n' + inc, 1)

VFP = r'''
/*
 * linux-r6: VFP. Run 5 showed NSACR=0 and CPACR=0 after vfp_init. The stock EG firmware itself
 * clears NSACR cp10/cp11 and CPACR (0x100356e0, Secure code), so the FPU may exist and only be
 * switched off. Try to switch it back on: an NSACR write is UNDEFINED in Non-secure state, so it is
 * guarded by an undef hook that records the trap and skips the instruction.
 */
static int z50_nsacr_trapped;

static int z50_nsacr_trap(struct pt_regs *regs, unsigned int instr)
{
	z50_nsacr_trapped = 1;
	regs->ARM_pc += 4;
	return 0;
}

static struct undef_hook z50_nsacr_hook = {
	.instr_mask	= 0xffff0fff,
	.instr_val	= 0xee010f51,		/* mcr p15, 0, Rt, c1, c1, 2 (NSACR) */
	.cpsr_mask	= MODE_MASK | PSR_T_BIT,
	.cpsr_val	= SVC_MODE,
	.fn		= z50_nsacr_trap,
};

static void z50_vfp_unlock(const char *when)
{
	u32 ns, ns2, cp, cp2;

	asm volatile("mrc p15, 0, %0, c1, c1, 2" : "=r" (ns));
	z50_nsacr_trapped = 0;
	asm volatile("mcr p15, 0, %0, c1, c1, 2\n\tisb" : : "r" ((ns | 0xc00) & ~0x8000) : "memory");
	asm volatile("mrc p15, 0, %0, c1, c1, 2" : "=r" (ns2));
	asm volatile("mrc p15, 0, %0, c1, c0, 2" : "=r" (cp));
	asm volatile("mcr p15, 0, %0, c1, c0, 2\n\tisb" : : "r" ((cp | 0xf00000) & ~0xc0000000) : "memory");
	asm volatile("mrc p15, 0, %0, c1, c0, 2" : "=r" (cp2));
	pr_notice("z50: vfp unlock (%s): NSACR %#x -> %#x (%s), CPACR %#x -> %#x (%s)\n", when, ns, ns2,
		  z50_nsacr_trapped ? "write trapped: CPU is Non-secure" : "write accepted: CPU is Secure",
		  cp, cp2, (cp2 & 0xf00000) == 0xf00000 ? "cp10/cp11 on" : "cp10/cp11 stay off: no FPU access");
}
'''
if 'z50_vfp_unlock' not in s:
    s = s.replace('/* what the CPU allows: VFP needs CPACR', VFP.lstrip('\n') + '\n/* what the CPU allows: VFP needs CPACR', 1)
    s = s.replace('\tif (z50_on_camera())\n\t\tz50_cpu_regs("secondary");\n',
                  '\tif (z50_on_camera()) {\n\t\tz50_vfp_unlock("secondary");\n\t\tz50_cpu_regs("secondary");\n\t}\n', 1)
    s = s.replace('\tif (z50_on_camera())\n\t\tz50_cpu_regs("boot cpu, before smp");\n',
                  '\tif (z50_on_camera()) {\n\t\tregister_undef_hook(&z50_nsacr_hook);\n'
                  '\t\tz50_vfp_unlock("boot cpu");\n\t\tz50_cpu_regs("boot cpu, before smp");\n\t}\n', 1)

USB = r'''
/*
 * linux-r6: USB. Stock firmware analysis (EG 2.60): Synopsys DWC3 at 0x2AA00000, IRQ INTID 236
 * (tk_def_int in FUN_10368f98), core init FUN_10369890. Before the core it runs FUN_103697ca:
 *   [0x2AA20000] = (v & ~0xf) | 3            glue: clocks / resets on
 *   [0x2B100000] = 0x100, 1 ms, = 0x101       PHY reset pulse (FUN_10330770)
 *   [0x2AA0C2C0] &= ~0x58000                  GUSB3PIPECTL
 *   [0x2AA31080] = 0x1026, [0x2AA31084] = 1
 *   DCTL.CSFTRST, wait; [0x2AA20008] = ((v & ~0x3f) | 0x10) & ~0x80000040
 * The same is done here, step by step with a card log line before every access (an access to a
 * block whose clock is off hangs the bus, see the SD gate), then GSNPSID decides whether the DWC3
 * node (a child of "nikon,z50-usb-glue", not populated automatically) is created.
 */
static void __iomem *z50_map(phys_addr_t pa)
{
	void __iomem *p = ioremap(pa & PAGE_MASK, PAGE_SIZE);

	return p ? p + (pa & ~PAGE_MASK) : NULL;
}

static int __init z50_usb_start(void)
{
	struct device_node *np;
	void __iomem *glue, *rst, *phy, *core;
	u32 v, id;

	np = of_find_compatible_node(NULL, NULL, "nikon,z50-usb-glue");
	if (!np || !z50_on_camera())
		return 0;
	glue = z50_map(0x2aa20000);
	rst = z50_map(0x2b100000);
	phy = z50_map(0x2aa31080);
	core = z50_map(0x2aa0c000);
	if (!glue || !rst || !phy || !core)
		return -ENOMEM;
	pr_notice("z50: usb: reading glue 0x2aa20000\n");
	v = readl(glue);
	pr_notice("z50: usb: glue +0 = %#x +8 = (next), +0x800 = (next)\n", v);
	writel((v & ~0xfu) | 3, glue);
	pr_notice("z50: usb: glue +0 <- %#x; PHY reset 0x2b100000 = 0x100, then 0x101\n", (v & ~0xfu) | 3);
	writel(0x100, rst);
	msleep(1);
	writel(0x101, rst);
	msleep(1);
	pr_notice("z50: usb: reading glue +8 / +0x800\n");
	pr_notice("z50: usb: glue +8 = %#x +0x800 = %#x\n", readl(glue + 8), readl(glue + 0x800));
	pr_notice("z50: usb: reading DWC3 GSNPSID 0x2aa0c120\n");
	id = readl(core + 0x120);
	pr_notice("z50: usb: GSNPSID = %#x GCTL = %#x GUSB2PHYCFG = %#x GUSB3PIPECTL = %#x DCTL = %#x\n",
		  id, readl(core + 0x110), readl(core + 0x200), readl(core + 0x2c0), readl(core + 0x704));
	writel(readl(core + 0x2c0) & ~0x58000u, core + 0x2c0);
	writel(0x1026, phy);
	writel(1, phy + 4);
	v = readl(glue + 8);
	writel(((v & ~0x3fu) | 0x10) & ~0x80000040u, glue + 8);
	if ((id & 0xffff0000) != 0x55330000 && (id & 0xffff0000) != 0x33310000) {
		pr_notice("z50: usb: no DWC3 ID, USB stays off\n");
		return 0;
	}
	pr_notice("z50: usb: DWC3 revision %#x, creating the controller (dwc3 + g_serial, console ttyGS0)\n", id);
	return of_platform_populate(np, NULL, NULL, NULL);
}
late_initcall(z50_usb_start);
'''
if 'z50_usb_start' not in s:
    s = s.rstrip('\n') + '\n' + USB
put(st, s)
print('z50-stages.c ok')

cfg = L / 'kernel/z50-sapp.config'
c = cfg.read_text(encoding='utf-8')
add = ('# linux-r6: DWC3 (Synopsys, 0x2AA00000 on the Z50) as a USB device, serial gadget + console ttyGS0\n'
       'CONFIG_USB_SUPPORT=y\nCONFIG_USB_GADGET=y\nCONFIG_USB_DWC3=y\nCONFIG_USB_DWC3_GADGET=y\n'
       'CONFIG_USB_G_SERIAL=y\nCONFIG_U_SERIAL_CONSOLE=y\n')
if 'CONFIG_USB_DWC3=y' not in c:
    put(cfg, c.rstrip('\n') + '\n' + add)
print('config ok')

rp = L / 'release.py'
r = rp.read_text(encoding='utf-8')
old = '        dts = dts.replace("clock-frequency = <48000000>;", "clock-frequency = <48000000>; nikon,z50-global-counter;", 1)\n'
new = old + ('        root += (\'z50-usb { compatible = "nikon,z50-usb-glue"; #address-cells = <1>; #size-cells = <1>; ranges; \'\n'
             '                 \'usb@2aa00000 { compatible = "snps,dwc3"; reg = <0x2aa00000 0x10000>; interrupts = <0 204 4>; \'\n'
             '                 \'dr_mode = "peripheral"; maximum-speed = "high-speed"; snps,dis_u3_susphy_quirk; snps,dis_u2_susphy_quirk; }; };\')\n'
             '        dts = dts.replace("loglevel=7", "console=ttyGS0,115200 loglevel=7", 1)\n')
if 'nikon,z50-usb-glue' not in r:
    assert r.count(old) == 1
    put(rp, r.replace(old, new))
print('release ok')

bp = L / 'sapp/build_sapp_linux.py'
b = bp.read_text(encoding='utf-8').replace("'kit': 'linux-r5' if", "'kit': 'linux-r6' if")
put(bp, b)
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r5'", "'out' / 'linux-r6'").replace('(out/linux-r5)', '(out/linux-r6)'))
print('kit ok')
