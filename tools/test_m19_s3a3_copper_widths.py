#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5b: execute one MC68020 image on one shared OS-stub instance.
The unchanged P3a.1/P3b/P3c per-width oracles validate geometry, pixels,
alignment, Copper words and allocation calls. The new layer models
distinct allocations, width boundaries and a shared screen lifetime.
Not a real ROM, DMA-cycle, or rendered WinUAE test.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from types import FunctionType
import test_m19_s3a3_copper_attach16b as p16
import test_m19_s3a3_copper_attach32 as p32
import test_m19_s3a3_copper_attach64 as p64

EX,GFX,INTUI=p64.EX,p64.GFX,p64.INTUI
VP,LOF,TAB,VIEW=p64.VP,p64.LOF,p64.TAB,p64.VIEW
BLANK,UCL,CL=0x6d000,0x6d100,0x6d200
TOTAL=16384
SEQUENCE=(16,32,64,32,16)
MODULES={16:p16,32:p32,64:p64}
ALL=set(range(1,8))
FIXED=set(range(2,8))
FMODES={1:0,2:4,4:12}

def context(phase):
    w=SEQUENCE[phase]
    mod=MODULES[w]
    stream=0x70000+phase*TOTAL
    desc=0x67000+phase*0x100
    data=0x68000+phase*0x1000
    g=dict(vars(mod),BLANK=BLANK,UCL=UCL,CL=CL,DESCS=desc,DATA=data,
           STREAM=stream,ODD=stream+8192,STREAM_BYTES=8192,STREAM_TOTAL=TOTAL)
    return g,{name:FunctionType(getattr(mod.Model,name).__code__,g)
              for name in ('os','merge','on_write')}

