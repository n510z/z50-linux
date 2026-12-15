"""Build v4 from pinned v3d and locally rebuilt executables. Never touch a card."""
from early_v4u import fast_boot
from build_v3d import ROOT, BOOT, SRC, records, sha, check_init, patch_chain, u32
import gzip, struct, zlib, json, re
from pathlib import Path
OLD=BOOT/'backup-v3d'
LAB=ROOT/'runs/v4'
OUT=LAB/'release'
NAMES=['ZIMAGE','INITRD.GZ','SAPP.BIN','LNXSTG.BIN','Z50.DTB']
def demand(cond,what):
    if not cond: raise ValueError(what)
def kernel():
    data=bytearray((OLD/'ZIMAGE').read_bytes())
    demand(sha(data)=='c4503ec338fcb0ba8580dc190bfc548dcce99717bd796b605c85595c2721c17e','v3d kernel')
    table=(OLD/'System.map').read_text()
    for addr,symbol in [('c05f402c','z50_boot_stage.part.0'),('c05f37d4','z50_wait_ms')]:
        demand(addr+' t '+symbol+'\n' in table,symbol)
    # Equivalent to changing three delay arguments in z50-stages.c.
    # Verify opcodes AND each adjacent branch to z50_wait_ms.
    for addr,old,new in [(0xc05f409c,0xe3a000c8,20),(0xc05f40b0,0xe3a00f4b,30),(0xc05f40c4,0xe30005dc,150)]:
        pos=addr-0xc0008000
        op,branch=struct.unpack_from('<II',data,pos)
        demand(op==old and branch>>24==(0xea if new==150 else 0xeb) and
               addr+12+4*((branch&0xffffff)-(1<<24))==0xc05f37d4,'LED call site')
        struct.pack_into('<I',data,pos,0xe3a00000+new)
    return bytes(data)
def initramfs():
    base=(OLD/'INITRD.GZ').read_bytes()
    demand(sha(base)=='8cdb6953e424934a5574fdd4510afc02ff3c59ff8cd315990212736ec71cac5b','v3d CPIO')
    edits={'init':(SRC/'init').read_bytes()}
    check_init(edits['init'], drawn_splash=True)
    demand(b"stage=init.version v4w" in edits["init"] and b"WIFI4V.BIN" in edits["init"],"v4w init")
    pre='etc/z50-desktop/'
    for name in ['jwmrc','mount.sh','session.sh','browser.py','input.py']:
        edits[pre+name]=(SRC/name).read_text(encoding='utf8').encode()
    blob=bytearray()
    # Static busybox + Go init cover SD, LCD, X mounts and USB. Only
    # iw and wpa_* use the initramfs dynamic linker and libraries.
    payload=bytearray()
    manifest=[]
    apps={}
    for name,h,b in records(gzip.decompress(base)):
        if (name.startswith('lib/') and '/' not in name[4:] and '.so.' in name) or name in ('usr/sbin/iw','sbin/wpa_cli','sbin/wpa_supplicant'):
            demand(b.startswith(b'\x7fELF') and 0<len(b)<4000000,name)
            manifest.append(dict(Path='/'+name,Size=len(b)))
            payload.extend(b)
            continue
        if name==pre+'bluetoothd':
            apps[name]=b
            continue
        if name=='TRAILER!!!':
            apps[pre+'movie']=(LAB.parent/'v4w/movie').read_bytes()
            demand(len(apps)==2 and all(b[:4]==b'\x7fELF' and b[18:20]==b'\x28\0' for b in apps.values()),'ARM apps')
            data=b''.join(apps.values())
            appmeta=json.dumps(dict(SHA256=sha(data),Files=[dict(Path='/'+n,Size=len(b)) for n,b in apps.items()])).encode()
            (OUT/'APPS4W.BIN').write_bytes(data)
            print('APPS4W.BIN',len(data),sha(data))
            demand(12000000<len(payload)<18000000,'wireless payload')
            OUT.mkdir(exist_ok=True)
            (OUT/'WIFI4V.BIN').write_bytes(payload)
            surf=(LAB.parent/'v4v/SURF4V.TGZ').read_bytes()
            demand(sha(surf)=='4fb8d52310db970c88fc7214c92de69ab1724ab37356c6188cb74c775c4ec475','NetSurf bundle')
            (OUT/'SURF4V.TGZ').write_bytes(surf)
            compile(edits[pre+'browser.py'],'browser.py','exec')
            meta=json.dumps(dict(SHA256=sha(payload),Files=manifest)).encode()
            print('WIFI4V.BIN',len(payload),sha(payload))
            for ino,item in enumerate(['wifi-manifest','surf','wifi_profile.py','quick','keys','input','apps-manifest','media','vlc-lite','reader'],900001):
                n=(pre+item).encode()+b'\0'
                body=meta if item=='wifi-manifest' else appmeta if item=='apps-manifest' else (SRC/item if item in ('vlc-lite','wifi_profile.py','surf') else LAB/item).read_bytes()
                if item=='wifi_profile.py':
                    compile(body,item,'exec')
                elif item in ('vlc-lite','surf'):
                    demand(body.startswith(b'#!/bin/sh\n'),item)
                elif item not in ('wifi-manifest','apps-manifest'):
                    demand(body[:4]==b'\x7fELF' and body[18:20]==b'\x28\0',item)
                blob.extend(b'070701'+b''.join(b'%08X'%v for v in (ino,0o100755,0,0,1,0,len(body),0,0,0,0,len(n),0))+n)
                blob.extend(bytes(-len(blob)%4)+body+bytes(-len(body)%4))
                edits[pre+item]=body
        if name in edits:
            b=edits[name]
            h=h[:54]+b'%08X'%len(b)+h[62:]
        blob.extend(h+b+bytes(-len(b)%4))
    blob.extend(bytes(-len(blob)%512))
    stream=gzip.compress(blob,compresslevel=6,mtime=0)
    unpacked={n:b for n,_,b in records(gzip.decompress(stream))}
    demand(all(unpacked[n]==b for n,b in edits.items()),'v4 cpio roundtrip')
    return stream
