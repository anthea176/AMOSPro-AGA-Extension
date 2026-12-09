#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ae CPU test of source-native private 3-stage Open transaction.

The P5ad B7 exporter and P5ae sequencer execute their ACTUAL bytes on
Unicorn MC68020, with separate independently placed AP20 native units.
True AGA Open and P5aa post-Open completion entry are HOOKED/MOCKED:
we verify arguments, A3 movement, order, fail-closed paths, return ABI,
not actual OS graphics, DMA, P5aa rollback or an AMOS Compiler executable.

NO public token rebind, real production tests, installed Lib or ASC.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack,unpack_from

from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import (
    UC_M68K_REG_PC,UC_M68K_REG_SR,UC_M68K_REG_A0,UC_M68K_REG_A1,
    UC_M68K_REG_A2,UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,
    UC_M68K_REG_A6,UC_M68K_REG_A7,
    UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
    UC_M68K_REG_D4,UC_M68K_REG_D5,
)
from audit_ap20 import inspect,parse,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5ad_b7_callback_export_in_memory import stage as parent_stage
from build_m19_g5_p5ae_private_open_transaction_in_memory import (
    stage, P5AD_SHA256, P5AD_SECTIONS, PRIVATE_STUB, NEW_P5AA_GROUP,
)
from m19_g5_p5ad_b7_callback_export_128_emit import ENTRY as B7_EXPORT
from m19_g5_p5ae_private_open_transaction_128_emit import ENTRY, GETP_SOURCE_OPEN_HEAD
from m19_g5_p5k_public_compat_128_emit import MARKER, PROLOGUE
from m19_g5_b7_128_dependency_audit import audit as dependency_audit
from test_m19_p0j_public_draw_gate_a import dispatch_models
from test_ap20_v2_island_dispatch import cpu

AGA_BASE=0x900000
EXEC_BASE=0x701000
TYPEOFMEM=EXEC_BASE-534
PARAMS=0xA04000
SP=0xA08000
RETURN=0xA00100
ARGS=(704,288,6)
MODE=0x00029000

PRESERVED={
    UC_M68K_REG_D0:0x11112222,UC_M68K_REG_D1:0x33334444,
    UC_M68K_REG_D4:0x55556666,UC_M68K_REG_D5:0x77778888,
    UC_M68K_REG_A2:0x00290000,UC_M68K_REG_A4:0x00490000,
    UC_M68K_REG_A5:0x00A01000,UC_M68K_REG_A6:0x00690000,
}


