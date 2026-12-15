set -e
S="%USERPROFILE%/AppData/Local/Temp/claude/88b31bbebdeb2369/8f7ba43e-ccce-40ee-af40-24d125673a68/scratchpad"; O="Z:/proshivka/линукс/out"
cd "$S"; rm -rf rel17 kit17 && mkdir rel17 && tar xf share/up/bundle.tar -C rel17
grep -c "z50: camera run 16" rel17/bundle/z50-stage-led.patch
cd "Z:/proshivka/линукс/sapp" && python build_sapp_linux.py "$S/rel17/bundle" "$S/kit17" | tail -7
timeout 1500 python run_kernel_unicorn.py "$S/kit17" > "$S/kit17/unicorn-run.txt" 2>&1 || true
head -c 150 "$S/kit17/unicorn-run.txt"; echo
grep -aE "SD read with|USB accesses" "$S/kit17/unicorn-run.txt" | cut -c1-600
grep -a "z50: usb\|Run /init" "$S/kit17/unicorn-run.txt" | head -12
sed 's/linux-r16/linux-r17/g' "$O/linux-r16/prepare-card.ps1" > "$S/kit17/prepare-card.ps1"; cp "$O/linux-r16/format-card-fat32.ps1" "$S/kit17/"
python - "$S" <<'PY'
import shutil, sys
from pathlib import Path
S = Path(sys.argv[1]); O = Path(r'Z:\proshivka\линукс\out')
for src, dst in ((S / 'kit17', O / 'linux-r17'), (S / 'rel17/bundle', O / 'release-sapp2-r17')):
    dst.mkdir(exist_ok=True)
    for f in src.iterdir(): shutil.copyfile(f, dst / f.name)
    print(dst.name, len(list(dst.iterdir())))
PY
python test_sapp_linux.py 2>&1 | tail -2
