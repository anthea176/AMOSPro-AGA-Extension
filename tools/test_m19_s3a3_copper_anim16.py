#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P4b independent pixel/paired-publication checks using the unchanged P4a OS model.
No WinUAE, IRQ cycle measurement or real DMA is simulated.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack
from test_m19_s3a3_copper_move16 import (
    Model, decode_pair, abstract_handoff, EX, GFX, STREAM, ODD, STREAM_BYTES,
    STREAM_TOTAL, HEAD, TAIL, SPRITE_BYTES, HANDOFF_Y, SPRITE_Y,
    MAX_RETRIES, VP, UCL, LOF, DATA, DATA_STRIDE, CPR,
)

CHANGES, HOLD = 32, 8


def pixels(frame):
    # Independent reference: rotate the original grid clockwise in matrix space.
    rows = [[4*(y//4)+x//4 for x in range(16)] for y in range(16)]
    for _ in range(frame):
        rows = [list(row) for row in zip(*rows)][::-1]
    return [p for row in rows for p in row]


def expected_bodies(frame):
    p = pixels(frame)
    bodies = [bytearray(), bytearray()]
    for y in range(16):
        for plane in range(4):
            w = sum(((p[16*y+x] >> plane)&1) << (15-x) for x in range(16))
            bodies[plane//2] += w.to_bytes(2, 'big')
    return tuple(bytes(b) for b in bodies)


class AnimationModel(Model):
    def __init__(self,*args,**kwargs):
        self.publications=[]; self.post_beam=None; self.overruns=0
        self.post_reads=0; self.frozen_copper=None; self.frozen_os=None
        super().__init__(*args,**kwargs)

    def on_write(self,u,access,p,n,v,user):
        if self.seen_overlay and STREAM<=p<STREAM+STREAM_TOTAL:
            assert self.irq and self.beam is not None and self.post_beam is None
            assert 0<=self.beam<=self.top+HANDOFF_Y-16
            i=len(self.publish_writes)
            assert i<32 and n==4
            row,member=divmod(i,2)
            assert p==(STREAM,ODD)[member]+HEAD+4*row
            frame=(len(self.publications)+1)%4
            body=expected_bodies(frame)[member]
            assert v==int.from_bytes(body[row*4:row*4+4],'big')
            self.publish_writes.append(p)
            return
        super().on_write(u,access,p,n,v,user)

    def os(self,u,pc,size,user):
        if pc not in self.vectors:
            return
        lib,off=self.vectors[pc]
        if (lib,off)==(GFX,426):
            assert not self.seen_overlay, 'animation must not move any sprite'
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
        limit=self.top+HANDOFF_Y-16
        if (lib,off)==(GFX,384):
            if self.beam is None:
                assert not self.publish_writes
                self.beam_reads+=1
                late=self.fault=='beamlate' or (self.fault=='beamlateonce' and self.beam_reads==1)
                self.beam=511 if self.fault=='beamoutside' else (limit+1 if late else (limit if self.fault=='beamlimit' else 4))
                if self.beam>limit:self.motion_late+=1
                self.ret(self.beam)
            else:
                assert self.post_beam is None and len(self.publish_writes)==32
                self.post_reads+=1
                self.post_beam=(limit+16 if self.fault=='afterlate' else
                                0 if self.fault=='afterwrap' else
                                limit+15 if self.fault=='afterlimit' else self.beam+1)
                self.ret(self.post_beam)
            return
        assert (lib,off)==(EX,126)
        if self.publish_writes:
            assert len(self.publish_writes)==32 and self.post_beam is not None
            expected=[base+HEAD+row*4 for row in range(16) for base in (STREAM,ODD)]
            assert self.publish_writes==expected
            assert self.beam<=limit
            stream=bytes(self.u.mem_read(STREAM,STREAM_BYTES))
            odd=bytes(self.u.mem_read(ODD,STREAM_BYTES))
            frame=(len(self.publications)+1)%4
            assert stream[:HEAD]==self.stream_snapshot[:HEAD]
            assert odd[:HEAD]==self.stream_snapshot[STREAM_BYTES:STREAM_BYTES+HEAD]
            assert stream[TAIL:]==self.stream_snapshot[TAIL:STREAM_BYTES]
            assert odd[TAIL:]==self.stream_snapshot[STREAM_BYTES+TAIL:]
            assert decode_pair(stream,odd)==pixels(frame)
            assert (stream[HEAD:TAIL],odd[HEAD:TAIL])==expected_bodies(frame)
            assert bytes(self.u.mem_read(LOF,len(self.frozen_copper)))==self.frozen_copper
            assert tuple(bytes(self.u.mem_read(DATA+i*DATA_STRIDE,SPRITE_BYTES)) for i in (0,2,3,4,5,6,7))==self.frozen_os
            assert self.r32(VP+20)==UCL
            assert self.placements[1]==(20,SPRITE_Y)
            self.publications.append((frame,self.frames))
            self.stream_snapshot=stream+odd
            if not self.beam<=self.post_beam<=limit+15:self.overruns+=1
        else:
            assert self.post_beam is None
            assert bytes(self.u.mem_read(STREAM,STREAM_TOTAL))==self.stream_snapshot
        self.irq=False; self.beam=None; self.post_beam=None; self.publish_writes=[]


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
            'beamlate':22,'beamoutside':22,'lofduring':24,'afterlate':25,'afterwrap':25}
    faults.update({'data'+str(i):15 for i in range(8)})
    faults.update({'get'+str(i):16 for i in range(1,8)})
    expected=[(i+1)%4 for i in range(CHANGES)]
    assert len({tuple(pixels(i)) for i in range(4)})==4
    assert all(sorted(pixels(i))==sorted(pixels(0)) for i in range(4))
    cases=0; publications=0
    for base in (0x10000,0x20000):
        for version in (39,40,47):
            for top in (0,32,44,60,64):
                m=AnimationModel(code,base,version,top=top)
                assert m.run()==0 and m.normal_cursor and m.copper_freed and m.stream_freed
                assert m.mouse_moves>0 and m.mouse_recursive_moves==0
                assert [f for f,t in m.publications]==expected
                assert all(b[1]-a[1]==HOLD for a,b in zip(m.publications,m.publications[1:]))
                assert m.beam_reads==m.post_reads==CHANGES and not m.overruns
                publications+=len(m.publications);cases+=1
            for fault,rc in dict(faults,**({'oddmissing':15} if version!=39 else {})).items():
                m=AnimationModel(code,base,version,fault)
                actual=m.run()
                assert actual==rc,(fault,actual,rc)
                if rc==22:assert m.motion_late==MAX_RETRIES and not m.publications and not m.post_reads
                if rc==25:assert len(m.publications)==m.post_reads==m.overruns==1
                if fault=='lofduring':assert 0<len(m.publications)<CHANGES
                publications+=len(m.publications);cases+=1
            for fault,late in (('beamlateonce',1),('beamlimit',0),('afterlimit',0)):
                m=AnimationModel(code,base,version,fault)
                assert m.run()==0 and [f for f,t in m.publications]==expected
                assert m.motion_late==late and m.beam_reads==CHANGES+late and m.post_reads==CHANGES
                assert not m.overruns
                publications+=len(m.publications);cases+=1
            m=AnimationModel(code,base,version,top=65)
            assert m.run()==17 and not m.publications
            cases+=1
    handoffs=0
    for top in (0,32,44,60,64):
        for frame in range(4):
            start=top+SPRITE_Y;stop=start+16
            even,odd=expected_bodies(frame)
            streams=[bytes([start,42,stop,attach])+body+bytes(STREAM_BYTES-TAIL)
                     for attach,body in ((0,even),(128,odd))]
            assert decode_pair(*streams)==pixels(frame)
            line=top+HANDOFF_Y;reset=(line+1)<<8
            handoffs+=abstract_handoff(line,reset,streams[0])+abstract_handoff(line,reset,streams[1],True)
    assert handoffs==5*4*656
    print('S3A3_P4B_CPU_MODEL_PASS',cases,'cases',len(code),'bytes',sha256(code).hexdigest())
    print('S3A3_P4B_PUBLICATIONS',publications,'paired bodies; 32 transitions per successful run')
    print('S3A3_P4B_ABSTRACT_HANDOFF_CASES',handoffs)
    print('REAL_DMA_AND_IRQ_DURATION_NOT_TESTED')

if __name__=='__main__':main()
