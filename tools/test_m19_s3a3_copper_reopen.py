#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5c: a single 68k image, 12 fresh screen lifecycles on one OS-stub.
Reuse unchanged P3 per-width oracles; test real native loop, state reset,
ownership, paired pixels, close fences, reporting, and failure stops.
No real ROM, cycle-exact DMA or global-memory leak proof.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from types import FunctionType
import test_m19_s3a3_copper_attach16b as p16
import test_m19_s3a3_copper_attach32 as p32
import test_m19_s3a3_copper_attach64 as p64

EX,GFX,INTUI=p64.EX,p64.GFX,p64.INTUI
DOS=0x56000
SCREEN,VP,VIEW,TAB,LOF,CPR=p64.SCREEN,p64.VP,p64.VIEW,p64.TAB,p64.LOF,p64.CPR
OTHER_VP=0x66500
ALL=set(range(1,8))
SEQUENCE=(16,32,64)*4
MODULES={16:p16,32:p32,64:p64}
FMODES={1:0,2:4,4:12}
CHIP_FREE,FAST_FREE=1700000,4000000

def context(width):
    mod=MODULES[width]
    g=dict(vars(mod))
    return g,{name:FunctionType(getattr(mod.Model,name).__code__,g)
              for name in ('os','merge','on_write')}