class WidthModel(p64.Model):
    def __init__(self,code,base,version,top=44,initial_width=1,fmode32=4,
                 fault=None,target=-1,memtype=3):
        self.target=target;self.inject=fault;self.fmode32=fmode32
        self.phase=-1;self.ctx,self.methods=context(0)
        self.activations=[];self.retirements=[];self.pointer_restores=[]
        self.width_changes=[];self.list_live=False;self.detach_at=None
        self.release1_at=None;self.retire_merge_at=None;self.close_at=None
        self.frozen={};self.stream_sizes={};self.freed_streams=set()
        self.desc_allocs=set();self.desc_frees=set()
        self.screen_opens=0;self.screen_closes=0;self.window_opens=0
        self.ucl_allocs=0;self.ucl_frees=0;self.cop_allocs=0;self.cop_frees=0
        self.detach_failed=False
        super().__init__(code,base,version,top=top,initial_width=initial_width)
        self.w8(GFX+237,memtype)
        self.initial_fmode=FMODES[initial_width]
        self.fmode=0

    def select(self):
        assert self.phase+1<len(SEQUENCE)
        assert not self.own and not self.cl and not self.list_live
        assert self.r32(VP+20)==0 and self.r8(GFX+166)==1 and self.r8(GFX+448)==1
        assert all(self.r32(TAB+4*i)==0 for i in range(1,8))
        assert not self.closed and self.window and self.hidden
        assert len(self.retirements)==self.phase+1
        assert len(self.alloc)==1+self.phase+1 and len(self.data)==8*(self.phase+1)
        self.phase+=1
        self.ctx,self.methods=context(self.phase)
        w=SEQUENCE[self.phase]
        self.fmode={16:0,32:self.fmode32,64:12}[w]
        self.ac=0;self.gets=0;self.ops=[];self.pending=None
        self.seen_overlay=False;self.normal_cursor=False
        self.placements={};self.attach_repairs=set();self.source_pixels={}
        self.calibration=None;self.stream_snapshot=None
        self.detach_at=None;self.release1_at=None;self.retire_merge_at=None

    def on_write(self,u,access,p,n,v,user):
        for start,snap in self.frozen.items():
            assert not start<=p<start+len(snap), 'write into published or retired DMA stream'
        if p==VP+20:
            assert n==4 and self.window and not self.closed and self.own==ALL and self.hidden
            if v:assert v==UCL and UCL in self.alloc and self.cl and len(self.ops)==10
        self.methods['on_write'](self,u,access,p,n,v,user)

    def merge(self):
        active=bool(self.r32(VP+20))
        if active:
            assert self.phase>=0 and self.hidden and self.own==ALL
            assert self.r32(TAB+4)==self.ctx['DESCS']+16
            assert self.r16(GFX+444)==SEQUENCE[self.phase]//16
            if not self.seen_overlay:
                self.activations.append((self.phase,SEQUENCE[self.phase],self.frames))
            self.list_live=True
        elif self.list_live:
            self.list_live=False;self.detach_at=self.frames
        elif self.seen_overlay and not self.own and self.normal_cursor:
            self.retire_merge_at=self.frames
        self.methods['merge'](self)
        if active:
            p=self.ctx['STREAM']
            snap=bytes(self.u.mem_read(p,TOTAL))
            assert self.frozen.setdefault(p,snap)==snap
        else:
            assert self.r32(LOF)==0xfffffffe

    def os(self,u,pc,size,user):
        if pc not in self.vectors:return
        lib,off=self.vectors[pc]
        if (lib,off)==(GFX,390):self.select()
        fault=self.inject if self.target==self.phase else None
        effective=fault
        if fault in ('attachmake','offmake','detachpersist','closefallback'):
            effective=None
            if (lib,off)==(INTUI,378):
                if fault=='attachmake' and self.r32(VP+20) and not self.seen_overlay:
                    effective='make'+str(self.rebuild+1)
                if fault=='offmake' and not self.own and self.seen_overlay:
                    effective='make'+str(self.rebuild+1)
                if fault in ('detachpersist','closefallback'):
                    if self.list_live and self.r32(VP+20)==0:self.detach_failed=True
                    if self.detach_failed:effective='make'+str(self.rebuild+1)
            if (lib,off)==(INTUI,66) and fault=='closefallback' and self.detach_failed:
                effective='closefallback'
        if fault in ('restorewidth','focusoff','tableoff'):effective=None
        if (lib,off)==(INTUI,612):self.screen_opens+=1;assert self.screen_opens==1
        if (lib,off)==(INTUI,606):self.window_opens+=1;assert self.window_opens==1
        if (lib,off)==(EX,198) and self.d(0)==12:
            assert UCL not in self.alloc and not self.cl and not self.list_live
            self.ucl_allocs+=1
        if (lib,off)==(GFX,594):
            assert not self.list_live and self.pending is None
            self.cop_allocs+=1
        if (lib,off)==(GFX,930) and not self.own:
            assert not self.list_live and not self.cl and UCL not in self.alloc
            assert self.hidden and self.r8(GFX+166)==1
            assert all(self.r32(TAB+4*i)==0 for i in range(1,8))
        if (lib,off)==(GFX,426):
            assert not self.list_live and self.phase>=0
        if (lib,off)==(GFX,546):
            assert not self.list_live
            if self.seen_overlay and not self.closed:
                assert self.detach_at is not None and self.frames-self.detach_at>=2
            self.cop_frees+=1
        if (lib,off)==(EX,210):
            p=self.a(1)
            if p==UCL:
                assert not self.list_live and not self.cl
                self.ucl_frees+=1
            elif p in self.stream_sizes:
                assert self.closed and not self.own and not self.list_live and not self.cl
                assert self.r32(VP+20)==0 and self.d(0)==TOTAL and p in self.alloc
                assert self.close_at is not None and self.frames-self.close_at>=2
                assert p not in self.freed_streams
                self.alloc.remove(p);self.freed_streams.add(p);self.stream_freed=True
                self.calls.append((lib,off));return
        if (lib,off)==(GFX,414):
            assert not self.list_live or self.closed
            if self.d(0)==1:
                if self.seen_overlay and not self.closed:
                    assert self.detach_at is not None and self.frames-self.detach_at>=2
                    assert self.hidden and not self.cl and UCL not in self.alloc
                self.release1_at=self.frames
        if (lib,off)==(GFX,1032):
            assert self.closed and self.close_at is not None and self.frames-self.close_at>=2
            p=self.a(2);assert p in self.desc_allocs and p not in self.desc_frees
            self.desc_frees.add(p)
        if (lib,off)==(INTUI,60) and self.seen_overlay and not self.closed:
            assert not self.list_live and 1 not in self.own and not self.cl and UCL not in self.alloc
            if self.own==FIXED:
                assert self.release1_at is not None and self.frames-self.release1_at>=2
                self.pointer_restores.append(self.phase)
            if not self.own and self.retire_merge_at is not None and self.phase not in self.retirements:
                assert self.frames-self.retire_merge_at>=2
                self.retirements.append(self.phase)
        if (lib,off)==(INTUI,66):
            self.screen_closes+=1;assert self.screen_closes==1
            if self.r32(VP+20) and effective not in ('close','closefallback'):
                self.list_live=False
        # The old stub assigns a width for its own static mode; preserve
        # all earlier allocations and the actual initial soft-pointer mode.
        self.fault=effective
        try:self.methods['os'](self,u,pc,size,user)
        finally:self.fault=None
        if (lib,off)==(EX,198) and self.d(0)!=0:
            # D0 is now the returned pointer; identify the fresh stream.
            p=self.d(0)
            if self.ctx['STREAM']<=p<self.ctx['STREAM']+8:
                assert p not in self.stream_sizes and p in self.alloc
                self.stream_sizes[p]=TOTAL
        if (lib,off)==(GFX,1020) and self.d(0):
            p=self.d(0);assert p in self.data and p not in self.desc_allocs
            self.desc_allocs.add(p)
        if (lib,off)==(GFX,930) and self.d(0)==1:
            self.width_changes.append((self.phase,self.r16(GFX+444),self.r16(GFX+446)))
        if (lib,off)==(GFX,414) and not self.own:
            self.w16(GFX+444,self.initial_width)
            self.w16(GFX+446,self.initial_fmode)
            if fault=='restorewidth' and self.seen_overlay and not self.closed:
                self.w16(GFX+444,4 if self.initial_width!=4 else 1)
        if (lib,off)==(INTUI,60) and not self.own and self.retire_merge_at is not None:
            if fault=='focusoff':self.w32(VIEW,0)
            if fault=='tableoff':self.w32(TAB+4,0x777777)
        if (lib,off)==(INTUI,66) and self.closed:
            self.close_at=self.frames;self.list_live=False
        if (lib,off)==(GFX,270):
            for p,snap in self.frozen.items():
                if p in self.alloc:assert bytes(self.u.mem_read(p,len(snap)))==snap

    def run(self):
        self.w32(p64.STACK,p64.STOP)
        self.u.reg_write(p64.A[7],p64.STACK)
        self.u.emu_start(self.base,p64.STOP,count=4000000)
        assert self.u.reg_read(p64.UC_M68K_REG_PC)==p64.STOP,'did not return'
        assert self.a(7)==p64.STACK+4
        assert self.depth==0 and not self.open and not self.window
        assert self.r8(GFX+448)==1 and self.r32(TAB)==0x12345678
        rc=self.d(0)
        if rc==92 and self.inject=='closefallback':
            assert not self.closed and self.list_live and self.own==ALL
            assert self.r32(VP+20)==UCL
        else:
            assert not self.own and self.r8(GFX+166)==1
            if rc!=92:
                assert self.closed and not self.alloc and not self.data and not self.cl
                assert self.desc_frees==self.desc_allocs and self.freed_streams==set(self.stream_sizes)
                assert not self.list_live
        if self.inject=='detachpersist':assert self.closed_before_release
        return rc

