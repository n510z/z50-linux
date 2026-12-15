from pathlib import Path
import subprocess,sys,time
d=Path(__file__).parent
deadline=time.monotonic()+720
while time.monotonic()<deadline:
 if b"READY\r" in (d/"drain1-serial.log").read_bytes() and b"OK: " in (d/"drain1-serial.log").read_bytes().split(b"READY\r")[-1] and b" MiB in " in (d/"drain1-serial.log").read_bytes()[-1000:]:break
 time.sleep(2)
else:raise RuntimeError("build dependencies did not finish")
time.sleep(2)
for name in ("drain_build.py","drain_export.py"):
 subprocess.run([sys.executable,"-u",str(d/name)],check=True)