def execute(parts:list[bytes], meta:dict, *,
            b7_base:int, p5aa_base:int,
            open_result:int=1, complete_result:int=1,
            mutate:str="") -> dict:
    u=cpu()
    u.mem_map(0,0x1000)
    u.mem_write(4,pack(">I",EXEC_BASE))
    u.mem_write(TYPEOFMEM,bytes.fromhex("70014e75"))  # OS mock TypeOfMem success

    b7=meta["parent_b7_group"]
    callback=meta["b7_callback_group_offset"]
    getter=meta["b7_getter_group_offset"]
    origin=AGA_BASE+len(DISPATCH_V2)+62656
    source_completion=meta["source_completion_offset"]
    transaction=meta["native_labels"]["entry"]
    group=parts[NEW_P5AA_GROUP]
    assert group.startswith(DISPATCH_V2)
    assert parts[b7][callback-4:callback]==MARKER.to_bytes(4,"big")
    assert parts[b7][callback:callback+4]==PROLOGUE.to_bytes(4,"big")
    assert unpack_from(">I",parts[145],
                       len(DISPATCH_V2)+62656)[0]==GETP_SOURCE_OPEN_HEAD

    u.mem_write(b7_base,parts[b7])
    u.mem_write(p5aa_base,group)
    u.mem_write(AGA_BASE,parts[145])
    if mutate=="marker":
        u.mem_write(b7_base+callback-4,b"BAD!")
    elif mutate=="getter_refuse":
        u.mem_write(b7_base+getter,bytes.fromhex("76004e75"))
    elif mutate=="getter_opcode":
        u.mem_write(b7_base+getter,bytes.fromhex("4e71"))
    u.mem_write(PARAMS,pack(">3I",*ARGS))
    u.mem_write(SP,pack(">I",RETURN))
    for k,v in PRESERVED.items():
        u.reg_write(k,v)
    u.reg_write(UC_M68K_REG_A0,origin if mutate!="open_null" else 0)
    u.reg_write(UC_M68K_REG_A1,b7_base+getter if mutate!="getter_null" else 0)
    u.reg_write(UC_M68K_REG_A3,PARAMS)
    u.reg_write(UC_M68K_REG_D3,MODE)
    u.reg_write(UC_M68K_REG_D2,0xdeadbeef)
    u.reg_write(UC_M68K_REG_SR,0x2000)
    u.reg_write(UC_M68K_REG_A7,SP)

    events=[]
    open_head=bytes(u.mem_read(origin,8))
    def return_from_stub(uc,flag):
        sp=uc.reg_read(UC_M68K_REG_A7)
        target=unpack_from(">I",bytes(uc.mem_read(sp,4)),0)[0]
        uc.reg_write(UC_M68K_REG_D3,flag)
        uc.reg_write(UC_M68K_REG_D2,0)
        uc.reg_write(UC_M68K_REG_A7,sp+4)
        uc.reg_write(UC_M68K_REG_PC,target)

    def intercept(uc,address,size,_unused):
        if address==b7_base+getter:
            events.append("B7_EXPORT")
        if address==TYPEOFMEM:
            events.append("MAPPED")
        if address==origin:
            assert uc.reg_read(UC_M68K_REG_D3)==MODE
            assert uc.reg_read(UC_M68K_REG_A3)==PARAMS
            assert bytes(uc.mem_read(origin,8))==open_head
            events.append("OPEN")
            uc.reg_write(UC_M68K_REG_A3,PARAMS+12)
            return_from_stub(uc,open_result)
        elif address==p5aa_base+source_completion:
            assert uc.reg_read(UC_M68K_REG_A0)==b7_base+callback
            assert uc.reg_read(UC_M68K_REG_A3)==PARAMS+12
            events.append("P5AA_COMPLETION")
            return_from_stub(uc,complete_result)

    hook=u.hook_add(UC_HOOK_CODE,intercept)
    try:
        u.emu_start(p5aa_base+transaction,RETURN,count=1200)
    finally:
        u.hook_del(hook)
    assert u.reg_read(UC_M68K_REG_PC)==RETURN
    expected_open=int(open_result in (0,1) and mutate not in
                      ("marker","getter_refuse","getter_opcode",
                       "open_null","getter_null"))
    assert events.count("OPEN")==expected_open,(mutate,events)
    assert events.count("B7_EXPORT")==int(mutate not in(
        "getter_null","getter_opcode","open_null")),(mutate,events)
    expected_final=expected_open*int(bool(open_result))
    assert events.count("P5AA_COMPLETION")==expected_final,(mutate,events)
    if expected_open:
        assert events.index("B7_EXPORT")<events.index("OPEN")
    if expected_final:
        assert events.index("OPEN")<events.index("P5AA_COMPLETION")
    success=bool(expected_final and complete_result)
    assert u.reg_read(UC_M68K_REG_D3)==int(success),(mutate,events)
    assert u.reg_read(UC_M68K_REG_D2)==0
    assert u.reg_read(UC_M68K_REG_A3)==PARAMS+expected_open*12
    assert u.reg_read(UC_M68K_REG_A7)==SP+4
    for reg,val in PRESERVED.items():
        assert u.reg_read(reg)==val,(mutate,reg,hex(val),hex(u.reg_read(reg)))
    # Source units were only mutated inside emulator RAM if fault injected.
    return dict(result=int(success),open_count=events.count("OPEN"),
                completion_count=events.count("P5AA_COMPLETION"),
                b7_export_count=events.count("B7_EXPORT"),
                a3_delta=u.reg_read(UC_M68K_REG_A3)-PARAMS,
                mapped_calls=events.count("MAPPED"))


