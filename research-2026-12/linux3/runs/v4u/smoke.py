"""Run the ARM harness against the HS candidate. Launch from linux3."""
from pathlib import Path
import sys,os,subprocess,time,json
here=Path(__file__).resolve().parent
os.chdir(here.parent/'v4')
code=Path('click.py').read_text()
# On a busy host the first launch can take longer than 4 guest seconds.
code=code.replace("if test:\n extra+=", """if kind=='nosd-u':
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
code=code.replace("   echo X11-CHECK-END","""   $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /opt/z50/reader --probe
   $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /opt/z50/keys &
   $B sleep 3
   if x search --onlyvisible --name '^Z50 Keys$'; then
        x mousemove 44 458 click 1
        $B sleep .5
        x mousemove 655 458 click 1
        $B sleep 2
        if ! x search --onlyvisible --name '^Z50 Keys$'; then echo KEYS-PASS; fi
   fi
   echo X11-CHECK-END""")
# On VMware shared folders the Windows QEMU disk backend may reject
# request_alignment. Supply both immutable images in an extra initramfs.
if os.getenv('Z50_VM_FILES','1')=='1':
 a=code.index("  args+=['-drive'")
 b=code.index(" extra+=ent('home.img'",a)
 code=code[:a]+"""  init+=f'$B mv /{f} /run/z50-log/{f}\\n'
"""+code[b:]
 code=code.replace("with open(kind+'.log'", """if not test and kind!='nosd-u':
 with open(kind+'.gz','ab') as fp:
  fp.write(bytes(-fp.tell()%4))
  for f in ('DESK3D.SFS','MEDIA3D.SFS'):
   fp.write(ent(f,(Path(folder)/f).read_bytes()))
  fp.write(ent('TRAILER!!!',b'',0))
with open(kind+'.log'""")
(here/'harness.py').write_text(code)
for i in range(180):
 if json.loads(Path('release/boot_info.json').read_text())['version']=='v4u':break
 time.sleep(5)
else:raise RuntimeError('no v4u')
for kind in sys.argv[1:] or ['tests-u','nosd-u','click-u']:
 print('start',kind,flush=True)
 subprocess.run([sys.executable,'-B',str(here/'harness.py'),kind],check=True)
 log=Path(kind+'.log').read_text(errors='replace')
 if kind=='tests-u':
  assert 'ARM-PASS' in log
 else:
  assert 'stage=init.version v4u' in log and 'panic:' not in log
  if kind=='nosd-u':
   assert log.index('stage=sd.device-timeout')<log.index('stage=desktop.failed')<log.index('NO-SD-END')
  else:
   assert 'stage=desktop.x11-ready' in log and 'SPEED-PASS' in log and log.count('CLOSE-PASS')==2 and 'X11-CHECK-END' in log
 print('PASS',kind,flush=True)