class ReopenModel(p64.Model):
    def __init__(self,code,base,version,top=44,initial_width=1,fmode32=4,
                 fault=None,target=-1):
        self.target=target;self.inject=fault;self.fmode32=fmode32
        self.cycle=-1;self.ctx,self.methods=context(16)
        self.reports=[];self.samples=[];self.completed=[];self.activations=[]
        self.opens=[];self.closes=[];self.window_opens=[];self.window_closes=[]
        self.closed_at=None;self.list_live=False;self.detach_at=None
        self.phase_rc=None;self.stats=[];self.last_sample=None
        self.dos_open=False;self.log_calls=0
        self.desc_allocs=set();self.desc_frees=set()
        self.alloc_events=set();self.free_events=set()
        self.get_events=set();self.release_events=set()
        self.ucl_allocs=0;self.ucl_frees=0;self.cop_allocs=0;self.cop_frees=0
        self.frozen=None;self.detach_failed=False
        super().__init__(code,base,version,top=top,initial_width=initial_width)
        self.w32(VIEW,OTHER_VP)
        self.w16(DOS+16,1100)
        for lib,offset in ((EX,216),(DOS,954)):
            self.vectors[lib-offset]=(lib,offset)
            self.u.mem_write(lib-offset,b'\x4e\x75')
        self.fmode=0

    def select(self):
        assert self.cycle+1<len(SEQUENCE)
        assert not self.own and not self.alloc and not self.data and not self.cl
        assert not self.open and not self.window and self.closed and not self.list_live
        assert self.r8(GFX+166)==self.r8(GFX+448)==1
        assert all(self.r32(TAB+4*i)==0 for i in range(1,8))
        assert self.r32(VIEW)==OTHER_VP
        assert self.r32(VP+20)==0
        if self.cycle>=0:
            assert self.reports[-1][2]==0 and self.completed[-1]==self.cycle
            assert self.r16(GFX+444)==self.initial_width
        self.cycle+=1
        w=SEQUENCE[self.cycle]
        self.ctx,self.methods=context(w)
        self.fmode={16:0,32:self.fmode32,64:12}[w]
        self.ac=0;self.gets=0;self.ops=[];self.pending=None
        self.seen_overlay=False;self.normal_cursor=False
        self.placements={};self.attach_repairs=set();self.source_pixels={}
        self.calibration=None;self.stream_snapshot=None
        self.closed_at=None;self.detach_at=None;self.frozen=None
        self.frames=0;self.rebuild=0;self.rethink=0
        self.copper_freed=False;self.stream_freed=False
        self.closed_before_release=False;self.detach_failed=False
        self.w32(VP+20,0)
        self.w32(LOF,0xfffffffe);self.w16(CPR+8,1)

    def on_write(self,u,access,p,n,v,user):
        if self.frozen is not None:
            start=self.ctx['STREAM']
            assert not start<=p<start+len(self.frozen), 'write into published DMA'
        if p==VP+20:
            assert n==4 and self.window and not self.closed and self.own==ALL and self.hidden
        self.methods['on_write'](self,u,access,p,n,v,user)

    def merge(self):
        active=bool(self.r32(VP+20))
        if active:
            assert self.cycle>=0 and self.hidden and self.own==ALL
            if not self.seen_overlay:self.activations.append(self.cycle)
            self.list_live=True
        elif self.list_live:
            self.list_live=False;self.detach_at=self.frames
        self.methods['merge'](self)
        if active:
            snap=bytes(self.u.mem_read(self.ctx['STREAM'],self.ctx['STREAM_TOTAL']))
            assert self.frozen is None or self.frozen==snap
            self.frozen=snap
        else:assert self.r32(LOF)==0xfffffffe

    def memory(self,kind):
        # Model only our resources; deliberate retain paths lower free RAM.
        assert kind in (2,4)
        n=sum((72 if p==self.ctx['BLANK'] else 12 if p==self.ctx['UCL']
               else self.ctx['STREAM_TOTAL']) for p in self.alloc)
        if kind==2:
            return CHIP_FREE-n-len(self.data)*self.ctx['SPRITE_BYTES']
        return FAST_FREE-(64*len(self.data))-(128 if self.cl else 0)

    def os(self,u,pc,size,user):
        if pc not in self.vectors:return
        lib,off=self.vectors[pc]
        if (lib,off)==(EX,552):
            name=bytes(self.u.mem_read(self.a(1),20)).split(b'\0')[0]
            if name==b'dos.library':
                assert not self.dos_open and self.d(0)==36 and self.cycle==-1
                if self.inject=='dosopen':self.ret(0);return
                self.dos_open=True
                if self.inject=='dosneg':self.w16(DOS+16,950)
                self.ret(DOS);return
            if name==b'graphics.library':self.select()
        if (lib,off)==(EX,414) and self.a(1)==DOS:
            assert self.dos_open and not self.open
            self.dos_open=False;return
        if (lib,off)==(EX,216):
            assert self.dos_open and not self.open and not self.depth
            kind=self.d(1)
            assert kind==(2 if len(self.samples)%2==0 else 4)
            val=self.memory(kind)
            self.samples.append((kind,val));self.ret(val);return
        if (lib,off)==(DOS,954):
            assert self.dos_open and not self.open and not self.depth
            fmt=bytes(self.u.mem_read(self.d(1),64)).split(b'\0')[0]
            assert fmt==b'P5c cycle %ld width %ld RC %ld CHIP %lu FAST %lu\n'
            p=self.d(2);values=tuple(self.r32(p+4*i) for i in range(5))
            idx,width,rc,chip,fast=values
            assert idx==self.cycle+1
            assert width==(0 if idx==0 else SEQUENCE[self.cycle])
            assert self.samples[-2:]==[(2,chip),(4,fast)]
            assert idx==len(self.reports)
            self.reports.append(values)
            self.log_calls+=1
            if idx and rc==0:
                assert self.closed and not self.window and not self.list_live
                assert not self.alloc and not self.data and not self.own and not self.cl
                assert self.normal_cursor and self.copper_freed and self.stream_freed
                assert self.r32(VIEW)==OTHER_VP and self.r32(VP+20)==0
                assert self.r16(GFX+444)==self.initial_width
                assert self.r16(GFX+446)==FMODES[self.initial_width]
                assert chip==CHIP_FREE and fast==FAST_FREE
                self.completed.append(self.cycle)
                self.stats.append((self.frames,self.rebuild,self.rethink))
            self.ret(-1 if self.inject=='log' and self.target==self.cycle else 40)
            return
        assert self.dos_open
        fault=self.inject if self.target==self.cycle else None
        effective=fault
        if fault in ('boundarymode','boundaryview','boundarytable','initialtable'):
            effective=None
        if fault=='initialtable' and (lib,off)==(EX,552) and name==b'intuition.library':
            self.w32(TAB+4,0x76543210)
        if (lib,off)==(INTUI,612):
            assert self.closed and not self.window and not self.own
            self.opens.append(self.cycle)
        if (lib,off)==(INTUI,606):
            assert not self.window and not self.closed
            self.window_opens.append(self.cycle)
        if (lib,off)==(INTUI,72):
            self.window_closes.append(self.cycle)
        if (lib,off)==(INTUI,66):
            self.closes.append(self.cycle)
            if self.r32(VP+20) and effective not in ('close','closefallback'):
                self.list_live=False
        if (lib,off)==(EX,198):
            size=self.d(0)
            if size==12:self.ucl_allocs+=1
        if (lib,off)==(GFX,594):
            assert not self.list_live;self.cop_allocs+=1
        if (lib,off)==(GFX,546):
            assert not self.list_live
            if self.seen_overlay and not self.closed:
                assert self.detach_at is not None and self.frames-self.detach_at>=2
            self.cop_frees+=1
        if (lib,off)==(EX,210):
            p=self.a(1)
            key=(self.cycle,p)
            assert key in self.alloc_events and key not in self.free_events
            self.free_events.add(key)
            if p==self.ctx['UCL']:self.ucl_frees+=1
            if p!=self.ctx['UCL']:
                assert self.closed and self.closed_at is not None and self.frames-self.closed_at>=2
                assert not self.list_live and not self.own
        if (lib,off)==(GFX,414):
            ch=self.d(0)
            assert not self.list_live or self.closed
            key=(self.cycle,ch)
            assert key in self.get_events and key not in self.release_events
            self.release_events.add(key)
            if ch==1 and not self.closed and self.seen_overlay:
                assert self.detach_at is not None and self.frames-self.detach_at>=2
                assert self.hidden and not self.cl
        if (lib,off)==(GFX,1032):
            assert self.closed and self.closed_at is not None and self.frames-self.closed_at>=2
            key=(self.cycle,self.a(2))
            assert key in self.desc_allocs and key not in self.desc_frees
            self.desc_frees.add(key)
        if (lib,off)==(GFX,930) and not self.own:
            assert not self.list_live and self.hidden and not self.cl
        # The old stub uses a per-width fake OS with the exact geometry and
        # pixel oracle; this layer retains the single process and lifetimes.
        self.fault=effective
        try:self.methods['os'](self,u,pc,size,user)
        finally:self.fault=None
        if (lib,off)==(INTUI,612) and not self.closed:
            self.w32(VIEW,VP)
        if (lib,off)==(INTUI,66) and self.closed:
            # CloseScreen owns and frees the attached UCL in the fallback.
            if self.closed_before_release:
                key=(self.cycle,self.ctx['UCL'])
                assert key in self.alloc_events and key not in self.free_events
                self.free_events.add(key)
                self.ucl_frees+=1;self.cop_frees+=1
            self.closed_at=self.frames
            self.list_live=False
            self.w32(VIEW,VP if fault=='boundaryview' else OTHER_VP)
            self.w32(LOF,0xfffffffe);self.w16(CPR+8,1)
            if fault=='boundarytable':self.w32(TAB+4,0x76543210)
            if fault=='boundarymode':
                self.w16(GFX+444,4 if self.initial_width!=4 else 1)
        if (lib,off)==(GFX,414) and not self.own:
            self.w16(GFX+444,self.initial_width)
            self.w16(GFX+446,FMODES[self.initial_width])
        if (lib,off)==(EX,198) and self.d(0):
            key=(self.cycle,self.d(0))
            assert key not in self.alloc_events and self.d(0) in self.alloc
            self.alloc_events.add(key)
        if (lib,off)==(GFX,1020) and self.d(0):
            key=(self.cycle,self.d(0))
            assert key not in self.desc_allocs and self.d(0) in self.data
            self.desc_allocs.add(key)
        if (lib,off)==(GFX,930) and self.d(0)!=0xffffffff:
            key=(self.cycle,self.d(0))
            assert key not in self.get_events and self.d(0) in self.own
            self.get_events.add(key)
        if (lib,off)==(GFX,270) and self.frozen is not None and self.ctx['STREAM'] in self.alloc:
            assert bytes(self.u.mem_read(self.ctx['STREAM'],len(self.frozen)))==self.frozen

    def run(self):
        self.w32(p64.STACK,p64.STOP)
        self.u.reg_write(p64.A[7],p64.STACK)
        self.u.emu_start(self.base,p64.STOP,count=8000000)
        assert self.u.reg_read(p64.UC_M68K_REG_PC)==p64.STOP,'did not return'
        assert self.a(7)==p64.STACK+4
        assert self.depth==0 and not self.open and not self.window and not self.dos_open
        assert self.r8(GFX+448)==1 and self.r32(TAB)==0x12345678
        rc=self.d(0)
        if rc==92 and self.inject=='closefallback':
            assert not self.closed and self.list_live and self.own==ALL
            assert self.r32(VP+20)==self.ctx['UCL']
        else:
            assert not self.own and self.r8(GFX+166)==1
            if rc not in (92,31):
                assert self.closed and not self.alloc and not self.data and not self.cl
                assert self.desc_frees==self.desc_allocs and self.free_events==self.alloc_events
                assert self.get_events==self.release_events and not self.list_live
            if rc==31 and self.inject.startswith('boundary'):
                assert self.closed and self.alloc and self.data and not self.list_live
        if self.inject=='detachpersist':assert self.closed_before_release
        return rc

