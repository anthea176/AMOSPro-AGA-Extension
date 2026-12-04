#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P7: actual MC68020 instructions, mocked Intuition/graphics/Exec DB.
No claim of native DMA, ROM timing, AMOS Runtime or Compiler proof.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import test_m19_s3a3_copper_top_focus_b as parent

P=parent.P
RI=0x72000
BM=(0x72100,0x72200)
SB=(0x72300,0x72310)
DI=(0x72400,0x72500)
PORT=(0x72600,0x72700)

class Model(parent.Model):
    def __init__(self,*args,**kwargs):
        self.ports=set();self.buffers=set();self.pending={}
        self.page=0;self.swaps=0;self.replies=0;self.free_order=[]
        self.drawn=False;self.waitblit=False;self.rast=None
        self.db_opened=False;self.refusals=0
        super().__init__(*args,**kwargs)
        self.w32(P.VP+36,RI);self.w32(RI+4,BM[0])
        for lib,offsets in ((P.INTUI,(768,774,780)),(P.EX,(666,672,372)),
                            (P.GFX,(198,228,234))):
            for off in offsets:
                self.vectors[lib-off]=(lib,off)
                self.u.mem_write(lib-off,b'\x4e\x75')
    def on_write(self,u,access,p,n,v,user):
        if p in (DI[0]+22,DI[0]+54,DI[1]+22,DI[1]+54):
            assert n==4 and not self.swaps
            assert v==PORT[0 if p in (DI[0]+22,DI[1]+22) else 1]
            return
        return super().on_write(u,access,p,n,v,user)
    def os(self,u,pc,size,user):
        if pc not in self.vectors:return
        lib,off=self.vectors[pc]
        if (lib,off)==(P.EX,666):
            self.calls.append((lib,off))
            assert not self.depth and self.seen_overlay
            i=len(self.ports)
            if self.fault=='port'+str(i):self.ret(0);return
            self.ports.add(PORT[i]);self.ret(PORT[i]);return
        if (lib,off)==(P.EX,672):
            self.calls.append((lib,off))
            assert not self.depth and not self.pending and not self.buffers
            assert self.a(0) in self.ports
            self.ports.remove(self.a(0));return
        if (lib,off)==(P.EX,372):
            self.calls.append((lib,off))
            assert not self.depth and self.a(0) in self.ports
            i=PORT.index(self.a(0))
            assert i in self.pending
            when,msg=self.pending[i]
            if self.frames<when:self.ret(0);return
            del self.pending[i]
            self.replies+=1
            if self.fault=='wrongmsg' and self.swaps==1 and i==0:msg+=2
            self.ret(msg);return
        if (lib,off)==(P.INTUI,768):
            self.calls.append((lib,off))
            assert not self.depth and self.a(0)==P.SCREEN and self.a(1)==0
            i=len(self.buffers)
            assert self.d(0)==i+1 and self.ports==set(PORT)
            if self.fault=='sb'+str(i):self.ret(0);return
            self.buffers.add(SB[i])
            self.w32(SB[i],BM[i]);self.w32(SB[i]+4,DI[i])
            self.ret(SB[i]);return
        if (lib,off)==(P.INTUI,774):
            self.calls.append((lib,off))
            assert not self.depth and not self.pending and self.waitblit
            assert self.a(0)==P.SCREEN and self.a(1) in self.buffers
            i=SB.index(self.a(1))
            if len(self.buffers)==2:assert i==1-self.page
            self.buffers.remove(SB[i]);self.free_order.append(i);return
        if (lib,off)==(P.GFX,198):
            self.calls.append((lib,off))
            assert not self.depth and self.buffers==set(SB)
            self.rast=self.a(1)
            assert self.base<=self.rast and self.rast+128<=self.base+self.size
            self.u.mem_write(self.rast,bytes(100));return
        if (lib,off)==(P.GFX,234):
            self.calls.append((lib,off))
            assert not self.depth and self.a(1)==self.rast
            assert self.r32(self.rast+4)==BM[1] and self.page==0 and self.d(0)==1
            assert not self.swaps and not self.drawn
            self.drawn=True;self.waitblit=False;return
        if (lib,off)==(P.GFX,228):
            self.calls.append((lib,off))
            assert not self.depth
            self.waitblit=True;return
        if (lib,off)==(P.INTUI,780):
            self.calls.append((lib,off))
            assert not self.depth and self.waitblit and self.drawn
            assert self.a(0)==P.SCREEN and self.a(1)==SB[1-self.page]
            assert not self.pending and self.buffers==set(SB)
            if self.fault=='swaprefuse' and self.swaps==3:
                self.refusals+=1;self.ret(0);return
            self.page^=1;self.swaps+=1;self.waitblit=False
            self.db_opened=True
            assert self.r32(DI[self.page]+22)==PORT[0]
            assert self.r32(DI[self.page]+54)==PORT[1]
            self.w32(RI+4,BM[self.page])
            delay0,delay1=(0,0) if self.fault=='immediate' else (2,1) if self.fault=='reverse' else (1,3)
            if self.fault=='timeout' and self.swaps==1:delay1=100000
            if self.fault=='recoverdrain' and self.swaps==1:delay1=190
            self.pending={0:(self.frames+delay0,DI[self.page]+8),
                          1:(self.frames+delay1,DI[self.page]+40)}
            if self.fault=='badbitmap' and self.swaps==1:self.w32(RI+4,0)
            if self.fault=='badcopper' and self.swaps==1:self.w32(P.LOF+8,self.r32(P.LOF+8)^2)
            self.ret(1);return
        if (lib,off)==(P.INTUI,66):
            assert not self.buffers and not self.ports and not self.pending
        return super().os(u,pc,size,user)

    def run_quarantine(self):
        self.w32(P.STACK,P.STOP)
        self.u.reg_write(P.A[7],P.STACK)
        self.u.emu_start(self.base,P.STOP,count=2000000)
        assert self.u.reg_read(P.UC_M68K_REG_PC)==P.STOP
        assert self.a(7)==P.STACK+4 and not self.depth
        assert self.d(0)==94
        assert self.open=={P.GFX,P.INTUI} and self.window and not self.closed
        assert self.buffers==set(SB) and self.ports==set(PORT)
        assert self.own==set(range(1,8)) and P.STREAM in self.alloc
        assert self.r32(P.VP+20)==P.UCL and not self.free_order
        assert self.swaps==1
        return 94

