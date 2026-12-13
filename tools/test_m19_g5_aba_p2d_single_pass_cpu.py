#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 P2d single-pass B7/Chip/AMOS BankChange native CPU regression.

CPU under Unicorn MC68020 with source-reemitted P0j B7, mock AMOS/Exec/
Gfx/Intuition; two relocations are NOT real Interpreter/Compiler Gates B/C.
No public AP20 links or installable alpha25 candidate are created.
"""
from __future__ import annotations

from hashlib import sha256
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_020

from amos_link_test_support import relocate
from build_m19_p0c_screen_close_in_memory import build as build_p0c
from m19_g5_aba_p2d_draw_join_emit import emit_g5_single_pass_b7
from m19_g5_aba_epoch_emit import BANK_CALLBACK_A5
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_p0j_end_lifecycle_gate_a import LifecycleMachine
from test_m19_p0j_pending_close_end_gate_a import ready
from test_m19_p0j_swap_barrier_gate_a import DB,SAFE,DISP,READY,DIRTY
from test_m19_p0j_explicit_safe_draw_gate_a import oracle,SIZE
from test_m19_g5_agbo_aba_lifecycle_cpu import reincarnate_in_same_address
from test_m5_generic import AMOS
from test_m19_p0a_r88_bank_gate_a import HEAD


class EpochB7(LifecycleMachine):
    def __init__(self,source,layout):
        super().__init__(source,layout)
        self.native,self.labels=emit_g5_single_pass_b7()
        self.uc.mem_write(self.entry,relocate(self.native,self.entry,{},self.uc))
        self.labels['routed_paint_all_entry']=self.labels['b7_multiframe_draw_entry']
        self.epoch_reads=0

    def event(self):
        return self.get(AMOS+BANK_CALLBACK_A5)

    def notify(self):
        assert self.event()==self.entry+self.labels['notify_entry']
        self.invoke_callback(BANK_CALLBACK_A5)


def sole(layout,*,masked=False):
    src,_=build_p0c()
    m=EpochB7(src,layout)
    assert m.run_select(10)==1 and m.run_get(1,4,5,20,8)==1
    if masked:assert m.mask(True,1,0)==1
    m.activate_aga_state()
    m.configure_real_state()
    m.put(DB+12,SAFE)
    m.put(DB+16,DISP)
    m.put(DB+20,0)
    m.safe=True
    assert m.public('bob',ident=1,x=5,y=7,image=1)==1
    return m


def test_single_aba(layout):
    m=sole(layout,masked=True)
    selected=m.selected_triple()
    initial=m.read_back()
    image=parse_payload(m.bank_payload(10)).image(1)
    expected=oracle(initial,image,5,7)
    assert m.event()==0
    assert m.frame()==1
    assert m.read_back()==expected
    assert m.event()==m.entry+m.labels['notify_entry']
    assert m.status()==READY
    old_chip=bytes(m.uc.mem_read(m.nodes()[10][1][0],m.nodes()[10][1][1]))
    checks=5

    assert m.invoke_guard('swap')==1
    assert m.status()==0
    m.put(DB+20,0) # mock Safe/Disp acknowledged
    bank,node_old=reincarnate_in_same_address(m,10)
    assert bank==m.find(10) and m.get(HEAD)==bank
    m.notify()
    assert m.event()==m.entry+m.labels['notify_entry']
    changed=parse_payload(m.bank_payload(10)).image(1)
    assert changed!=image
    before=m.read_back()
    expected=oracle(before,changed,5,7)
    assert m.frame()==1
    assert m.read_back()==expected
    assert m.status()==READY
    assert m.selected_triple()==selected
    new_chip=bytes(m.uc.mem_read(m.nodes()[10][1][0],m.nodes()[10][1][1]))
    assert new_chip!=old_chip
    checks+=8
    # Successful Close disarms epoch, frees private Chip; Bob metadata may
    # be reused only after a new screen is opened and a new stage verified.
    assert m.invoke_guard('close')==1
    assert m.event()==0
    assert m.status()==0
    assert not m.chip_live and not m.metadata
    checks+=4
    print('G5_P2D_SINGLE_PASS_ABA_PAINT_PASS',layout,checks,
          'pixel-exact replacement, DIRTY->READY, no stale Chip, Close',flush=True)
    return checks


def test_single_failure(layout):
    m=sole(layout)
    assert m.frame()==1
    assert m.invoke_guard('swap')==1
    m.put(DB+20,0)
    reincarnate_in_same_address(m,10)
    m.notify()
    m.chip_fail=True
    before=m.read_back()
    blits=len(m.paint_blits)
    assert m.frame()==0
    assert m.status()==DIRTY
    assert m.read_back()==before
    assert len(m.paint_blits)==blits
    assert m.invoke_guard('swap')==0
    assert m.event()!=0
    m.chip_fail=False
    assert m.invoke_guard('close')==1 and m.event()==0
    checks=7
    print('G5_P2D_SINGLE_PASS_FAIL_CLOSED_PASS',layout,checks,
          'AllocVec failure, no stale DMA, blocked Swap, callback detached')
    return checks


def test_two_bobs_end(layout):
    m=ready(layout,cls=EpochB7,inject_failure=False)
    assert m.event()==m.entry+m.labels['notify_entry']
    assert m.status()==READY
    assert len(m.chip_live)==2
    checks=3
    # Another frame without mutation MUST stay on O(1) epoch path.
    n=m.chip_allocs
    assert m.invoke_guard('swap')==1
    m.put(DB+20,0)
    assert m.frame()==1
    assert m.chip_allocs==n and len(m.paint_blits)>=4
    checks+=2
    # Failed End must leave callback installed, original Screen and DMA
    # resources intact, then an acknowledged retry may close safely.
    m.put(DB+20,3)
    m.invoke_callback(0x1cc)
    assert m.get(m.real_state)==m.screen
    assert m.event()!=0 and m.status()==READY
    m.safe_after=m.safe_count+2
    m.disp_after=m.disp_count+4
    m.invoke_callback(0x1d0)
    assert m.get(m.real_state)==0
    assert not m.chip_live and not m.metadata
    assert m.event()==0
    assert m.callbacks()==(m.old_end,m.old_end)
    checks+=6
    print('G5_P2D_SINGLE_PASS_END_LIFETIME_PASS',layout,checks,
          '2 Bobs, no extra allocations/frame, pending End preserves hook',
          'successful End disarms')
    return checks


def test_preflight_no_hook(layout):
    m=sole(layout)
    # P0j image-frame preflight must refuse before trying Bnk.Change arm.
    assert m.public('bob',ident=1,x=5,y=7,image=4096)==1
    assert m.frame()==0
    assert m.status()==DIRTY
    assert m.event()==0
    assert not m.chip_live and not m.metadata
    assert m.invoke_guard('swap')==0
    return 5


def main():
    source,labels=emit_g5_single_pass_b7()
    tail=source[labels['b7_guarded_draw_entry']:]
    ins=list(Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_020).
             disasm(tail,0x100000+labels['b7_guarded_draw_entry']))
    assert ins and sum(inst.size for inst in ins)==len(tail)
    assert all(not x.mnemonic.startswith('dc.') for x in ins)
    print('G5_P2D_SINGLE_PASS_SOURCE',len(source),sha256(source).hexdigest(),
          'B7 offset',labels['b7_guarded_draw_entry'],
          'P2b resolve',labels['p2b_resolve_entry'],flush=True)
    count=0
    for layout in ('interpreted','compiled'):
        count+=test_single_aba(layout)
        count+=test_single_failure(layout)
        count+=test_two_bobs_end(layout)
        count+=test_preflight_no_hook(layout)
    print('G5_P2D_SINGLE_PASS_MC68020_CPU_GATE_A',count,
          'PRIVATE SOURCE + mock OS; no AP20 build, WinUAE, real Compiler')


if __name__=='__main__':
    main()
