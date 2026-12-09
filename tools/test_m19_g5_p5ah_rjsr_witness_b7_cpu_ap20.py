#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ah MC68020: non-executed Rjsr B7 linker relocation witness.

Build ACTUAL source-emitted MC68020 P5ah+P5af+P5ae/B7 bytes from exact P4b.
Patch the hidden Rjsr operand AS THE SOURCE AMOS LINKER WOULD DO, never
execute it. Test 2 contiguous Runtime-like and 2 independently relocated
Compiler-like placements with corrupt/unpatched references and signatures.
The true Open, P5aa completion, OS TypeOfMem are MOCKED; NO real B/C gate.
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
from build_m19_g5_p5af_state_anchored_open_in_memory import stage as parent_stage
from build_m19_g5_p5ah_rjsr_witness_b7_in_memory import (
    stage,P5AF_SHA256,P5AF_SECTIONS,PRIVATE_STUB,
    NEW_P5AA_GROUP,AGA_GROUP,B7_GROUP,
)
from m19_g5_p5af_state_anchored_open_128_emit import (
    AGA_STATE_GROUP,OPEN_FROM_STATE,
)
from m19_g5_p5ah_rjsr_witness_b7_getter_emit import (
    B7_GETTER_GROUP_OFFSET,B7_CALLBACK_GROUP_OFFSET,GETTER_SIGNATURE,
    RJSR,EXTENSION,LINK_RELOCATED_OPCODE,
)
from m19_g5_p5k_public_compat_128_emit import MARKER,PROLOGUE
from m19_p0c_program_end_bridge_emit import STATE_A5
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
P5AA_COMPLETION_GROUP_OFFSET=len(DISPATCH_V2)+37594
PRESERVED={
    UC_M68K_REG_D0:0x11112222,UC_M68K_REG_D1:0x33334444,
    UC_M68K_REG_D4:0x55556666,UC_M68K_REG_D5:0x77778888,
    UC_M68K_REG_A2:0x00290000,UC_M68K_REG_A4:0x00490000,
    UC_M68K_REG_A5:OWNER,UC_M68K_REG_A6:0x00690000,
}


