"""v4z, packaged offline. Pin the boot layout before accepting a new Image."""
from build_v4y import *
from post_v4z import local_restore
from build_v4 import kernel_table,CHUNKS,FULL
Z=ROOT/'runs/v4z'
ZOUT=Z/'release'
def replace_kernel(l,s,k):
    table=kernel_table(k)
    demand(len(table)==129*4 and len(k)%4==0, 'different POST layout required')
    l[CHUNKS:CHUNKS+len(table)]=table
    for off in (0x868,0x1b38):struct.pack_into('<I',l,off,len(k))
    for off in (0x86c,0x1b3c,FULL):struct.pack_into('<I',l,off,zlib.crc32(k))
    l[0x1b40:0x1b44]=k[:4]
    struct.pack_into('<I',s,0x180,sum(v for v, in struct.iter_unpack('<I',l))&0xffffffff)
def verify_z(folder):
    k,r,s,l,d=[(folder/n).read_bytes() for n in NAMES]
    demand(k==(Z/'Image').read_bytes() and len(r)<=0xf00000 and struct.unpack_from('>I',d,0xf0)[0]==0xa8100000+len(r),'ranges')
    check_stage(k,r,s,l,d)
    check_stage(k,r,(folder/'SAPP_BASE.BIN').read_bytes(),(folder/'LNXSTG_BASE.BIN').read_bytes(),d)
    meta=json.loads((folder/'boot_info.json').read_text())
    for n in NAMES+['APPS4Z.BIN','WIFI4V.BIN','SURF4V.TGZ']:
        tag={'ZIMAGE':'Image','Z50.DTB':'DTB'}.get(n,Path(n).stem)
        demand(meta[tag+'_sha256']==sha((folder/n).read_bytes()),n)
    return {n:sha(b) for n,b in zip(NAMES,[k,r,s,l,d])}
def build(dest=ZOUT,version="v4z",movie_path=Z/"movie",pkg="APPS4Z.BIN"):
    DEST=dest
    prev=verify(W)
    demand(prev['LNXSTG.BIN'].startswith('b6dd37c5cdf97fea') and prev['INITRD.GZ'].startswith('18af5e50a9ee67d3'),'v4w baseline')
    DEST.mkdir(exist_ok=True)
    for name in ('WIFI4V.BIN','SURF4V.TGZ'):
        shutil.copyfile(W/name,DEST/name)
    k=(Z/'Image').read_bytes()
    demand(b'bank event=' in k and b'START patch rc=' in k and b'z50-h264 linux3 ready' in k, 'missing driver')
    (DEST/'ZIMAGE').write_bytes(k)
    for filename in ('System.map','kernel-linux3.config'):shutil.copyfile(Z/filename,DEST/filename)
    base=(W/'INITRD.GZ').read_bytes()
    pre='etc/z50-desktop/'
    meta=json.loads((W/'boot_info.json').read_text())
    files={n:b for n,_,b in records(gzip.decompress(base))}
    apps=json.loads(files[pre+'apps-manifest'])
    old=(W/'APPS4W.BIN').read_bytes()
    assert sha(old)==apps['SHA256'] and [f['Path'] for f in apps['Files']]==['/'+pre+'bluetoothd','/'+pre+'movie']
    init,media,movie=(p.read_bytes() for p in (Z/'init',Z/'media',movie_path))
    assert all(b.startswith(b'\x7fELF') and b[18:20]==b'\x28\x00' for b in (init,media,movie))
    assert pkg.encode() in init and ('stage=init.version '+version).encode() in init
    new=old[:apps['Files'][0]['Size']]+movie
    apps['Files'][1]['Size']=len(movie)
    apps['SHA256']=sha(new)
    (DEST/pkg).write_bytes(new)
    from retro1.native import extend
    retroApp=(ROOT/'runs/retro1/retro').read_bytes()
    archive=(ROOT/'runs/retro1/PLAYER.TGZ').read_bytes()
    mount,menu=extend(files[pre+'mount.sh'].decode(),files[pre+'jwmrc'].decode(),retroApp,archive)
    from retro1.lang27 import localize
    changes=localize(ROOT,pre,mount,menu,files[pre+'browser.py'].decode())
    launcher=files[pre+'launch.sh'].decode()
    session=files[pre+'session.sh'].decode()
    hook=(ROOT/'tools/retro1/panel-launch.sh').read_text(encoding='utf8')
    assert 'cold=0' in launcher and 'stamp xvfb' in session
    changes[pre+'launch.sh']=launcher.replace('cold=0',hook+'\ncold=0',1).encode()
    changes[pre+'session.sh']=session.replace('stamp xvfb','stamp xvfb\nsh /opt/z50/launch.sh panels33 &',1).encode()
    assert changes.keys()<=files.keys()
    ram=pack(base,{'init':init,pre+'apps-manifest':json.dumps(apps).encode(),**changes})
    (DEST/'INITRD.GZ').write_bytes(ram)
    from add_dtb_node import main as add_pcm
    add_pcm(W/'Z50.DTB',DEST/'Z50.DTB','--no-irq')
    d=bytearray((DEST/'Z50.DTB').read_bytes())
    demand(len(d)<4096 and d.count(b'nikon,z50-pcm-dma\0')==1,'DTB for 33B')
    struct.pack_into('>I',d,0xf0,0xa8100000+len(ram))
    (DEST/'Z50.DTB').write_bytes(d)
    (DEST/'board-linux3.dts').write_text(re.sub(r'initrd-end=<0x[0-9a-f]+>',f'initrd-end=<{0xa8100000+len(ram):#x}>',(W/'board-linux3.dts').read_text()))
    with (DEST/'board-linux3.dts').open('a',encoding='ascii') as f:
        f.write('\n'+(ROOT/'kernel/z50-pcm-dma.dtsi').read_text(encoding='ascii'))
    for suffix in ('','_BASE'):
        st,sp='LNXSTG'+suffix+'.BIN','SAPP'+suffix+'.BIN'
        a,b=bytearray((W/st).read_bytes()),bytearray((W/sp).read_bytes())
        patch_chain(d,ram,a,b)
        adjust(a,b,k,ram)
        sub_sector(a,b)
        replace_kernel(a,b,k)
        local_restore(a,b)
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
    print(verify_z(DEST),apps['SHA256'])
if __name__=='__main__':build()