# The SRAM relocator has a second, independent full-image literal plus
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
    demand(struct.unpack_from('>I',d,0xe0)[0]==0xa8100000,'unexpected initrd start layout')
    mem=b'memory@80000000\0'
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
    if l[0x16d4:0x16da]==bytes.fromhex('0ff26c480326'):
        for off,blob in ((0x1b3c,k),(0x1b8c,r)):
            demand(l[off:off+8]==struct.pack('<I',zlib.crc32(blob))+blob[:4],'immutable POST '+hex(off))
    check_layout(l,d)
    for a,m,b in [(0x868,0x1b38,k),(0x87c,0x1b74,d),(0x890,0x1b88,r)]:
        demand((u32(l,a),u32(l,m),u32(l,a+4))==(len(b),len(b),zlib.crc32(b)),'CRC '+hex(a))
    demand(u32(s,0x180)==sum(i for i, in struct.iter_unpack('<I',l))&0xffffffff,'SAPP sum')

def verify(folder):
    k,r,s,l,d=map(lambda n:(folder/n).read_bytes(),NAMES)
    demand(k==kernel() and len(r)<=0xf00000 and struct.unpack_from('>I',d,0xf0)[0]==0xa8100000+len(r),'boot ranges')
    check_stage(k,r,s,l,d)
    if (folder/'LNXSTG_BASE.BIN').is_file():
        check_stage(k,r,(folder/'SAPP_BASE.BIN').read_bytes(),(folder/'LNXSTG_BASE.BIN').read_bytes(),d)
    return {n:sha(b) for n,b in zip(NAMES,[k,r,s,l,d])}
def package(dest,k,r,d,version):
    dest.mkdir(exist_ok=True)
    struct.pack_into('>I',d,0xf0,0xa8100000+len(r))
    (dest/'ZIMAGE').write_bytes(k)
    (dest/'Z50.DTB').write_bytes(d)
    (dest/'INITRD.GZ').write_bytes(r)
    for suffix in ['','_BASE']:
        st,sp='LNXSTG'+suffix+'.BIN','SAPP'+suffix+'.BIN'
        a,b=bytearray((OLD/st).read_bytes()),bytearray((OLD/sp).read_bytes())
        demand(u32(a,0x868)==len(k) and u32(a,0x1b38)==len(k),'kernel length')
        patch_kernel(a,k,d)
        fast_boot(a)
        patch_chain(d,r,a,b)
        (dest/st).write_bytes(a)
        (dest/sp).write_bytes(b)
    info=json.loads((OLD/'boot_info.json').read_text())
    info['version']=version.replace('v4','v4w',1)
    for name in NAMES+['APPS4W.BIN','SURF4V.TGZ','WIFI4V.BIN','LNXSTG_BASE.BIN','SAPP_BASE.BIN']:
        tag={'ZIMAGE':'Image','Z50.DTB':'DTB'}.get(name,Path(name).stem)
        data=(dest/name).read_bytes()
        info[tag+'_bytes']=len(data)
        info[tag+'_sha256']=sha(data)
    (dest/'boot_info.json').write_text(json.dumps(info,indent=2)+'\n')
    print(info['version'],verify(dest))
if __name__=='__main__':
    k,r=kernel(),initramfs()
    package(OUT,k,r,bytearray((OLD/'Z50.DTB').read_bytes()),'v4')
    (OUT/'board-linux3.dts').write_text(re.sub(r'initrd-end=<0x[0-9a-f]+>',f'initrd-end=<{0xa8100000+len(r):#x}>',(OLD/'board-linux3.dts').read_text()))
