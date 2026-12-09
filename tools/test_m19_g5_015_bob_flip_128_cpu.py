#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 private Flip 128 orientation mode/GetP, owner, epoch, Bob life.

Actual source-linked MC68020 with modeled Exec/AMOS/B7; no image
variant transformation, hotspot, real Runtime/Compiler or DMA.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_bob_flip_128_emit import emit,SET,READ,ROOT,TABLE,R
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

ARG=0x5C000
MASK=(1<<32)-1

def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    raw,labels,_=p5li_emit(m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],cb-m.labels["registry_close_entry"])
    code,all_labels,meta=emit(
        raw,labels,source_prefix=raw,with_dispatcher=False)
    assert code.startswith(raw) and meta["slots"]==128
    m.uc.mem_write(m.frame_base,relocate(code,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(code))
    m.frame_labels.update(all_labels)
    return m,meta

def invoke(m,name,ident,mode=0,*,owner=AMOS,count=8000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[3],ARG)
    m.put(ARG,ident&MASK)
    m.uc.reg_write(DR[3],(mode if name==SET else ident)&MASK)
    prev={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[name],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 Bob Flip 128",name,ident,mode,
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-12:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    assert m.a(3)==ARG+(4 if name==SET else 0)
    for reg,val in prev.items():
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
        assert invoke(m,SET,128,3)==0 and invoke(m,READ,128)==-1
        assert m.public_compat("p5k_boot_entry")==1
        assert m.page("bind")==1
        assert invoke(m,SET,128,3)==0 and invoke(m,READ,128)==-1
        checks+=5

        for ident in (1,64,65,127,128):
            assert m.run_select(10 if ident&1 else 11)==1
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=ident%17,y=ident%23)==1
            checks+=2
        for ident in (1,64,65,127,128):
            assert invoke(m,READ,ident)==0
            checks+=1
        for ident,mode in ((1,1),(64,2),(65,3),(127,0),(128,3)):
            assert invoke(m,SET,ident,mode)==1
            assert invoke(m,READ,ident)==mode
            assert m.get(table+(ident-1)*4)==mode
            checks+=3

        before=bytes(m.uc.mem_read(table,512))
        for ident,mode in ((1,-1),(1,4),(1,256),
                           (0,1),(129,1),(-1,1),(127,999)):
            assert invoke(m,SET,ident,mode)==0
            assert bytes(m.uc.mem_read(table,512))==before
            checks+=2
        for ident in (0,-1,129):
            assert invoke(m,READ,ident)==-1
            checks+=1
        assert invoke(m,SET,1,2,owner=AMOS+0x2000)==0
        assert invoke(m,READ,1,owner=AMOS+0x2000)==-1
        assert bytes(m.uc.mem_read(table,512))==before
        checks+=3

        guard=m.entry+m.labels["frame_guard_state"]
        for status in (READY,DIRTY):
            m.put(guard,status)
            assert invoke(m,SET,1,0)==0
            assert invoke(m,READ,1)==-1
            assert bytes(m.uc.mem_read(table,512))==before
            m.put(guard,0)
            checks+=3

        assert m.public_compat("p5k_bob_off_entry",ident=65)==1
        assert invoke(m,SET,65,2)==0 and invoke(m,READ,65)==-1
        assert m.run_select(10)==1
        assert m.public_compat("p5k_bob_set_entry",
               ident=65,image=1,x=7,y=8)==1
        assert invoke(m,READ,65)==3
        checks+=4

        epoch=m.get(root+R["epoch"]);assert epoch!=0
        m.put(root+R["epoch"],epoch+1)
        assert invoke(m,READ,65)==0
        assert m.get(table+64*4)==3
        assert invoke(m,SET,128,2)==1
        assert invoke(m,READ,128)==2
        assert invoke(m,READ,65)==0
        assert m.get(table+64*4)==0
        assert m.get(root+R["epoch"])==epoch
        checks+=7

        assert m.island_allocs==1 and len(m.snap_allocs)==2
        m.invoke_guard("close")
        assert m.page("retire")==1
        assert invoke(m,SET,128,0)==0
        assert invoke(m,READ,128)==-1
        checks+=4
    print("G5_015_BOB_FLIP_128_ACTIVE_P5D_EPOCH_GETP_MC68020_CPU_PASS",checks,
          dict(layouts=2,slots=128,modes=4,default_orientation=0,
               lifetime="P5d owner and B8 epoch",off_then_on_retains_mode=True,
               AGBO_stamps_checked=True,A3_arg_pops=4,
               pixel_transform_and_hotspot="PENDING",public="PENDING",
               Gates_B_C_D="NOT EXECUTED"),flush=True)
    return checks
if __name__=="__main__":
    check()
