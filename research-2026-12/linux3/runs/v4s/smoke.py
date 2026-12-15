"""Run the ARM harness against the HS candidate. Launch from linux3."""
from pathlib import Path
import sys,os,subprocess,time,json
here=Path(__file__).resolve().parent
os.chdir(here.parent/'v4')
code=Path('click.py').read_text()
# On a busy host the first launch can take longer than 4 guest seconds.
code=code.replace("if test:\n extra+=", """if kind=='nosd-s':
 args[args.index('-append')+1]+=' z50.logdev=/dev/mmcblk0p1'
 init+='''( $B sleep 25; echo NO-SD-END; $B poweroff -f ) &
exec /init
'''
elif test:
 extra+=""").replace('timeout=260','timeout=660')
if os.getenv('Z50_TEST_SD_FILES')=='1':
 # Read the two verified SFS files directly, without showing QEMU the card device.
 code=code.replace("folder='../v3d/release'","folder='E:'").replace("(Path(folder)/f).stat()", "(Path('E:/')/f).stat()")
a=code.index('       $B sleep 4\n       w=')
b=code.index('       [ -n "$w" ]',a)
code=code[:a]+'''       for try in 1 2 3 4 5 6 7 8 9 10; do
           $B sleep 2
           w=$(x search --onlyvisible --name "^Quick " | $B head -n1)
           [ -z "$w" ] || break
       done
'''+code[b:]
code=code.replace('       $B sleep 1\n       if x search','       $B sleep 3\n       if x search')
# Wait for --probe windows to unmap before the panel click. Exercise the
# separate move / button down / button up messages used when holding a key.
code=code.replace('       echo "click $1 365" > "$rt/pointer"', '''       $B sleep 3
       echo "move $1 365" > "$rt/pointer"
       $B sleep 1
       x getmouselocation
       echo "button 1 1" > "$rt/pointer"
       $B sleep .2
       echo "button 1 0" > "$rt/pointer"''').replace('       x getwindowname "$w"', '       $B sleep 2\n       x getwindowname "$w"')
(here/'harness.py').write_text(code)
for i in range(180):
 if json.loads(Path('release/boot_info.json').read_text())['version']=='v4s':break
 time.sleep(5)
else:raise RuntimeError('no v4s')
for kind in sys.argv[1:] or ['tests-s','nosd-s','click-s']:
 print('start',kind,flush=True)
 subprocess.run([sys.executable,'-B',str(here/'harness.py'),kind],check=True)
 log=Path(kind+'.log').read_text(errors='replace')
 if kind=='tests-s':
  assert 'ARM-PASS' in log
 else:
  assert 'stage=init.version v4s' in log and 'panic:' not in log
  if kind=='nosd-s':
   assert log.index('stage=sd.device-timeout')<log.index('stage=desktop.failed')<log.index('NO-SD-END')
  else:
   assert 'stage=desktop.x11-ready' in log and 'SPEED-PASS' in log and log.count('CLOSE-PASS')==2 and 'X11-CHECK-END' in log
 print('PASS',kind,flush=True)
