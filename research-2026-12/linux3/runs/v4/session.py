from pathlib import Path
import shutil
root=Path("initrd-src")
for name in ["session.sh","mount.sh"]:
 shutil.copyfile(root/name,Path("runs/v4/src-v3d")/name)
s=(root/"session.sh").read_text()
s=s[:s.index("# Off switches")]+s[s.index("export XDG_CACHE_HOME"):]
s=s[:s.index('if [ "$prewarm"')]+'''wait "$wm"
'''
s=s.replace('cd "$HOME"','''cd "$HOME"
stamp() { read -r t rest < /proc/uptime; echo "stage=v4.$1 uptime=$t"; }
stamp session''').replace('jwm -f','stamp xvfb\njwm -f')
s=s[:s.index('# One python')]+'''# Keep one FIFO descriptor across exec and fallback so no initial input is lost.
(
    exec 7<>"$XDG_RUNTIME_DIR/pointer"
    if ! /opt/z50/input <&7; then
        stamp input-fallback
        printf 'ready 0 0\\n' >&7
        exec python3 -B /opt/z50/input.py <&7
    fi
) &
printf 'ready 0 0\\n' > "$XDG_RUNTIME_DIR/pointer"
'''+s[s.index('# Defer xfsettingsd'):]
s=s.replace("sleep 2","stamp wm-input-ready\n        sleep 4")
(root/'session.sh').write_text(s,newline='\n')
s=(root/'mount.sh').read_text().replace('$B cp /etc/z50-desktop/jwmrc', '''$B cp /etc/z50-desktop/input /etc/z50-desktop/quick opt/z50/
$B chmod 755 opt/z50/input opt/z50/quick
$B cp /etc/z50-desktop/jwmrc''')
(root/'mount.sh').write_text(s,newline='\n')
s=Path('runs/v4/jwmrc').read_text()
s=s.replace('label="Files">sh /opt/z50/launch.sh files','label="Files">/opt/z50/quick files').replace('label="Settings" height="12">','''label="Settings" height="39">
      <Program label="Quick settings">/opt/z50/quick settings</Program>
      <Program label="Thunar (full)">sh /opt/z50/launch.sh files</Program>''')
for name in ('settings','files'):
 s=s.replace('exec:sh /opt/z50/launch.sh '+name,'exec:/opt/z50/quick '+name)
(root/'jwmrc').write_text(s,newline='\n')
for name in ['ZIMAGE','INITRD.GZ','SAPP.BIN','LNXSTG.BIN','SAPP_BASE.BIN','LNXSTG_BASE.BIN','Z50.DTB','board-linux3.dts','boot_info.json','System.map']:
 dst=Path('boot/backup-v3d')/name
 dst.parent.mkdir(exist_ok=True)
 if not dst.exists():shutil.copyfile(Path('boot')/name,dst)
