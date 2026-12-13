#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2c private full-frame source-only MC68020 CPU tests.

Uses the P2b exact AMOS/Exec/Gfx MOCK harness and a real source-generated
P0h/P0j image-frame preflight. Does not paint or represent real WinUAE Gates.
"""
from __future__ import annotations

from hashlib import sha256
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_020

from amos_link_test_support import relocate
from build_m19_p0c_screen_close_in_memory import build as build_p0c
from m19_g5_aba_p2c_frame_gate_emit import emit_aba_frame_gate
from test_m19_g5_aba_p2b_chip_bridge_cpu import (
    EpochChipMachine,pixels,CANARY,OUT,
)
from test_m19_g5_agbo_aba_lifecycle_cpu import reincarnate_in_same_address
from test_m5_generic import AMOS
from test_m19_p0a_r88_bank_gate_a import HEAD


class FrameMachine(EpochChipMachine):
    def __init__(self,source,layout):
        super().__init__(source,layout)
        self.private,self.labels=emit_aba_frame_gate()
        self.uc.mem_write(self.entry,relocate(self.private,self.entry,{},self.uc))

    def guard(self,owner=AMOS):
        return self.enter('p2c_frame_guard_entry',owner=owner)[0]


def one(layout):
    original,_=build_p0c()
    m=FrameMachine(original,layout)
    assert m.run_select(10)==1 and m.run_get(1,4,5,20,8)==1
    m.activate_aga_state()
    m.configure_real_state()
    assert m.public('bob',ident=1,x=5,y=7,image=1)==1
    assert m.stage(10)==1
    assert m.guard()==0
    assert m.arm()==1
    assert m.lookup_guard(10)==(0,CANARY)
    checked=3

    assert m.guard()==1
    ok,desc=m.lookup_guard(10)
    assert ok==1
    old=pixels(m,10,desc)
    assert m.bob_guard(1)==1
    checked+=3

    allocations=m.chip_allocs
    for _ in range(3):assert m.guard()==1
    assert m.chip_allocs==allocations
    checked+=2

    # A size change without notification is missed by historical P0j, but
    # rejected before the full-frame gate could pass Chip to any painter.
    node=m.find(10)
    size=m.get(node+4)
    m.put(node+4,size-2)
    assert m.guard()==0 and m.lookup_guard(10)==(0,CANARY)
    m.put(node+4,size)
    assert m.guard()==1
    checked+=2

    # Deterministic ABA: source generation, bank ID, pointer, head and
    # size are unchanged; new planar pixels at identical source address.
    address,old_source=reincarnate_in_same_address(m,10)
    assert address==m.find(10)
    assert m.lookup(10)[0]==1
    m.notify()
    assert m.lookup_guard(10)==(0,CANARY)
    m.chip_fail=True
    assert m.guard()==0
    assert m.lookup_guard(10)==(0,CANARY)
    m.chip_fail=False
    assert m.guard()==1
    ok,desc=m.lookup_guard(10)
    assert ok==1 and pixels(m,10,desc)!=old
    checked+=6

    assert m.guard(owner=AMOS+0x1000)==0
    assert m.close_guard()==1
    assert m.close_guard()==1 and m.guard()==0
    assert not m.chip_live and not m.metadata
    checked+=4

    print('G5_P2C_FRAME_SINGLE_NATIVE_PASS',layout,checked,
          'ABA, shrink, failure, no stale Chip, Double Close',flush=True)
    return checked


def two(layout):
    original,_=build_p0c()
    m=FrameMachine(original,layout)
    for bank,rect in ((10,(4,5,20,8)),(11,(7,8,16,15))):
        assert m.run_select(bank)==1
        assert m.run_get(1,*rect)==1
    m.activate_aga_state()
    m.configure_real_state()
    assert m.run_select(10)==1
    assert m.public('bob',ident=1,x=5,y=7,image=1)==1
    assert m.run_select(11)==1
    assert m.public('bob',ident=2,x=9,y=11,image=1)==1
    assert m.stage(10)==1 and m.stage(11)==1
    selected=m.selected_triple()
    assert m.arm()==1 and m.guard()==1
    assert m.lookup_guard(10)[0]==1 and m.lookup_guard(11)[0]==1
    first_10=pixels(m,10,m.lookup_guard(10)[1])
    first_11=pixels(m,11,m.lookup_guard(11)[1])
    assert m.selected_triple()==selected
    checked=6

    # Only bank 10's AGBO planar pixel changes; event is GLOBAL.
    m.notify()
    assert m.lookup_guard(10)==(0,CANARY)
    assert m.lookup_guard(11)==(0,CANARY)
    node=m.find(10)+24
    src=bytearray(m.bank_payload(10))
    start=m.get(node+16)
    src[start]^=0x40
    m.uc.mem_write(node,bytes(src))
    count=m.chip_allocs
    assert m.guard()==1
    assert m.chip_allocs==count+2
    assert m.guard()==1 and m.chip_allocs==count+2
    assert pixels(m,10,m.lookup_guard(10)[1])!=first_10
    assert pixels(m,11,m.lookup_guard(11)[1])==first_11
    assert m.selected_triple()==selected
    checked+=7

    # AMOS Erase notification after removal; frame MUST refuse before DMA.
    m.put(HEAD,0)
    m.notify()
    assert m.guard()==0
    assert m.close_guard()==1
    assert not m.metadata and not m.chip_live
    checked+=3
    print('G5_P2C_FRAME_MULTI_NATIVE_PASS',layout,checked,
          '64-slot scan, two original banks, repeated frame, Erase fail-closed',
          flush=True)
    return checked


def main():
    source,labels=emit_aba_frame_gate()
    appended=source[labels['p2c_frame_guard_entry']:]
    ins=list(Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_020).
             disasm(appended,0x100000+labels['p2c_frame_guard_entry']))
    assert ins and sum(x.size for x in ins)==len(appended)
    assert all(not x.mnemonic.startswith('dc.') for x in ins)
    print('G5_P2C_FRAME_SOURCE',len(source),'frame_suffix',len(appended),
          'sha256',sha256(source).hexdigest(),flush=True)
    total=0
    for layout in ('interpreted','compiled'):
        total+=one(layout)
        total+=two(layout)
    print('G5_P2C_FRAME_NATIVE_GATE_A',total,
          'SOURCE ONLY, MOCK AMOS/Exec/Gfx, no public Draw/real Compiler/WinUAE')


if __name__=='__main__':
    main()
