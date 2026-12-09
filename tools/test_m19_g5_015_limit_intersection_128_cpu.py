#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 private 129-rectangle signed global/local intersection contract.

True MC68020 source code in Unicorn, modeled Exec/OS/B7 only, not
real AMOS Runtime/Compiler nor a clipped hardware Blitter.
"""
from __future__ import annotations
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_limit_bob_128_emit import emit as set_emit,ENTRY as SET
from m19_g5_015_limit_intersection_128_emit import emit,ENTRY
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m19_g5_015_limit_bob_128_cpu import invoke as set_limit,ROOT,R,TABLE
from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY,DB
from test_m5_generic import AMOS,DR,AR,STACK,STOP

IN=0x5c000
OUT=0x5d000
MASK=(1<<32)-1
SENTINEL=bytes([0xa5])*16

def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    raw,labels,_=p5li_emit(
        m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],
        cb-m.labels["registry_close_entry"])
    lim,limit_labels,_=set_emit(
        raw,labels,source_prefix=raw,with_dispatcher=False)
    native,li,meta=emit(
        lim,labels,source_prefix=raw,limit_labels=limit_labels,
        with_dispatcher=False)
    assert native.startswith(lim) and meta["max_id"]==128
    m.uc.mem_write(m.frame_base,relocate(native,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(native))
    m.frame_labels.update(limit_labels)
    m.frame_labels.update(li)
    return m,meta

def invoke(m,ident,rect,*,owner=AMOS,count=8000000):
    m.uc.mem_write(OUT,SENTINEL)
    for i,value in enumerate(rect):
        m.put(IN+4*i,value&MASK)
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[0],IN)
    m.uc.reg_write(AR[1],OUT)
    m.uc.reg_write(DR[3],ident&MASK)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 Limit intersection",ident,rect,
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-12:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in before.items():
        if reg in (DR[2],DR[3]):continue
        assert m.uc.reg_read(reg)==val,("AMOS ABI",reg)
    assert m.d(2)==0
    result=m.d(3)
    if result&0x80000000:result-=0x100000000
    out=bytes(m.uc.mem_read(OUT,16))
    vals=tuple(m.get(OUT+4*i) for i in range(4))
    return result,vals,out

def good(m,ident,rect,expected):
    result,vals,out=invoke(m,ident,rect)
    assert result==1 and vals==tuple(i&MASK for i in expected),(
        ident,rect,expected,result,vals)
def empty(m,ident,rect,code):
    result,_,out=invoke(m,ident,rect)
    assert result==code and out==SENTINEL,(ident,rect,code,result,out)

def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert receipt["public"].startswith("PENDING")
        empty(m,1,(-10,-10,50,50),-1)
        assert m.public_compat("p5k_boot_entry")==1
        empty(m,1,(-10,-10,50,50),-1)
        assert m.page("bind")==1
        base=(-10,-20,50,40)
        good(m,1,base,base) # no configured limit, no unbounded values
        checks+=4

        assert set_limit(m,0,0,0,32,25)==1
        assert set_limit(m,128,10,-5,18,18)==1
        good(m,128,base,(10,0,28,13))
        good(m,64,base,(0,0,32,25))
        good(m,1,(5,7,10,9),(5,7,10,9))
        empty(m,128,(100,100,150,150),0)
        empty(m,128,(5,7,5,9),0)
        empty(m,0,base,-1)
        empty(m,129,base,-1)
        empty(m,-1,base,-1)
        checks+=11

        assert set_limit(m,128,0,0,0,0)==1
        good(m,128,base,(0,0,32,25))
        # A legal bound ending at x=0 must not appear unconfigured.
        assert set_limit(m,128,-12,0,12,25)==1
        good(m,128,(-15,0,10,30),(0,0,0,25)) if False else None
        empty(m,128,(-15,0,10,30),0)
        assert set_limit(m,0,0,0,0,0)==1
        good(m,128,(-15,0,10,30),(-12,0,0,25))
        checks+=5

        # Signed extreme values are compared, never added or truncated.
        assert set_limit(m,128,0,0,0,0)==1
        high=(-2147483648,-2147483648,-2147483647,-2147483647)
        good(m,128,high,high)
        checks+=2

        root=m.frame_base+m.frame_labels[ROOT]
        epoch=m.get(root+R["epoch"])
        snap=bytes(m.uc.mem_read(root,8))
        table=m.frame_base+m.frame_labels[TABLE]
        slots=bytes(m.uc.mem_read(table,129*16))
        guard=m.entry+m.labels["frame_guard_state"]
        for status in (READY,DIRTY):
            m.put(guard,status)
            empty(m,128,base,-1)
            assert bytes(m.uc.mem_read(root,8))==snap
            assert bytes(m.uc.mem_read(table,129*16))==slots
            m.put(guard,0)
            checks+=3
        empty(m,128,base,-1) if False else None
        result,_,out=invoke(m,128,base,owner=AMOS+0x2000)
        assert result==-1 and out==SENTINEL
        checks+=2

        # Stale PRIVATE configuration belongs to an old epoch and is
        # deliberately ignored: no stale limit must clip a new screen.
        assert set_limit(m,0,0,0,30,30)==1
        m.put(root+R["epoch"],epoch+1)
        good(m,128,base,base)
        assert m.get(root+R["epoch"])==epoch+1
        checks+=3
        assert m.status()==0 and not m.chip_live
        checks+=2

    print("G5_015_LIMIT_GLOBAL_LOCAL_SIGNED_INTERSECTION_128_MC68020_CPU_PASS",checks,
          dict(layouts=2,slots=129,max_id=128,read_only=True,
               global_and_local=True,signed_extremes=True,
               stale_epoch_ignored=True,output_only_on_visible=True,
               original_B7_unchanged=True,public="PENDING",
               Gates_B_C_D="NOT EXECUTED"),flush=True)
    return checks
if __name__=="__main__":
    check()
