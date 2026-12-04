#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P8 private 64x256 gate: real MC68020, mocked OS/raster.
No DMA timing claim. Hidden interval assumes PAL, correct early
handoff and normal OS pointer reset; forced VB fetch is not simulated.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
import test_m19_s3a3_copper_attach64 as P

H=16
BODY=4096
TAIL=4112
HIDDEN=pack('>I',0xff00ff06)+bytes(4)+pack('>H',0xff06)+bytes(6)

class Model(P.Model):
    def __init__(self,*args,**kwargs):
        self.irq=False;self.beam_calls=0;self.irq_bytes=0
        self.hidden_frames=0;self.hides=0;self.shows=0
        self.live_body_bytes=0;self.body_this=0
        self.max_irq_bytes=0;self.late_injected=False
        self.full_header=None
        super().__init__(*args,**kwargs)
        for lib,offsets in ((P.EX,(120,126)),(P.GFX,(384,))):
            for off in offsets:
                self.vectors[lib-off]=(lib,off)
                self.u.mem_write(lib-off,b'\x4e\x75')
    def pair(self):
        return tuple(bytes(self.u.mem_read(a,P.STREAM_BYTES)) for a in (P.STREAM,P.ODD))
    def hidden_pair(self):
        a,b=self.pair()
        return a[:H]==b[:H]==a[H:2*H]==b[H:2*H]==HIDDEN
    def on_write(self,u,access,p,n,v,user):
        for addr in (P.STREAM,P.ODD):
            if addr<=p<addr+P.STREAM_BYTES and P.STREAM in self.alloc:
                o=p-addr
                assert o+n<=TAIL
                if self.seen_overlay and self.r32(P.VP+20):
                    if o<32:
                        assert self.irq and n in (2,4)
                        assert o in (0,8,16,20,24,26,28)
                        self.irq_bytes+=n
                    else:
                        assert not self.irq and self.depth==0
                        assert self.hidden_frames>=2 and self.hidden_pair()
                        self.live_body_bytes+=n;self.body_this+=n
                return
        return super().on_write(u,access,p,n,v,user)
    def merge(self):
        if not self.r32(P.VP+20):
            self.w32(P.LOF,0xfffffffe);self.w16(P.CPR+8,1);return
        assert self.r32(P.VP+20)==P.UCL and self.ops[0]==('wait',-4,0x40)
        assert self.ops[-1]==('wait',10000,255)
        assert [x[1] for x in self.ops[1:9]]==[0x120,0x122,0x124,0x126,0x140,0x142,0x148,0x14a]
        assert ((self.ops[1][2]<<16)|self.ops[2][2])==P.STREAM
        assert ((self.ops[3][2]<<16)|self.ops[4][2])==P.ODD
        assert self.placements[1]==(20,0)
        line=self.top-4;reset=(line+1)<<8
        assert all(x[2]==reset for x in self.ops[5:9])
        a,b=self.pair()
        ctl=(self.top<<8)|2
        self.full_header=pack('>HH',self.top<<8|42,ctl)+bytes(4)+pack('>H',ctl)+bytes(6)
        assert a[:H]==self.full_header and b[:H]==P.attached_header(a[:H])
        assert a[H:TAIL]==self.source_pixels[0]*16
        assert b[H:TAIL]==self.source_pixels[1]*16
        assert not any(a[TAIL:]+b[TAIL:])
        # Full 9-bit positions and first/last rows, not DMA cycle model.
        assert (a[8]+256)==self.top+256
        for ch in range(2,8,2):
            lo=bytes(self.u.mem_read(P.DATA+ch*P.DATA_STRIDE,P.SPRITE_BYTES))
            hi=bytes(self.u.mem_read(P.DATA+(ch+1)*P.DATA_STRIDE,P.SPRITE_BYTES))
            assert P.decode_pair(lo,hi)==[((y//4)*4+(x%16)//4)^(0,15,5,10)[x//16] for y in range(16) for x in range(64)]
        words=[((line<<8|0x41)<<16)|0xfffe]
        words.extend((r<<16)|v for op,r,v in self.ops[1:9])
        if self.fault=='merge':words[2]^=2
        if self.fault=='mergeline':words[0]^=0x01000000
        words.extend([0x01fc000c,0xfffffffe])
        self.u.mem_write(P.LOF,pack('>'+str(len(words))+'I',*words))
        self.w16(P.CPR+8,len(words));self.seen_overlay=True
    def os(self,u,pc,size,user):
        if pc not in self.vectors:return
        lib,off=self.vectors[pc]
        if (lib,off)==(P.EX,120):
            self.calls.append((lib,off))
            assert not self.depth and not self.irq
            self.irq=True;self.beam_calls=0;self.irq_bytes=0
            return
        if (lib,off)==(P.GFX,384):
            self.calls.append((lib,off))
            assert self.irq and not self.depth
            self.beam_calls+=1
            assert self.beam_calls in (1,2)
            v=0 if self.beam_calls==1 else 1
            if self.beam_calls==1:
                if self.fault=='latehide' and not self.hides:v=self.top
                if self.fault=='lateshow' and self.hides==1 and not self.shows:v=self.top
                if self.fault=='retry' and not self.late_injected:
                    v=self.top;self.late_injected=True
            if self.beam_calls==2 and (self.fault=='overrunhide' and not self.hides or self.fault=='overrunshow' and self.hides==1 and not self.shows):
                v=self.top-4
            self.ret(v);return
        if (lib,off)==(P.EX,126):
            self.calls.append((lib,off))
            assert self.irq
            self.irq=False
            self.max_irq_bytes=max(self.max_irq_bytes,self.irq_bytes)
            if self.irq_bytes:
                assert self.irq_bytes==44 and self.beam_calls==2
                a,b=self.pair()
                if self.hidden_pair():
                    assert self.hides==self.shows
                    self.hides+=1;self.hidden_frames=0;self.body_this=0
                else:
                    assert self.hides==self.shows+1 and self.hidden_frames>=2
                    assert self.body_this==8160
                    assert a[:H]==self.full_header and b[:H]==P.attached_header(a[:H])
                    mask=255 if self.shows%2==0 else 0
                    assert a[H:TAIL]==bytes(x^mask for x in self.source_pixels[0])*16
                    assert b[H:TAIL]==bytes(x^mask for x in self.source_pixels[1])*16
                    assert not any(a[TAIL:]+b[TAIL:])
                    self.shows+=1;self.hidden_frames=0
            return
        assert not self.irq
        if (lib,off)==(P.GFX,270) and self.seen_overlay and self.r32(P.VP+20):
            if self.hidden_pair():self.hidden_frames+=1
        if (lib,off)==(P.GFX,378) and self.d(0)==0xfffffffc:
            self.calls.append((lib,off))
            assert self.a(1)==P.UCL and self.cl and self.pending is None
            self.pending=('wait',-4,self.d(1));return
        if (lib,off)==(P.GFX,426) and self.r16(self.a(1)+10)==1:
            self.calls.append((lib,off))
            assert self.depth==0 and 1 in self.own and self.a(0)==P.VP
            assert (self.d(0),self.d(1))==(20,0) and self.frames>=79
            assert set(self.placements)==set(range(2,8))
            q=self.r32(self.a(1))
            self.placements[1]=(20,0)
            stop=self.top+16+(self.fault=='calibration')
            ctl=(stop<<8)|(0x80 if self.fault=='calibrationctl' else 0)
            self.w16(q,self.top<<8|42);self.w16(q+2,ctl)
            self.w16(q+8,ctl^(0x100 if self.fault=='calibrationdma' else 0))
            self.w32(P.TAB+4,self.a(1));return
        return super().os(u,pc,size,user)

def main():
    p=argparse.ArgumentParser();p.add_argument('raw',type=Path)
    code=p.parse_args().raw.read_bytes()
    count=0;updates=0
    for base in (0x10000,0x20000):
        for version in (39,40,47):
            for top in (16,32,44,48):
                m=Model(code,base,version,top=top)
                assert m.run()==0
                assert m.hides==m.shows==12 and m.live_body_bytes==12*8160
                assert m.max_irq_bytes==44 and m.normal_cursor and m.stream_freed
                count+=1;updates+=m.shows
            for top in (15,49):
                m=Model(code,base,version,top=top)
                assert m.run()==17;count+=1
            for fault,rc,hi,sh in (('retry',0,12,12),('latehide',41,0,0),
                                   ('lateshow',41,1,0),('overrunhide',42,1,0),
                                   ('overrunshow',42,1,1),('merge',19,0,0),
                                   ('mergeline',19,0,0),('stream',15,0,0),
                                   ('calibration',17,0,0),('calibrationdma',17,0,0),
                                   ('focusoverlay',20,0,0),('detachpersist',90,12,12)):
                m=Model(code,base,version,fault)
                actual=m.run()
                assert actual==rc,(fault,actual,rc)
                assert not m.irq and (m.hides,m.shows)==(hi,sh),(fault,m.hides,m.shows)
                if fault=='overrunhide':assert m.live_body_bytes==0
                count+=1;updates+=m.shows
    print('P8_GATED64_CPU_PASS',count,len(code),sha256(code).hexdigest())
    print('P8_GATED64_MODELED_UPDATES',updates)
    print('NATIVE_DMA_AND_GAPLESS_ANIMATION_NOT_TESTED')

if __name__=='__main__':main()
