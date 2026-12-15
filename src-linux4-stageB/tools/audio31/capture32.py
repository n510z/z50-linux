"""QEMU-only sink. No MMIO. Count the samples emitted by the actual Snes9x build."""
import array,os,socket,sys
path='/run/z50-control/pcm31'
volume='/run/z50-control/volume33'
fd=os.open(volume,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o660)
os.fchown(fd,0,1000)
os.fchmod(fd,0o660)
levels=[20,0,10,20]
stage=start=0
peaks=[0]*4
os.pwrite(fd,bytes([levels[stage]]),0)
with socket.socket(socket.AF_UNIX,socket.SOCK_SEQPACKET) as s:
    s.bind(path)
    os.chown(path,0,1000)
    os.chmod(path,0o660)
    s.listen(1)
    s.settimeout(45)
    c,_=s.accept()
    samples=active=changes=prev=peak=0
    with c:
        c.settimeout(30)
        while True:
            packet=c.recv(1026)
            if not packet:break
            if len(packet)%2 or len(packet)>1024:raise ValueError(len(packet))
            for v in array.array('h',packet):
                active+=v!=0
                changes+=(v<0)!=(prev<0)
                prev=v
                peak=max(peak,abs(v))
                if samples-start>=4096:peaks[stage]=max(peaks[stage],abs(v))
                samples+=1
            if samples-start>=8192 and stage<len(levels)-1:
                stage+=1
                start=samples
                os.pwrite(fd,bytes([levels[stage]]),0)
    print('SNES32 samples=%d active=%d signs=%d peak=%d'%(samples,active,changes,peak),flush=True)
    if active<1000 or changes<100 or peak>8192:sys.exit(1)
    os.close(fd)
    print('VOLUME33 levels',levels,'peaks',peaks,flush=True)
    assert peaks[1]==0 and peaks[2]>100 and all(1.8*peaks[2]<p<2.2*peaks[2] for p in (peaks[0],peaks[3])),peaks
    print('VOLUME33-PASS',flush=True)
    print('SNES-PCM32-PASS',flush=True)
