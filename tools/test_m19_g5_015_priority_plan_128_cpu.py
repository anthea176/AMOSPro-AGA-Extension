#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private 128 Bob priority order: signed LONG Y, stable ID tie, no DMA.

Exec/AMOS/B7 mocked under Unicorn MC68020 in two layouts. No public
token, no P5i mode consumer yet, not an actual AMOS Runtime/Compiler run.
"""
from __future__ import annotations

from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_priority_plan_128_emit import emit,ENTRY,BUFFER_BYTES
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m5_generic import AMOS,DR,AR,STACK,STOP

OUT=0x5c000

def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    raw,labels,_=p5li_emit(
        m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],
        cb-m.labels["registry_close_entry"])
    code,all_labels,meta=emit(
        raw,labels,source_prefix=raw,with_dispatcher=False)
    assert code.startswith(raw) and meta["capacity"]==128
    m.uc.mem_write(m.frame_base,relocate(code,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(code))
    m.frame_labels.update(all_labels)
    return m,meta

def invoke(m,mode,*,owner=AMOS,out=OUT,count=35000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x195000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x44000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[0],out)
    m.uc.reg_write(DR[3],mode&0xffffffff)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 Priority planner MC68020",mode,
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-12:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,value in before.items():
        if reg in (DR[2],DR[3]):continue
        assert m.uc.reg_read(reg)==value,("AMOS ABI",mode,reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def order(m):
    count=m.get(OUT)
    assert 0<=count<=128
    return [(m.get(OUT+4+i*8),m.get(OUT+8+i*8))
            for i in range(count)]

def check():
    checks=0
    rows={1:12,64:3,65:3,127:-8,128:12}
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert receipt["public"].startswith("PENDING")
        m.uc.mem_write(OUT,bytes([0xa5])*BUFFER_BYTES)
        assert invoke(m,0)==0 # no P5k owner
        assert bytes(m.uc.mem_read(OUT,BUFFER_BYTES))==bytes([0xa5])*BUFFER_BYTES
        assert m.public_compat("p5k_boot_entry")==1
        assert invoke(m,0)==1 and order(m)==[]  # empty is legal
        checks+=3
        for ident,y in rows.items():
            assert m.run_select(10 if ident%2 else 11)==1
            assert m.public_compat(
                "p5k_bob_set_entry",ident=ident,image=1,x=2,y=y)==1
            checks+=2
        table=m.get(m.frame_base+m.frame_labels["object_root"]+4)
        snapshot=bytes(m.uc.mem_read(table,128*24))
        cases={
            0:[1,64,65,127,128],
            1:[127,64,65,1,128],
            2:[128,127,65,64,1],
            3:[128,1,65,64,127],
        }
        for mode,expected in cases.items():
            assert invoke(m,mode)==1
            result=order(m)
            assert [i for y,i in result]==expected,(mode,result,expected)
            assert bytes(m.uc.mem_read(table,128*24))==snapshot
            checks+=3
        base=bytes(m.uc.mem_read(OUT,BUFFER_BYTES))
        for mode in (-1,4,0x7fffffff):
            assert invoke(m,mode)==0
            assert bytes(m.uc.mem_read(OUT,BUFFER_BYTES))==base
            checks+=2
        assert invoke(m,0,owner=AMOS+0x2000)==0
        assert bytes(m.uc.mem_read(OUT,BUFFER_BYTES))==base
        checks+=2
        # The source P5lc preflight rejects a corrupt ACTIVE flag before
        # any scratch write, including the final ID 128.
        m.put(table+127*24+16,2)
        assert invoke(m,1)==0
        assert bytes(m.uc.mem_read(OUT,BUFFER_BYTES))==base
        m.put(table+127*24+16,1)
        checks+=2
        assert invoke(m,1)==1 and [i for _,i in order(m)]==cases[1]
        checks+=1

        # FULL-capacity validation: 128 simultaneously live P5d objects,
        # two original B7 AGBO banks, signed Y and repeated Y values.
        full,_=prepare(layout)
        assert full.public_compat("p5k_boot_entry")==1
        priorities={}
        for ident in range(1,129):
            bank=10 if ident&1 else 11
            y=((ident*53)%213)-106
            assert full.run_select(bank)==1
            assert full.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=(ident%21)-10,y=y)==1, (layout,ident)
            priorities[ident]=y
        full_table=full.get(full.frame_base+full.frame_labels["object_root"]+4)
        full_before=bytes(full.uc.mem_read(full_table,128*24))
        for mode in range(4):
            expected=(
                list(range(1,129)) if mode==0
                else sorted(priorities,key=lambda i:(priorities[i],i))
                     if mode==1 else
                list(range(128,0,-1)) if mode==2
                else sorted(priorities,key=lambda i:(priorities[i],i),
                            reverse=True))
            assert invoke(full,mode)==1
            assert len(order(full))==128
            assert [i for _,i in order(full)]==expected, (layout,mode)
            assert bytes(full.uc.mem_read(full_table,128*24))==full_before
            assert full.status()==0
            checks+=5
        # Worst-case stable tie ordering: all 128 Y coordinates equal.
        # Mode 1 must retain ID ascending; mode 3 must reverse all IDs.
        for ident in range(1,129):
            assert full.run_select(10 if ident&1 else 11)==1
            assert full.public_compat("p5k_bob_set_entry",
                ident=ident,image=1,x=0,y=17)==1
        assert invoke(full,1)==1
        assert [i for _,i in order(full)]==list(range(1,129))
        assert invoke(full,3)==1
        assert [i for _,i in order(full)]==list(range(128,0,-1))
        assert full.status()==0
        checks+=128+128+6
    print("G5_015_PRIVATE_128_PRIORITY_PLAN_SIGNEDY_CPU_PASS",checks,
          dict(layouts=2,sorted_count=5,capacity=128,all_128_active=True,
               all_128_equal_Y_ties=True,full_Y_signed=True,
               priority_modes=4,no_DMA_or_B8_write=True,
               public="PENDING: not drawn by P5i",BCD="NOT EXECUTED"),flush=True)
    return checks

if __name__=="__main__":
    check()
