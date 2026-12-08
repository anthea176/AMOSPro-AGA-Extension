#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5le prepared AMOS bank-node commit, shared 128 P5d/P0f, MC68020 CPU.

Prepared detached nodes supplied from the trusted TEST fixture, not user
program memory. The native operation verifies and atomically publishes
real AMOS list links and 128 stamps. P5h does full pixel/AGBO validation;
tests use two relocation layouts and mocked AMOS/Exec/B7 graphics.
No public Insert/Delete, real Compiler/Runtime, or physical DMA claim.
"""
from __future__ import annotations

from struct import pack
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5le_p1e_prepared_128_emit import emit
from m19_p0a_amos_bank_transaction_emit import CUR_BANKS_A5
from m19_p0a_multi_bob_abk import insert_blank_image,delete_images,parse_payload
from test_m19_g5_p5ld_back_update_128_cpu import loaded as loaded_p5ld
from test_m19_g5_frame_preflight_128_cpu import ISLAND,ISLAND_BYTES
from test_m5_generic import DR,AR,AMOS,STACK,STOP

NEW0=0xc40000
NEW1=0xc60000

def loaded(layout):
    m,_=loaded_p5ld(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    registry_delta=cb-m.labels["registry_state"]
    raw,labels,meta=emit(m.bank_delta,m.guard_delta,registry_delta)
    assert raw.startswith(m.private_native)
    m.uc.mem_write(m.frame_base,relocate(raw,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(raw))
    m.frame_labels=labels
    return m,meta

def stage(m,bank,new,ptr):
    """Simulate a correctly allocated, detached AMOS list node."""
    oldnode=m.find(bank)
    assert oldnode
    assert len(new)+24<0x20000
    m.uc.mem_write(ptr,bytes(24+len(new)))
    m.put(ptr,0)
    m.put(ptr+4,len(new)+16)
    m.put(ptr+8,bank)
    m.uc.mem_write(ptr+12,bytes(m.uc.mem_read(oldnode+12,12)))
    m.uc.mem_write(ptr+24,new)
    # Lst.Cree has allocated this private detached object in a caller-owned
    # list; keep it tracked by the AMOS Lst.Del mock for old-node retirement.
    m.alive.add(ptr)
    return ptr

def signature(m,bank):
    return (
        m.find(bank),
        m.bank_payload(bank),
        bytes(m.uc.mem_read(ISLAND,ISLAND_BYTES)),
        bytes(m.uc.mem_read(m.frame_base+m.frame_labels["identity_stamp_table"],128*16)),
        m.selected_triple(),m.notifications,
        m.get(m.entry+m.labels["registry_state"]),
        m.get(m.entry+m.labels["registry_state"]+4),
        m.status(),
    )

def invoke(m,bank,node,*,first=0,last=0,owner=AMOS,old_ptr=None,
           old_gen=None,old_size=None,old_head=None,count=40000000):
    old=m.bank_payload(bank)
    old_node=m.find(bank)
    assert old
    source=old_node+24 if old_ptr is None else old_ptr
    p=parse_payload(old)
    generation=p.generation if old_gen is None else old_gen
    head=m.get(AMOS+CUR_BANKS_A5) if old_head is None else old_head
    size=len(old) if old_size is None else old_size
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x114400+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    for reg,value in ((DR[1],bank),(DR[2],first),(DR[3],last),
                      (DR[4],source),(DR[5],generation),
                      (DR[6],head),(DR[7],size),(AR[0],node)):
        m.uc.reg_write(reg,value&0xffffffff)
    prev={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels["p5le_p1e_commit_prepared_bank_128_entry"],
                       STOP,count=count)
    except Exception as error:
        raise AssertionError(("P5le MC68020 fault",str(error),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:])) from error
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP,"P5le no RTS"
    assert m.a(7)==STACK+4,("P5le SP",m.a(7))
    for reg,val in prev.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==val,("AMOS ABI",reg,hex(val),hex(m.uc.reg_read(reg)))
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,meta=loaded(layout)
        assert meta["slots"]==128 and meta["stamp_bytes"]==16
        assert m.public_compat("p5k_boot_entry")==1
        assert m.run_select(10)==1
        assert m.public_compat("p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
        assert m.run_select(11)==1
        assert m.public_compat("p5k_bob_set_entry",ident=64,image=1,x=13,y=9)==1
        assert m.run_select(10)==1
        source=m.bank_payload(10)
        expanded=insert_blank_image(source,2,8,7,8)
        assert parse_payload(expanded).generation==parse_payload(source).generation+1
        node=stage(m,10,expanded,NEW0)
        prev=signature(m,10)
        assert invoke(m,10,node,old_gen=parse_payload(source).generation+1)==0
        assert signature(m,10)==prev
        assert invoke(m,10,node,old_size=len(source)+2)==0
        assert signature(m,10)==prev
        assert invoke(m,10,node,owner=AMOS+0x2000)==0
        assert signature(m,10)==prev
        checks+=10

        # P5h full validation: corrupt a byte in the complete staged AGBO,
        # reject before node relink, public notification or 128-stamp write.
        off=NEW0+24+32+32 # directory reserved long at +32
        prior=m.get(off)
        m.put(off,1)
        assert invoke(m,10,node)==0 and signature(m,10)==prev
        m.put(off,prior)
        checks+=2

        # Dirty/ready and Chip cache owner roots must refuse without writes.
        guard=m.entry+m.labels["frame_guard_state"]
        for status in (1,2):
            m.put(guard,status)
            oldsig=signature(m,10)
            assert invoke(m,10,node)==0 and signature(m,10)==oldsig
            m.put(guard,0)
            checks+=2
        registry=m.entry+m.labels["registry_state"]
        m.put(registry,AMOS);m.put(registry+4,0xc20000)
        snap=signature(m,10)
        assert invoke(m,10,node)==0 and signature(m,10)==snap
        m.put(registry,0);m.put(registry+4,0)
        checks+=2

        # Real AMOS link switch, Bnk.Change and original Lst.Del; all 128
        # active bank refs/stamps must become the new node. Non-target bank
        # Bob 64 and its stamp cannot change.
        oldnode=m.find(10)
        stamp64=m.frame_base+m.frame_labels["identity_stamp_table"]+63*16
        before64=bytes(m.uc.mem_read(stamp64,16))
        prevnotify=m.notifications
        assert invoke(m,10,node)==1,("P5le valid commit refused",layout,m.calls[-12:])
        assert m.find(10)==node and oldnode not in m.alive
        assert m.bank_payload(10)==expanded
        assert m.notifications==prevnotify+1
        stamp128=m.frame_base+m.frame_labels["identity_stamp_table"]+127*16
        assert tuple(m.get(stamp128+i) for i in (0,4,8,12))==(
            node+24,parse_payload(expanded).generation,
            m.get(AMOS+CUR_BANKS_A5),len(expanded))
        assert bytes(m.uc.mem_read(stamp64,16))==before64
        assert m.get(ISLAND+127*24+16)==1
        assert m.get(m.entry+m.labels["bank_active_state"]+4)==node+24
        assert m.public_compat("p5k_bob_set_entry",ident=127,image=2,x=3,y=4)==1
        checks+=10

        # A second prepared edit with deletion of ID1 turns Bob128 OFF,
        # preserves Bob127 on image2 and leaves unrelated bank11 intact.
        shorter=delete_images(expanded,1,1)
        assert len(parse_payload(shorter).images)==1
        node2=stage(m,10,shorter,NEW1)
        assert invoke(m,10,node2,first=1,last=1)==1
        assert m.find(10)==node2 and m.bank_payload(10)==shorter
        assert m.get(ISLAND+127*24+16)==0
        assert bytes(m.uc.mem_read(stamp128,16))==bytes(16)
        stamp127=m.frame_base+m.frame_labels["identity_stamp_table"]+126*16
        assert m.get(ISLAND+126*24+16)==1
        assert (m.get(stamp127),m.get(stamp127+4))==(node2+24,parse_payload(shorter).generation)
        assert bytes(m.uc.mem_read(stamp64,16))==before64
        checks+=8

        # A new edit containing no required survivor image must refuse
        # before any AMOS list or 128 Bob publication.
        m2,_=loaded(layout)
        assert m2.public_compat("p5k_boot_entry")==1
        assert m2.run_select(10)==1
        assert m2.public_compat("p5k_bob_set_entry",ident=128,image=1)==1
        old=m2.bank_payload(10)
        empty=delete_images(old,1,1)
        stage(m2,10,empty,NEW0)
        oldsig=signature(m2,10)
        assert invoke(m2,10,NEW0)==0 and signature(m2,10)==oldsig
        # The complete last-image delete is not in this stage: P5h
        # requires at least one valid new image.
        assert invoke(m2,10,NEW0,first=1,last=1)==0
        assert signature(m2,10)==oldsig
        checks+=4

    print("G5_P5LE_P1E_PREPARED_NODE_REAL_AMOS_BANK_COMMIT_128_MC68020_CPU_PASS",
          checks,dict(placements=2,real_amos_list=True,notify="Bnk.Change",
          cleanup="Lst.Del",p5h_full_new_bank=True,p5d_p0f_stamps=128,
          public="NOT BOUND",external_allocator="STAGED TEST FIXTURE",
          gates="CPU MODELED; B/C/D NOT RUN"),flush=True)
    return checks

if __name__=="__main__":
    check()
