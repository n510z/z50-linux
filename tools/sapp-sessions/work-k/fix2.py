from pathlib import Path
p=Path('k/bsl.py'); t=p.read_text(encoding='utf-8')
B=chr(92)
bad_text="b'Z50 KERNLOG v1\r\nempty: the kernel has not written here yet\r\n'"
if bad_text not in t: bad_text=bad_text.replace('\r\n','\n')
assert bad_text in t
t=t.replace(bad_text,"b'Z50 KERNLOG v1"+B+"nempty: the kernel has not written here yet"+B+"n'")
t=t.replace("b'\0'","b'"+B+"0'")
old=".word ' + ','.join(f'{v:#x}' for v in KLOG_NONCE) + '''"
assert old in t
t=t.replace(old,".word " + ','.join(f'{v:#x}' for v in (0x5a3c9e21, 0x0b7d4f66, 0xd2e81a93, 0x6c45b0f7)))
p.write_text(t,encoding='utf-8')
