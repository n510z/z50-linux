"""Run the ARM harness against the HS candidate. Launch from linux3."""
from pathlib import Path
import sys,os,subprocess,time,json
here=Path(__file__).resolve().parent
os.chdir(here.parent/'v4')
code=Path('click.py').read_text()
# On a busy host the first launch can take longer than 4 guest seconds.
code=code.replace("if test:\n extra+=", """if kind=='nosd-x':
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
   x mousemove 640 456; $B sleep .5; x mousedown 1; $B sleep .3; x mouseup 1
   $B sleep 6
   if x search --onlyvisible --name '^Z50 Keys$'; then
        x mousemove 44 405 click 1
        $B sleep .5
        x mousemove 640 456; $B sleep .5; x mousedown 1; $B sleep .3; x mouseup 1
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
 code=code.replace("with open(kind+'.log'", """if not test and kind!='nosd-x':
 with open(kind+'.gz','ab') as fp:
  fp.write(bytes(-fp.tell()%4))
  for f in ('DESK3D.SFS','MEDIA3D.SFS'):
   fp.write(ent(f,(Path(folder)/f).read_bytes()))
  fp.write(ent('TRAILER!!!',b'',0))
with open(kind+'.log'""")
code=code.replace(" extra+=ent('home.img'", """ extra+=ent("APPS4X.BIN",Path("release/APPS4X.BIN").read_bytes())
 init+='$B mv /APPS4X.BIN /run/z50-log/\\n'
 extra+=ent("SURF4V.TGZ",Path("release/SURF4V.TGZ").read_bytes())
 init+='$B mv /SURF4V.TGZ /run/z50-log/\\n'
 extra+=ent('home.img'""")
code=code.replace(" init+='''cd /lib", """ extra+=ent("WIFI4V.BIN.test",Path("release/WIFI4V.BIN").read_bytes())
 init+='''$B mv /WIFI4V.BIN.test /run/z50-log/
export TEST_WIFI_PACKAGE=1
cd /lib""")
if (here/'hd-start.bin').exists():
 code=code.replace(" extra+=ent('home.img'", """ src=Path('../v4x')
 raw=bytearray(int((src/'hd-length.txt').read_text()))
 raw[:1600000]=(src/'hd-start.bin').read_bytes()[:1600000]
 raw[-260000:]=(src/'hd-end.bin').read_bytes()
 extra+=ent('color.mov',bytes(raw),0o100644)
 extra+=ent('home.img'""")
 code=code.replace("   echo X11-CHECK-END","""   $B touch "$root/tmp/test.mov"
   $B mount -o bind /color.mov "$root/tmp/test.mov"
   movie() { $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /opt/z50/movie -file /tmp/test.mov -frames 4 "$@"; }
   movie -movie -probe || echo PROBE-FAIL
   if movie -color > /run/color.raw; then
       $B sha256sum /run/color.raw
       $B wc -c < /run/color.raw
   else echo COLOR-FAIL; fi
   echo X11-CHECK-END""")
if sys.argv[1:]==['gesture-w']:
 code=code.replace(" extra+=ent('home.img'", """ extra+=ent('gesture.py',Path('../v4x/gesture_test.py').read_bytes(),0o100644)
 extra+=ent('home.img'""")
 a=code.index('   for app in settings files')
 b=code.index('   echo X11-CHECK-END',a)
 code=code[:a]+"""   $B cp /gesture.py "$root/tmp/gesture.py"
   $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /usr/bin/python3 -B /tmp/gesture.py --fifo || echo GESTURE-FAIL
"""+code[b:]
(here/'harness.py').write_text(code.replace('release/','../v4x/release/'))
for i in range(180):
 if json.loads(Path('../v4x/release/boot_info.json').read_text())['version']=='v4x':break
 time.sleep(5)
else:raise RuntimeError('no v4x')
for kind in sys.argv[1:] or ['tests-x','nosd-x','click-x']:
 print('start',kind,flush=True)
 subprocess.run([sys.executable,'-B',str(here/'harness.py'),kind],check=True)
 log=Path(kind+'.log').read_text(errors='replace')
 if kind=='tests-x':
  assert 'ARM-PASS' in log and 'WIFI-PACKAGE-PASS' in log
 else:
  assert 'stage=init.version v4x' in log and 'panic:' not in log
  if kind=='gesture-w':
   assert 'GESTURE-PASS' in log and 'X11-CHECK-END' in log and 'input-fallback' not in log
  elif kind=='nosd-x':
   assert log.index('stage=sd.device-timeout')<log.index('stage=desktop.failed')<log.index('NO-SD-END')
  else:
   if (here/'hd-start.bin').exists():assert 'MATRIX flat16' in log and '203fef4934c30d5dd63ff351c54cd24077a4e11dc4a31578f3e4a4ea75347fc5  /run/color.raw' in log and 'PROBE-FAIL' not in log
   assert 'stage=apps.tools' in log and 'stage=desktop.browser-ready' in log and 'stage=desktop.x11-ready' in log and 'SPEED-PASS' in log and log.count('CLOSE-PASS')==2 and 'X11-CHECK-END' in log and 'KEYS-PASS' in log and 'READER-PASS' in log
 print('PASS',kind,flush=True)
