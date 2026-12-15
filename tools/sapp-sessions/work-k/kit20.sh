set -e
S="%USERPROFILE%/AppData/Local/Temp/claude/88b31bbebdeb2369/8f7ba43e-ccce-40ee-af40-24d125673a68/scratchpad"; O="Z:/proshivka/линукс/out"
cd "$S"; rm -rf rel20 kit20 && mkdir rel20 && tar xf share/up/bundle.tar -C rel20
grep -c z50_pll_fix rel20/bundle/z50-stage-led.patch
cd "Z:/proshivka/линукс/sapp" && python build_sapp_linux.py "$S/rel20/bundle" "$S/kit20" | tail -7
timeout 1500 python run_kernel_unicorn.py "$S/kit20" > "$S/kit20/unicorn-run.txt" 2>&1 || true
head -c 150 "$S/kit20/unicorn-run.txt"; echo
grep -aE "SD read with|USB accesses" "$S/kit20/unicorn-run.txt" | cut -c1-600
grep -a "z50: usb\|Run /init" "$S/kit20/unicorn-run.txt" | head -12
sed 's/linux-r17/linux-r20/g' "$O/linux-r17/prepare-card.ps1" > "$S/kit20/prepare-card.ps1"; cp "$O/linux-r17/format-card-fat32.ps1" "$S/kit20/"
python - "$S" <<'PY'
import shutil, sys
from pathlib import Path
S = Path(sys.argv[1]); O = Path(r'Z:\proshivka\линукс\out')
for src, dst in ((S / 'kit20', O / 'linux-r20'), (S / 'rel20/bundle', O / 'release-sapp2-r20')):
    dst.mkdir(exist_ok=True)
    for f in src.iterdir(): shutil.copyfile(f, dst / f.name)
    print(dst.name, len(list(dst.iterdir())))
PY
python test_sapp_linux.py 2>&1 | tail -2
