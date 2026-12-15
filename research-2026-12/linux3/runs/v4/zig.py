from pathlib import Path
import urllib.request,zipfile,hashlib
f=Path('zig.whl')
if not f.exists():urllib.request.urlretrieve("https://files.pythonhosted.org/packages/e0/0c/66f4710aedf5544e15779ff9c6e770322986e15daf9299b1a4df0be19e09/ziglang-0.13.0-py3-none-win_amd64.whl",f)
assert hashlib.sha256(f.read_bytes()).hexdigest()=="b64b2aa936ebbfeecfbb2611df331a5474edebe1246b98c2f56d6ae4d58b71fc"
z=zipfile.ZipFile(f)
for n in z.namelist():
 if n.startswith(('ziglang/zig.exe','ziglang/lib/include/','ziglang/lib/libc/include/generic-glibc/','ziglang/lib/libc/include/arm-linux','ziglang/lib/libc/include/any-linux','ziglang/lib/libc/include/arm-','ziglang/lib/std/std.zig','ziglang/lib/libc/glibc/','ziglang/lib/libc/include/generic-linux')):z.extract(n)
