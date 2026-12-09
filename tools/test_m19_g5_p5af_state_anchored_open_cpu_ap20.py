#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5af: actual MC68020 source AGA-State-anchored Open pointer test.

Execute the G5-P5af native wrapper plus P5ae native sequencer and P5ad
B7 exporter as source-built machine code, in TWO independent placements.
The Open and completion bodies and Exec TypeOfMem ARE MOCKED. Verify
source A5+$1C8 State → EXACT original Open address, End signature,
safe rejection before Open, function ABI D2/D3/A3 and public token
preservation. This does NOT verify true AMOS Runtime/Compiler/DMA or
supply B7 getter A1 to a public token.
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
    UC_M68K_REG_A6,UC_M68K_REG_A7,UC_M68K_REG_D0,UC_M68K_REG_D1,
    UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,
)
from audit_ap20 import inspect,parse,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5ae_private_open_transaction_in_memory import stage as parent_stage
from build_m19_g5_p5af_state_anchored_open_in_memory import (
    stage,P5AE_SHA256,P5AE_SECTIONS,PRIVATE_STUB,NEW_P5AA_GROUP,AGA_GROUP,
)
from m19_g5_p5ae_private_open_transaction_128_emit import (
    GETP_SOURCE_OPEN_HEAD,
)
from m19_g5_p5af_state_anchored_open_128_emit import (
    AGA_STATE_NATIVE,AGA_OPEN_NATIVE,OPEN_FROM_STATE,
)
from m19_p0c_program_end_bridge_emit import (
    END_SIGNATURE,END_STATE_DELTA,STATE_A5,
)
from m19_g5_p5k_public_compat_128_emit import MARKER, PROLOGUE
from m19_g5_b7_128_dependency_audit import audit as dependency_audit
from test_m19_p0j_public_draw_gate_a import dispatch_models
from test_ap20_v2_island_dispatch import cpu

EXEC_BASE=0x701000
TYPEOFMEM=EXEC_BASE-534
PARAMS=0xA04000
SP=0xA08000
RETURN=0xA00100
ARGS=(704,288,6)
MODE=0x00029000
OWNER=0x00A01000

PRESERVED={
    UC_M68K_REG_D0:0x11112222,UC_M68K_REG_D1:0x33334444,
    UC_M68K_REG_D4:0x55556666,UC_M68K_REG_D5:0x77778888,
    UC_M68K_REG_A2:0x00290000,UC_M68K_REG_A4:0x00490000,
    UC_M68K_REG_A5:OWNER,UC_M68K_REG_A6:0x00690000,
}


