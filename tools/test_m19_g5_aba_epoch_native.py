#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2a: native MC68020 event hook CPU/ABI tests; mock AMOS 365 data-zone.

PRIVATE source-only test, NOT public AGBO ABA fix, WinUAE, real Compiler
or a full Gate A for the current alpha.25.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack, unpack

from m19_g5_aba_epoch_emit import emit_aba_epoch, BANK_CALLBACK_A5

try:
    from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
    from unicorn.m68k_const import (
        UC_CPU_M68K_M68020,
        UC_M68K_REG_D0, UC_M68K_REG_D1, UC_M68K_REG_D2, UC_M68K_REG_D3,
        UC_M68K_REG_D4, UC_M68K_REG_D5, UC_M68K_REG_D6, UC_M68K_REG_D7,
        UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A2, UC_M68K_REG_A3,
        UC_M68K_REG_A4, UC_M68K_REG_A5, UC_M68K_REG_A6, UC_M68K_REG_A7,
        UC_M68K_REG_PC, UC_M68K_REG_SR,
    )
    from capstone import Cs, CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_020
except ImportError as exc:
    raise SystemExit('Install pinned test deps: unicorn==2.1.4 capstone==5.0.9') from exc

DR = [UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
      UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7]
AR = [UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
      UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6]
CODE=0x340000
OTHER=0x470000
AMOS=0x51000
AMOS2=0x61000
EXEC=0x20000
OUTPUT=0x57000
STACK=0xf00000
STOP=0x10000
CANARY=b'\xa5' * 8
EXPECTED_SHA='769803f4a9407f02960fe43dbf49e2760cbfaa75230f9225bc0d9e39bd58b494'


class EpochMachine:
    def __init__(self, base: int):
        self.base=base
        self.code,self.labels=emit_aba_epoch()
        self.uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.uc.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.uc.mem_map(0,0x1000000)
        self.uc.mem_write(base,self.code)
        self.uc.mem_write(STOP,b'\x4e\x71')
        self.put(4,EXEC)
        self.uc.mem_write(EXEC+0x128,b'\x00\x02')  # AFF_68020
        self.uc.mem_write(OUTPUT,CANARY)

    def put(self,addr: int,value: int):
        self.uc.mem_write(addr,pack('>I',value&0xffffffff))

    def get(self,addr: int) -> int:
        return unpack('>I',self.uc.mem_read(addr,4))[0]

    def state(self) -> tuple[int,int,int]:
        loc=self.base+self.labels['event_state']
        return self.get(loc),self.get(loc+4),self.get(loc+8)

    def set_epoch(self,epoch: int):
        self.put(self.base+self.labels['event_state']+4,epoch)

    def hook(self,owner=AMOS) -> int:
        return self.get(owner+BANK_CALLBACK_A5)

    def call(self,kind,*,owner=AMOS,out=OUTPUT):
        uc=self.uc
        uc.mem_write(OUTPUT,CANARY)
        for i,r in enumerate(DR): uc.reg_write(r,0x11220000+i)
        for i,r in enumerate(AR): uc.reg_write(r,0x450000+i*0x100)
        uc.reg_write(UC_M68K_REG_A5,owner)
        uc.reg_write(UC_M68K_REG_A1,out)
        before={r:uc.reg_read(r) for r in DR+AR}
        uc.reg_write(UC_M68K_REG_SR,0x2000)
        uc.reg_write(UC_M68K_REG_A7,STACK)
        self.put(STACK,STOP)
        entry=self.base+self.labels[kind+'_entry']
        try:
            uc.emu_start(entry,STOP,count=100000)
        except Exception as exc:
            raise AssertionError((kind,hex(uc.reg_read(UC_M68K_REG_PC)),str(exc))) from exc
        assert uc.reg_read(UC_M68K_REG_PC)==STOP,(kind,'return PC')
        assert uc.reg_read(UC_M68K_REG_A7)==STACK+4,(kind,'stack')
        for r,v in before.items():
            if kind=='notify':
                assert uc.reg_read(r)==v,(kind,r,'callback corrupted')
            elif r not in (UC_M68K_REG_D2,UC_M68K_REG_D3):
                assert uc.reg_read(r)==v,(kind,r,'AMOS ABI corrupted')
        if kind!='notify':
            assert uc.reg_read(UC_M68K_REG_D2)==0,kind
            assert uc.reg_read(UC_M68K_REG_D3) in (0,1),kind
        return uc.reg_read(UC_M68K_REG_D3),bytes(uc.mem_read(OUTPUT,8))


