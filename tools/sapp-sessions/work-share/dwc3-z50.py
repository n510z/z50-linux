import sys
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

p2 = sys.argv[1].replace('gadget.c', 'core.c')
c = open(p2).read()
old2 = """	evt = dwc->ev_buf;
	evt->lpos = 0;
	dwc3_writel(dwc->regs, DWC3_GEVNTADRLO(0),
			lower_32_bits(evt->dma));
	dwc3_writel(dwc->regs, DWC3_GEVNTADRHI(0),
			upper_32_bits(evt->dma));
	dwc3_writel(dwc->regs, DWC3_GEVNTSIZ(0),
			DWC3_GEVNTSIZ_SIZE(evt->length));
"""
new2 = """	evt = dwc->ev_buf;
	evt->lpos = 0;
	{
		/*
		 * z50: camera run 16 read GEVNTADR 0:0 with GEVNTSIZ set after the soft reset of
		 * soft connect, so the core never wrote an event. Write until the address sticks.
		 */
		int tries;

		for (tries = 1; tries <= 200; tries++) {
			dwc3_writel(dwc->regs, DWC3_GEVNTADRLO(0), lower_32_bits(evt->dma));
			dwc3_writel(dwc->regs, DWC3_GEVNTADRHI(0), upper_32_bits(evt->dma));
			dwc3_writel(dwc->regs, DWC3_GEVNTSIZ(0), DWC3_GEVNTSIZ_SIZE(evt->length));
			if (dwc3_readl(dwc->regs, DWC3_GEVNTADRLO(0)) == lower_32_bits(evt->dma))
				break;
			udelay(50);
		}
		dev_info(dwc->dev, "z50: event buffer %#llx len %u: GEVNTADR reads %#x:%#x SIZ %#x after %d writes, DCTL %#x\\n",
			 (unsigned long long)evt->dma, evt->length, dwc3_readl(dwc->regs, DWC3_GEVNTADRHI(0)),
			 dwc3_readl(dwc->regs, DWC3_GEVNTADRLO(0)), dwc3_readl(dwc->regs, DWC3_GEVNTSIZ(0)), tries,
			 dwc3_readl(dwc->regs, DWC3_DCTL));
	}
"""
if 'z50: camera run 16' not in c:
    assert c.count(old2) == 1
    c = c.replace(old2, new2)
    open(p2, 'w').write(c)
print('dwc3 core ok')
