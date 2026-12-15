set -e
S="%USERPROFILE%/AppData/Local/Temp/claude/88b31bbebdeb2369/8f7ba43e-ccce-40ee-af40-24d125673a68/scratchpad"; O="Z:/proshivka/линукс/out"
cd "$S"; rm -rf rel10 kit10 && mkdir rel10 && tar xf share/up/bundle.tar -C rel10
grep -c z50_usb_bringup rel10/bundle/z50-stage-led.patch
cd "Z:/proshivka/линукс/sapp" && python build_sapp_linux.py "$S/rel10/bundle" "$S/kit10" | tail -7
timeout 1500 python run_kernel_unicorn.py "$S/kit10" > "$S/kit10/unicorn-run.txt" 2>&1 || true
head -c 150 "$S/kit10/unicorn-run.txt"; echo
grep -aE "SD read with|USB accesses" "$S/kit10/unicorn-run.txt" | cut -c1-600
grep -a "z50: usb\|Run /init" "$S/kit10/unicorn-run.txt" | head -12
sed 's/linux-r9/linux-r10/g' "$O/linux-r9/prepare-card.ps1" > "$S/kit10/prepare-card.ps1"; cp "$O/linux-r9/format-card-fat32.ps1" "$S/kit10/"
python - "$S" <<'PY'
import shutil, sys
from pathlib import Path
S = Path(sys.argv[1]); O = Path(r'Z:\proshivka\линукс\out')
for src, dst in ((S / 'kit10', O / 'linux-r10'), (S / 'rel10/bundle', O / 'release-sapp2-r10')):
    dst.mkdir(exist_ok=True)
    for f in src.iterdir(): shutil.copyfile(f, dst / f.name)
    print(dst.name, len(list(dst.iterdir())))
PY
python test_sapp_linux.py 2>&1 | tail -2