def run_layout(base):
    m=EpochMachine(base)
    code,labels=emit_aba_epoch()
    assert code==m.code and labels==m.labels
    ins=list(Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_020).
             disasm(code[:labels['event_state']],base))
    assert sum(i.size for i in ins)==labels['event_state']
    assert all(not x.mnemonic.startswith('dc.') for x in ins)
    checked=0

    assert m.state()==(0,0,0) and m.hook()==0
    assert m.call('notify')[0]==0x11220003 and m.state()==(0,0,0)
    checked+=1
    assert m.call('read')==(0,CANARY)
    checked+=1

    m.uc.mem_write(EXEC+0x128,b'\x00\x00')
    assert m.call('arm')[0]==0 and m.hook()==0 and m.state()==(0,0,0)
    m.uc.mem_write(EXEC+0x128,b'\x00\x02')
    checked+=1
    m.put(AMOS+BANK_CALLBACK_A5,0x87654320)
    assert m.call('arm')[0]==0 and m.hook()==0x87654320
    assert m.state()==(0,0,0)
    m.put(AMOS+BANK_CALLBACK_A5,0)
    checked+=1

    assert m.call('arm')[0]==1
    assert m.hook()==base+labels['notify_entry'] and m.state()==(AMOS,1,0)
    checked+=1
    assert m.call('arm')[0]==1 and m.state()==(AMOS,1,0)
    checked+=1
    assert m.call('notify',owner=AMOS2)[0]==0x11220003 and m.state()==(AMOS,1,0)
    checked+=1
    assert m.call('notify')[0]==0x11220003 and m.state()==(AMOS,2,0)
    checked+=1
    rc,out=m.call('read')
    assert rc==1 and unpack('>2I',out)==(2,0)
    checked+=1
    assert m.call('read',owner=AMOS2)==(0,CANARY)
    assert m.call('read',out=OUTPUT+1)==(0,CANARY)
    checked+=2
    assert m.call('arm',owner=AMOS2)[0]==0 and m.hook(AMOS2)==0
    assert m.call('disarm',owner=AMOS2)[0]==0
    checked+=2

    # Poison on 32-bit wrap; a failed client must not promote stale Chip.
    m.set_epoch(0xffffffff)
    m.call('notify')
    assert m.state()==(AMOS,0,0xffffffff)
    assert unpack('>2I',m.call('read')[1])==(0,0xffffffff)
    m.call('notify')
    assert m.state()==(AMOS,1,0xffffffff)
    checked+=2

    m.put(AMOS+BANK_CALLBACK_A5,0x87654320)  # foreign takeover
    assert m.call('read')==(0,CANARY)
    assert m.call('disarm')[0]==0 and m.state()==(AMOS,1,0xffffffff)
    assert m.hook()==0x87654320
    checked+=2
    m.put(AMOS+BANK_CALLBACK_A5,base+labels['notify_entry'])
    assert m.call('disarm')[0]==1 and m.hook()==0
    assert m.state()==(0,0,0)
    checked+=1
    assert m.call('arm')[0]==1 and m.state()==(AMOS,1,0)
    assert m.call('disarm')[0]==1 and m.state()==(0,0,0)
    checked+=2
    assert m.call('read')==(0,CANARY)
    checked+=1

    print('G5_P2A_ABA_EPOCH_NATIVE_020_PASS',hex(base),checked,
          'callback ABI owner epoch wrap foreign hook read disarm; MOCK AMOS')
    return checked


def main():
    code,labels=emit_aba_epoch()
    assert sha256(code).hexdigest()==EXPECTED_SHA
    total=run_layout(CODE)+run_layout(OTHER)
    print('G5_P2A_ABA_EPOCH_NATIVE_020_TOTAL',total,
          'SOURCE ONLY, not wired to real AGA, no Runtime/Compiler Gate B/C')


if __name__=='__main__':
    main()
