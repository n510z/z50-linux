"""Make test_speaker33d_sim.py from linux3/tools/test_audio_speaker33.py (the Unicorn harness
of the v32 helper: simulated GPIO, SIO6, WM8962, clock and IF0 pages, 26 cases).

Added: /dev/z50pcm. DMA=0 -> open fails with ENOENT, so speaker33d must fall back to the
PIO loop and pass every original case unchanged. DMA=1 -> a model of z50_pcm_dma.c:
START/STATUS/STOP ioctls and word writes, each word checked like a PIO word on IF0.

usage: python -B make_harness33d.py <test_audio_speaker33.py> <out.py>
then:  python -B <out.py> <speaker binary> 0|1
"""
import sys
from pathlib import Path

EDITS = [
    ("initial=state.copy();ticks=[];music=[];reads=[]",
     "initial=state.copy();ticks=[];music=[];reads=[];dma=[];dmastate=[]"),
    ("  if op==97:assert (a,b,c)==(0,0,0xfffffff8);ret=0",
     "  if op==97:assert (a,b)==(0,0) and (c==0xfffffff8 or (c==0 and dmastate==['start']));ret=0"),
    ("   assert (a,b,c)==(0,4,2048)\n",
     "   assert (a,b)==(0,4) and (c==2048 or (c==0 and dmastate==['start']))\n"),
    ("  elif op==5:\n   assert m.mem_read(a,9)==b'/dev/mem\\x00'\n   ret=4\n",
     "  elif op==5 and bytes(m.mem_read(a,12))==b'/dev/z50pcm\\x00':\n"
     "   assert b==0x80001 and not dmastate\n"
     "   dmastate.append('open');ret=5 if DMA else 0xfffffffe\n"
     "  elif op==5:\n   assert m.mem_read(a,9)==b'/dev/mem\\x00'\n   ret=4\n"
     "  elif op==54:\n"
     "   assert a==5 and DMA\n"
     "   if b==0x7a50:\n"
     "    assert dmastate==['open'] and state[0x31]==0xc4 and state[0x231]&32;dmastate[:]=['start'];ret=0\n"
     "   elif b==0x80247a52:\n"
     "    assert dmastate==['start'];hw=max(0,len(dma)-1024)\n"
     "    for i,v in enumerate((hw,len(dma),hw//256,hw//256,0,0,0,0,1)):w(c+4*i,v)\n"
     "    ret=0\n"
     "   elif b==0x7a51:\n"
     "    assert dmastate==['start'];dmastate[:]=['stop'];ret=0\n"
     "   else:raise ValueError(b)\n"
     "  elif op==6:\n"
     "   assert a==5 and dmastate in (['open'],['stop']);dmastate.append('closed');ret=0\n"
     "  elif op==4 and a==5:\n"
     "   assert dmastate==['start'] and c%4==0 and 0<c<=2560\n"
     "   assert state[0x31]==0xc4 and state[0x28]==0x6f and state[0x1a]==0x190 and state[0x231]&32\n"
     "   assert state[0x69]==0xb0 and state[0x63]==2 and state[0x6b]==0x3f and state[0x6d]==0xc3\n"
     "   for v in struct.unpack('<%dI'%(c//4),m.mem_read(b,c)):\n"
     "    assert v>>16==v&65535 and abs(((v&65535)^32768)-32768)<=7700\n"
     "    dma.append(v)\n"
     "   ret=c\n"),
    (" if case==\"slow\":\n  assert int(lines[11].split()[1],16)==19*512 and 9200<len(music)<9690,(len(music),lines[11])\n",
     " if DMA and dmastate:assert dmastate==['stop','closed'],dmastate\n"
     " if DMA and music:raise AssertionError('PIO music on the DMA path')\n"
     " music=music or dma\n"
     " if case==\"slow\":\n  assert int(lines[11].split()[1],16)==19*512 and 9200<len(music)<(10300 if DMA else 9690),(len(music),lines[11])\n"),
    (" print('SIMULATED',case,lines[:1])",
     " print('SIMULATED','DMA' if DMA else 'PIO',case,lines[:1],len(music),'words',lines[10] if DMA and dma else '')"),
    ("if __name__=='__main__':\n", "if __name__=='__main__':\n DMA=int(sys.argv[2])\n"),
    # the simulated codec raises its thermal flag once sound is playing, by PIO or by DMA
    ("if case=='thermal' and k==0x802f and music:rx=1", "if case=='thermal' and k==0x802f and (music or dma):rx=1"),
]


def main(src, out):
    t = Path(src).read_text(encoding='utf8')
    for old, new in EDITS:
        n = t.count(old)
        if n != 1:
            raise SystemExit(f'expected 1 match, found {n}: {old[:60]!r}')
        t = t.replace(old, new)
    Path(out).write_text('DMA=0\n' + t, encoding='utf8', newline='\n')
    print('wrote', out)


if __name__ == '__main__':
    main(*sys.argv[1:])
