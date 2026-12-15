"""Run the ARM harness against the HS candidate. Launch from linux3."""
from pathlib import Path
import sys,os,subprocess,time,json
here=Path(__file__).resolve().parent
os.chdir(here.parent/'v4')
code=Path('click.py').read_text().replace("Path('tests.arm')","Path('../v4z/tests.arm')").replace('uImage','uImage-z')
# Desktop now has four launchers. Hit the centres of the live trays.
assert '"588 settings" "359 files"' in code
code=code.replace('"588 settings" "359 files"', '"430 settings" "240 files"')
# On a busy host the first launch can take longer than 4 guest seconds.
code=code.replace("if test:\n extra+=", """if kind=='nosd-z':
 args[args.index('-append')+1]+=' z50.logdev=/dev/mmcblk0p1'
 init+='''( $B sleep 25; echo NO-SD-END; $B poweroff -f ) &
exec /init
'''
elif test:
 extra+=""").replace('timeout=260','timeout=900')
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
   # JWM needs the pointer to enter the tray before the press. A combined
   # mousemove/click can arrive before the tray has processed the crossing.
   echo RETRO-OPEN
   x mousemove 598 365
   $B sleep 1
   x getmouselocation
   x mousedown 1
   $B sleep .4
   x mouseup 1
   for try in 1 2 3 4 5 6 7 8 9 10; do
       $B sleep 1
       retro=$(x search --onlyvisible --name '^Z50 Retro$' | $B head -n1)
       [ -z "$retro" ] || break
   done
   if [ -n "$retro" ]; then
       x getwindowgeometry "$retro"
       for pt in "316 69" "65 72" "522 308"; do
           set -- $pt
           x mousemove --window "$retro" "$1" "$2"
           $B sleep .3
           x mousedown 1
           $B sleep .2
           x mouseup 1
           $B sleep 1
       done
       map="$root/home/desktop/.z50-buttons-NES"
       if [ -f "$map" ] && [ "$($B wc -c < "$map")" = 9 ] && [ "$($B od -An -tu1 -N1 "$map" | $B tr -d ' ')" = 2 ]; then
           echo RETRO-KEYS-PASS
       else
           echo RETRO-KEYS-FAILED
           $B ls -l "$map" || true
       fi
       x key alt+F4
       for try in 1 2 3 4 5; do
           $B sleep 1
           if ! x search --onlyvisible --name '^Z50 Retro$'; then echo RETRO-EXIT-PASS; break; fi
       done
   else
       echo RETRO-WINDOW-MISSING
       $B ls -l "$root/opt/z50/retro" || true
       x search --onlyvisible --name . getwindowname %@ || true
   fi
   echo X11-CHECK-END""")
# On VMware shared folders the Windows QEMU disk backend may reject
# request_alignment. Supply both immutable images in an extra initramfs.
if os.getenv('Z50_VM_FILES','1')=='1':
 a=code.index("  args+=['-drive'")
 b=code.index(" extra+=ent('home.img'",a)
 code=code[:a]+"""  init+=f'$B mv /{f} /run/z50-log/{f}\\n'
"""+code[b:]
 code=code.replace("with open(kind+'.log'", """if not test and kind!='nosd-z':
 with open(kind+'.gz','ab') as fp:
  fp.write(bytes(-fp.tell()%4))
  for f in ('DESK3D.SFS','MEDIA3D.SFS'):
   fp.write(ent(f,(Path(folder)/f).read_bytes()))
  fp.write(ent('TRAILER!!!',b'',0))
