set -e
S="%USERPROFILE%/AppData/Local/Temp/claude/88b31bbebdeb2369/8f7ba43e-ccce-40ee-af40-24d125673a68/scratchpad"; O="Z:/proshivka/линукс/out"
cd "$S"; rm -rf rel9 kit9 && mkdir rel9 && tar xf share/up/bundle.tar -C rel9
grep -c gate_keep rel9/bundle/z50-stage-led.patch
cd "Z:/proshivka/линукс/sapp" && python build_sapp_linux.py "$S/rel9/bundle" "$S/kit9" | tail -7
timeout 1500 python run_kernel_unicorn.py "$S/kit9" > "$S/kit9/unicorn-run.txt" 2>&1 || true
head -c 150 "$S/kit9/unicorn-run.txt"; echo
grep -aE "SD read with|USB accesses" "$S/kit9/unicorn-run.txt" | cut -c1-600
grep -a "z50: usb\|Run /init" "$S/kit9/unicorn-run.txt" | head -12
sed 's/linux-r8/linux-r9/g' "$O/linux-r8/prepare-card.ps1" > "$S/kit9/prepare-card.ps1"; cp "$O/linux-r8/format-card-fat32.ps1" "$S/kit9/"
python - "$S" <<'PY'
import shutil, sys
from pathlib import Path
S = Path(sys.argv[1]); O = Path(r'Z:\proshivka\линукс\out')
for src, dst in ((S / 'kit9', O / 'linux-r9'), (S / 'rel9/bundle', O / 'release-sapp2-r9')):
    dst.mkdir(exist_ok=True)
    for f in src.iterdir(): shutil.copyfile(f, dst / f.name)
    print(dst.name, len(list(dst.iterdir())))
PY
python test_sapp_linux.py 2>&1 | tail -2
