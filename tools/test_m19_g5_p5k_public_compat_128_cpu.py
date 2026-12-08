#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5k-a: AMOS-shaped Bob/Off/Draw ABI on ONE private P5d/P0f 128 state.

Executes REAL source-emitted MC68020 P5k atop P5i and B7 (original native
P0c Chip cache, P0d Safe painter). Unicorn models Exec, AMOS/graphics
services and Blitter, NEVER actual AMOS Runtime, Compiler, or hardware.
No public AP20 token is rebound, Close/B8 is not yet unified.
"""
from __future__ import annotations

from struct import pack
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_020
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from build_m19_p0c_screen_close_in_memory import build as build_p0c
from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
from m19_g5_frame_paint_128_emit import emit as emit_p5i
from m19_g5_p5k_public_compat_128_emit import emit as emit_p5k
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_g5_frame_paint_128_cpu import Paint128Machine
from test_m19_g5_frame_preflight_128_cpu import ISLAND,ISLAND_BYTES,OUTPUT
from test_m19_p0j_swap_barrier_gate_a import DB,SAFE,DISP
from test_m19_p0d_safe_bank_blit_native import oracle,SIZE
from test_m5_generic import DR,AR,AMOS,STACK,STOP

ARG=OUTPUT+0x100

class PublicCompatMachine(Paint128Machine):
    def __init__(self,source,layout):
        super().__init__(source,layout)
        b7,labels,_=emit_b7()
        assert self.native==b7 and self.labels==labels
        self.bank_delta=labels["p5i_b7_callback_entry"]-labels["bank_active_state"]
        self.guard_delta=labels["p5i_b7_callback_entry"]-labels["frame_guard_state"]
        code,flabels,report=emit_p5k(self.bank_delta,self.guard_delta)
        self.frame_labels=flabels
        self.frame_report=report
        self.uc.mem_write(self.frame_base,relocate(code,self.frame_base,{},self.uc))
        self.p5k_native=code
        self.p5k_calls=0

    def public_compat(self,kind,*,ident=1,image=1,x=5,y=7,
                      owner=AMOS,callback=None,count=60000000):
        assert kind in ("p5k_boot_entry","p5k_bob_set_entry",
                        "p5k_bob_off_entry","p5k_bob_draw_entry",
                        "p5k_unbind_after_close_entry")
        for i,r in enumerate(DR):
            self.uc.reg_write(r,0x126700+i)
        for i,r in enumerate(AR[:7]):
            self.uc.reg_write(r,0x43000+i*256)
        self.uc.reg_write(AR[5],owner)
        self.uc.reg_write(AR[0],self.bridge_ptr if callback is None else callback)
        self.uc.reg_write(DR[3],image if kind=="p5k_bob_set_entry" else ident)
        self.uc.reg_write(AR[3],ARG)
        self.uc.mem_write(ARG,pack(">III",y&0xffffffff,x&0xffffffff,ident&0xffffffff))
        before={r:self.uc.reg_read(r) for r in DR+AR[:7]}
        self.uc.reg_write(UC_M68K_REG_SR,0x2000)
        self.uc.reg_write(AR[7],STACK)
        self.put(STACK,STOP)
        self.p5k_calls+=1
        try:
            self.uc.emu_start(self.frame_base+self.frame_labels[kind],
                STOP,count=count)
        except Exception as error:
            raise AssertionError(("P5k private public-shaped CPU fault",
                kind,str(error),hex(self.uc.reg_read(UC_M68K_REG_PC)),
                self.calls[-12:],self.guard_visits[-10:],
                self.paint_blits[-10:])) from error
        assert self.uc.reg_read(UC_M68K_REG_PC)==STOP,(kind,"not RTS")
        assert self.a(7)==STACK+4,(kind,"unbalanced SP",hex(self.a(7)))
        for r,v in before.items():
            if r in (DR[2],DR[3]):continue
            if r==AR[3] and kind=="p5k_bob_set_entry":
                assert self.uc.reg_read(r)==ARG+12, (kind,"A3 GetP pop ABI")
            else:
                assert self.uc.reg_read(r)==v,(kind,"preserved ABI",r)
        assert self.d(2)==0 and self.d(3) in (0,1),(kind,self.d(2),self.d(3))
        return self.d(3)

def ready(layout):
    base,_=build_p0c()
    m=PublicCompatMachine(base,layout)
    assert m.run_select(10)==1
    assert m.run_get(1,4,5,20,8)==1
    assert m.mask(True,1,0)==1
    assert m.run_select(11)==1
    assert m.run_get(1,7,8,16,15)==1
    m.activate_aga_state()
    m.configure_real_state()
    m.put(DB+12,SAFE)
    m.put(DB+16,DISP)
    m.put(DB+20,0)
    m.safe=True
    assert m.status()==0 and not m.island_live
    return m

def main():
    old,_,_=emit_p5i()
    native,labels,meta=emit_p5k(
        emit_b7()[1]["p5i_b7_callback_entry"]-emit_b7()[1]["bank_active_state"],
        emit_b7()[1]["p5i_b7_callback_entry"]-emit_b7()[1]["frame_guard_state"])
    assert native.startswith(old) and len(native)<32766
    tail=native[len(old):labels["p5k_registration_state"]]
    cs=Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_020)
    dis=list(cs.disasm(tail,0x20000+len(old)))
    assert dis and sum(i.size for i in dis)==len(tail)
    assert all(not insn.mnemonic.startswith("dc.") for insn in dis)
    checks=0
    for layout in ("interpreted","compiled"):
        m=ready(layout)
        # Exact byte-authenticated callback plus P5d allocation, one owner.
        assert m.public_compat("p5k_boot_entry")==1
        assert m.island_live and m.island_allocs==1 and not m.island_frees
        assert m.public_compat("p5k_boot_entry")==0
        assert m.island_allocs==1
        checks+=3

        # Real selected bank, not D1 supplied by caller. Two 128-slot
        # objects share the only P5d table that P5i Draw later reads.
        for ident,bank,x,y in ((1,10,5,7),(64,11,9,11),
                               (65,10,17,13),(127,11,26,19),
                               (128,10,-3,29)):
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                                   ident=ident,image=1,x=x,y=y)==1, (layout,ident)
        expected=m.read_back()
        for ident,bank,x,y in ((1,10,5,7),(64,11,9,11),
                               (65,10,17,13),(127,11,26,19),
                               (128,10,-3,29)):
            image=parse_payload(m.bank_payload(bank)).image(1)
            expected=oracle(expected,image,x,y)
        front=tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)
        snap=m.records(),m.stamps(),m.selected_triple()
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert m.read_back()==expected
        assert m.status()==2 and m.b7_paints==5 and m.swap_count==0
        assert (m.records(),m.stamps(),m.selected_triple())==snap
        assert tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)==front
        checks+=10
        # The pending READY frame is immutable until the original B5 Swap.
        assert m.public_compat("p5k_bob_set_entry",ident=128,image=1,x=1,y=1)==0
        assert m.public_compat("p5k_bob_off_entry",ident=128)==0
        assert m.public_compat("p5k_bob_draw_entry")==0
        assert (m.records(),m.stamps())==snap[:2]
        assert m.invoke_guard("swap")==1 and m.status()==0
        assert m.public_compat("p5k_bob_off_entry",ident=128)==1
        assert m.private("identity_check_entry",ident=128,bank=10)==0
        checks+=7

        # Existing active bank selection must not be forged/stale.
        m=ready(layout)
        assert m.public_compat("p5k_boot_entry")==1
        assert m.run_select(10)==1
        baseline=m.records(),m.stamps()
        selected=m.entry+m.labels["bank_active_state"]
        old_ptr=m.get(selected+4)
        old_head=m.get(selected+8)
        m.put(selected+4,old_ptr+4)
        assert m.public_compat("p5k_bob_set_entry",ident=128)==0
        m.put(selected+4,old_ptr)
        m.put(selected+8,old_head+4)
        assert m.public_compat("p5k_bob_set_entry",ident=128)==0
        m.put(selected+8,old_head)
        assert (m.records(),m.stamps())==baseline
        assert m.public_compat("p5k_bob_set_entry",ident=128)==1
        checks+=5

        # Inauthentic B7 callback must roll back AllocMem once, without
        # publishing owner/stamps, and allow a fresh good private boot.
        m=ready(layout)
        assert m.public_compat("p5k_boot_entry",callback=m.bridge_ptr+2)==0
        assert not m.island_live and m.island_allocs==m.island_frees==1
        assert m.get(m.frame_base+m.frame_labels["object_root"])==0
        assert m.public_compat("p5k_boot_entry")==1
        assert m.island_allocs==2 and m.island_frees==1
        checks+=4

        # Wrong A5: no new records, no bank mutation, no Draw.
        m=ready(layout)
        assert m.public_compat("p5k_boot_entry")==1
        assert m.run_select(11)==1
        before=m.records(),m.stamps(),m.read_back()
        assert m.public_compat("p5k_bob_set_entry",owner=AMOS+0x2000,ident=128)==0
        assert m.public_compat("p5k_bob_off_entry",owner=AMOS+0x2000,ident=128)==0
        assert m.public_compat("p5k_bob_draw_entry",owner=AMOS+0x2000)==0
        assert (m.records(),m.stamps(),m.read_back())==before
        checks+=4

        # Complete 128 simultaneously ACTIVE through public-ABI-shaped
        # commands, then actual P5i->B7 native source pixel painter.
        items=tuple((ident,10 if ident%2 else 11,
                     (ident*7)%82-8,(ident*11)%58-6)
                    for ident in range(1,129))
        m=ready(layout)
        assert m.public_compat("p5k_boot_entry")==1
        bank_images={bank:parse_payload(m.bank_payload(bank)).image(1)
                     for bank in (10,11)}
        expected=m.read_back()
        for ident,bank,x,y in items:
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                                   ident=ident,image=1,x=x,y=y)==1, (layout,ident)
            expected=oracle(expected,bank_images[bank],x,y)
        selected=m.selected_triple()
        assert m.public_compat("p5k_bob_draw_entry",count=90000000)==1
        assert m.b7_paints==128
        assert m.read_back()==expected and m.status()==2
        assert m.selected_triple()==selected
        assert len(m.chip_live)==2 and m.chip_allocs==2
        assert m.swap_count==0
        checks+=7

        # Close/End are deliberately NOT wired: unbind refuses while
        # allocation is still live. P5d private release, then unbind.
        m=ready(layout)
        assert m.public_compat("p5k_boot_entry")==1
        assert m.public_compat("p5k_unbind_after_close_entry")==0
        assert m.private("object_close_entry")==1
        assert m.public_compat("p5k_unbind_after_close_entry")==1
        assert not m.island_live and m.island_frees==1
        assert m.public_compat("p5k_bob_set_entry",ident=128)==0
        assert m.public_compat("p5k_boot_entry")==1
        checks+=6

    assert checks==92,checks
    print("G5_P5K_PUBLIC_SHAPED_ABI_128_SHARED_OWNER_MC68020_CPU_PASS",checks,dict(
        two_layouts=True,source_native_bytes=len(native),
        source_sha256=meta["native_sha256"],
        object_count=128,selected_bank="REAL SOURCE B7 STATE",
        stamps="P5d/P0f 128 SHARED WITH P5i FRAME",
        pixel_exact=True,guard="B5 DIRTY/READY REFUSES MODIFY",
        lifecycle="PRIVATE BOOT/UNBIND ONLY",
        public="NO AP20 TOKENS REBOUND; 64 REMAINS",
        system="OS/AMOS/BLITTER MOCKED; B/C/D NOT RUN"),flush=True)

if __name__=="__main__":
    main()
