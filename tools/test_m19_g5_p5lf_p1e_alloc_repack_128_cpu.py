#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5lf native MC68020 P1e Lst.Cree/repack/commit with 128 P5d Bobs.

Tests the REAL emitted instructions, two relocations, historical AMOS
Lst.Cree/Lst.Del/Bnk.Change MOCKS, full AGBO payload bytes, and fail-after-
allocation rollback. Not actual Runtime, Compiler, DMA, or public AMOS API.
"""
from __future__ import annotations

from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5lf_p1e_alloc_repack_128_emit import emit
from m19_p0a_multi_bob_abk import insert_blank_image,delete_images,parse_payload
from m19_p0a_amos_bank_transaction_emit import CUR_BANKS_A5
from test_m19_g5_p5le_p1e_prepared_128_cpu import loaded as loaded_p5le, signature
from test_m19_g5_frame_preflight_128_cpu import ISLAND
from test_m19_p0j_swap_barrier_gate_a import DIRTY,READY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

def loaded(layout):
    m,_=loaded_p5le(layout)
    callback=m.labels["p5i_b7_callback_entry"]
    registry_delta=callback-m.labels["registry_state"]
    raw,labels,meta=emit(m.bank_delta,m.guard_delta,registry_delta)
    from m19_g5_p5le_p1e_prepared_128_emit import emit as emit_p5le
    previous,_,_=emit_p5le(m.bank_delta,m.guard_delta,registry_delta)
    assert raw.startswith(previous)  # source bytes, BEFORE Unicorn relocation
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
        m.uc.emu_start(m.frame_base+m.frame_labels["p5lf_p1e_alloc_repack_commit_128_entry"],
                       STOP,count=count)
    except Exception as e:
        raise AssertionError(("P5lf MC68020 fault",str(e),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            len(m.alive),m.notifications)) from e
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4,("P5lf SP",hex(m.a(7)))
    for reg,value in prev.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==value,("P5lf ABI",reg,hex(value),hex(m.uc.reg_read(reg)))
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def check():
    count=0
    for layout in ("interpreted","compiled"):
        m,meta=loaded(layout)
        assert meta["slots"]==128 and meta["allocation"].startswith("AMOS")
        assert m.public_compat("p5k_boot_entry")==1
        assert m.run_select(10)==1
        assert m.public_compat("p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
        assert m.run_select(11)==1
        assert m.public_compat("p5k_bob_set_entry",ident=64,image=1,x=10,y=9)==1
        assert m.run_select(10)==1
        original=m.bank_payload(10)
        before=signature(m,10)
        initial_alive=set(m.alive)
        expected=insert_blank_image(original,2,8,7,8)
        assert len(parse_payload(expected).images)==2
        # Reject malformed edit metadata and unknown bank, no allocation.
        for kw in (dict(first=0),dict(first=4097),dict(first=1),
                   dict(first=2,width=0),dict(first=2,height=0),
                   dict(first=2,depth=9),dict(first=2,width=4097),
                   dict(first=2,width=4096,height=4096),
                   dict(first=2,last=1)):
            args=dict(bank=10,first=2)
            args.update(kw)
            assert edit(m,**args)==0,("incorrectly accepted",kw)
            assert signature(m,10)==before
            assert set(m.alive)==initial_alive
            count+=1
        for status in (DIRTY,READY):
            guard=m.entry+m.labels["frame_guard_state"]
            m.put(guard,status)
            oldsig=signature(m,10)
            assert edit(m,10,2)==0 and signature(m,10)==oldsig
            m.put(guard,0)
            count+=1
        assert edit(m,10,2,owner=AMOS+0x2000)==0
        assert signature(m,10)==before
        count+=1

        # Lst.Cree refusal: owner table, bank and exact 128 stamps untouched.
        m.alloc_fail=True
        assert edit(m,10,2)==0
        m.alloc_fail=False
        assert set(m.alive)==initial_alive and signature(m,10)==before
        count+=2

        # Native stage allocated successfully, but changed B5 state before
        # P5le commit: Lst.Del must roll back the temporary, live list intact.
        inject={"enabled":True,"called":0}
        target=m.frame_base+m.frame_labels["p5le_p1e_commit_prepared_bank_128_entry"]
        def deny_commit(uc,address,size,user):
            if inject["enabled"]:
                inject["called"]+=1
                m.put(m.entry+m.labels["frame_guard_state"],DIRTY)
        m.uc.hook_add(UC_HOOK_CODE,deny_commit,begin=target,end=target)
        oldsig=signature(m,10)
        assert edit(m,10,2)==0
        assert inject["called"]==1
        m.put(m.entry+m.labels["frame_guard_state"],0)
        assert signature(m,10)==oldsig
        assert set(m.alive)==initial_alive
        assert m.find(10) and m.bank_payload(10)==original
        assert m.notifications==before[5]
        inject["enabled"]=False
        count+=5

        # True AMOS-node allocation and full native source repack/commit.
        oldnode=m.find(10)
        oldnodes=len(m.alive)
        stamp64=m.frame_base+m.frame_labels["identity_stamp_table"]+63*16
        stamp128=m.frame_base+m.frame_labels["identity_stamp_table"]+127*16
        stamp64_before=bytes(m.uc.mem_read(stamp64,16))
        assert edit(m,10,2,0,8,7,8)==1,("P5lf insert refused",layout,m.calls[-12:])
        assert m.find(10)!=oldnode and oldnode not in m.alive
        assert len(m.alive)==oldnodes
        assert m.bank_payload(10)==expected
        assert m.notifications==before[5]+1
        assert bytes(m.uc.mem_read(stamp64,16))==stamp64_before
        assert m.get(stamp128)==m.find(10)+24
        assert m.get(stamp128+4)==parse_payload(expected).generation
        assert m.get(ISLAND+127*24+16)==1
        assert m.get(m.entry+m.labels["bank_active_state"]+4)==m.find(10)+24
        count+=10

        # Delete ID 1 with non-empty resulting AGBO. Bob128 is OFF, while
        # a later Bob127 bound to image2 stays valid and stamp refreshed.
        assert m.public_compat("p5k_bob_set_entry",ident=127,image=2,x=3,y=4)==1
        expected2=delete_images(expected,1,1)
        oldnode=m.find(10)
        assert edit(m,10,1,1)==1
        assert m.find(10)!=oldnode and oldnode not in m.alive
        assert m.bank_payload(10)==expected2
        assert m.get(ISLAND+127*24+16)==0
        assert bytes(m.uc.mem_read(stamp128,16))==bytes(16)
        stamp127=m.frame_base+m.frame_labels["identity_stamp_table"]+126*16
        assert m.get(ISLAND+126*24+16)==1
        assert m.get(stamp127)==m.find(10)+24
        assert bytes(m.uc.mem_read(stamp64,16))==stamp64_before
        count+=9

        # Last image and empty OLD bank require separately qualified path.
        oldsig=signature(m,10)
        alive=set(m.alive)
        assert edit(m,10,2,2)==0
        assert signature(m,10)==oldsig and set(m.alive)==alive
        assert m.run_select(12)==1
        emptysnap=signature(m,12)
        assert edit(m,12,1,0,13,16,2)==0
        assert signature(m,12)==emptysnap
        count+=4

        # AGBO image geometry is NOT a hardcoded 320x256x8 screen.
        # Mixed image sizes/depths and non-16px width (actual stride and
        # padding) go through the native repack and P5h full validation.
        for width,height,depth in ((17,9,1),(39,11,4),(64,19,8)):
            geom,_=loaded(layout)
            assert geom.public_compat("p5k_boot_entry")==1
            assert geom.run_select(10)==1
            assert geom.public_compat("p5k_bob_set_entry",
                       ident=128,image=1,x=5,y=7)==1
            original_geom=geom.bank_payload(10)
            expected_geom=insert_blank_image(original_geom,2,width,height,depth)
            assert edit(geom,10,2,0,width,height,depth)==1,(
                layout,width,height,depth,geom.calls[-10:])
            assert geom.bank_payload(10)==expected_geom
            assert geom.get(ISLAND+127*24+16)==1
            assert geom.get(geom.frame_base+
                    geom.frame_labels["identity_stamp_table"]+127*16)==geom.find(10)+24
            count+=4

    print("G5_P5LF_P1E_NATIVE_ALLOC_REPACK_COMMIT_128_MC68020_CPU_PASS",count,
          dict(placements=2,amos_services="Lst.Cree/Lst.Del/Bnk.Change MOCKED",
          p5lf="NATIVE size+copy, 128 stamps, rollback after allocation",
          public="NOT BOUND",Gates_B_C_D="NOT EXECUTED"),flush=True)
    return count

if __name__=="__main__":
    check()
