#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P4c: paired movement and animation on real MC68020 instructions with OS stubs.
The immutable P4a OS model and P4b independent image oracle are reused.
This does not simulate cycle-exact DMA or IRQ duration.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from test_m19_s3a3_copper_move16 import (
    Model, trajectory, decode_pair, all_motion_handoffs, MOVE_FRAMES,
    EX, GFX, STREAM, ODD, STREAM_BYTES, STREAM_TOTAL, HEAD, TAIL,
    SPRITE_BYTES, HANDOFF_Y, MAX_RETRIES, VP, UCL, LOF, DATA, DATA_STRIDE, CPR,
)
from test_m19_s3a3_copper_anim16 import pixels, expected_bodies

HOLD=8
IMAGES=tuple(pixels(i) for i in range(4))
BODIES=tuple(expected_bodies(i) for i in range(4))

def image_for(t):
    return (t//HOLD+1)%4

def addresses(t):
    return [STREAM,ODD]+([base+HEAD+4*row for row in range(16)
                          for base in (STREAM,ODD)] if t%HOLD==0 else [])

class CombinedModel(Model):
    def __init__(self,*args,**kwargs):
        self.publications=[]; self.images=[]; self.post_beam=None; self.overruns=0
        self.post_reads=0; self.frozen_copper=None; self.frozen_os=None
        super().__init__(*args,**kwargs)

    def on_write(self,u,access,p,n,v,user):
        if self.seen_overlay and STREAM<=p<STREAM+STREAM_TOTAL:
            assert self.irq and self.beam is not None and self.post_beam is None
            assert 0<=self.beam<=self.top+HANDOFF_Y-16
            t=len(self.motion_positions)
            assert self.motion_requested[-1]==trajectory(t)
            assert len(self.motion_requested)==t+1
            i=len(self.publish_writes)
            expected=addresses(t)
            assert i<len(expected) and n==4 and p==expected[i]
            if i<2:
                want=int.from_bytes(self.calibration,'big')|(0x80 if i else 0)
            else:
                row,member=divmod(i-2,2)
                want=int.from_bytes(BODIES[image_for(t)][member][row*4:row*4+4],'big')
            assert v==want,(t,i,hex(v),hex(want))
            self.publish_writes.append(p)
            return
        super().on_write(u,access,p,n,v,user)

    def os(self,u,pc,size,user):
        if pc not in self.vectors:
            return
        lib,off=self.vectors[pc]
        if (lib,off)==(GFX,426) and self.seen_overlay:
            assert len(self.motion_requested)==len(self.motion_positions)
        if (lib,off) not in ((EX,120),(EX,126),(GFX,384)):
            return super().os(u,pc,size,user)
        self.calls.append((lib,off))
        assert self.depth==0
        if (lib,off)==(EX,120):
            assert not self.irq and self.seen_overlay
            self.irq=True; self.beam=None; self.post_beam=None; self.publish_writes=[]
            if self.frozen_copper is None:
                self.frozen_copper=bytes(self.u.mem_read(LOF,4*self.r16(CPR+8)))
                self.frozen_os=tuple(bytes(self.u.mem_read(DATA+i*DATA_STRIDE,SPRITE_BYTES)) for i in (0,2,3,4,5,6,7))
            return
        assert self.irq
        t=len(self.motion_positions)
        limit=self.top+HANDOFF_Y-16
        if (lib,off)==(GFX,384):
            if self.beam is None:
                assert not self.publish_writes and len(self.motion_requested)==t+1
                self.beam_reads+=1
                late=(self.fault=='beamlate' or
                      (self.fault=='beamlateonce' and self.beam_reads==1) or
                      (self.fault=='beamlateplainonce' and self.beam_reads==2) or
                      (self.fault=='beamlateanimonce' and self.beam_reads==9) or
                      (self.fault=='beamlateafter' and t==8))
                self.beam=511 if self.fault=='beamoutside' else (limit+1 if late else (limit if self.fault=='beamlimit' else 4))
                if self.beam>limit:self.motion_late+=1
                self.ret(self.beam)
            else:
                assert self.post_beam is None and self.publish_writes==addresses(t)
                self.post_reads+=1
                self.post_beam=(limit+16 if self.fault=='afterlate' or
                                (self.fault=='afterplainlate' and t==1) or
                                (self.fault=='afteranimlate' and t==8) else
                                0 if self.fault=='afterwrap' else
                                limit+15 if self.fault=='afterlimit' else self.beam+1)
                self.ret(self.post_beam)
            return
        assert (lib,off)==(EX,126)
        if self.publish_writes:
            assert self.publish_writes==addresses(t) and self.post_beam is not None
            assert self.beam<=limit
            stream=bytes(self.u.mem_read(STREAM,STREAM_BYTES))
            odd=bytes(self.u.mem_read(ODD,STREAM_BYTES))
            assert stream[:HEAD]==self.calibration
            assert odd[:3]==stream[:3] and odd[3]==(stream[3]|0x80)
            x,y=trajectory(t)
            assert stream[0]==y+self.top and stream[2]==y+self.top+16
            assert (stream[1]*2+(stream[3]&1))==x+64
            assert stream[TAIL:]==self.stream_snapshot[TAIL:STREAM_BYTES]
            assert odd[TAIL:]==self.stream_snapshot[STREAM_BYTES+TAIL:]
            frame=image_for(t)
            assert (stream[HEAD:TAIL],odd[HEAD:TAIL])==BODIES[frame]
            if t%HOLD==0:
                assert decode_pair(stream,odd)==IMAGES[frame]
                self.images.append((t,frame,self.frames))
            else:
                assert stream[HEAD:TAIL]==self.stream_snapshot[HEAD:TAIL]
                assert odd[HEAD:TAIL]==self.stream_snapshot[STREAM_BYTES+HEAD:STREAM_BYTES+TAIL]
            assert bytes(self.u.mem_read(LOF,len(self.frozen_copper)))==self.frozen_copper
            assert tuple(bytes(self.u.mem_read(DATA+i*DATA_STRIDE,SPRITE_BYTES)) for i in (0,2,3,4,5,6,7))==self.frozen_os
            assert self.r32(VP+20)==UCL
            assert self.placements[1]==(x,y)
            self.motion_positions.append((x,y))
            self.publications.append((t,frame,self.frames))
            self.stream_snapshot=stream+odd
            if not self.beam<=self.post_beam<=limit+15:self.overruns+=1
        else:
            assert self.post_beam is None
            assert bytes(self.u.mem_read(STREAM,STREAM_TOTAL))==self.stream_snapshot
        self.irq=False; self.beam=None; self.post_beam=None; self.publish_writes=[]

def check_success(m,late=0):
    assert m.run()==0 and m.normal_cursor and m.copper_freed and m.stream_freed
    assert m.abstract_cases==656 and m.mouse_moves>0 and m.mouse_recursive_moves==0
    assert m.motion_positions==m.motion_requested==[trajectory(i) for i in range(MOVE_FRAMES)]
    assert [(t,f) for t,f,v in m.publications]==[(t,image_for(t)) for t in range(MOVE_FRAMES)]
    assert [(t,f) for t,f,v in m.images]==[(t,image_for(t)) for t in range(0,MOVE_FRAMES,HOLD)]
    assert m.beam_reads==MOVE_FRAMES+late and m.post_reads==MOVE_FRAMES
    assert m.motion_late==late and not m.overruns
    deltas=[b[2]-a[2] for a,b in zip(m.publications,m.publications[1:])]
    assert all(d>=1 for d in deltas)
    assert sum(d-1 for d in deltas)==(late if m.fault in ('beamlateplainonce','beamlateanimonce') else 0)
    if not late:assert all(b[2]-a[2]==HOLD for a,b in zip(m.images,m.images[1:]))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('raw',type=Path);args=p.parse_args()
    code=args.raw.read_bytes()
    faults={'gfx':10,'intuition':11,'screen':12,'window':13,'blank':13,'video':14,
            'ucl':18,'cinit':18,'merge':19,'focus':17,'close':92,
            'make1':14,'make2':19,'make3':21,'rethink1':14,'rethink2':19,'rethink3':21,
            'stream':15,'streamtype':15,'calibration':17,'mergewait':19,
            'mergeline':19,'mergeextra':19,'mergeorder':19,'focusoverlay':20,
            'datawidth':15,'dataalign':15,'dataend':15,'dataterm':15,'evenattach':15,
            'streamalign':15,'widthget':16,'fmodeget':16,'calibrationctl':17,
            'pairctl':17,'pairpos':17,'mergefmode':19,'widthdrift':20,'detachpersist':90,'closefallback':92,
            'neutralpixels':15,'neutralattach':15,'neutraldrift':20,'mergeodd':19,'mergeodddata':19,
            'beamlate':22,'beamoutside':22,'lofduring':24,'motionx':23,'motiony':23,
            'motionstop':23,'motionattach':23,'motionfine':23,'motionscan':23,'afterlate':25,'afterwrap':25,'afterplainlate':25,
            'afteranimlate':25,'beamlateafter':22}
    faults.update({'data'+str(i):15 for i in range(8)})
    faults.update({'get'+str(i):16 for i in range(1,8)})
    cases=0; abstract_cases=0; publications=0; image_writes=0
    assert len({tuple(p) for p in IMAGES})==4
    for base in (0x10000,0x20000):
        for version in (39,40,47):
            for top in (0,32,44,60,64):
                m=CombinedModel(code,base,version,top=top)
                check_success(m)
                abstract_cases+=m.abstract_cases
                publications+=len(m.publications);image_writes+=len(m.images);cases+=1
            for fault,rc in dict(faults,**({'oddmissing':15} if version!=39 else {})).items():
                m=CombinedModel(code,base,version,fault)
                actual=m.run()
                assert actual==rc,(fault,actual,rc)
                if fault in ('beamlate','beamoutside'):
                    assert m.motion_late==MAX_RETRIES and not m.publications and not m.post_reads
                if fault=='beamlateafter':
                    assert m.motion_late==MAX_RETRIES and len(m.publications)==m.post_reads==8
                    assert len(m.images)==1
                if rc==23:assert not m.publications
                if rc==25:
                    assert m.overruns==1
                    assert len(m.publications)==m.post_reads=={'afterlate':1,'afterwrap':1,'afterplainlate':2,'afteranimlate':9}[fault]
                    assert len(m.images)==(2 if fault=='afteranimlate' else 1)
                if fault=='lofduring':assert 0<len(m.publications)<MOVE_FRAMES
                publications+=len(m.publications);image_writes+=len(m.images);cases+=1
            for fault,late in (('beamlateonce',1),('beamlateplainonce',1),('beamlateanimonce',1),('beamlimit',0),('afterlimit',0)):
                m=CombinedModel(code,base,version,fault)
                check_success(m,late)
                publications+=len(m.publications);image_writes+=len(m.images);cases+=1
            m=CombinedModel(code,base,version,top=65)
            assert m.run()==17 and not m.publications
            cases+=1
    motion_handoffs=all_motion_handoffs()
    assert motion_handoffs==5*64*656
    print('S3A3_P4C_CPU_MODEL_PASS',cases,'cases',len(code),'bytes',sha256(code).hexdigest())
    print('S3A3_P4C_PUBLICATIONS',publications,'paired headers;',image_writes,'paired bodies')
    print('S3A3_P4C_ABSTRACT_HANDOFF_CASES',abstract_cases+motion_handoffs)
    print('S3A3_P4C_COMBINED_MODEL_PASS',MOVE_FRAMES,'positions;',MOVE_FRAMES//HOLD,'image changes per positive run')
    print('REAL_DMA_AND_IRQ_DURATION_NOT_TESTED')

if __name__=='__main__':main()
