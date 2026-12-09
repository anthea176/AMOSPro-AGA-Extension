#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""128 Bob Planes private setter, selected active IDs and native GetP ABI.

Unicorn MC68020 two layouts, exact P5d/P5h AGBO and B8 ownership,
modeled Exec/AMOS/graphics. Real RastPort B7/Runtime/Compiler untested.
"""
from __future__ import annotations
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_limit_bob_128_emit import emit as limit_emit
from m19_g5_015_limit_intersection_128_emit import emit as clip_emit
from m19_g5_015_bob_planes_128_emit import emit,SET,READ,ROOT,TABLE,R
from test_m19_g5_015_limit_intersection_128_cpu import prepare as clip_prepare
from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

ARG=0x5c000
MASK=(1<<32)-1

def prepare(layout):
    m,_=clip_prepare(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    raw,labels,_=p5li_emit(
        m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],
        cb-m.labels["registry_close_entry"])
    lim,ll,_=limit_emit(raw,labels,source_prefix=raw,with_dispatcher=False)
    clipped,_,_=clip_emit(
        lim,labels,source_prefix=raw,limit_labels=ll,with_dispatcher=False)
    native,li,meta=emit(
        clipped,labels,source_prefix=raw,with_dispatcher=False)
    assert native.startswith(clipped) and meta["slots"]==128
    m.uc.mem_write(m.frame_base,relocate(native,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(native))
    m.frame_labels.update(li)
    return m,meta

def invoke(m,name,ident,mask=255,*,owner=AMOS,count=8000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[3],ARG)
    m.put(ARG,ident&MASK)
    m.uc.reg_write(DR[3],(mask if name==SET else ident)&MASK)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[name],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 Bob Planes 128",name,ident,mask,
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-12:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    assert m.a(3)==ARG+(4 if name==SET else 0)
    for reg,val in before.items():
        if reg in (DR[2],DR[3],AR[3] if name==SET else DR[3]):
            continue
        assert m.uc.reg_read(reg)==val,("AMOS ABI",name,reg)
    assert m.d(2)==0
    v=m.d(3)
    return v-0x100000000 if v&0x80000000 else v

def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert receipt["public"].startswith("PENDING")
        root=m.frame_base+m.frame_labels[ROOT]
        table=m.frame_base+m.frame_labels[TABLE]
        assert invoke(m,SET,1,0x81)==0 and invoke(m,READ,1)==-1
        assert m.public_compat("p5k_boot_entry")==1
        assert invoke(m,SET,1,0x81)==0 and invoke(m,READ,1)==-1
        assert m.page("bind")==1
        assert invoke(m,SET,1,0x81)==0 and invoke(m,READ,1)==-1 # inactive
        checks+=5

        for ident in (1,64,65,128):
            assert m.run_select(10 if ident&1 else 11)==1
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=ident%17,y=ident%23)==1
            checks+=2
        for ident in (1,64,65,128):
            assert invoke(m,READ,ident)==255
            checks+=1
        assert invoke(m,SET,1,0x81)==1
        assert invoke(m,READ,1)==0x81
        assert m.get(table)==0x7e
        assert invoke(m,SET,128,0)==1
        assert invoke(m,READ,128)==0
        assert m.get(table+127*4)==0xff
        assert invoke(m,SET,65,255)==1
        assert invoke(m,READ,65)==255
        assert m.get(table+64*4)==0
        assert invoke(m,READ,64)==255
        checks+=10

        before=bytes(m.uc.mem_read(table,512))
        for ident,mask in ((1,-1),(1,256),(1,0x10000),
                           (0,1),(129,1),(-1,1),(127,256)):
            assert invoke(m,SET,ident,mask)==0
            assert bytes(m.uc.mem_read(table,512))==before
            checks+=2
        for ident in (0,-1,129):
            assert invoke(m,READ,ident)==-1
            checks+=1
        assert invoke(m,SET,1,2,owner=AMOS+0x1000)==0
        assert invoke(m,READ,1,owner=AMOS+0x1000)==-1
        assert bytes(m.uc.mem_read(table,512))==before
        checks+=3

        guard=m.entry+m.labels["frame_guard_state"]
        for status in (READY,DIRTY):
            m.put(guard,status)
            assert invoke(m,SET,1,255)==0
            assert invoke(m,READ,1)==-1
            assert bytes(m.uc.mem_read(table,512))==before
            m.put(guard,0)
            checks+=3
        assert m.public_compat("p5k_bob_off_entry",ident=1)==1
        assert invoke(m,SET,1,5)==0 and invoke(m,READ,1)==-1
        assert m.run_select(10)==1
        assert m.public_compat("p5k_bob_set_entry",
               ident=1,image=1,x=2,y=3)==1
        assert invoke(m,READ,1)==0x81 # preserve mode across Off/On
        checks+=4

        epoch=m.get(root+R["epoch"]);assert epoch!=0
        m.put(root+R["epoch"],epoch+1)
        assert invoke(m,READ,1)==255
        assert m.get(table)==0x7e # read does not mutate prior config
        assert invoke(m,SET,128,0x24)==1
        assert invoke(m,READ,128)==0x24
        assert invoke(m,READ,1)==255
        assert m.get(table)==0
        assert m.get(root+R["epoch"])==epoch
        checks+=7

        assert m.island_allocs==1 and len(m.snap_allocs)==2
        m.invoke_guard("close")
        assert m.page("retire")==1
        assert invoke(m,SET,128,255)==0
        assert invoke(m,READ,128)==-1
        checks+=4
    print("G5_015_BOB_PLANES_128_ACTIVE_P5D_EPOCH_GETP_MC68020_CPU_PASS",checks,
          dict(layouts=2,slots=128,default_mask=255,
               no_destination_planes_mask0=True,P2c_inverse_encoding=True,
               stale_owner_epoch_refused=True,off_then_on_retains_mask=True,
               A3_arg_pops=4,original_B7_mask_hook="PENDING",
               installed_lib_untouched=True,BCD_DMA="NOT EXECUTED"),flush=True)
    return checks
if __name__=="__main__":
    check()
