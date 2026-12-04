#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P6b corrected native focus diagnostic; CPU and OS model only.
Reuse P3a.1 ownership, allocation, failure and pixel checks unchanged.
Model signed CWait(-4) as a hypothesis; this cannot establish ROM or DMA timing.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from types import FunctionType
import test_m19_s3a3_copper_attach16b as parent

P=parent
HANDOFF_Y=-4
OTHER_VP=0x66500
HANDOFF=FunctionType(P.abstract_handoff.__code__,
                     dict(vars(P),HANDOFF_Y=HANDOFF_Y,SPRITE_Y=0))
class Model(P.Model):
    def __init__(self,*args,**kwargs):
        self.depth_events=[]
        self.hold_calls=[]
        self.background=False
        self.returned=False
        self.merges=0
        super().__init__(*args,**kwargs)
        for off in (246,252,450):
            self.vectors[P.INTUI-off]=(P.INTUI,off)
            self.u.mem_write(P.INTUI-off,b'\x4e\x75')
    def os(self,u,pc,size,user):
        if pc not in self.vectors:return
        lib,off=self.vectors[pc]
        if self.background:
            self.hold_calls.append((lib,off))
        if (lib,off)==(P.INTUI,246):
            self.calls.append((lib,off))
            assert self.depth==0 and self.a(0)==P.SCREEN and self.seen_overlay
            assert self.r32(P.VP+20)==P.UCL and self.own==set(range(1,8))
            self.depth_events.append('back')
            self.background=True
            if self.fault!='backrefused':
                self.w16(P.VP+32,self.r16(P.VP+32)|0x2000)
                # Real Intuition may retain the newly opened hidden VP as
                # head, while another visible VP remains linked after it.
                self.w32(P.VIEW,P.VP)
                self.w32(P.VP,OTHER_VP)
                self.w32(OTHER_VP,0)
                self.w32(OTHER_VP+8,0x66600)
                self.w16(OTHER_VP+32,0)
                self.w32(P.LOF,0xfffffffe)
                self.w16(P.CPR+8,1)
                if self.fault=='foreignhead':
                    self.w32(P.VIEW,OTHER_VP)
                    self.w32(OTHER_VP,P.VP)
                    self.w32(P.VP,0)
                elif self.fault=='ownabsent':
                    self.w32(P.VIEW,OTHER_VP)
                    self.w32(P.VP,0)
                elif self.fault=='behindhidden':
                    self.w16(OTHER_VP+32,0x2000)
                elif self.fault=='behindnodsp':
                    self.w32(OTHER_VP+8,0)
                elif self.fault=='behindempty':
                    self.w32(P.VIEW,0)
                elif self.fault=='behindviewnull':
                    self.w32(P.GFX+34,0)
                elif self.fault=='behindviewodd':
                    self.w32(P.GFX+34,P.VIEW+1)
                elif self.fault=='behindcycle':
                    self.w32(OTHER_VP,P.VP)
                elif self.fault=='behindodd':
                    self.w32(P.VP,OTHER_VP+1)
                elif self.fault=='behinducl':
                    self.w32(P.VP+20,0)
                elif self.fault in ('chain16','chain17'):
                    n=15 if self.fault=='chain16' else 16
                    self.w32(P.VP,0x71000)
                    for i in range(n):
                        v=0x71000+i*64
                        self.w32(v,v+64 if i+1<n else 0)
                        self.w32(v+8,0x66600)
                        self.w16(v+32,0x2000 if i+1<n else 0)
            return
        if (lib,off)==(P.INTUI,252):
            self.calls.append((lib,off))
            assert self.background and self.a(0)==P.SCREEN and self.depth==0
            assert self.hold_calls[:181]==[(P.GFX,270)]*181
            assert self.hold_calls[181]==(P.EX,132)
            assert all(x==(P.EX,534) for x in self.hold_calls[182:-2])
            assert self.hold_calls[-2:]==[(P.EX,138),(P.INTUI,252)]
            self.depth_events.append('front')
            self.background=False
            if self.fault!='frontrefused':
                self.w32(P.GFX+34,P.VIEW)
                self.w32(P.VIEW,P.VP)
                self.w32(P.VP,0)
                self.w32(P.VP+20,P.UCL)
                self.w16(P.VP+32,self.r16(P.VP+32)&~0x2000)
                self.merge()
            return
        if (lib,off)==(P.INTUI,450):
            self.calls.append((lib,off))
            assert not self.background and self.a(0)==P.WIN and self.depth==0
            self.depth_events.append('activate')
            self.returned=True
            return
        if (lib,off)==(P.GFX,378) and self.d(0)==0xfffffffc:
            self.calls.append((lib,off))
            assert self.a(1)==P.UCL and self.cl and self.pending is None
            self.pending=('wait',-4,self.d(1))
            return
        if (lib,off)==(P.GFX,426) and self.r16(self.a(1)+10)==1:
            self.calls.append((lib,off))
            assert self.depth==0 and 1 in self.own and self.a(0)==P.VP
            assert (self.d(0),self.d(1))==(20,0)
            assert self.frames>=79 and set(self.placements)==set(range(2,8))
            assert self.r16(P.GFX+444)==1 and self.r16(P.GFX+446)==0
            q=self.r32(self.a(1))
            assert self.r8(q+3)&0x80==0
            self.placements[1]=(20,0)
            top=self.top
            ctl=((top+16+(self.fault=='calibration'))<<8)
            if self.fault=='calibrationctl':ctl|=0x80
            self.w16(q,(top<<8)|42)
            self.w16(q+2,ctl)
            self.calibration=bytes(self.u.mem_read(q,P.HEAD))
            self.w32(P.TAB+4,self.a(1))
            return
        return super().os(u,pc,size,user)

    def merge(self):
        if not self.r32(P.VP+20):
            self.w32(P.LOF,0xfffffffe)
            self.w16(P.CPR+8,1)
            return
        assert self.r32(P.VP+20)==P.UCL
        assert self.ops[0]==('wait',HANDOFF_Y,P.HANDOFF_H)
        assert self.ops[-1]==('wait',10000,255)
        assert len(self.ops)==10 and P.STREAM in self.alloc
        regs=[0x120,0x122,0x124,0x126,0x140,0x142,0x148,0x14a]
        assert [x[1] for x in self.ops[1:9]]==regs
        assert ((self.ops[1][2]<<16)|self.ops[2][2])==P.STREAM
        assert ((self.ops[3][2]<<16)|self.ops[4][2])==P.ODD
        line=self.top+HANDOFF_Y;reset=(line+1)<<8
        assert all(op[2]==reset for op in self.ops[5:9])
        stream=bytes(self.u.mem_read(P.STREAM,P.STREAM_BYTES))
        odd=bytes(self.u.mem_read(P.ODD,P.STREAM_BYTES))
        assert stream[:P.HEAD]==self.calibration
        assert odd[:3]==stream[:3] and odd[3]==(stream[3]|0x80)
        assert stream[P.HEAD:P.TAIL]==self.source_pixels[0]
        assert odd[P.HEAD:P.TAIL]==self.source_pixels[1]
        assert stream[P.TAIL:]==odd[P.TAIL:]==bytes(P.STREAM_BYTES-P.TAIL)
        assert self.placements=={1:(20,0),**{ch:(20+64*(ch//2),96) for ch in range(2,8)}}
        assert self.r32(P.TAB+4)==P.DESCS+16
        assert P.decode_pair(stream,odd)==[(y//4)*4+x//4 for y in range(16) for x in range(16)]
        self.abstract_cases+=HANDOFF(line,reset,stream,False)+HANDOFF(line,reset,odd,True)
        if self.stream_snapshot is not None:assert self.stream_snapshot==stream+odd
        self.stream_snapshot=stream+odd
        words=[((line<<8|P.HANDOFF_H|1)<<16)|0xfffe]
        words.extend((r<<16)|v for op,r,v in self.ops[1:9])
        if self.fault=='merge':words[2]^=2
        if self.fault=='mergeline':words[0]^=0x01000000
        if self.fault=='mergeextra':words.append(0x01440000)
        if self.fault=='mergeodd':words[4]^=2
        if self.fault=='mergeorder':words[1],words[2]=words[2],words[1]
        if self.fault=='returnmerge' and self.merges:words[0]^=0x01000000
        words.extend([0x01fc0000,0xfffffffe])
        self.u.mem_write(P.LOF,pack('>'+str(len(words))+'I',*words))
        self.w16(P.CPR+8,len(words))
        self.seen_overlay=True
        self.merges+=1

def main():
    p=argparse.ArgumentParser()
    p.add_argument('raw',type=Path)
    code=p.parse_args().raw.read_bytes()
    faults={'gfx':10,'intuition':11,'screen':12,'window':13,'blank':13,
            'video':14,'stream':15,'streamtype':15,'datawidth':15,
            'dataalign':15,'dataend':15,'dataterm':15,'evenattach':15,
            'streamalign':15,'widthget':16,'fmodeget':16,'neutralpixels':15,
            'neutralattach':15,'calibration':17,'calibrationctl':17,
            'pairctl':17,'pairpos':17,'ucl':18,'cinit':18,'merge':19,
            'mergeline':19,'mergeextra':19,'mergeorder':19,'mergeodd':19,
            'focusoverlay':20,'widthdrift':20,'neutraldrift':20,
            'backrefused':25,'frontrefused':23,'returnmerge':23,
            'behindhidden':27,'behindnodsp':27,'behindempty':27,
            'behindviewnull':26,'behindviewodd':26,'behindcycle':28,
            'behindodd':28,'behinducl':24,'chain17':28,
            'make3':21,'rethink3':21,'detachpersist':90,'closefallback':92,'close':92}
    faults.update({'data'+str(i):15 for i in range(8)})
    faults.update({'get'+str(i):16 for i in range(1,8)})
    count=0;abstract=0
    for base in (0x10000,0x20000):
        for version in (39,40,47):
            for top in (16,32,44,60,64):
                m=Model(code,base,version,top=top)
                assert m.run()==0
                assert m.depth_events==['back','front','activate']
                assert m.merges==2 and m.returned and m.normal_cursor and m.stream_freed
                assert m.mouse_recursive_moves==0
                count+=1;abstract+=m.abstract_cases
            for variant in ('foreignhead','ownabsent','chain16'):
                m=Model(code,base,version,variant)
                assert m.run()==0 and m.normal_cursor and m.stream_freed,variant
                count+=1;abstract+=m.abstract_cases
            for top in (15,65):
                m=Model(code,base,version,top=top)
                assert m.run()==17
                count+=1
            for fault,rc in dict(faults,**({'oddmissing':15} if version!=39 else {})).items():
                m=Model(code,base,version,fault)
                actual=m.run()
                assert actual==rc,(fault,actual,rc)
                count+=1
    print('P6B_TOP_FOCUS_CPU_PASS',count,len(code),sha256(code).hexdigest())
    print('P6B_TOP_FOCUS_ABSTRACT_HANDOFF_CASES',abstract)
    print('NATIVE_DMA_FOCUS_VISUAL_NOT_TESTED')

if __name__=='__main__':main()
