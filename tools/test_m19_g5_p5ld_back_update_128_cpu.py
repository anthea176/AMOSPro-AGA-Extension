#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5ld private 128 Bob B8 two physical page refresh; real MC68020 bytes.

Exec/graphics/Blitter and Safe port are MODELED, not B/C/D or real DMA.
"""
from __future__ import annotations

from struct import pack
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5ld_back_update_128_emit import emit
from m19_b8_page_manager_emit import R as B8
from m19_p0j_swap_barrier_emit import DIRTY,READY
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_p0d_safe_bank_blit_native import oracle
from test_m19_g5_p5lb_two_page_cpu import prepare,SNAP0,SNAP1
from test_m19_g5_frame_preflight_128_cpu import ISLAND
from test_m19_p0j_swap_barrier_gate_a import DB
from test_m5_generic import DR,AR,AMOS,STACK,STOP

def loaded(layout,**kwargs):
    m=prepare(layout,**kwargs)
    raw,labels,meta=emit(m.bank_delta,m.guard_delta)
    assert raw.startswith(m.private_native)
    m.uc.mem_write(m.frame_base,relocate(raw,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(raw))
    m.frame_labels=labels
    return m,meta

def update(m,*,owner=AMOS,count=80000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x114400+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    prev={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels["p5ld_p2d_update_back_128_entry"],
                       STOP,count=count)
    except Exception as error:
        raise AssertionError(("P5ld MC68020 fault",str(error),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            m.guard_visits[-10:],m.paint_blits[-10:])) from error
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in prev.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==val,("AMOS ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def check():
    count=0
    for layout in ("interpreted","compiled"):
        m,meta=loaded(layout)
        assert meta["objects"]==128 and meta["snapshots"]==2
        assert update(m)==0  # P5k object owner not booted.
        assert m.public_compat("p5k_boot_entry")==1
        assert update(m)==1  # no active Bob, NO B8 snapshot allocation.
        assert not m.snap_allocs and m.status()==0
        count+=4

        assert m.run_select(10)==1
        assert m.public_compat("p5k_bob_set_entry",
                 ident=128,image=1,x=5,y=7)==1
        bank_image=parse_payload(m.bank_payload(10)).image(1)
        back1=[p[:] for p in m.read_back()]
        front0=m.bitmap_bytes(0)
        expected=oracle([p[:] for p in back1],bank_image,5,7)
        rc=update(m)
        assert rc==1,(layout,rc,m.status(),m.get(m.b8root()+B8['valid']),
                      m.snap_allocs,m.guard_visits[-12:],m.calls[-10:])
        assert len(m.snap_allocs)==2 and m.island_allocs==1
        assert m.get(m.b8root()+B8["valid"])==2,(
            layout,'B8 valid',m.get(m.b8root()+B8['valid']),
            'front',m.get(DB+8),'status',m.status(),
            'paints',m.b7_paints,'visits',m.guard_visits[-15:],
            'snapshots',m.snap_allocs,'calls',m.calls[-12:])
        assert m.read_back()==expected and m.status()==READY
        assert bytes(m.uc.mem_read(SNAP1,len(m.bitmap_bytes(1))))==b"".join(back1)
        assert m.bitmap_bytes(0)==front0
        assert m.swap_count==0 # No hidden extra Swap.
        count+=8

        assert m.invoke_guard("swap")==1
        assert m.status()==0 and m.get(DB+8)==1
        back0=[p[:] for p in m.read_back()]
        expected0=oracle([p[:] for p in back0],bank_image,5,7)
        assert update(m)==1
        assert m.get(m.b8root()+B8["valid"])==3
        assert m.read_back()==expected0 and m.status()==READY
        assert bytes(m.uc.mem_read(SNAP0,len(m.bitmap_bytes(0))))==b"".join(back0)
        count+=6

        assert m.invoke_guard("swap")==1
        assert m.status()==0 and m.get(DB+8)==0
        assert m.public_compat("p5k_bob_set_entry",
                 ident=128,image=1,x=17,y=21)==1
        expected_move=oracle([p[:] for p in back1],bank_image,17,21)
        assert update(m)==1 # restore original physical page1 first
        assert m.read_back()==expected_move
        assert m.status()==READY and m.get(m.b8root()+B8["valid"])==3
        assert bytes(m.uc.mem_read(SNAP1,len(m.bitmap_bytes(1))))==b"".join(back1)
        assert m.invoke_guard("swap")==1
        count+=7

        assert m.public_compat("p5k_bob_off_entry",ident=128)==1
        assert m.status()==0 and m.get(DB+8)==1
        assert update(m)==1 # no active Bobs, restore physical page0.
        assert m.read_back()==back0 and m.status()==0
        assert m.get(m.b8root()+B8["valid"])==3
        assert m.invoke_guard("swap")==1
        count+=6

        # A failed restore must latch DIRTY; the real guarded Swap refuses.
        m.safe=False
        m.put(DB+20,1)
        assert update(m)==0
        assert m.status()==DIRTY
        assert m.invoke_guard("swap")==0
        assert m.get(DB+8)==0
        count+=4

        # Stale source stamp at Bob ID128 must refuse BEFORE snapshots.
        n,_=loaded(layout)
        assert n.public_compat("p5k_boot_entry")==1
        assert n.run_select(10)==1
        assert n.public_compat("p5k_bob_set_entry",ident=128,
                image=1,x=2,y=3)==1
        last=n.frame_base+n.frame_labels["identity_stamp_table"]+127*16+4
        orig=n.get(last)
        n.put(last,orig+1)
        assert update(n)==0
        assert not n.snap_allocs and n.status()==0
        n.put(last,orig)
        assert update(n)==1
        assert n.get(n.b8root()+B8["valid"])==2
        count+=7

        # Wrong owner cannot create buffers, draw or modify the front.
        x,_=loaded(layout)
        assert x.public_compat("p5k_boot_entry")==1
        assert x.run_select(10)==1
        assert x.public_compat("p5k_bob_set_entry",ident=128)==1
        front=x.bitmap_bytes(0)
        assert update(x,owner=AMOS+0x2000)==0
        assert not x.snap_allocs and x.bitmap_bytes(0)==front
        assert x.status()==0
        count+=4

        # Alternate geometry/depth: no hardcoded 320x256x8 assumption in
        # private B8 restore; no bank draw is attempted on 4-plane screen.
        q,_=loaded(layout,depth=4,rows=32,bpr=10)
        assert q.public_compat("p5k_boot_entry")==1
        assert q.page("bind")==1
        assert q.page("capture")==1
        page1=q.bitmap_bytes(1)
        assert q.get(q.b8root()+B8["bytes"])==10*32*4
        q.uc.mem_write(q.back_planes[0],bytes([0xa3])*10*32)
        assert update(q)==1
        assert q.bitmap_bytes(1)==page1 and q.status()==0
        count+=6

    print("G5_P5LD_PRIVATE_128_B8_TWO_PAGE_BACK_UPDATE_MC68020_CPU_PASS",
          count,dict(placements=2,real_p5k_B7_painter=True,
          physical_snapshots=2,clears_off=True,
          alternate_bitmaps="BytesPerRow*Rows*Depth",DMA="MODELED",
          public="NOT BOUND; NO IMPLICIT SWAP",BCD="NOT EXECUTED"),flush=True)
    return count

if __name__=="__main__":
    check()
