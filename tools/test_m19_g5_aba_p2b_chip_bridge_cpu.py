#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2b MC68020 *private* Chip epoch bridge with source-qualified P0c/P0j.

Calls execute actual emitted 68020 instructions under Unicorn with mocked
AMOS/Exec/Gfx services and forced same-address ABA reuse. This does NOT
run a real AMOS interpreted or Compiler program or render DMA on hardware.
"""
from __future__ import annotations

from hashlib import sha256
from struct import unpack

from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_020
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from m19_g5_aba_p2b_chip_bridge_emit import emit_aba_chip_bridge
from m19_g5_aba_epoch_emit import BANK_CALLBACK_A5
from m19_p0a_multi_bob_abk import parse_payload
from test_m5_generic import DR,AR,AMOS,EXEC,GFX,STACK,STOP
from test_m19_p0a_r88_bank_gate_a import HEAD
from test_m19_p0j_explicit_bank_stage_gate_a import StageMachine
from build_m19_p0c_screen_close_in_memory import build as build_p0c
from amos_link_test_support import relocate
from test_m19_g5_agbo_aba_lifecycle_cpu import reincarnate_in_same_address

OUT=0x43100
CANARY=b'Z'*28


class EpochChipMachine(StageMachine):
    def __init__(self,source,layout):
        super().__init__(source,layout)
        self.bridge,self.labels=emit_aba_chip_bridge()
        self.uc.mem_write(self.entry,relocate(self.bridge,self.entry,{},self.uc))
        self.labels['routed_paint_all_entry']=self.labels['routed_paint_prechecked_entry']

    def enter(self,name,*,bank=10,bob=1,owner=AMOS,gfx=GFX,out=OUT):
        self.uc.mem_write(OUT,CANARY)
        for n,r in enumerate(DR):
            self.uc.reg_write(r,0x770000+n)
        for n,r in enumerate(AR[:7]):
            self.uc.reg_write(r,0x43000+n*0x100)
        self.uc.reg_write(AR[5],owner)
        self.uc.reg_write(AR[4],gfx)
        self.uc.reg_write(AR[1],out)
        self.uc.reg_write(DR[3],bank)
        self.uc.reg_write(DR[0],bob)
        saved={r:self.uc.reg_read(r) for r in DR+AR[:7]}
        self.uc.reg_write(UC_M68K_REG_SR,0x2000)
        self.uc.reg_write(AR[7],STACK)
        self.put(STACK,STOP)
        self.explicit_shadow_writes=[]
        self.in_explicit_lookup=True
        try:
            self.uc.emu_start(self.entry+self.labels[name],STOP,count=16000000)
        except Exception as exc:
            raise AssertionError((name,bank,layout,
                hex(self.uc.reg_read(UC_M68K_REG_PC)),str(exc),
                self.calls[-6:])) from exc
        finally:
            self.in_explicit_lookup=False
        assert self.uc.reg_read(UC_M68K_REG_PC)==STOP,(layout,name,'PC')
        assert self.a(7)==STACK+4,(layout,name,'SP')
        assert not self.explicit_shadow_writes,(layout,name,
                                                'global selector mutated',
                                                self.explicit_shadow_writes)
        for reg,old in saved.items():
            if name=='notify_entry':
                assert self.uc.reg_read(reg)==old,(name,'callback ABI',reg)
            elif reg not in (DR[2],DR[3]):
                assert self.uc.reg_read(reg)==old,(name,'AMOS ABI',reg)
        if name!='notify_entry':
            assert self.d(2)==0 and self.d(3) in (0,1),(name,self.d(2),self.d(3))
        return self.d(3),bytes(self.uc.mem_read(OUT,28))

    def arm(self):
        return self.enter('arm_entry')[0]

    def notify(self):
        self.enter('notify_entry')

    def resolve(self,bank=10):
        return self.enter('p2b_resolve_entry',bank=bank)

    def lookup_guard(self,bank=10):
        return self.enter('p2b_lookup_entry',bank=bank)

    def bob_guard(self,bob=1):
        return self.enter('p2b_bob_guard_entry',bob=bob)[0]

    def close_guard(self):
        return self.enter('p2b_close_entry')[0]


def pixels(m,bank,descriptor):
    payload,generation,chip,length,ctx,source_bank,head=unpack('>7I',descriptor)
    assert source_bank==bank and head==HEAD
    assert payload==m.find(bank)+24 and generation==m.get(payload+24)
    assert ctx%2==0 and m.get(ctx+20)!=0
    expected=b''.join(img.planes+(img.mask or b'')
                      for img in parse_payload(m.bank_payload(bank)).images)
    assert length==len(expected)
    output=bytes(m.uc.mem_read(chip,length))
    assert output==expected,(bank,output[:32],expected[:32])
    return output


def setup_one(layout):
    original,_=build_p0c()
    m=EpochChipMachine(original,layout)
    assert m.run_select(10)==1 and m.run_get(1,4,5,20,8)==1
    m.activate_aga_state()
    m.configure_real_state()
    assert m.public('bob',ident=1,x=5,y=7,image=1)==1
    assert m.stage(10)==1
    return m


def case_one(layout):
    m=setup_one(layout); checked=0
    assert m.lookup_guard()==(0,CANARY) # no active notification
    assert m.arm()==1 and m.get(AMOS+BANK_CALLBACK_A5)==m.entry+m.labels['notify_entry']
    checked+=2
    # P0c was staged before the notification arm, so it remains unsealed.
    assert m.lookup_guard()==(0,CANARY)
    assert m.resolve()[0]==1
    ok,desc=m.lookup_guard()
    assert ok==1
    initial=pixels(m,10,desc)
    assert m.bob_guard(1)==1
    checked+=4

    before_alloc=m.chip_allocs
    for _ in range(8):
        assert m.resolve()[0]==1 and m.lookup_guard()[0]==1
    assert m.chip_allocs==before_alloc
    checked+=1

    # BANK SHRINK is NOT notified: P0j's pointer+generation alone still
    # accepts it, but the P2b physical-size/AGBO-length guard must refuse.
    banknode=m.find(10)
    stored_size=m.get(banknode+4)
    m.put(banknode+4,stored_size-2)
    assert m.lookup(10)[0]==1  # historical blind spot
    assert m.lookup_guard()==(0,CANARY)
    assert m.resolve()==(0,CANARY)
    m.put(banknode+4,stored_size)
    assert m.lookup_guard()[0]==1
    checked+=4

    # ABA fixture destroys and recreates the source AT THE SAME ADDRESS,
    # same size, generation and bank-list head, with different valid pixels.
    node,original=reincarnate_in_same_address(m,10)
    assert m.find(10)==node and m.get(node+24+24)==parse_payload(original).generation
    assert m.lookup(10)[0]==1, 'historical unsafe P0j accepts ABA'
    m.notify()
    assert m.lookup_guard()==(0,CANARY),'stale Chip descriptor leaked'
    checked+=2

    # A failed Chip allocation must not publish the old buffer.
    old=m.nodes()[10][1][0]
    m.chip_fail=True
    assert m.resolve()==(0,CANARY)
    assert m.bob_guard(1)==0
    assert m.lookup_guard()==(0,CANARY)
    assert old in m.chip_live
    m.chip_fail=False
    checked+=4

    # Lazy full validator and replacement are now forced despite exact ABA.
    ok,now=m.resolve();assert ok==1
    new_pixels=pixels(m,10,now)
    assert new_pixels!=initial
    assert m.lookup_guard()[0]==1
    assert m.bob_guard(1)==1
    checked+=4
    assert m.close_guard()==1
    assert m.get(AMOS+BANK_CALLBACK_A5)==0
    assert not m.chip_live and not m.metadata
    assert m.close_guard()==1 and m.lookup_guard()==(0,CANARY)
    checked+=4
    print('G5_P2B_CHIP_ABA_NATIVE_PASS',layout,checked,
          'same-addr stale denied, staged pixels updated, Bob unchanged,',
          'allocation failure, Close idempotent',flush=True)
    return checked


def case_two(layout):
    original,_=build_p0c()
    m=EpochChipMachine(original,layout)
    for bank,rect in ((10,(4,5,20,8)),(11,(7,8,16,15))):
        assert m.run_select(bank)==1
        assert m.run_get(1,*rect)==1
    m.activate_aga_state();m.configure_real_state()
    assert m.run_select(10)==1 and m.public('bob',ident=1,x=5,y=7,image=1)==1
    assert m.run_select(11)==1 and m.public('bob',ident=2,x=9,y=11,image=1)==1
    selected=m.selected_triple()
    assert m.stage(10)==1 and m.stage(11)==1
    assert m.arm()==1
    assert m.resolve(10)[0]==1 and m.resolve(11)[0]==1
    old_10=pixels(m,10,m.lookup_guard(10)[1])
    old_11=pixels(m,11,m.lookup_guard(11)[1])
    assert m.bob_guard(1)==1 and m.bob_guard(2)==1
    n=m.chip_allocs
    checked=6
    m.notify() # global event, only bank 10 actually changes source pixels
    bank10=m.find(10)+24
    src=bytearray(m.bank_payload(10))
    start=m.get(bank10+16)
    src[start]^=0x80
    m.uc.mem_write(bank10,bytes(src))
    assert m.lookup_guard(10)==(0,CANARY)
    assert m.lookup_guard(11)==(0,CANARY)
    assert m.resolve(10)[0]==1
    assert pixels(m,10,m.lookup_guard(10)[1])!=old_10
    assert m.bob_guard(2)==1
    assert pixels(m,11,m.lookup_guard(11)[1])==old_11
    assert m.selected_triple()==selected
    assert m.chip_allocs==n+2,('global epoch requires a single restage per used bank')
    checked+=8

    # Removing a source: callback arrives, old cached node is never usable.
    m.put(HEAD,0);m.notify()
    assert m.lookup_guard(10)==(0,CANARY)
    assert m.resolve(10)==(0,CANARY)
    # A source-independent Close must release metadata without dereferencing
    # the erased original bank payload.
    assert m.close_guard()==1 and not m.metadata and not m.chip_live
    checked+=3
    print('G5_P2B_MULTI_BANK_NATIVE_PASS',layout,checked,
          'two Bobs persistent, lazy restage, selector untouched, Erase Close')
    return checked


def main():
    raw,labels=emit_aba_chip_bridge()
    # Disassemble only the executable P2b suffix; legacy source includes
    # embedded data, and the P2a event_state has 12 noncode bytes.
    start=labels['p2b_lookup_entry']
    end=labels['p2b_return']
    suffix=raw[start:]
    ins=list(Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_020).
             disasm(suffix,0x100000+start))
    assert sum(i.size for i in ins)==len(suffix)
    assert all(not x.mnemonic.startswith('dc.') for x in ins)
    print('G5_P2B_SOURCE',len(raw),sha256(raw).hexdigest(),
          'P2b executable bytes',len(suffix),
          'guard entry',start,flush=True)
    total=0
    for layout in ('interpreted','compiled'):
        total+=case_one(layout)
        total+=case_two(layout)
    print('G5_P2B_MC68020_CPU_GATE_A',total,
          'PRIVATE SOURCE + MOCK AMOS/Exec/Gfx; no public Draw/WinUAE/Compiler/Amiga')


if __name__=='__main__':
    main()