def main():
    p=argparse.ArgumentParser();p.add_argument('raw',type=Path)
    code=p.parse_args().raw.read_bytes()
    count=0;swaps=0
    for base in (0x10000,0x20000):
        for version in (39,40,47):
            for fault in (None,'immediate','reverse'):
                m=Model(code,base,version,fault)
                assert m.run()==0
                assert m.swaps==100 and m.replies==200 and m.page==0
                assert m.free_order==[1,0] and m.drawn
                assert not m.ports and not m.buffers and not m.pending
                assert m.normal_cursor and m.stream_freed
                count+=1;swaps+=m.swaps
            for fault,rc,ns in (('port0',32,0),('port1',32,0),('sb0',32,0),
                                ('sb1',32,0),('swaprefuse',33,3),
                                ('badcopper',35,1),('recoverdrain',34,1)):
                m=Model(code,base,version,fault)
                actual=m.run()
                assert actual==rc,(fault,actual,rc)
                assert m.swaps==ns and not m.buffers and not m.ports and not m.pending
                assert m.replies==2*ns
                if ns:assert m.free_order==[1-m.page,m.page]
                count+=1;swaps+=ns
            for fault in ('timeout','wrongmsg','badbitmap'):
                m=Model(code,base,version,fault)
                assert m.run_quarantine()==94
                count+=1;swaps+=1
            for fault,rc in (('gfx',10),('intuition',11),('screen',12),
                             ('window',13),('stream',15),('merge',19),
                             ('focusoverlay',20),('detachpersist',90)):
                m=Model(code,base,version,fault)
                actual=m.run()
                assert actual==rc,(fault,actual,rc)
                assert not m.buffers and not m.ports and not m.pending
                count+=1;swaps+=m.swaps
    print('P7_DB_CPU_PASS',count,len(code),sha256(code).hexdigest())
    print('P7_DB_ACCEPTED_SWAPS_MODEL',swaps)
    print('NATIVE_DMA_DB_VISUAL_NOT_TESTED')

if __name__=='__main__':main()