def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    old,previous=parent_stage(parent,report)
    assert sha256(old).hexdigest()==P5AD_SHA256
    assert len(unpack_ap20(old)[1])==P5AD_SECTIONS
    image,meta=stage(parent,report)
    assert image==stage(parent,report)[0]
    assert sha256(image).hexdigest()==meta["sha256"]
    assert meta["installable"] is False
    assert meta["legacy_64_blockers"]==10
    assert meta["signatures"]==119
    meta["parent_b7_group"]=previous["b7_group"]
    meta["b7_callback_group_offset"]=previous["export_callback_group_offset"]
    meta["b7_getter_group_offset"]=previous["export_getter_group_offset"]
    checks=10
    tk,parts,_=unpack_ap20(image)
    ot,op,_=unpack_ap20(old)
    assert tk==ot
    assert len(parts)==len(op)+1==316
    assert parts[PRIVATE_STUB][:2]==RBSR
    assert unpack_from(">HH",parts[PRIVATE_STUB],2)==(
        NEW_P5AA_GROUP,meta["new_private_offset"])
    assert parts[NEW_P5AA_GROUP].startswith(op[PRIVATE_STUB])
    assert len(parts[NEW_P5AA_GROUP])-len(op[PRIVATE_STUB])==meta["appended_native_bytes"]
    assert meta["native_labels"]["entry"]>meta["native_labels"]["completion"]
    assert meta["signed_pc16_max"]<32766
    assert pc16_displacements(parts)[PRIVATE_STUB]==6
    assert parts[145]==op[145] and parts[249]==op[249]
    assert unpack_from(">HH",parts[12],2)==(145,62656)
    before=inspect(parse(old));after=inspect(parse(image))
    assert not before["issues"] and not after["issues"]
    assert before["tokens"]==after["tokens"]
    assert sum(bool(row["signature"]) for row in walk_tokens(tk))==119
    assert len(meta["public_routes"])==6
    for k,idx in meta["public_routes"].items():
        assert unpack_from(">H",parts[idx],2)[0]==NEW_P5AA_GROUP
        checks+=1
    checks+=19
    assert dispatch_models(parts,NEW_P5AA_GROUP,meta["new_private_offset"],
                           PRIVATE_STUB)==2
    checks+=2

    scenarios=(
        ("success",1,1,"",1,1),
        ("open_refuse",0,1,"",0,0),
        ("completion_refuse",1,0,"",0,1),
        ("bad_b7_marker",1,1,"marker",0,0),
        ("getter_refuse",1,1,"getter_refuse",0,0),
        ("getter_opcode",1,1,"getter_opcode",0,0),
        ("open_null",1,1,"open_null",0,0),
        ("getter_null",1,1,"getter_null",0,0),
    )
    for b7,p5 in ((0x300000,0x500000),(0x500000,0x300000)):
        for name,op_ret,comp_ret,mutation,expected,opened in scenarios:
            result=execute(parts,meta,b7_base=b7,p5aa_base=p5,
                           open_result=op_ret,complete_result=comp_ret,
                           mutate=mutation)
            assert result["result"]==expected,(name,result)
            assert result["open_count"]==opened,(name,result)
            checks+=7
    assert dependency_audit()["blocker_count"]==10
    print("G5_P5AE_PRIVATE_TRUSTED_OPEN_B7_P5AA_68020_AP20_PASS",checks,dict(
        sha256=meta["sha256"],bytes=meta["bytes"],sections=meta["sections"],
        private_group=NEW_P5AA_GROUP,stub=PRIVATE_STUB,
        native_added=meta["appended_native_bytes"],
        pc16_max=meta["signed_pc16_max"],source_completion=meta["source_completion_offset"],
        cpu_scenarios=2*len(scenarios),dispatch_models=2,
        original_open=(12,145,62656),signatures=119,
        public_rebinding=False,legacy_64_blockers=10,
        gates="SOURCE/CPU/AP20 TARGETED; Open/P5aa body mocked; not B/C/D/DMA",
        installable=False,
    ),flush=True)
    return checks


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    a=p.parse_args()
    check(a.vasm,a.reference_alpha14)