def positive(m):
    assert m.run()==0
    assert m.phase==4 and m.screen_opens==m.window_opens==m.screen_closes==1
    assert [w for p,w,t in m.activations]==list(SEQUENCE)
    assert m.retirements==m.pointer_restores==list(range(5))
    assert m.width_changes==[(i,w//16,{16:0,32:m.fmode32,64:12}[w]) for i,w in enumerate(SEQUENCE)]
    assert m.ucl_allocs==m.ucl_frees==m.cop_allocs==m.cop_frees==5
    assert m.rebuild==m.rethink==16
    assert len(m.stream_sizes)==len(m.freed_streams)==5
    assert len(m.desc_allocs)==len(m.desc_frees)==40
    assert m.r16(GFX+444)==m.initial_width and m.r16(GFX+446)==m.initial_fmode
    assert m.abstract_cases==5*656 and m.mouse_moves>0 and m.mouse_recursive_moves==0

def main():
    p=argparse.ArgumentParser();p.add_argument('raw',type=Path);args=p.parse_args()
    code=args.raw.read_bytes()
    cases=phases=handoffs=0
    for base in (0x10000,0x20000):
        for version in (39,40,47):
            for top,initial,fmode in ((32,1,4),(44,2,8),(60,4,4),(44,1,8),(32,4,8),(60,2,4)):
                m=WidthModel(code,base,version,top,initial,fmode);positive(m)
                cases+=1;phases+=len(m.retirements);handoffs+=m.abstract_cases
    startup={'gfx':10,'intuition':11,'screen':12,'window':13,'blank':13,'video':14}
    for fault,rc in startup.items():
        m=WidthModel(code,0x10000,40,fault=fault)
        got=m.run();assert got==rc,(fault,got,rc)
        cases+=1
    faults={'data3':15,'stream':15,'get1':16,'get7':16,'widthget':16,'fmodeget':16,
            'neutralpixels':15,'calibration':17,'pairctl':17,'ucl':18,'cinit':18,
            'merge':19,'attachmake':19,'detachpersist':90,'offmake':29,
            'restorewidth':29,'focusoff':29,'tableoff':29}
    for phase in range(5):
        for fault,rc in faults.items():
            m=WidthModel(code,0x10000,40,fault=fault,target=phase)
            got=m.run();assert got==rc,(phase,fault,got,rc)
            assert m.phase==phase and all(p<=phase for p in m.retirements)
            cases+=1;phases+=len(m.retirements);handoffs+=m.abstract_cases
    for version,base in ((39,0x20000),(47,0x10000)):
        for phase in (1,2,4):
            for fault,rc in (('get7',16),('merge',19),('detachpersist',90),('closefallback',92)):
                m=WidthModel(code,base,version,fault=fault,target=phase)
                got=m.run();assert got==rc,(version,phase,fault,got,rc)
                cases+=1;phases+=len(m.retirements);handoffs+=m.abstract_cases
    print('S3A3_P5B_CPU_MODEL_PASS',cases,'cases',len(code),'bytes',sha256(code).hexdigest())
    print('S3A3_P5B_WIDTH_MODEL_PASS',phases,'retirement boundaries;',len(SEQUENCE),'width phases per positive run')
    print('S3A3_P5B_ABSTRACT_HANDOFF_CASES',handoffs)
    print('REAL_DMA_AND_OS_RENDER_NOT_TESTED')

if __name__=='__main__':main()
