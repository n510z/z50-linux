"""linux-r14 (camera run 13):
 - USB is alive after the r12/r13 power-up (GSNPSID 0x5533290a, DSTS SOF counter runs), but g_serial
   bind failed with -19: GHWPARAMS3 0x028c5085 = NUM_EPS 5, NUM_IN_EPS 3. Linux 6.1 dwc3 numbers
   physical endpoints out/in alternately, so only ep1in is a non-control IN endpoint and CDC ACM
   (bulk IN + notify IN) does not fit. The stock firmware enables DALEPENA 0x9b (ep1in, ep2out,
   ep3in): OUT and IN endpoints are counted separately -> dwc3 patch (share/dwc3-z50.py).
 - heartbeat line every 10 s so a card log shows when the camera was switched off or hung;
 - LCD thread: lcd_mode param (1 = auto at ~105 s, 2 = now, 0 = cancel), from the USB console:
   write /sys/module/z50_stages/parameters/lcd_mode 2
 - USB console: new 'write FILE TEXT' command."""
from pathlib import Path

L = Path(r'Z:\proshivka\линукс')
S = Path(__file__).resolve().parent.parent


def put(path, s):
    path.write_text(s, encoding='utf-8', newline='\n')


def sub(s, old, new):
    assert s.count(old) == 1, old[:90]
    return s.replace(old, new, 1)


st = L / 'kernel/src/arch/arm/mach-milbeaut/z50-stages.c'
s = st.read_text(encoding='utf-8')
if 'lcd_mode' not in s:
    s = sub(s, '#include <linux/sizes.h>\n', '#include <linux/sizes.h>\n#include <linux/moduleparam.h>\n')
    s = sub(s, 'static int z50_lcd_bringup(void *unused)\n{',
            '/* linux-r14: 1 = start ~105 s after boot, 2 = start now, 0 = never; '
            '/sys/module/z50_stages/parameters/lcd_mode */\n'
            'static int lcd_mode = 1;\nmodule_param(lcd_mode, int, 0644);\n\n'
            'static int z50_lcd_bringup(void *unused)\n{')
    s = sub(s, '\tmsleep(75000);\n\tpr_notice("z50: lcd: SAPP state',
            '\tfor (i = 0; i < 100 && READ_ONCE(lcd_mode) == 1; i++)\n'
            '\t\tmsleep(1000);\n'
            '\tif (!READ_ONCE(lcd_mode)) {\n'
            '\t\tpr_notice("z50: lcd: cancelled (lcd_mode 0)\\n");\n'
            '\t\treturn 0;\n'
            '\t}\n'
            '\tpr_notice("z50: lcd: SAPP state')
    s = s.rstrip('\n') + '\n' + r'''
/* linux-r14: heartbeat, so the card log shows when the camera was switched off or hung */
static int z50_heartbeat(void *unused)
{
	unsigned int t = 0;

	for (;;) {
		unsigned int step = t < 600 ? 10 : 60;

		msleep(step * 1000);
		t += step;
		pr_notice("z50: alive %us\n", t);
	}
	return 0;
}

static int __init z50_heartbeat_start(void)
{
	if (z50_on_camera())
		kthread_run(z50_heartbeat, NULL, "z50beat");
	return 0;
}
late_initcall(z50_heartbeat_start);
'''
    put(st, s)
print('z50-stages.c ok')

DWC3 = r'''import sys
p = sys.argv[1]
s = open(p).read()
old = """static int dwc3_gadget_init_endpoints(struct dwc3 *dwc, u8 total)
{
	u8				epnum;

	INIT_LIST_HEAD(&dwc->gadget->ep_list);

	for (epnum = 0; epnum < total; epnum++) {
		int			ret;

		ret = dwc3_gadget_init_endpoint(dwc, epnum);
		if (ret)
			return ret;
	}

	return 0;
}
"""
new = """static int dwc3_gadget_init_endpoints(struct dwc3 *dwc, u8 total)
{
	u8				epnum, num_in, num_out, top = 0;

	INIT_LIST_HEAD(&dwc->gadget->ep_list);

	/*
	 * z50: the Milbeaut DWC3 of the Nikon Z50 has NUM_EPS 5 with NUM_IN_EPS 3. Numbering the
	 * physical endpoints out/in alternately leaves a single non-control IN endpoint, too few
	 * for CDC ACM. Like the stock firmware (DALEPENA 0x9b) and Linux before 4.18, OUT and IN
	 * endpoints are counted separately: OUT n is physical 2n, IN n is physical 2n + 1.
	 */
	num_in = DWC3_NUM_IN_EPS(&dwc->hwparams);
	if (!num_in || num_in >= total)
		num_in = (total + 1) / 2;
	num_out = total - num_in;

	for (epnum = 0; epnum < DWC3_ENDPOINTS_NUM; epnum++) {
		int			ret;

		if ((epnum >> 1) >= ((epnum & 1) ? num_in : num_out))
			continue;
		ret = dwc3_gadget_init_endpoint(dwc, epnum);
		if (ret)
			return ret;
		top = epnum + 1;
	}
	dev_info(dwc->dev, "z50: %u IN + %u OUT endpoints, physical 0..%u\\n", num_in, num_out, top - 1);
	dwc->num_eps = top;

	return 0;
}
"""
if 'z50: the Milbeaut DWC3' not in s:
    assert s.count(old) == 1
    s = s.replace(old, new)
    open(p, 'w').write(s)
print('dwc3 ok')
'''
put(S / 'share' / 'dwc3-z50.py', DWC3)
print('dwc3 patch script ok')

gp = L / 'debugshell_linux.go'
g = gp.read_text(encoding='utf-8')
if 'case "write":' not in g:
    g = sub(g, '\tcase "peek", "poke":\n',
            '\tcase "write":\n'
            '\t\tif len(f) < 3 {\n'
            '\t\t\tfmt.Fprintln(w, "usage: write FILE TEXT")\n'
            '\t\t\treturn\n'
            '\t\t}\n'
            '\t\tif err := os.WriteFile(f[1], []byte(strings.Join(f[2:], " ")+"\\n"), 0644); err != nil {\n'
            '\t\t\tfmt.Fprintln(w, err)\n'
            '\t\t} else {\n'
            '\t\t\tfmt.Fprintln(w, "ok")\n'
            '\t\t}\n'
            '\tcase "peek", "poke":\n')
    g = g.replace('help | dmesg [N] | cat FILE | ls DIR | peek ADDR [WORDS] | poke ADDR VALUE | reboot',
                  'help | dmesg [N] | cat FILE | ls DIR | write FILE TEXT | peek ADDR [WORDS] | poke ADDR VALUE | reboot')
    put(gp, g)
print('go shell ok')

bp = L / 'sapp/build_sapp_linux.py'
put(bp, bp.read_text(encoding='utf-8').replace("'kit': 'linux-r13' if", "'kit': 'linux-r14' if"))
tp = L / 'sapp/test_sapp_linux.py'
put(tp, tp.read_text(encoding='utf-8').replace("'out' / 'linux-r13'", "'out' / 'linux-r14'").replace('(out/linux-r13)', '(out/linux-r14)'))
print('kit ok')