def execute(parts:list[bytes],meta:dict, *,
            contiguous:bool,base:int=0x100000,
            mutate:str="",open_result:int=1,complete_result:int=1)->dict:
    u=cpu()
    u.mem_map(0,0x1000)
    u.mem_write(4,pack(">I",EXEC_BASE))
    u.mem_write(TYPEOFMEM,bytes.fromhex("4e75"))
    offsets=[]
    running=0
    for part in parts:
        offsets.append(running)
        running+=len(part)
    if contiguous:
        assert base in (0x100000,0x500000) and running<0x80000
        u.mem_write(base,b"".join(parts))
        aga=base+offsets[AGA_GROUP]
        b7=base+offsets[B7_GROUP]
        p5aa=base+offsets[NEW_P5AA_GROUP]
        readable=((base,base+running),)
        assert b7+B7_GETTER_GROUP_OFFSET>aga+AGA_STATE_GROUP
    else:
        aga,b7,p5aa=(
            (0x900000,0x300000,0x500000) if base==0x100000
            else (0x300000,0x900000,0x500000)
        )
        for address,part in ((aga,parts[AGA_GROUP]),
                             (b7,parts[B7_GROUP]),
                             (p5aa,parts[NEW_P5AA_GROUP])):
            u.mem_write(address,part)
        readable=((aga,aga+len(parts[AGA_GROUP])),
                  (b7,b7+len(parts[B7_GROUP])),
                  (p5aa,p5aa+len(parts[NEW_P5AA_GROUP])))
        assert abs(b7-aga)>=0x200000
    witness=p5aa+meta["marker_group_entry"]
    assert bytes(u.mem_read(witness,6))==RJSR
    assert (meta["marker_bytes"],meta["source_extension_number"],
            meta["b7_group"])==(RJSR.hex(),EXTENSION,B7_GROUP)
    # This is deliberately a MODEL of GRouJ/LRouJ relocation, NOT
    # execution of AMOS Runtime or Compiler. Their source both encode
    # patched op=JSR abs.l, operand=relocated group249 start.
    if mutate!="unpatched":
        relocated=b7
        if mutate=="reloc_zero":
            relocated=0
        elif mutate=="reloc_odd":
            relocated=b7+1
        elif mutate=="reloc_unmapped":
            relocated=0x00f00000
        elif mutate=="reloc_wronggroup":
            relocated=p5aa
        elif mutate=="reloc_wrap":
            relocated=0xfffff000
        opcode=0x4eb8 if mutate=="marker_opcode" else LINK_RELOCATED_OPCODE
        u.mem_write(witness,pack(">HI",opcode,relocated))

    state=aga+AGA_STATE_GROUP
    oldopen=state+OPEN_FROM_STATE
    getter=b7+B7_GETTER_GROUP_OFFSET
    cb=b7+B7_CALLBACK_GROUP_OFFSET
    source_completion=p5aa+P5AA_COMPLETION_GROUP_OFFSET
    assert oldopen==aga+len(DISPATCH_V2)+62656
    assert parts[B7_GROUP][B7_GETTER_GROUP_OFFSET:
                           B7_GETTER_GROUP_OFFSET+10]==GETTER_SIGNATURE
    assert parts[NEW_P5AA_GROUP][P5AA_COMPLETION_GROUP_OFFSET:
                                 P5AA_COMPLETION_GROUP_OFFSET+4]==bytes.fromhex("48e7fffe")
    u.mem_write(OWNER+STATE_A5,pack(">I",state))
    if mutate=="state_null":
        u.mem_write(OWNER+STATE_A5,pack(">I",0))
    elif mutate=="state_odd":
        u.mem_write(OWNER+STATE_A5,pack(">I",state+1))
    elif mutate=="state_wrong":
        u.mem_write(OWNER+STATE_A5,pack(">I",state+4))
    elif mutate=="state_unmapped":
        u.mem_write(OWNER+STATE_A5,pack(">I",0x00f00000))
    elif mutate=="state_wrap":
        u.mem_write(OWNER+STATE_A5,pack(">I",0xfffffff0))
    elif mutate=="b7_dispatcher":
        u.mem_write(b7,bytes.fromhex("4e714e71"))
    elif mutate=="getter_opcode":
        u.mem_write(getter,bytes.fromhex("4e714e71"))
    elif mutate=="getter_tail":
        u.mem_write(getter+8,bytes.fromhex("4e71"))
    elif mutate=="callback_marker":
        u.mem_write(cb-4,b"BAD!")
    elif mutate=="callback_prologue":
        u.mem_write(cb,bytes.fromhex("4e714e71"))
    elif mutate=="open_opcode":
        u.mem_write(oldopen,bytes.fromhex("4e714e71"))
    u.mem_write(PARAMS,pack(">3I",*ARGS))
    u.mem_write(SP,pack(">I",RETURN))
    for reg,value in PRESERVED.items():
        u.reg_write(reg,0 if reg==UC_M68K_REG_A5 and mutate=="owner_null" else value)
    u.reg_write(UC_M68K_REG_A0,0x13371337)  # no supplied foreign Open ptr
    u.reg_write(UC_M68K_REG_A1,0x14471447)  # no supplied foreign B7 ptr
    u.reg_write(UC_M68K_REG_A3,PARAMS)
    u.reg_write(UC_M68K_REG_D3,MODE)
    u.reg_write(UC_M68K_REG_D2,0xdeadbeef)
    u.reg_write(UC_M68K_REG_SR,0x2000)
    u.reg_write(UC_M68K_REG_A7,SP)

    events=[]
    def return_from(uc,*,d0=None,d3=None):
        sp=uc.reg_read(UC_M68K_REG_A7)
        target=unpack_from(">I",bytes(uc.mem_read(sp,4)))[0]
        if d0 is not None:
            uc.reg_write(UC_M68K_REG_D0,d0)
        if d3 is not None:
            uc.reg_write(UC_M68K_REG_D3,d3)
            uc.reg_write(UC_M68K_REG_D2,0)
        uc.reg_write(UC_M68K_REG_A7,sp+4)
        uc.reg_write(UC_M68K_REG_PC,target)

    def intercept(uc,address,_size,_user):
        if address==witness:
            raise AssertionError("G5-P5ah forbidden Rjsr marker executed")
        if address==TYPEOFMEM:
            pointer=uc.reg_read(UC_M68K_REG_A1)
            valid=int(OWNER<=pointer<OWNER+0x1000 or
                      any(lo<=pointer<hi for lo,hi in readable))
            events.append("TYPEOFMEM")
            return_from(uc,d0=valid)
        elif address==getter:
            events.append("B7_GETTER_EXEC")
        elif address==oldopen:
            assert uc.reg_read(UC_M68K_REG_D3)==MODE
            assert uc.reg_read(UC_M68K_REG_A3)==PARAMS
            events.append("ORIGINAL_OPEN")
            uc.reg_write(UC_M68K_REG_A3,PARAMS+12)
            return_from(uc,d3=open_result)
        elif address==source_completion:
            assert uc.reg_read(UC_M68K_REG_A0)==cb
            assert uc.reg_read(UC_M68K_REG_A3)==PARAMS+12
            events.append("P5AA_COMPLETION")
            return_from(uc,d3=complete_result)

    hook=u.hook_add(UC_HOOK_CODE,intercept)
    try:
        u.emu_start(p5aa+meta["wrapper_group_entry"],RETURN,count=3000)
    finally:
        u.hook_del(hook)
    assert u.reg_read(UC_M68K_REG_PC)==RETURN,(mutate,events)
    bad_before_getter=mutate in (
        "owner_null","state_null","state_odd","state_wrong",
        "state_unmapped","state_wrap","getter_opcode","getter_tail",
        "callback_marker","callback_prologue","open_opcode",
        "b7_dispatcher","unpatched","marker_opcode","reloc_zero",
        "reloc_odd","reloc_unmapped","reloc_wronggroup","reloc_wrap")
    want_getter=int(not bad_before_getter)
    want_open=want_getter*int(mutate!="open_opcode")
    want_complete=want_open*int(bool(open_result))
    assert events.count("B7_GETTER_EXEC")==want_getter,(mutate,events)
    assert events.count("ORIGINAL_OPEN")==want_open,(mutate,events)
    assert events.count("P5AA_COMPLETION")==want_complete,(mutate,events)
    if want_open:
        assert events.index("B7_GETTER_EXEC")<events.index("ORIGINAL_OPEN")
    if want_complete:
        assert events.index("ORIGINAL_OPEN")<events.index("P5AA_COMPLETION")
    success=int(bool(want_complete and complete_result))
    assert u.reg_read(UC_M68K_REG_D3)==success,(mutate,events)
    assert u.reg_read(UC_M68K_REG_D2)==0
    assert u.reg_read(UC_M68K_REG_A3)==PARAMS+12*want_open
    assert u.reg_read(UC_M68K_REG_A7)==SP+4
    for reg,value in PRESERVED.items():
        expect=0 if mutate=="owner_null" and reg==UC_M68K_REG_A5 else value
        assert u.reg_read(reg)==expect,(mutate,reg,hex(u.reg_read(reg)))
    return dict(result=success,opened=want_open,
                getter=want_getter,completed=want_complete,
                a3_delta=12*want_open,
                mem_checks=events.count("TYPEOFMEM"))


