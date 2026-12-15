cd /w/linux-6.1.176/drivers/usb/dwc3
sed -n 1398,1435p core.h | grep -n parameters
sed -n 3661,3700p gadget.c
grep -n 'DWC3_ENDPOINTS_NUM' core.h | head -3
