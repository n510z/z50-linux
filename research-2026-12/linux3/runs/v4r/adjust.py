from pathlib import Path
import shutil
lab=Path("runs/v4r")
for folder,label in [('boot','failed'),('boot/backup-v4-hs','failed-hs')]:
    dst=lab/label
    dst.mkdir(exist_ok=True)
    for name in ['ZIMAGE','INITRD.GZ','LNXSTG.BIN','SAPP.BIN','Z50.DTB','LNXSTG_BASE.BIN','SAPP_BASE.BIN','board-linux3.dts','boot_info.json']:
        f=Path(folder)/name
        if not (dst/name).exists():shutil.copyfile(f,dst/name)
p=Path("tools/build_v4.py")
shutil.copyfile(p,lab/'build_v4.before')
s=p.read_text()
s=s.replace('def verify(folder):','''# The SRAM relocator has a second, independent full-image literal plus
# one CRC per 64 KiB, including the short final chunk. Layout is pinned
# to the v3d stage, five region records at 0x1b30.
CHUNKS=0x1b30+5*20
FULL=0x1e58
def kernel_table(k):
    return b''.join(struct.pack('<I',zlib.crc32(k[i:i+65536])) for i in range(0,len(k),65536))

def check_kernel(stage,k):
    table=kernel_table(k)
    demand(len(table)==129*4 and u32(stage,0x1b34)==0x80008000,'kernel descriptor layout')
    demand(u32(stage,0x868)==u32(stage,0x1b38)==len(k),'kernel length')
    demand(u32(stage,0x86c)==zlib.crc32(k),'file CRC')
    for j in range(0,len(table),4):
        demand(u32(stage,CHUNKS+j)==u32(table,j),f'kernel chunk CRC {j//4}')
    demand(u32(stage,FULL)==zlib.crc32(k),'relocated kernel CRC')

def relocation_edits(d):
    # The alternate-bank path writes individual bytes to the DTB. Longer
    # bootargs move the memory node. Locate the fields by their actual data.
    mem=b'memory@80000000\\\\0'
    cells=struct.pack('>II',0x80000000,0x80000000)
    demand(d.count(mem)==d.count(cells)==1,'ambiguous memory layout')
    name=d.index(mem)+7
    reg=d.index(cells)
    return [(0x1a3e,name),(0x1a44,reg),(0x1a4a,reg+4),(0x1a50,0xe0),(0x1a56,0xf0),
            (0x1a68,name+1),(0x1a6e,reg),(0x1a74,reg+4)]

def check_layout(stage,d):
    for pc,offset in relocation_edits(d):
        demand(offset<4096 and u32(stage,pc)==0x1000f882+(offset<<16),f'DTB relocation at {pc:#x}')

def patch_kernel(stage,k,d):
    old=(OLD/'ZIMAGE').read_bytes()
    check_kernel(stage,old)
    check_layout(stage,(OLD/'Z50.DTB').read_bytes())
    table=kernel_table(k)
    demand(len(k)==len(old),'new kernel needs new stage layout')
    stage[CHUNKS:CHUNKS+len(table)]=table
    for off in (0x86c,FULL):struct.pack_into('<I',stage,off,zlib.crc32(k))
    for pc,offset in relocation_edits(d):
        demand(offset<4096,'DTB field outside Thumb immediate range')
        struct.pack_into('<H',stage,pc+2,0x1000|offset)
    check_kernel(stage,k)
    check_layout(stage,d)

def check_stage(k,r,s,l,d):
    check_kernel(l,k)
    check_layout(l,d)
    for a,m,b in [(0x868,0x1b38,k),(0x87c,0x1b74,d),(0x890,0x1b88,r)]:
        demand((u32(l,a),u32(l,m),u32(l,a+4))==(len(b),len(b),zlib.crc32(b)),'CRC '+hex(a))
    demand(u32(s,0x180)==sum(i for i, in struct.iter_unpack('<I',l))&0xffffffff,'SAPP sum')

def verify(folder):''')
a=s.index('    for a,m,b in',s.index('def verify(folder):'))
s=s[:a]+'''    check_stage(k,r,s,l,d)
    if (folder/'LNXSTG_BASE.BIN').is_file():
        check_stage(k,r,(folder/'SAPP_BASE.BIN').read_bytes(),(folder/'LNXSTG_BASE.BIN').read_bytes(),d)
'''+s[s.index('    return {n:sha(b)',a):]
s=s.replace("        struct.pack_into('<I',a,0x86c,zlib.crc32(k))","        patch_kernel(a,k,d)")
s=s.replace("info['version']=version","info['version']=version.replace('v4','v4r',1)")
p.write_text(s,newline='\n')
