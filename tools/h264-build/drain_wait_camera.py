import re,sys,time
from pathlib import Path
from serial import SerialException
from serial.tools.list_ports import comports
r=Path('Z:/proshivka/линукс')
sys.path[:0]=[str(r),str(r/'kernel')]
from bt_console import Console
from test_h264_power_usb import test
deadline=time.monotonic()+180
last=None
while time.monotonic()<deadline:
    state='waiting for camera Linux USB'
    if any(p.vid==0x0525 and p.pid==0xa4a7 for p in comports()):
        try:
            c=Console()
            try:
                boot=c.run('cat /proc/sys/kernel/random/boot_id',8).strip()
                attrs=c.run('ls /sys/bus/platform/devices/24070000.video-codec',8).splitlines()
                lcd=c.run('cat /run/lcd.log',8)
            finally:c.port.close()
        except (SerialException,OSError,SystemExit,TimeoutError,RuntimeError) as err:
            state=str(err)
        else:
            if re.fullmatch(r'[0-9a-f-]{36}',boot) and boot != '596dc167-c3ee-4a69-91f8-489ccb151ad2' and 'sequence_samples' in attrs and 'lcd-init PASS:' in lcd:
                log=r/'out/camera-runs'/('drain8-'+boot[:8]+'-'+str(time.time_ns())+'.txt')
                print('starting',boot,log,flush=True)
                test(log,sequence=True)
                break
            state=f'boot {boot[:40]} sequence={ "sequence_samples" in attrs } lcd={ "lcd-init PASS:" in lcd }'
    if state!=last: print(state,flush=True); last=state
    time.sleep(4)
else:
    print('USB wait finished:',last)