def execute(parts:list[bytes], meta:dict, *,
            aga_base:int,b7_base:int,p5aa_base:int,
            open_result:int=1,complete_result:int=1,mutate:str="")->dict:
    u=cpu()
    u.mem_map(0,0x1000)
    u.mem_write(4,pack(">I",EXEC_BASE))
    u.mem_write(TYPEOFMEM,bytes.fromhex("4e75"))  # intercepted Exec stub
    b7=meta["parent_b7_group"]
    cb=meta["b7_callback_group_offset"]
    getter=meta["b7_getter_group_offset"]
    wrapper=meta["wrapper_group_entry"]
    source_completion=meta["source_completion_offset"]
    group=parts[NEW_P5AA_GROUP]
    state=aga_base+len(DISPATCH_V2)+AGA_STATE_NATIVE
    original=state+OPEN_FROM_STATE
    assert original==aga_base+len(DISPATCH_V2)+AGA_OPEN_NATIVE
    assert parts[AGA_GROUP][len(DISPATCH_V2)+0x5a:
                            len(DISPATCH_V2)+0x5a+12] == b"".join(
                                pack(">I",x) for x in END_SIGNATURE)
    assert unpack_from(">I",parts[AGA_GROUP],len(DISPATCH_V2)+AGA_OPEN_NATIVE)[0]==GETP_SOURCE_OPEN_HEAD
    assert parts[b7][cb-4:cb]==MARKER.to_bytes(4,"big")
    assert parts[b7][cb:cb+4]==PROLOGUE.to_bytes(4,"big")

    u.mem_write(aga_base,parts[AGA_GROUP])
    u.mem_write(b7_base,parts[b7])
    u.mem_write(p5aa_base,group)
    u.mem_write(OWNER+STATE_A5,pack(">I",state))
    if mutate=="state_null":
        u.mem_write(OWNER+STATE_A5,pack(">I",0))
    elif mutate=="state_odd":
        u.mem_write(OWNER+STATE_A5,pack(">I",state+1))
    elif mutate=="state_underflow":
        u.mem_write(OWNER+STATE_A5,pack(">I",0x100))
    elif mutate=="state_wrong":
        u.mem_write(OWNER+STATE_A5,pack(">I",state+4))
    elif mutate=="state_overflow":
        u.mem_write(OWNER+STATE_A5,pack(">I",0xfffffff0))
    elif mutate=="end_corrupt":
        u.mem_write(state+END_STATE_DELTA,bytes.fromhex("4e714e71"))
    elif mutate=="open_corrupt":
        u.mem_write(original,bytes.fromhex("4e714e71"))
    elif mutate=="b7_marker":
        u.mem_write(b7_base+cb-4,b"BAD!")
    elif mutate=="getter_refuse":
        u.mem_write(b7_base+getter+4,bytes.fromhex("7600"))
    elif mutate=="getter_opcode":
        u.mem_write(b7_base+getter,bytes.fromhex("4e71"))
    u.mem_write(PARAMS,pack(">3I",*ARGS))
    u.mem_write(SP,pack(">I",RETURN))
    for k,v in PRESERVED.items():
        u.reg_write(k,0 if mutate=="owner_null" and k==UC_M68K_REG_A5 else v)
    u.reg_write(UC_M68K_REG_A0,0x12345678)  # Must NOT be used as Open pointer
    u.reg_write(UC_M68K_REG_A1,0 if mutate=="getter_null" else b7_base+getter)
    u.reg_write(UC_M68K_REG_A3,PARAMS)
    u.reg_write(UC_M68K_REG_D3,MODE)
    u.reg_write(UC_M68K_REG_D2,0xdeadbeef)
    u.reg_write(UC_M68K_REG_SR,0x2000)
    u.reg_write(UC_M68K_REG_A7,SP)

    events=[]
    def return_from(uc,*,d0=None,d3=None):
        sp=uc.reg_read(UC_M68K_REG_A7)
        target=unpack_from(">I",bytes(uc.mem_read(sp,4)),0)[0]
        if d0 is not None: uc.reg_write(UC_M68K_REG_D0,d0)
        if d3 is not None:
            uc.reg_write(UC_M68K_REG_D3,d3)
            uc.reg_write(UC_M68K_REG_D2,0)
        uc.reg_write(UC_M68K_REG_A7,sp+4)
        uc.reg_write(UC_M68K_REG_PC,target)

    def intercept(uc,address,_size,_user):
        if address==TYPEOFMEM:
            pointer=uc.reg_read(UC_M68K_REG_A1)
            owner_valid=(OWNER<=pointer<OWNER+0x1000)
            aga_valid=(aga_base<=pointer<aga_base+len(parts[AGA_GROUP]))
            b7_valid=(b7_base<=pointer<b7_base+len(parts[b7]))
            p5_valid=(p5aa_base<=pointer<p5aa_base+len(group))
            valid=int(owner_valid or aga_valid or b7_valid or p5_valid)
            events.append("TYPEOFMEM")
            return_from(uc,d0=valid)
        elif address==b7_base+getter:
            events.append("B7_EXPORT")
        elif address==original:
            assert uc.reg_read(UC_M68K_REG_D3)==MODE
            assert uc.reg_read(UC_M68K_REG_A3)==PARAMS
            events.append("OPEN")
            uc.reg_write(UC_M68K_REG_A3,PARAMS+12)
            return_from(uc,d3=open_result)
        elif address==p5aa_base+source_completion:
            assert uc.reg_read(UC_M68K_REG_A0)==b7_base+cb
            assert uc.reg_read(UC_M68K_REG_A3)==PARAMS+12
            events.append("P5AA_COMPLETION")
            return_from(uc,d3=complete_result)

    hook=u.hook_add(UC_HOOK_CODE,intercept)
    try:
        u.emu_start(p5aa_base+wrapper,RETURN,count=2000)
    finally:
        u.hook_del(hook)
    assert u.reg_read(UC_M68K_REG_PC)==RETURN
    refused_before_open=mutate in (
        "owner_null","state_null","state_odd","state_underflow",
        "state_wrong","state_overflow","end_corrupt","open_corrupt",
        "b7_marker","getter_refuse","getter_opcode","getter_null")
    before_getter=mutate in (
        "owner_null","state_null","state_odd","state_underflow",
        "state_wrong","state_overflow","end_corrupt","open_corrupt","getter_null")
    want_open=int(not refused_before_open)
    want_getter=int(not before_getter)
    want_comp=want_open*int(bool(open_result))
    assert events.count("B7_EXPORT")==want_getter,(mutate,events)
    assert events.count("OPEN")==want_open,(mutate,events)
    assert events.count("P5AA_COMPLETION")==want_comp,(mutate,events)
    if want_open:
        assert events.index("B7_EXPORT")<events.index("OPEN")
    if want_comp:
        assert events.index("OPEN")<events.index("P5AA_COMPLETION")
    success=int(bool(want_comp and complete_result))
    assert u.reg_read(UC_M68K_REG_D3)==success,(mutate,events)
    assert u.reg_read(UC_M68K_REG_D2)==0
    assert u.reg_read(UC_M68K_REG_A3)==PARAMS+want_open*12
    assert u.reg_read(UC_M68K_REG_A7)==SP+4
    for reg,val in PRESERVED.items():
        expected=0 if mutate=="owner_null" and reg==UC_M68K_REG_A5 else val
        assert u.reg_read(reg)==expected,(mutate,reg,hex(u.reg_read(reg)))
    return dict(result=success,opened=want_open,getter=want_getter,
                completed=want_comp,a3_delta=want_open*12,
                os_mem_checks=events.count("TYPEOFMEM"))