with open(kind+'.log'""")
code=code.replace(" extra+=ent('home.img'", """ extra+=ent("APPS4Z.BIN",Path("release/APPS4Z.BIN").read_bytes())
 init+='$B mv /APPS4Z.BIN /run/z50-log/\\n'
 extra+=ent("SURF4V.TGZ",Path("release/SURF4V.TGZ").read_bytes())
 init+='$B mv /SURF4V.TGZ /run/z50-log/\\n'
 extra+=ent('home.img'""")
code=code.replace(" init+='''cd /lib", """ extra+=ent("WIFI4V.BIN.test",Path("release/WIFI4V.BIN").read_bytes())
 init+='''$B mv /WIFI4V.BIN.test /run/z50-log/
export TEST_WIFI_PACKAGE=1
cd /lib""")
if (here.parent/'v4x/hd-start.bin').exists():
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
# A private 32 KiB LoROM test pattern, no external game data. The reset
# vector jumps into an infinite branch. Exercise the real ARM core and X11
# loader without requiring the user's card or private save directory.
code=code.replace(" extra+=ent('home.img'", """ sys.path.insert(0,'../../tools/audio31')
 from tone32 import tone
 rom=tone()
 extra+=ent('capture32.py',Path('../../tools/audio31/capture32.py').read_bytes(),0o100644)
 extra+=ent('test25.sfc',bytes(rom),0o100644)
 extra+=ent('snes25',Path('../retro1/snes25').read_bytes(),0o100755)
 extra+=ent('home.img'""")
code=code.replace("   echo X11-CHECK-END","""   for panel in wifi bt wifi bt; do
       $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /bin/sh /opt/z50/launch.sh "$panel" &
       if [ "$panel" = wifi ];then title='^Wi-Fi$';else title='^Bluetooth input$';fi
       for i in $($B seq 1 90);do
          win=$(x search --onlyvisible --name "$title" | $B head -1)
          [ -n "$win" ] && break
          $B sleep .3
       done
       if [ -n "$win" ];then
          echo "PANEL-OPEN $panel"
          x windowactivate "$win"
          $B sleep .4
          x key alt+F4
          $B sleep 1
       else
          $B cat "$root/run/user/1000/panels33.log"
          echo PANEL-FAILED
          break
       fi
   done
   $B cat "$root/run/user/1000/panels33.log"
   $B cp /capture32.py "$root/tmp/capture32.py"
   $B chroot "$root" /usr/bin/python3 -B /tmp/capture32.py >/run/pcm32.log 2>&1 &
   cap32=$!
   for try in $($B seq 1 50); do
       [ -S "$root/run/z50-control/pcm31" ] && break
       $B sleep .2
   done
   $B cp /snes25 "$root/opt/z50/snes-probe"
   $B chmod 755 "$root/opt/z50/snes-probe"
   $B cp /test25.sfc "$root/tmp/test25.sfc"
   $B chmod 644 "$root/tmp/test25.sfc"
   $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /opt/z50/snes-probe /tmp/test25.sfc >/run/test25.log 2>&1 &
   probe=$!
   for try in $($B seq 1 35); do
       $B sleep 1
       if $B grep -q 'SNES ms=.* frames=[1-9].* displayed=[1-9]' /run/test25.log; then
           wnd=$(x search --onlyvisible --name '^Z50 SNES$' | $B head -1)
           if [ -n "$wnd" ]; then
               x getwindowgeometry "$wnd"
               x key --window "$wnd" Escape
               echo SNES-VIDEO-PASS
           fi
           break
       fi
       kill -0 "$probe" 2>/dev/null || break
   done
   $B sleep 2
   $B cat /run/test25.log
   if kill -0 "$probe" 2>/dev/null; then kill "$probe" || true; fi
   wait "$cap32" || true
   $B cat /run/pcm32.log
   echo X11-CHECK-END""")
if sys.argv[1:]==['gesture-w']:
 code=code.replace(" extra+=ent('home.img'", """ extra+=ent('gesture.py',Path('../v4x/gesture_test.py').read_bytes(),0o100644)
 extra+=ent('home.img'""")
 a=code.index('   for app in settings files')
 b=code.index('   echo X11-CHECK-END',a)
 code=code[:a]+"""   $B cp /gesture.py "$root/tmp/gesture.py"
   $B chroot "$root" /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /usr/bin/python3 -B /tmp/gesture.py --fifo || echo GESTURE-FAIL
"""+code[b:]
(here/'harness.py').write_text(code.replace('release/','../v4z/release/'))
for i in range(180):
 if json.loads(Path('../v4z/release/boot_info.json').read_text())['version']=='v4z':break
 time.sleep(5)
else:raise RuntimeError('no v4z')
for kind in sys.argv[1:] or ['tests-z','nosd-z','click-z']:
 print('start',kind,flush=True)
 subprocess.run([sys.executable,'-B',str(here/'harness.py'),kind],check=True)
 log=Path(kind+'.log').read_text(errors='replace')
 if kind=='tests-z':
  assert 'ARM-PASS' in log and 'WIFI-PACKAGE-PASS' in log
  for test_name in ('TestPower26Stages','TestPower26FailClosed','TestPower26Card','TestPower26IPC','TestPower27NoChargeMode','TestRetro27Queue','TestRetro27Pixels','TestRetro28Span','TestRetro29Input','TestRetro29Diff','TestRetro29LCH','TestRetro29Registers','TestRetro29Panel','TestController28Generic','TestController28Pro2','TestController28Route','TestCameraDirectionSmoothHoldAndRelease','TestRearDialVolume33','TestVolumeBar34'):
   if '--- PASS: '+test_name not in log:raise RuntimeError('Missing ARM test '+test_name)
  print('POWER-RETRO-29-ARM-PASS',flush=True)
 else:
  assert 'stage=init.version v4z' in log and 'panic:' not in log
  if kind=='gesture-w':
   assert 'GESTURE-PASS' in log and 'X11-CHECK-END' in log and 'input-fallback' not in log
  elif kind=='nosd-z':
   assert log.index('stage=sd.device-timeout')<log.index('stage=desktop.failed')<log.index('NO-SD-END')
  else:
   if (here.parent/'v4x/hd-start.bin').exists():assert 'MATRIX flat16' in log and '203fef4934c30d5dd63ff351c54cd24077a4e11dc4a31578f3e4a4ea75347fc5  /run/color.raw' in log and 'PROBE-FAIL' not in log
   required=['stage=apps.tools','stage=desktop.browser-ready','stage=desktop.x11-ready','SPEED-PASS',
             'X11-CHECK-END','KEYS-PASS','READER-PASS','stage=v4.retro.ready','RETRO-KEYS-PASS','RETRO-EXIT-PASS','SNES-VIDEO-PASS','SNES-PCM32-PASS','VOLUME33-PASS',
             'SNES 33B2 mix=16020 queue=1280']
   missing=[m for m in required if m not in log]
   if log.count('PANEL-OPEN wifi')!=2 or log.count('PANEL-OPEN bt')!=2 or 'PANEL-FAILED' in log or 'Traceback (most recent call last)' in log:missing.append('Bluetooth and Wi-Fi twice')
   if log.count('CLOSE-PASS')!=2:missing.append('CLOSE-PASS x2')
   if missing:raise RuntimeError(kind+' missing '+', '.join(missing)+' (runs/v4/'+kind+'.log)')
 print('PASS',kind,flush=True)
