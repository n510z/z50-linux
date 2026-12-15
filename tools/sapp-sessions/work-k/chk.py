import importlib.util, json
spec = importlib.util.spec_from_file_location('rel', r'Z:\proshivka\линукс\release.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
facts = json.load(open(r'Z:\proshivka\линукс\sapp\sapp1-layout.json', encoding='utf-8-sig'))
d, _ = m.tree('sapp2', facts, {'zImage': 1560344, 'kernel': 0x400000, 'initramfs': 849670, 'dtb': 1100})
i = d.index('cpus {'); print(d[i:i + 420]); j = d.index('bootargs'); print(d[j:j + 200]); print(d[d.index('timer'):][:200])