def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    old,previous=parent_stage(parent,report)
    assert sha256(old).hexdigest()==P5AE_SHA256
    assert len(unpack_ap20(old)[1])==P5AE_SECTIONS
    image,meta=stage(parent,report)
    assert image==stage(parent,report)[0]
    assert sha256(image).hexdigest()==meta["sha256"]
    assert meta["installable"] is False
    assert meta["legacy_64_blockers"]==10
    assert meta["signatures"]==119
    meta["parent_b7_group"]=249
    meta["b7_callback_group_offset"]=63346
    meta["b7_getter_group_offset"]=63986
    meta["source_completion_offset"]=previous["source_completion_offset"]
    checks=10
    tk,ps,_=unpack_ap20(image)
    ot,op,_=unpack_ap20(old)
    assert tk==ot
    assert len(ps)==len(op)==316
    assert ps[AGA_GROUP]==op[AGA_GROUP]
    assert ps[249]==op[249]
    assert ps[NEW_P5AA_GROUP].startswith(op[NEW_P5AA_GROUP])
    assert len(ps[NEW_P5AA_GROUP])-len(op[NEW_P5AA_GROUP])==meta["appended_native_bytes"]
    assert ps[PRIVATE_STUB][:2]==RBSR
    assert unpack_from(">HH",ps[PRIVATE_STUB],2)==(
        NEW_P5AA_GROUP,meta["wrapper_rbsr_offset"])
    assert meta["open_from_state_delta"]==62206
    assert meta["state_ptr_a5"]==0x1c8
    assert meta["source_state_native_offset"]==0x1c2
    assert meta["source_end_state_delta"]==-0x168
    assert meta["signed_pc16_max"]==32416
    assert pc16_displacements(ps)==pc16_displacements(op)
    assert inspect(parse(image))["tokens"]==inspect(parse(old))["tokens"]
    assert sum(bool(row["signature"]) for row in walk_tokens(tk))==119
    assert unpack_from(">HH",ps[12],2)==(145,62656)
    assert len(meta["public_routes"])==6
    checks+=21
    for name,i in meta["public_routes"].items():
        assert unpack_from(">H",ps[i],2)[0]==NEW_P5AA_GROUP
        checks+=2
    assert dispatch_models(ps,NEW_P5AA_GROUP,
                           meta["wrapper_rbsr_offset"],PRIVATE_STUB)==2
    checks+=2

    scenarios=(
        ("success",1,1,"",1,1),
        ("open_refuse",0,1,"",0,1),
        ("completion_refuse",1,0,"",0,1),
        ("state_null",1,1,"state_null",0,0),
        ("state_odd",1,1,"state_odd",0,0),
        ("state_underflow",1,1,"state_underflow",0,0),
        ("state_wrong",1,1,"state_wrong",0,0),
        ("state_overflow",1,1,"state_overflow",0,0),
        ("end_corrupt",1,1,"end_corrupt",0,0),
        ("open_corrupt",1,1,"open_corrupt",0,0),
        ("b7_marker",1,1,"b7_marker",0,0),
        ("getter_refuse",1,1,"getter_refuse",0,0),
        ("getter_opcode",1,1,"getter_opcode",0,0),
        ("getter_null",1,1,"getter_null",0,0),
        ("owner_null",1,1,"owner_null",0,0),
    )
    for aga,b7,p5 in ((0x900000,0x300000,0x500000),
                       (0x100000,0x500000,0x300000)):
        for name,openret,compret,mutation,result,opened in scenarios:
            out=execute(ps,meta,aga_base=aga,b7_base=b7,p5aa_base=p5,
                        open_result=openret,complete_result=compret,
                        mutate=mutation)
            assert out["result"]==result,(name,out)
            assert out["opened"]==opened,(name,out)
            checks+=7
    assert dependency_audit()["blocker_count"]==10
    print("G5_P5AF_STATE_ANCHORED_OPEN_MC68020_AP20_PASS",checks,dict(
        sha256=meta["sha256"],bytes=meta["bytes"],sections=meta["sections"],
        wrapper_added=meta["appended_native_bytes"],
        original_open=(12,145,62656),open_state_delta=62206,
        cpu_scenarios=2*len(scenarios),dispatch_models=2,
        public_rebinding=False,signature_count=119,legacy_64_blockers=10,
        still_missing="B7 getter A1 Runtime/Compiler provisioning",
        gates="Targeted real source getter/wrapper CPU; Open/P5aa/OS MOCKED; B/C/D/DMA not executed",
        installable=False,
    ),flush=True)
    return checks


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",required=True,type=Path)
    p.add_argument("--reference-alpha14",required=True,type=Path)
    a=p.parse_args()
    check(a.vasm,a.reference_alpha14)
