"""Original diagnostic LoROM. Send a looping BRR waveform using the SPC IPL."""
def tone():
    rom=bytearray([0xea])*32768
    # ARAM $0200 code, $0300 directory, $0310 looping waveform.
    dsp=[(0x6c,0x20),(0x5d,3),(0xc,100),(0x1c,100),(0x5c,0),
         (0,100),(1,100),(2,0),(3,4),(4,0),(5,0),(7,112),(0x4c,1)]
    spc=b''.join(bytes([0x8f,r,0xf2,0x8f,v,0xf3]) for r,v in dsp)+bytes.fromhex('2f fe')
    # Upload to $0280 instead, so length fits one 8-bit sequence.
    payload=spc.ljust(128,b'\0')+bytes.fromhex('10 03 10 03').ljust(16,b'\0')+bytes.fromhex('a3 02 45 66 42 0e cb aa ce')
    code=bytearray([0x78])
    def send(reg,v):code.extend([0xa9,v,0x8d,reg,0x21])
    def wait(v):code.extend([0xad,0x40,0x21,0xc9,v,0xd0,0xf9])
    wait(0xaa)
    send(0x42,0x80);send(0x43,2);send(0x41,1);send(0x40,0xcc);wait(0xcc)
    for i,b in enumerate(payload):
        send(0x41,b);send(0x40,i);wait(i)
    send(0x42,0x80);send(0x43,2);send(0x41,0);send(0x40,len(payload)+1)
    code.extend([0x80,0xfe])
    rom[:len(code)]=code
    rom[0x7fc0:0x7fd5]=b'Z50 PCM TEST'.ljust(21,b' ')
    rom[0x7fd5:0x7fe0]=bytes([0x20,0,5,0,2,1,0,255,255,0,0])
    for off in range(0x7fe0,0x8000,2):rom[off:off+2]=bytes([0,128])
    return bytes(rom)
