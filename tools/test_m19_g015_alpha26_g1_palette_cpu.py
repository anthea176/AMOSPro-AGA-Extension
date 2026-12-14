#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact alpha.26 G1 AGAPAL pointer routes, fades and RGB32 cycling.

Retain the historical independent format and DDA palette oracles, and
execute current CORE145 via its actual public AP20 offsets. Modeled OS.
The distinct Aga Bank Palette * bank-number routes are not covered here.
"""
from __future__ import annotations

from itertools import product
from struct import pack_into
from unittest.mock import patch
from test_m19_g015_alpha26_g12_cpu import (
    active, install, call, generic, AMOS, STATE, UC_CPU_M68K_M68020,
)
from agapal_r30_layout import init_payload, parse_payload
from test_m13_agapal_r30 import BankMachine, BANK
from test_m13_agapal_capture_r31 import CaptureMachine
from test_m13_agapal_apply_r32 import ApplyMachine
from test_m13_agapal_fade_r33 import FadeMachine, check_fade
from test_m13_aga_fade_black_r34 import BlackMachine, check_black
from test_m13_aga_fade_white_r35 import WhiteMachine, check_white
from test_m13_palette_cycle_r36 import CycleMachine, expected_colors


def run(raw,parts,rows):
    n=dict(init=0,capture=0,apply=0,fade_bank=0,black=0,white=0,cycle=0,refusals=0)
    for layout in ("runtime","direct"):
        def invoke(m,name,*args):
            result=call(m,install(m,parts,rows,name,layout),args)
            assert not m.owned and not m.open_libraries and not m.open_files
            assert m.plane_writes==0
            return result
        for slots,flags in product((1,8,256),(1,3)):
            m=BankMachine(raw,count=slots,flags=flags)
            assert invoke(m,"aga palette bank init",BANK,slots)==1
            assert m.get_native()[:16]==m.original_header[:16]
            assert m.get_native()[16:24]==b"AGAPAL  "
            assert m.get_payload()==init_payload(slots)
            assert m.type_calls==2 and m.writes
            n["init"]+=1
        for depth,flags in product(range(1,9),(1,3)):
            for index in (0,7):
                m=CaptureMachine(raw,slots=8,slot=index,depth=depth,flags=flags)
                old=m.get_native()
                expected=bytearray(init_payload(8))
                off=16+8*8+768*index
                rgb=m.expected_rgb(1<<depth)
                expected[off:off+len(rgb)]=rgb
                pack_into(">H",expected,16+index*8+4,1<<depth)
                assert invoke(m,"aga palette bank capture",BANK,index)==1
                assert m.get_payload()==bytes(expected) and m.get_native()==old
                assert m.type_calls==2 and m.rgb_calls==m.alloc_calls==1
                assert parse_payload(m.get_payload()).entries[index][1]==1<<depth
                n["capture"]+=1
                m=ApplyMachine(raw,slots=8,index=index,depth=depth,flags=flags)
                old=m.get_native()+m.get_payload()
                initial=tuple(m.screen_palette)
                want=m.expected_colors(index)
                assert invoke(m,"aga palette bank apply",BANK,index)==1
                assert tuple(m.screen_palette)==want+initial[len(want):]
                assert m.get_native()+m.get_payload()==old and not m.writes
                assert m.type_calls==2 and m.load_calls==m.alloc_calls==1
                n["apply"]+=1
            for duration in (1,3,7):
                m=FadeMachine(raw,depth=depth,index=7,flags=flags)
                old=m.get_native()+m.get_payload()
                result=invoke(m,"aga fade to bank",BANK,7,duration)
                check_fade(m,result,duration)
                assert m.get_native()+m.get_payload()==old and not m.writes
                n["fade_bank"]+=1
                for cls,name,key,check in (
                        (BlackMachine,"aga fade to black","black",check_black),
                        (WhiteMachine,"aga fade to white","white",check_white)):
                    m=cls(raw,depth=depth,flags=flags)
                    old=m.get_native()+m.get_payload()
                    method="fade_"+key
                    # Reuse the oracle, redirect only its public caller.
                    setattr(m,method,lambda vbl=3: invoke(m,name,vbl))
                    check(m,duration)
                    assert m.get_native()+m.get_payload()==old and not m.writes
                    n[key]+=1
            for direction in (1,-1):
                for first,last in ((0,(1<<depth)-1),(max(0,(1<<depth)-2),(1<<depth)-1)):
                    m=CycleMachine(raw,depth=depth,flags=flags)
                    m.expected_first,m.expected_last=first,last
                    # Deliberately retain sub-RGB24 fractions: rotation
                    # must preserve all 32 bits of each OS component.
                    m.screen_palette=[tuple(v ^ ((i*73+j*97)&0xffff)
                                            for j,v in enumerate(rgb))
                                      for i,rgb in enumerate(m.screen_palette)]
                    initial=tuple(m.screen_palette)
                    old=m.get_native()+m.get_payload()
                    assert invoke(m,"aga palette cycle",first,last,direction)==1
                    assert tuple(m.screen_palette)==expected_colors(initial,first,last,direction)
                    assert m.get_calls==m.load_calls==m.alloc_calls==1
                    assert m.wait_calls==m.type_calls==0
                    assert m.get_native()+m.get_payload()==old and not m.writes
                    n["cycle"]+=1
        for cls,name,args in (
                (BankMachine,"aga palette bank init",(BANK,0)),
                (BankMachine,"aga palette bank init",(BANK,257)),
                (CaptureMachine,"aga palette bank capture",(BANK,-1)),
                (CaptureMachine,"aga palette bank capture",(BANK,8)),
                (ApplyMachine,"aga palette bank apply",(BANK,-1)),
                (ApplyMachine,"aga palette bank apply",(BANK,8)),
                (FadeMachine,"aga fade to bank",(BANK,0,0)),
                (FadeMachine,"aga fade to bank",(BANK,0,256)),
                (BlackMachine,"aga fade to black",(0,)),
                (BlackMachine,"aga fade to black",(256,)),
                (WhiteMachine,"aga fade to white",(0,)),
                (WhiteMachine,"aga fade to white",(256,)),
                (CycleMachine,"aga palette cycle",(0,1,0)),
                (CycleMachine,"aga palette cycle",(1,1,1)),
                (CycleMachine,"aga palette cycle",(0,256,1))):
            m=cls(raw)
            before=m.get_native()+m.get_payload()
            initial=getattr(m,"screen_palette",None)
            if initial is not None: initial=tuple(initial)
            assert invoke(m,name,*args)==0
            assert m.get_native()+m.get_payload()==before and not m.writes
            assert m.alloc_calls==0
            if initial is not None: assert tuple(m.screen_palette)==initial
            n["refusals"]+=1
        for cls,name,args in (
                (CaptureMachine,"aga palette bank capture",(BANK,0)),
                (ApplyMachine,"aga palette bank apply",(BANK,0)),
                (FadeMachine,"aga fade to bank",(BANK,0,3)),
                (BlackMachine,"aga fade to black",(3,)),
                (WhiteMachine,"aga fade to white",(3,)),
                (CycleMachine,"aga palette cycle",(0,1,1))):
            m=cls(raw)
            m.allocation_failure=1
            before=m.get_native()+m.get_payload()
            initial=tuple(getattr(m,"screen_palette",()))
            assert invoke(m,name,*args)==0
            assert m.alloc_calls==1
            assert m.get_native()+m.get_payload()==before and not m.writes
            assert tuple(getattr(m,"screen_palette",()))==initial
            assert not getattr(m,"load_calls",0) and not getattr(m,"wait_calls",0)
            n["refusals"]+=1
    assert n==dict(init=12,capture=64,apply=64,fade_bank=96,
                   black=96,white=96,cycle=128,refusals=42),n
    print("G1_ALPHA26_PALETTE_EXACT_CPU_PASS",n,sum(n.values()),
          "pointer AGAPAL routes, exact DDA/RGB32, OS mocked",flush=True)


if __name__=="__main__":
    raw,parts,rows=active()
    with patch.object(generic,"UC_CPU_M68K_M68000",UC_CPU_M68K_M68020):
        run(raw,parts,rows)
    assert active()[0]==raw
