"""Offline only. Replay Z50 speaker scripts in the order used by the public Z6II port."""
from z50_audio_trace30 import d, play, table, json

class Codec(dict):
    def __setitem__(self, k, v):
        # R49 and R5 share DAC_MUTE. R49 bit 2 strobes the volume update.
        if k == 49:
            super().__setitem__(5,(self.get(5,24)&~8)|((v&16)>>1))
            v &= ~4
        if k == 5:
            super().__setitem__(49,(self.get(49,16)&~16)|((v&8)<<1))
        super().__setitem__(k,v)

def route():
    state=Codec({5:24,49:16,7:10,41:0,11:192,110:2})
    stages=[]
    for idx, pair in [(0,[0,0]),(22,[8,3]),(21,[7,3])]:
        t=table(idx,play[0],state)
        assert t['status']==0 and t['call']==pair and not t['reads_without_prior_write'],t
        snapshot={hex(k):hex(v) for k,v in state.items() if k in (5,7,8,10,11,26,40,41,49,51,99,105,107,108,110,155)}
        print(pair,snapshot)
        stages.append(dict(trace=t,registers=snapshot))
    (d/'s70r-route30.json').write_text(json.dumps(stages,indent=1))
    assert state[0x63]&2 and state[0x69]&128 and not state[5]&8
if __name__=='__main__':route()
