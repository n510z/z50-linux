from pathlib import Path
s=Path('arm.py').read_text()
s=s.replace("   echo X11-CHECK-END",'''   x() { $B chroot "$root" /usr/bin/xdotool "$@"; }
   for pair in "588 settings" "359 files"; do
       set -- $pair
       echo "click $1 365" > "$rt/pointer"
       $B sleep 4
       w=$(x search --onlyvisible --name "^Quick " | $B head -n1)
       [ -n "$w" ] || { echo NO-WINDOW-$2; $B poweroff -f; exit 1; }
       x getwindowname "$w"
       eval "$(x getwindowgeometry --shell "$w")"
       echo "panel $2 $w $X $Y"
       if [ "$2" = settings ]; then
           echo "click $((X+540)) $((Y+80))" > "$rt/pointer"
           $B sleep 1
           test "$($B cat "$rt/pointer-speed")" = 2 && echo SPEED-PASS
       else
           echo "click $((X+240)) $((Y+22))" > "$rt/pointer"
           $B sleep 1
           x key F5
       fi
       x key Escape
       $B sleep 1
       if x search --onlyvisible --name '^Quick '; then echo CLOSE-FAIL; else echo CLOSE-PASS; fi
   done
   echo X11-CHECK-END''')
Path('panel.py').write_text(s)
