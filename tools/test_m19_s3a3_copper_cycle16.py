#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5a repeated enable/disable with unchanged P4a MC68020 OS model.
Checks reservation, list and pointer lifecycle; not real DMA/ROM timing.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from test_m19_s3a3_copper_move16 import (
    Model, EX, GFX, INTUI, STREAM, STREAM_TOTAL, STREAM_BYTES, ODD,
    HEAD, TAIL, SPRITE_BYTES, HANDOFF_Y, VP, UCL, LOF, DATA, DATA_STRIDE,
    CPR, TAB, DESCS, VIEW, CL,
)

CYCLES, ON_FRAMES, OFF_FRAMES=8,30,25
FIXED=set(range(2,8))
ALL=set(range(1,8))

class LifecycleModel(Model):
    def __init__(self,*args,**kwargs):
        self.activations=[]; self.restores=[]; self.detach_at=None
        self.acquires1=0; self.releases1=0; self.ucl_allocs=0; self.ucl_frees=0
        self.cop_allocs=0; self.cop_frees=0
        self.ever_overlay=False; self.list_live=False; self.frozen=None; self.fixed=None
        self.release_at=None; self.off_frames=0
        super().__init__(*args,**kwargs)

    def on_write(self,u,access,p,n,v,user):
        if self.ever_overlay and STREAM<=p<STREAM+STREAM_TOTAL:
            raise AssertionError('immutable DMA stream modified after first activation')
        if p==VP+20:
            assert n==4 and self.window and not self.closed
            assert self.own==ALL and self.hidden
            if v:
                assert v==UCL and UCL in self.alloc and self.cl and len(self.ops)==10
            else:
                assert self.r32(VP+20)==UCL
        super().on_write(u,access,p,n,v,user)

    def merge(self):
        active=bool(self.r32(VP+20))
        if active:
            assert self.own==ALL and self.hidden
            assert self.r32(TAB+4)==DESCS+16
            assert not self.irq
            if not self.seen_overlay:
                assert len(self.activations)==len(self.restores)
                self.activations.append(self.frames)
                self.detach_at=None
                self.release_at=None
                self.ever_overlay=True
                if self.frozen is None:
                    self.frozen=bytes(self.u.mem_read(STREAM,STREAM_TOTAL))
                    self.fixed=tuple(bytes(self.u.mem_read(DATA+i*DATA_STRIDE,SPRITE_BYTES)) for i in range(2,8))
            self.list_live=True
        elif self.list_live:
            self.list_live=False
            self.detach_at=self.frames
        super().merge()
        if active:
            assert bytes(self.u.mem_read(STREAM,STREAM_TOTAL))==self.frozen
        else:
            assert self.r32(LOF)==0xfffffffe

    def os(self,u,pc,size,user):
        if pc not in self.vectors:
            return
        lib,off=self.vectors[pc]
        assert (lib,off) not in ((EX,120),(EX,126),(GFX,384)), 'static lifecycle must not mask IRQ'
        # Failure injection in later cycles is explicit, rather than resetting
        # the historical model's lifetime counters or allocations.
        original=self.fault
        if (lib,off)==(EX,198) and self.d(0)==12:
            assert UCL not in self.alloc and not self.cl and not self.list_live
            self.ucl_allocs+=1
            if original=='uclagain' and self.ucl_allocs==2:self.fault='ucl'
        if (lib,off)==(GFX,594):
            assert not self.list_live and not self.seen_overlay
            assert not self.pending
            self.ops=[]; self.cop_allocs+=1
            if original=='cinitagain' and self.cop_allocs==2:self.fault='cinit'
        if (lib,off)==(GFX,930):
            ch=self.tags(self.a(1))[0x82000020]
            if ch==1:
                if self.acquires1:
                    assert self.own==FIXED and self.hidden and not self.list_live
                    assert not self.seen_overlay and UCL not in self.alloc
                    assert self.r32(TAB+4)==0 and self.r8(GFX+166)==0xfd
                    assert len(self.restores)==self.acquires1
                    if original=='getagain':self.fault='get1'
                self.acquires1+=1
        if (lib,off)==(GFX,426) and self.r16(self.a(1)+10)==1:
            assert not self.list_live and not self.seen_overlay
        if (lib,off)==(GFX,546):
            assert not self.list_live
            if self.seen_overlay and not self.closed:
                assert self.detach_at is not None and self.frames-self.detach_at>=2
            self.cop_frees+=1
        if (lib,off)==(EX,210) and self.a(1)==UCL:
            assert not self.list_live and not self.cl
            self.ucl_frees+=1
        if (lib,off)==(GFX,414) and self.d(0)==1:
            assert not self.list_live or self.closed
            if self.seen_overlay and not self.closed:
                assert self.detach_at is not None and self.frames-self.detach_at>=2
                assert not self.cl and UCL not in self.alloc and self.hidden
            self.releases1+=1
            self.release_at=self.frames
        restoring=(lib,off)==(INTUI,60) and self.seen_overlay and not self.closed
        if restoring:
            assert not self.list_live and self.own.issubset(FIXED)
            assert not self.cl and UCL not in self.alloc
            assert self.release_at is not None
            # On the nominal cycle all six other reservations remain.
            if self.own==FIXED:assert self.frames-self.release_at>=2
        if (lib,off)==(INTUI,378) and original=='detachpersist2' and self.rebuild>=4:
            self.fault='detachpersist'
        if (lib,off)==(INTUI,66) and self.r32(VP+20) and original!='closefallback':
            # Successful fallback close retires the screen-owned list.
            self.list_live=False
        try:
            super().os(u,pc,size,user)
        finally:
            self.fault=original
        if (lib,off)==(GFX,426) and self.r16(self.a(1)+10)==1 and self.acquires1>1:
            if original=='calagain':
                p=self.r32(self.a(1));self.w16(p,self.r16(p)^1)
            if original=='neutralagain':
                p=self.r32(self.a(1));self.w32(p+HEAD,1)
        if restoring:
            if self.own==FIXED:
                assert self.r32(TAB+4)==0 and self.r8(GFX+166)==0xfd
                assert not self.hidden
                self.restores.append(self.frames)
            self.seen_overlay=False
        if (lib,off)==(GFX,270) and self.ever_overlay:
            if self.fixed is not None and not self.closed:
                assert tuple(bytes(self.u.mem_read(DATA+i*DATA_STRIDE,SPRITE_BYTES)) for i in range(2,8))==self.fixed
            if not self.hidden and not self.closed and self.own==FIXED:
                assert not self.list_live and self.r32(VP+20)==0 and self.r32(TAB+4)==0
                self.off_frames+=1
                if original=='focusoff' and len(self.restores)==1:self.w32(VIEW,0)
                if original=='widthoff' and len(self.restores)==1:
                    self.w16(GFX+444,2);self.w16(GFX+446,4)
        if (lib,off)==(INTUI,66) and self.closed:
            self.list_live=False
        if (lib,off)==(EX,210) and self.a(1) in (STREAM,STREAM+1):
            assert not self.list_live and self.closed

