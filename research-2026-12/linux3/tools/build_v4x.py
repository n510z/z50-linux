"""Z50 v4x. Pin the v4w card, keep its Image, SD mode and ROM interface."""
from build_v4 import *
from build_v3d import pack
from early_v4w import patch,asm,br
import shutil
X=ROOT/'runs/v4x'
W=ROOT/'runs/v4w/release'
DEST=X/'release'
def adjust(stage,sapp,k,r):
    # POST already has an independent kernel CRC. The last region is
    # immutable initramfs, also checked at load. Do not learn a *new*
    # checksum from potentially damaged bytes during the second pass.
    # Keep snapshots of the live mailbox, service and mutable DTB.
    patch(stage,0x16d4,asm('adr.w r8,#0x1b30; movs r6,#5',0x16d4),
          asm('adr.w r8,#0x1b44; movs r6,#3',0x16d4))
    assert stage[0x1b3c:0x1b44]==bytes(8) and stage[0x1b8c:0x1b94]==bytes(8)
    for off,data in ((0x1b3c,k),(0x1b8c,r)):
        struct.pack_into('<I',stage,off,zlib.crc32(data))
        stage[off+4:off+8]=data[:4]
    # In the legacy search reject an impossible candidate by its first
    # word before spending seconds on the rest. A match still requires
    # the entire CRC. Never filter the independent 64 KiB recovery loop.
    pc=0x20a0
    ext=asm("""
        ldr r0,[r4]
        ldr.w r1,[r8,#16]
        cmp r0,r1
        beq matched
        b.w #0x1830
    matched:
        str r4,[r7,#40]
        mov r0,r4
        b.w #0x1824
    """,pc)
    from early_v4w import md
    assert [int(i.op_str[1:],0) for i in md.disasm(ext,pc) if i.mnemonic=='b.w']==[0x1830,0x1824]
    assert len(ext)<=24
    patch(stage,len(stage)-24,bytes(24),ext.ljust(24,b'\0'))
    patch(stage,0x1820,asm('str r4,[r7,#40];mov r0,r4',0x1820),br(0x1820,pc,'b.w'))
    struct.pack_into('<I',sapp,0x180,sum(i for i, in struct.iter_unpack('<I',stage))&0xffffffff)
def build(version="v4x",dest=DEST,movie_path=X/"movie",pkg="APPS4X.BIN",stage_filter=None):
    DEST=dest
    prev=verify(W)
    demand(prev['LNXSTG.BIN'].startswith('b6dd37c5cdf97fea') and prev['INITRD.GZ'].startswith('18af5e50a9ee67d3'),'v4w baseline')
    DEST.mkdir(exist_ok=True)
    for name in ('ZIMAGE','WIFI4V.BIN','SURF4V.TGZ'):
        shutil.copyfile(W/name,DEST/name)
    k=(W/'ZIMAGE').read_bytes()
    base=(W/'INITRD.GZ').read_bytes()
    pre='etc/z50-desktop/'
    meta=json.loads((W/'boot_info.json').read_text())
    files={n:b for n,_,b in records(gzip.decompress(base))}
    apps=json.loads(files[pre+'apps-manifest'])
    old=(W/'APPS4W.BIN').read_bytes()
    assert sha(old)==apps['SHA256'] and [f['Path'] for f in apps['Files']]==['/'+pre+'bluetoothd','/'+pre+'movie']
    init,media,movie=(p.read_bytes() for p in (SRC/'init',LAB/'media',movie_path))
    assert all(b.startswith(b'\x7fELF') and b[18:20]==b'\x28\x00' for b in (init,media,movie))
    assert pkg.encode() in init and ('stage=init.version '+version).encode() in init
    new=old[:apps['Files'][0]['Size']]+movie
    apps['Files'][1]['Size']=len(movie)
    apps['SHA256']=sha(new)
    (DEST/pkg).write_bytes(new)
    ram=pack(base,{'init':init,pre+'media':media,pre+'apps-manifest':json.dumps(apps).encode()})
    (DEST/'INITRD.GZ').write_bytes(ram)
    d=bytearray((W/'Z50.DTB').read_bytes())
    struct.pack_into('>I',d,0xf0,0xa8100000+len(ram))
    (DEST/'Z50.DTB').write_bytes(d)
    (DEST/'board-linux3.dts').write_text(re.sub(r'initrd-end=<0x[0-9a-f]+>',f'initrd-end=<{0xa8100000+len(ram):#x}>',(W/'board-linux3.dts').read_text()))
    for suffix in ('','_BASE'):
        st,sp='LNXSTG'+suffix+'.BIN','SAPP'+suffix+'.BIN'
        a,b=bytearray((W/st).read_bytes()),bytearray((W/sp).read_bytes())
        patch_chain(d,ram,a,b)
        adjust(a,b,k,ram)
        if stage_filter:stage_filter(a,b)
        (DEST/st).write_bytes(a)
        (DEST/sp).write_bytes(b)
    meta={a:b for a,b in meta.items() if not a.startswith('APPS4W_')}
    meta['version']=version
    for name in NAMES+[pkg,'LNXSTG_BASE.BIN','SAPP_BASE.BIN']:
        tag={'ZIMAGE':'Image','Z50.DTB':'DTB'}.get(name,Path(name).stem)
        data=(DEST/name).read_bytes()
        meta[tag+'_bytes']=len(data)
        meta[tag+'_sha256']=sha(data)
    (DEST/'boot_info.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(verify(DEST),apps['SHA256'])
if __name__=='__main__':build()