def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    old,previous=parent_stage(parent,report)
    assert sha256(old).hexdigest()==P5AF_SHA256
    assert len(unpack_ap20(old)[1])==P5AF_SECTIONS
    image,meta=stage(parent,report)
    assert image==stage(parent,report)[0]
    assert sha256(image).hexdigest()==meta["sha256"]
    assert meta["installable"] is False
    assert meta["legacy_64_blockers"]==10
    assert meta["signatures"]==119
    checks=10
    tk,ps,_=unpack_ap20(image)
    ot,op,_=unpack_ap20(old)
    assert tk==ot
    assert len(ps)==len(op)==316
    assert ps[AGA_GROUP]==op[AGA_GROUP] and ps[B7_GROUP]==op[B7_GROUP]
    assert ps[NEW_P5AA_GROUP].startswith(op[NEW_P5AA_GROUP])
    assert len(ps[NEW_P5AA_GROUP])-len(op[NEW_P5AA_GROUP])==meta["appended_native_bytes"]
    assert ps[PRIVATE_STUB][:2]==RBSR
    assert unpack_from(">HH",ps[PRIVATE_STUB],2)==(
        NEW_P5AA_GROUP,meta["wrapper_rbsr_offset"])
    assert meta["source_extension_number"]==13
    assert meta["marker_bytes"]=="fe11f70d00f9"
    assert meta["marker_expected_after_relocation"]=="4eb9 + relocated group249 address"
    assert meta["b7_group"]==249
    assert meta["init_source_git_blob"]=="b2de0fc624e1c2451e9ceb53f71218963d967b46"
    assert meta["state_ptr_a5"]==0x1c8
    assert ps[NEW_P5AA_GROUP][meta["marker_group_entry"]:] == RJSR
    assert ps[NEW_P5AA_GROUP][meta["marker_group_entry"]-2:
                              meta["marker_group_entry"]]==bytes.fromhex("4e75")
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
        ("complete_refuse",1,0,"",0,1),
        ("state_null",1,1,"state_null",0,0),
        ("state_odd",1,1,"state_odd",0,0),
        ("state_wrong",1,1,"state_wrong",0,0),
        ("state_unmapped",1,1,"state_unmapped",0,0),
        ("state_wrap",1,1,"state_wrap",0,0),
        ("getter_opcode",1,1,"getter_opcode",0,0),
        ("getter_tail",1,1,"getter_tail",0,0),
        ("callback_marker",1,1,"callback_marker",0,0),
        ("callback_prologue",1,1,"callback_prologue",0,0),
        ("open_opcode",1,1,"open_opcode",0,0),
        ("owner_null",1,1,"owner_null",0,0),
        ("b7_dispatcher",1,1,"b7_dispatcher",0,0),
        ("unpatched",1,1,"unpatched",0,0),
        ("marker_opcode",1,1,"marker_opcode",0,0),
        ("reloc_zero",1,1,"reloc_zero",0,0),
        ("reloc_odd",1,1,"reloc_odd",0,0),
        ("reloc_unmapped",1,1,"reloc_unmapped",0,0),
        ("reloc_wronggroup",1,1,"reloc_wronggroup",0,0),
        ("reloc_wrap",1,1,"reloc_wrap",0,0),
    )
    for contiguous in (True,False):
        for base in (0x100000,0x500000):
            for name,openret,compret,mutation,result,opened in scenarios:
                out=execute(ps,meta,contiguous=contiguous,base=base,
                            open_result=openret,complete_result=compret,
                            mutate=mutation)
                assert out["result"]==result,(contiguous,base,name,out)
                assert out["opened"]==opened,(contiguous,base,name,out)
                checks+=7
    assert dependency_audit()["blocker_count"]==10
    print("G5_P5AH_NONEXECUTED_RJSR_RELOCATION_WITNESS_MC68020_AP20_PASS",checks,dict(
        sha256=meta["sha256"],bytes=meta["bytes"],
        sections=meta["sections"],wrapper_added=meta["appended_native_bytes"],
        rjsr_marker=meta["marker_bytes"],
        extension=meta["source_extension_number"],b7_group=meta["b7_group"],
        cpu_scenarios=4*len(scenarios),contiguous_scenarios=2*len(scenarios),
        sparse_scenarios=2*len(scenarios),dispatch_models=2,
        original_open=(12,145,62656),public_rebinding=False,
        signatures=119,legacy_64_blockers=10,
        gates="Targeted MC68020 source relocation MODEL; Rjsr not executed; Open/P5aa/OS MOCKED; true B/C/D/DMA not executed",
        actual_compiler_gate=False,installable=False,
    ),flush=True)
    return checks


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",required=True,type=Path)
    p.add_argument("--reference-alpha14",required=True,type=Path)
    a=p.parse_args()
    check(a.vasm,a.reference_alpha14)
