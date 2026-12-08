#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c1 native MC68020: 128 shared P1e/P2d guards + B8 first capture.

Real emitted bytes, two placements, full P5d P0f/B7 B8 source, Exec and
graphics are mocked. No public P1e bank edit, Auto Update, Compiler or DMA.
"""
from __future__ import annotations

from struct import pack,unpack
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5lc_consumers_128_emit import emit
from m19_b8_page_manager_emit import R as B8
from test_m19_g5_p5lb_two_page_cpu import prepare,SNAP0,SNAP1
from test_m19_g5_frame_preflight_128_cpu import ISLAND
from test_m5_generic import DR,AR,AMOS,STACK,STOP
from test_m19_p0j_swap_barrier_gate_a import DB

def loaded(layout):
    m=prepare(layout)
    raw,labels,meta=emit(m.bank_delta,m.guard_delta)
    assert raw.startswith(m.private_native)
    m.uc.mem_write(m.frame_base,relocate(raw,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(raw))
    m.frame_labels=labels
    return m,meta

def invoke(m,op,*,owner=AMOS,bank=10,source=0,generation=0,head=0,size=0):
    label={
        "scan":"p5lc_p2d_scan_128_entry",
        "p1e":"p5lc_p1e_preflight_128_entry",
        "capture":"p5lc_p2d_capture_once_128_entry",
    }[op]
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x114400+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    for reg,value in ((DR[1],bank),(DR[4],source),(DR[5],generation),
                      (DR[6],head),(DR[7],size)):
        m.uc.reg_write(reg,value)
    prev={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[label],STOP,count=18000000)
    except Exception as error:
        raise AssertionError(("P5lc native fault",op,str(error),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:])) from error
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP,(op,"not RTS")
    assert m.a(7)==STACK+4,(op,"stack imbalance")
    for reg,val in prev.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==val,("AMOS ABI",op,reg)
    assert m.d(2)==0 and m.d(3) in (0,1,2)
    return m.d(3)

def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,meta=loaded(layout)
        assert meta["object_slots"]==128 and meta["stamp_slots"]==128
        assert invoke(m,"scan")==0 and invoke(m,"p1e")==0
        assert m.public_compat("p5k_boot_entry")==1
        assert invoke(m,"scan")==1
        assert invoke(m,"p1e")==1
        assert invoke(m,"capture")==1 and not m.snap_allocs
        checks+=5

        for ident,bank in ((1,10),(64,11),(65,10),(127,11),(128,10)):
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=ident%31,y=ident%27)==1
            checks+=1
        assert invoke(m,"scan")==2
        stamps=m.stamps()
        record128=m.get(ISLAND+127*24+16)
        assert record128==1
        selected10=unpack(">IIII",stamps[127*16:128*16])
        assert all(selected10[:1]) and selected10[2]!=0
        assert invoke(m,"p1e",bank=10,source=selected10[0],
                      generation=selected10[1],head=selected10[2],
                      size=selected10[3])==1
        assert invoke(m,"p1e",bank=11,source=selected10[0],
                      generation=selected10[1],head=selected10[2],
                      size=selected10[3])==0
        assert invoke(m,"p1e",bank=10,source=selected10[0],
                      generation=selected10[1]+1,head=selected10[2],
                      size=selected10[3])==0
        checks+=6

        # A corruption on the very LAST slot must not be hidden by 64 slots.
        last=m.frame_base+m.frame_labels["identity_stamp_table"]+127*16
        m.put(last+4,selected10[1]+9)
        assert invoke(m,"p1e",bank=10,source=selected10[0],
                      generation=selected10[1],head=selected10[2],
                      size=selected10[3])==0
        m.put(last+4,selected10[1])
        assert invoke(m,"p1e",bank=10,source=selected10[0],
                      generation=selected10[1],head=selected10[2],
                      size=selected10[3])==1
        checks+=2

        # B5 DIRTY and READY prohibit bank preflight, P2d scan and capture.
        guard=m.entry+m.labels["frame_guard_state"]
        for status in (1,2):
            m.put(guard,status)
            assert invoke(m,"scan")==0
            assert invoke(m,"p1e",bank=10,source=selected10[0],
                          generation=selected10[1],head=selected10[2],
                          size=selected10[3])==0
            assert invoke(m,"capture")==0
            m.put(guard,0)
            checks+=3

        assert invoke(m,"scan",owner=AMOS+0x2000)==0
        assert invoke(m,"p1e",owner=AMOS+0x2000)==0
        assert invoke(m,"capture",owner=AMOS+0x2000)==0
        checks+=3

        before=m.bitmap_bytes(1)
        assert invoke(m,"capture")==0 # active but B8 pool not yet bound
        assert m.page("bind")==1
        assert invoke(m,"scan")==2
        assert invoke(m,"capture")==1
        assert bytes(m.uc.mem_read(SNAP1,len(before)))==before
        assert m.get(m.b8root()+B8["valid"])==2
        assert invoke(m,"capture")==0 # same hidden page must never recapture
        checks+=6

        # Other physical page, independent snapshot and epoch.
        m.put(DB+8,1)
        page0=m.bitmap_bytes(0)
        assert invoke(m,"capture")==1
        assert bytes(m.uc.mem_read(SNAP0,len(page0)))==page0
        assert m.get(m.b8root()+B8["valid"])==3
        assert invoke(m,"capture")==0
        checks+=4

        # B8 epoch mismatch refuses BOTH independent consumers and writes.
        root=m.p5lbroot()
        old_epoch=m.get(root+4)
        m.put(root+4,old_epoch+1)
        assert invoke(m,"scan")==0
        assert invoke(m,"p1e",bank=10,source=selected10[0],
                      generation=selected10[1],head=selected10[2],
                      size=selected10[3])==0
        assert invoke(m,"capture")==0
        m.put(root+4,old_epoch)
        checks+=3

        # An invalid active flag at ID128 cannot pass either path.
        m.put(ISLAND+127*24+16,2)
        assert invoke(m,"scan")==0
        assert invoke(m,"p1e",bank=10,source=selected10[0],
                      generation=selected10[1],head=selected10[2],
                      size=selected10[3])==0
        m.put(ISLAND+127*24+16,1)
        checks+=2

        assert m.public_compat("p5k_bob_off_entry",ident=128)==1
        assert invoke(m,"scan")==2
        checks+=2
        assert m.invoke_guard("close")==1
        assert m.page("retire")==1
        assert invoke(m,"scan")==0
        assert invoke(m,"p1e")==0
        assert not m.snap_allocs and m.island_frees==1
        checks+=4

    print("G5_P5LC_128_P1E_P2D_SHARED_B8_MC68020_CPU_PASS",checks,dict(
        placements=2,source="P5k/P5lb prefix byte-exact",
        P1e="READ_ONLY_128_STAMPS",P2d="SCAN_128_AND_FIRST_B8_CAPTURE",
        two_pages=True,owner_epoch=True,B5_dirty_ready_refuse=True,
        public="NOT REBOUND",BC_D="NOT EXECUTED"),flush=True)
    return checks

if __name__=="__main__":
    check()
