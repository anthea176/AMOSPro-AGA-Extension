#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 native Flip 128 signed hotspot geometry and unchanged Bob anchor.

Unicorn MC68020 with modeled Exec/AMOS/B7, original source P5d/P5h,
no actual AGBO Chip flip, true Runtime B/Compiler C/DMA D.
"""
from __future__ import annotations
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_bob_flip_128_emit import emit as flip_emit,SET
from m19_g5_015_bob_flip_hotspot_128_emit import emit,ENTRY
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m19_g5_015_bob_flip_128_cpu import invoke as flip
from test_m5_generic import AMOS,DR,AR,STACK,STOP

IN=0x5C000
OUT=0x5D000
MASK=(1<<32)-1
SENTINEL=bytes([0xa5])*16

def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    raw,labels,_=p5li_emit(m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],cb-m.labels["registry_close_entry"])
    mode,mode_labels,_=flip_emit(
        raw,labels,source_prefix=raw,with_dispatcher=False)
    native,li,meta=emit(
        mode,labels,source_prefix=raw,flip_labels=mode_labels,
        with_dispatcher=False)
    assert native.startswith(mode) and meta["slots"]==128
    m.uc.mem_write(m.frame_base,relocate(native,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(native))
    m.frame_labels.update(mode_labels);m.frame_labels.update(li)
    return m,meta

def invoke(m,ident,geo,*,owner=AMOS,count=8000000):
    m.uc.mem_write(OUT,SENTINEL)
    for i,val in enumerate(geo):
        m.put(IN+4*i,val&MASK)
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[0],IN);m.uc.reg_write(AR[1],OUT)
    m.uc.reg_write(DR[3],ident&MASK)
    saved={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 Flip 128 hotspot",ident,geo,str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in saved.items():
        if reg in (DR[2],DR[3]):continue
        assert m.uc.reg_read(reg)==val,("AMOS ABI",reg)
    assert m.d(2)==0
    return m.d(3),tuple(m.get(OUT+4*i) for i in range(4)),bytes(m.uc.mem_read(OUT,16))

def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert receipt["public"].startswith("PENDING")
        assert invoke(m,128,(8,7,1,2))[0]==0
        assert m.public_compat("p5k_boot_entry")==1
        assert m.page("bind")==1
        checks+=3
        objects={1:(10,20,16),64:(11,23,11),
                 65:(10,-3,19),127:(11,8,-17),128:(10,41,21)}
        for ident,(bank,x,y) in objects.items():
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=x,y=y)==1
            checks+=2
        for ident,(bank,x,y) in objects.items():
            for mode in range(4):
                assert flip(m,SET,ident,mode)==1
                w,h,hx,hy=8,7,1,2
                hotx=(w-1-hx) if mode&1 else hx
                hoty=(h-1-hy) if mode&2 else hy
                res,vals,_=invoke(m,ident,(w,h,hx,hy))
                assert res==1 and vals==tuple(z&MASK for z in (
                    x-hotx,y-hoty,hotx,hoty)),(layout,ident,mode,vals)
                checks+=3
        assert flip(m,SET,128,3)==1
        res,vals,_=invoke(m,128,(8,7,-2,-1))
        assert res==1 and vals==tuple(x&MASK for x in (32,14,9,7))
        checks+=2
        for geo in ((0,7,1,2),(8,0,1,2),(-1,7,1,2),
                    (8,-1,1,2),(2147483647,8,-2147483648,0)):
            res,vals,out=invoke(m,128,geo)
            assert res==0 and out==SENTINEL,(layout,geo,res)
            checks+=2
        for ident in (0,-1,129,66):
            res,vals,out=invoke(m,ident,(8,7,1,2))
            assert res==0 and out==SENTINEL
            checks+=2
        res,_,out=invoke(m,128,(8,7,1,2),owner=AMOS+0x2000)
        assert res==0 and out==SENTINEL
        checks+=2
        assert m.public_compat("p5k_bob_off_entry",ident=128)==1
        assert invoke(m,128,(8,7,1,2))[0]==0
        checks+=2
        assert not m.chip_live and len(m.snap_allocs)==2
        checks+=1
    print("G5_015_FLIP_128_HOTSPOT_P2B_SIGNED_GEOMETRY_MC68020_CPU_PASS",checks,
          dict(layouts=2,capacity=128,modes=4,
               signed_overflow_refused=True,anchor_stays_logical=True,
               P2b_mirror_hotspot_formula=True,
               AGBO_geometry_provenance="CALLER NOT YET WIRED",
               actual_Chip_image_variant="PENDING",public="PENDING",
               Gates_B_C_D="NOT EXECUTED"),flush=True)
    return checks
if __name__=="__main__":
    check()
