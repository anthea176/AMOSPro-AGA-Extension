#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5lg source-private P1e empty-bank/last-image MC68020 CPU cases.

Tests actual emitted MC68020 instructions with two independent relocations.
AMOS Lst.Cree/Lst.Del/Bnk.Change, Exec and graphics are modeled as before.
No public AP20 token, actual AMOS Runtime/Compiler, or physical DMA claim.
"""
from __future__ import annotations

from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5lg_p1e_empty_edge_128_emit import emit,R
from m19_g5_p5lf_p1e_alloc_repack_128_emit import emit as emit_p5lf
from m19_p0a_multi_bob_abk import (
    delete_images,insert_blank_image,empty_bank,parse_payload,
)
from test_m19_g5_p5lf_p1e_alloc_repack_128_cpu import loaded as loaded_p5lf
from test_m19_g5_p5le_p1e_prepared_128_cpu import signature
from test_m19_g5_frame_preflight_128_cpu import ISLAND
from test_m19_p0j_swap_barrier_gate_a import DIRTY,READY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

def loaded(layout):
    m,_=loaded_p5lf(layout)
    callback=m.labels["p5i_b7_callback_entry"]
    registry_delta=callback-m.labels["registry_state"]
    raw,labels,meta=emit(m.bank_delta,m.guard_delta,registry_delta)
    old,_,_=emit_p5lf(m.bank_delta,m.guard_delta,registry_delta)
    assert raw.startswith(old)
    m.uc.mem_write(m.frame_base,relocate(raw,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(raw))
    m.frame_labels=labels
    return m,meta

def edit(m,bank,first,last=0,width=8,height=7,depth=8,
         *,owner=AMOS,count=40000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x114400+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    for reg,value in ((DR[1],bank),(DR[2],first),(DR[3],last),
                      (DR[4],width),(DR[5],height),(DR[6],depth)):
        m.uc.reg_write(reg,value&0xffffffff)
    prev={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(
            m.frame_base+m.frame_labels["p5lg_p1e_empty_edge_128_entry"],
            STOP,count=count)
    except Exception as e:
        raise AssertionError(("P5lg MC68020 fault",str(e),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            len(m.alive),m.notifications)) from e
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4,("P5lg SP",hex(m.a(7)))
    for reg,value in prev.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==value,("P5lg ABI",reg,hex(value),hex(m.uc.reg_read(reg)))
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def check():
    count=0
    for layout in ("interpreted","compiled"):
        m,meta=loaded(layout)
        assert meta["slots"]==128
        assert m.public_compat("p5k_boot_entry")==1
        assert m.run_select(10)==1
        assert m.public_compat("p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
        assert m.run_select(11)==1
        assert m.public_compat("p5k_bob_set_entry",ident=64,image=1,x=9,y=11)==1
        assert m.run_select(10)==1
        stamp128=m.frame_base+m.frame_labels["identity_stamp_table"]+127*16
        stamp64=m.frame_base+m.frame_labels["identity_stamp_table"]+63*16
        before64=bytes(m.uc.mem_read(stamp64,16))
        original=m.bank_payload(10)
        before=signature(m,10)
        initial_alive=set(m.alive)
        expected=delete_images(original,1,1)
        assert len(expected)==32 and not parse_payload(expected).images
        # Reject malformed last-delete metadata, B5 dirty/ready, foreign A5.
        for kw in (dict(first=0,last=1),dict(first=4097,last=4097),
                   dict(first=2,last=2),dict(first=1,last=0),
                   dict(first=2,last=1)):
            args=dict(bank=10,first=1,last=1);args.update(kw)
            assert edit(m,**args)==0,("incorrectly accepted",kw)
            assert signature(m,10)==before and set(m.alive)==initial_alive
            count+=1
        for state in (DIRTY,READY):
            guard=m.entry+m.labels["frame_guard_state"]
            m.put(guard,state)
            snap=signature(m,10)
            assert edit(m,10,1,1)==0 and signature(m,10)==snap
            m.put(guard,0)
            count+=1
        assert edit(m,10,1,1,owner=AMOS+0x2000)==0
        assert signature(m,10)==before
        count+=1

        # No B7 Chip-cache may exist during bank edit.
        root=m.entry+m.labels["registry_state"]
        m.put(root,AMOS);m.put(root+4,0xc20000)
        snap=signature(m,10)
        assert edit(m,10,1,1)==0 and signature(m,10)==snap
        m.put(root,0);m.put(root+4,0)
        count+=1

        # Lst.Cree failed: no new node, old bank/source/stamps unchanged.
        m.alloc_fail=True
        assert edit(m,10,1,1)==0
        m.alloc_fail=False
        assert signature(m,10)==before and set(m.alive)==initial_alive
        count+=2

        # Corrupt the NEW canonical empty payload AFTER native P1e repack:
        # the guarded commit must refuse and Lst.Del rollback its node.
        inj={"enabled":True,"called":0}
        target=m.frame_base+m.frame_labels["p5lg_commit_canonical_empty"]
        def invalid_new(uc,address,size,user):
            if inj["enabled"]:
                inj["called"]+=1
                node=m.get(m.a(4)+R["new_node"])
                assert node and node in m.alive
                m.put(node+24+28,1) # AGBO reserved field forbidden
        m.uc.hook_add(UC_HOOK_CODE,invalid_new,begin=target,end=target)
        assert edit(m,10,1,1)==0
        assert inj["called"]==1
        assert signature(m,10)==before and set(m.alive)==initial_alive
        inj["enabled"]=False
        count+=3

        oldnode=m.find(10)
        history=[]
        start=m.frame_base+m.frame_labels["p5lg_commit_canonical_empty"]
        end=m.frame_base+m.frame_labels["p5lg_commit_refuse"]
        def trace_commit(uc,address,size,user):
            if start<=address<=end:
                history.append((address-m.frame_base,
                                bytes(uc.mem_read(address,size)).hex(),
                                m.d(0),m.d(1),m.d(3)))
                if len(history)>14: del history[0]
        m.uc.hook_add(UC_HOOK_CODE,trace_commit,begin=start,end=end)
        assert edit(m,10,1,1)==1,("P5lg last delete refused",layout,m.calls[-12:],
                                 history,m.get(root),m.get(root+4))
        assert m.find(10)!=oldnode and oldnode not in m.alive
        assert m.bank_payload(10)==expected
        assert m.get(ISLAND+127*24+16)==0
        assert bytes(m.uc.mem_read(stamp128,16))==bytes(16)
        assert bytes(m.uc.mem_read(stamp64,16))==before64
        assert m.get(m.entry+m.labels["bank_active_state"]+4)==m.find(10)+24
        assert len(m.alive)==len(initial_alive)
        count+=8

        # Existing empty AGBO -> native blank image via original repacker.
        # The old empty bank is now selected, no Bob128 has its old image.
        blank=insert_blank_image(expected,3,17,9,4)
        after_delete=signature(m,10)
        priornode=m.find(10)
        assert edit(m,10,3,0,17,9,4)==1,("P5lg empty insert refused",layout,m.calls[-12:])
        assert m.find(10)!=priornode and priornode not in m.alive
        assert m.bank_payload(10)==blank
        assert m.get(ISLAND+127*24+16)==0
        assert bytes(m.uc.mem_read(stamp64,16))==before64
        assert m.public_compat("p5k_bob_set_entry",ident=128,image=3,x=8,y=4)==1
        assert m.get(stamp128)==m.find(10)+24
        assert m.get(stamp128+4)==parse_payload(blank).generation
        assert len(m.alive)==len(initial_alive)
        count+=9

        # A distinct fresh AMOS empty bank also supports 1/4/8 plane
        # first image without assuming 320x256x8 screen geometry.
        for width,height,depth in ((9,7,1),(39,11,4),(64,19,8)):
            geom,_=loaded(layout)
            assert geom.public_compat("p5k_boot_entry")==1
            assert geom.run_select(12)==1
            base=geom.bank_payload(12)
            assert base==empty_bank()
            other=geom.bank_payload(11)
            expected=insert_blank_image(base,5,width,height,depth)
            assert edit(geom,12,5,0,width,height,depth)==1,(
                layout,width,height,depth,geom.calls[-12:])
            assert geom.bank_payload(12)==expected
            assert geom.bank_payload(11)==other
            assert geom.public_compat("p5k_bob_set_entry",ident=128,image=5,x=2,y=3)==1
            count+=5

        # Fail-closed on a corrupt OLD canonical empty payload, not a
        # permissive count==0 bypass. Roll back all AMOS nodes and stamps.
        bad,_=loaded(layout)
        assert bad.public_compat("p5k_boot_entry")==1
        assert bad.run_select(12)==1
        ptr=bad.find(12)+24+28
        bad.put(ptr,1)
        snap=signature(bad,12)
        alive=set(bad.alive)
        assert edit(bad,12,5,0,8,7,2)==0
        assert signature(bad,12)==snap and set(bad.alive)==alive
        count+=3

    print("G5_P5LG_P1E_CANONICAL_EMPTY_AND_LAST_DELETE_128_MC68020_CPU_PASS",count,
          dict(placements=2,amos_services="Lst.Cree/Lst.Del/Bnk.Change MODELED",
          edge="OLD_EMPTY_INSERT / DELETE_ALL_TO_EMPTY",
          shared_stamps_128="P5d/P0f",planes=[1,4,8],
          cache="LIVE CHIP REGISTRY REFUSED",
          public="NOT BOUND",Gates_B_C_D="NOT EXECUTED"),flush=True)
    return count

if __name__=="__main__":
    check()