def check_success(m):
    assert m.run()==0 and m.normal_cursor and m.copper_freed and m.stream_freed
    assert len(m.activations)==len(m.restores)==CYCLES
    assert m.acquires1==m.releases1==CYCLES
    assert m.ucl_allocs==m.ucl_frees==m.cop_allocs==m.cop_frees==CYCLES
    assert m.rebuild==m.rethink==1+2*CYCLES
    assert m.off_frames==OFF_FRAMES*CYCLES
    assert all(r-a==ON_FRAMES+6 for a,r in zip(m.activations,m.restores))
    assert all(b-a>=OFF_FRAMES+4 for a,b in zip(m.restores,m.activations[1:]))
    assert m.ac==8 and m.gets==6+CYCLES
    assert not m.list_live and m.mouse_moves>0 and m.mouse_recursive_moves==0
    assert m.abstract_cases==656*CYCLES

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
            'lofduring':24,'getagain':26,'calagain':27,'neutralagain':27,
            'uclagain':18,'cinitagain':18,'focusoff':28,'widthoff':28,
            'make4':19,'rethink4':19,'make5':21,'rethink5':21,'detachpersist2':90}
    faults.update({'data'+str(i):15 for i in range(8)})
    faults.update({'get'+str(i):16 for i in range(1,8)})
    cases=0; cycles=0; handoffs=0
    for base in (0x10000,0x20000):
        for version in (39,40,47):
            for top in (0,32,44,60,64):
                m=LifecycleModel(code,base,version,top=top)
                check_success(m)
                cycles+=len(m.restores);handoffs+=m.abstract_cases;cases+=1
            for fault,rc in dict(faults,**({'oddmissing':15} if version!=39 else {})).items():
                m=LifecycleModel(code,base,version,fault)
                actual=m.run()
                assert actual==rc,(fault,actual,rc)
                if fault in ('getagain','calagain','neutralagain','uclagain','cinitagain','focusoff','widthoff'):
                    assert len(m.activations)==len(m.restores)==1
                if fault=='detachpersist2':
                    assert m.closed_before_release and len(m.activations)==2 and len(m.restores)==1
                if rc!=92:assert not m.list_live
                cases+=1;cycles+=len(m.restores);handoffs+=m.abstract_cases
            m=LifecycleModel(code,base,version,top=65)
            assert m.run()==17 and not m.activations
            cases+=1
    print('S3A3_P5A_CPU_MODEL_PASS',cases,'cases',len(code),'bytes',sha256(code).hexdigest())
    print('S3A3_P5A_LIFECYCLE_MODEL_PASS',cycles,'completed on/off cycles;',CYCLES,'per positive run')
    print('S3A3_P5A_ABSTRACT_HANDOFF_CASES',handoffs)
    print('REAL_DMA_AND_OS_RENDER_NOT_TESTED')

if __name__=='__main__':main()
