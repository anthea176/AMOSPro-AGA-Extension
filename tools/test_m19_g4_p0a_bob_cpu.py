#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G4: actual P0a source MC68020 native capture high-coordinate CPU oracle.

Authentic current P0a AGBO implementation, not obsolete R89/AGABOB01.
Its exact source is proven present inside G238 alpha.14-derived AP20.
Run on the source-built R88/P0a test machine under Unicorn MC68020,
in both interpret and Compiler-style relocated layouts. The real AMOS
Compiler and WinUAE Runtime B are NOT executed by this harness.
"""
from __future__ import annotations

from hashlib import sha256
from struct import unpack_from
from unittest.mock import patch
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_020
import test_m19_p0a_r88_get_gate_a as engine
from build_m19_p0a_r88_get_in_memory import build as build_p0a
from m19_p0a_get_bob_emit import emit_get_bob as old_source
from m19_g4_p0a_get_bob_emit import emit_g4_p0a_get_bob as new_source


def machine(parent,layout,depth,emitter):
    with patch.object(engine,"emit_get_bob",emitter):
        return engine.CaptureMachine(parent,layout=layout,depth=depth)


def success(parent,layout,depth):
    old=machine(parent,layout,depth,old_source)
    new=machine(parent,layout,depth,new_source)
    for m in (old,new):
        assert m.run_select(10)==1
    for img,rect in ((1,(3,5,19,12)),(3,(7,8,39,16)),
                     (2,(0,0,0,0)),(1,(10,6,26,17))):
        for m in (old,new):
            assert m.run_get(img,*rect)==1,(layout,depth,img,rect,m.stage_log)
            engine.check_image(m,10,img,*rect)
        assert old.bank_payload(10)==new.bank_payload(10),(
            "legacy 320x256-compatible output changed",layout,depth,img)
        assert new.scratch_allocs==new.scratch_frees
    return 4


def high_coordinate(parent,layout,depth,width,height,stride,box):
    with patch.multiple(engine,SCREEN_W=width,SCREEN_H=height,STRIDE=stride):
        m=machine(parent,layout,depth,new_source)
        assert m.run_select(10)==1
        assert m.run_get(1,*box)==1,(
            "high-coordinate capture failed",width,height,box,depth,layout,
            m.stage_log[-10:],m.calls[-8:])
        engine.check_image(m,10,1,*box)
        saved=m.bank_payload(10)
        assert m.scratch_allocs==m.scratch_frees
        # The screen and caller rectangle must both lie in native range.
        for badstate in ((12,32768),(16,32768),(12,0),(16,0)):
            off,value=badstate
            old=m.get(engine.STATE+off)
            m.put(engine.STATE+off,value)
            assert m.run_get(2,*box)==0,(badstate,layout,depth)
            assert m.bank_payload(10)==saved,"refusal mutated original bank"
            m.put(engine.STATE+off,old)
        for bad in ((2,32768,0,32768,0),(2,0,32768,0,32768),
                    (2,-1,0,0,0),
                    (2,0,0,width,0),(2,0,0,0,height)):
            assert m.run_get(*bad)==0,(bad,layout,depth)
            assert m.bank_payload(10)==saved
        # Repeat capture/replacement on same high-coordinate geometry to
        # exercise the new 1..32767 preflight of existing AGBO directory.
        assert m.run_get(1,*box)==1
        engine.check_image(m,10,1,*box)
        assert m.scratch_allocs==m.scratch_frees
        return 2


def main():
    old,ol=old_source()
    new,nl=new_source()
    assert len(new)==len(old)==4550 and ol==nl
    assert old[:ol["get_entry"]]==new[:nl["get_entry"]]
    assert new==new_source()[0]
    diff=[i for i,(before,after) in enumerate(zip(old,new)) if before!=after]
    assert len(diff)==16 and diff==sum(([a,a+1] for a in diff[::2]),[])
    for at in diff[::2]:
        assert old[at-2:at+2]==bytes.fromhex("00001000")
        assert new[at-2:at+2]==bytes.fromhex("00007fff")
    start=ol["get_entry"]
    code=new[start:]
    ins=list(Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_020)
             .disasm(code,0))
    assert sum(x.size for x in ins)==len(code),"68020 native opcode decode"
    assert not any(x.mnemonic.startswith("dc.") for x in ins)
    parent,meta=build_p0a()
    assert meta["commands"]==80 and meta["entries"]==90
    total=0
    for layout in ("interpreted","compiled"):
        for depth in (1,4,8):
            total+=success(parent,layout,depth)
            total+=high_coordinate(parent,layout,depth,4209,8,528,
                                   (4099,1,4111,5))
            total+=high_coordinate(parent,layout,depth,65,4209,12,
                                   (3,4094,19,4102))
    print("G4 P0A GET AGA BOB MC68020 CPU GATE A PASS",
          total,"source-native capture/old-output/high-X/high-Y cases",
          "with 8 source bounds changed")
    print("source_sha",sha256(new).hexdigest(),
          "no Runtime B/real Compiler C/physical D")


if __name__=="__main__":
    main()