def positive(m):
    assert m.run()==0
    assert m.cycle==11 and m.completed==list(range(12))
    assert m.activations==m.opens==m.closes==m.window_opens==m.window_closes==list(range(12))
    assert len(m.reports)==13 and len(m.samples)==26
    assert [r[:3] for r in m.reports]==[(0,0,0)]+[(i+1,w,0) for i,w in enumerate(SEQUENCE)]
    assert m.ucl_allocs==m.ucl_frees==m.cop_allocs==m.cop_frees==12
    assert len(m.desc_allocs)==len(m.desc_frees)==96
    assert len(m.get_events)==len(m.release_events)==84
    assert all(r==t==3 for f,r,t in m.stats)
    assert m.abstract_cases==12*656 and m.mouse_moves>0 and m.mouse_recursive_moves==0

def main():
    p=argparse.ArgumentParser();p.add_argument('raw',type=Path);args=p.parse_args()
    code=args.raw.read_bytes()
    cases=cycles=handoffs=0
    for base in (0x10000,0x20000):
        for version in (39,40,47):
            for top,initial,fmode in ((32,1,4),(44,2,8),(60,4,4)):
                m=ReopenModel(code,base,version,top,initial,fmode);positive(m)
                cases+=1;cycles+=len(m.completed);handoffs+=m.abstract_cases
    for fault in ('dosopen','dosneg'):
        m=ReopenModel(code,0x10000,40,fault=fault)
        assert m.run()==30 and m.cycle==-1 and not m.reports
        cases+=1
    faults={'gfx':10,'intuition':11,'screen':12,'window':13,'blank':13,'video':14,
            'data3':15,'stream':15,'get1':16,'get7':16,'widthget':16,'fmodeget':16,
            'neutralpixels':15,'calibration':17,'pairctl':17,'ucl':18,'cinit':18,
            'merge':19,'make2':19,'detachpersist':90,'close':92,'closefallback':92,
            'boundarymode':31,'boundaryview':31,'boundarytable':31,'initialtable':31}
    for target in (0,1,2,5,11):
        for fault,rc in faults.items():
            m=ReopenModel(code,0x10000,40,fault=fault,target=target)
            got=m.run();assert got==rc,(target,fault,got,rc)
            assert m.cycle==target and m.completed==list(range(target))
            assert m.reports[-1][:3]==(target+1,SEQUENCE[target],rc)
            cases+=1;cycles+=len(m.completed);handoffs+=m.abstract_cases
    for target in (-1,0,5,11):
        m=ReopenModel(code,0x20000,39,fault='log',target=target)
        assert m.run()==30 and m.cycle==target and len(m.completed)==target+1
        cases+=1;cycles+=len(m.completed);handoffs+=m.abstract_cases
    print('S3A3_P5C_CPU_MODEL_PASS',cases,'cases',len(code),'bytes',sha256(code).hexdigest())
    print('S3A3_P5C_REOPEN_MODEL_PASS',cycles,'completed cycles;',len(SEQUENCE),'per positive run')
    print('S3A3_P5C_ABSTRACT_HANDOFF_CASES',handoffs)
    print('REAL_DMA_AND_OS_RENDER_NOT_TESTED')

if __name__=='__main__':main()
