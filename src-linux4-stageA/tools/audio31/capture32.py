"""QEMU-only sink. No MMIO. Count the samples emitted by the actual Snes9x build."""
import array,os,socket,sys
path='/run/z50-control/pcm31'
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
                samples+=1
    print('SNES32 samples=%d active=%d signs=%d peak=%d'%(samples,active,changes,peak),flush=True)
    if active<1000 or changes<100 or peak>8192:sys.exit(1)
    print('SNES-PCM32-PASS',flush=True)
