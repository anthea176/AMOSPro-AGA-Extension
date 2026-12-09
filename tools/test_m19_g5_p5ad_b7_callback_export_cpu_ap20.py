#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ad targeted MC68020/AP20 audit for private B7 P5I! exporter.

Execute the actual 68020 LEA(d16,PC), not only decode its displacement.
Compare independent placements, preserve AMOS A3/stack/all other registers,
and prove that old Open and six already-staged public routes stay intact.
The native exporter is PRIVATE. The true Open chain is still NOT linked.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from, pack

from audit_ap20 import inspect,parse,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5ab_six_public_routes_one_root_in_memory import stage as p5ab, ROUTES
from build_m19_g5_p5ad_b7_callback_export_in_memory import (
    stage, P5AB_SHA256, P5AB_SECTIONS, EXPORT_STUB, B7_GROUP, P5AA_GROUP,
)
from m19_g5_p5k_public_compat_128_emit import MARKER, PROLOGUE
from m19_g5_b7_128_dependency_audit import audit as dependency_audit
from test_m19_p0j_public_draw_gate_a import dispatch_models
from test_ap20_v2_island_dispatch import cpu
from unicorn.m68k_const import (
    UC_M68K_REG_PC,UC_M68K_REG_SR,UC_M68K_REG_A0,UC_M68K_REG_A1,
    UC_M68K_REG_A2,UC_M68K_REG_A3,UC_M68K_REG_A5,UC_M68K_REG_A7,
    UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
    UC_M68K_REG_D4,UC_M68K_REG_D5,
)


def run_export_at(native:bytes, getter:int, callback:int, base:int)->int:
    """Execute the actual exporter instruction sequence at its loaded address."""
    u=cpu()
    u.mem_write(base,native)
    end=0xA00100
    sp=0xA08000
    saved={
        UC_M68K_REG_D0:0x11112222,UC_M68K_REG_D1:0x33334444,
        UC_M68K_REG_D4:0x55556666,UC_M68K_REG_D5:0x77778888,
        UC_M68K_REG_A1:0x00290000,UC_M68K_REG_A2:0x00390000,
        UC_M68K_REG_A3:0x00490000,UC_M68K_REG_A5:0x00590000,
    }
    for k,v in saved.items():u.reg_write(k,v)
    u.reg_write(UC_M68K_REG_A0,0x12345678)
    u.reg_write(UC_M68K_REG_D2,0x87654321)
    u.reg_write(UC_M68K_REG_D3,0x0fedcba9)
    u.reg_write(UC_M68K_REG_SR,0x2000)
    u.reg_write(UC_M68K_REG_A7,sp)
    u.mem_write(sp,pack(">I",end))
    before=bytes(u.mem_read(base,len(native)))
    u.emu_start(base+getter,end,count=32)
    assert u.reg_read(UC_M68K_REG_PC)==end
    assert u.reg_read(UC_M68K_REG_A0)==base+callback
    assert u.reg_read(UC_M68K_REG_D2)==0
    assert u.reg_read(UC_M68K_REG_D3)==1
    assert u.reg_read(UC_M68K_REG_A7)==sp+4
    for k,v in saved.items():assert u.reg_read(k)==v,(k,hex(v))
    assert bytes(u.mem_read(base,len(native)))==before
    return 7+len(saved)


def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    old,oldmeta=p5ab(parent,report)
    assert sha256(old).hexdigest()==P5AB_SHA256
    assert len(unpack_ap20(old)[1])==P5AB_SECTIONS
    image,meta=stage(parent,report)
    assert image==stage(parent,report)[0]
    assert sha256(image).hexdigest()==meta["sha256"]
    assert meta["installable"] is False
    assert meta["legacy_64_blockers"] == 10
    assert meta["signatures"]==119
    checks=10

    ot,op,_=unpack_ap20(old)
    tk,parts,_=unpack_ap20(image)
    assert len(parts)==len(op)+1==315
    assert parts[B7_GROUP][:-10]==op[EXPORT_STUB]
    assert parts[P5AA_GROUP]==op[P5AA_GROUP-1]
    assert parts[145]==op[145]
    assert parts[EXPORT_STUB][:2]==RBSR
    assert unpack_from(">HH",parts[EXPORT_STUB],2)==(
        B7_GROUP,meta["export_rbsr_offset"])
    assert parts[EXPORT_STUB][6:]==bytes.fromhex("4e75")
    assert meta["export_rbsr_offset"]>32767
    assert meta["appended_native_bytes"]==10
    assert meta["b7_native_bytes"]<=65534
    assert len(DISPATCH_V2)==34
    callback=meta["export_callback_group_offset"]
    getter=meta["export_getter_group_offset"]
    assert callback==63346
    assert getter>callback
    assert getter-34==meta["export_rbsr_offset"]
    assert parts[B7_GROUP][callback-4:callback]==MARKER.to_bytes(4,"big")
    assert parts[B7_GROUP][callback:callback+4]==PROLOGUE.to_bytes(4,"big")
    assert parts[B7_GROUP][getter:getter+2]==bytes.fromhex("41fa")
    delta=unpack_from(">h",parts[B7_GROUP],getter+2)[0]
    assert getter+2+delta==callback==meta["export_callback_group_offset"]
    assert parts[B7_GROUP][getter+4:getter+10]==bytes.fromhex("760174004e75")
    assert sha256(parts[B7_GROUP]).hexdigest()==meta["b7_native_sha256"]
    checks+=19

    o=inspect(parse(old))
    n=inspect(parse(image))
    assert not o["issues"] and not n["issues"]
    assert [(r["name"],r["signature"]) for r in o["tokens"]]==[
        (r["name"],r["signature"]) for r in n["tokens"]]
    for a,b in zip(o["tokens"],n["tokens"]):
        for role in ("instruction","function"):
            assert b[role]==a[role]+int(a[role]>=EXPORT_STUB)
            checks+=1
    assert len([r for r in walk_tokens(tk) if r["signature"]])==119
    assert len([r for r in walk_tokens(ot) if r["signature"]])==119
    original_open=[x for x in walk_tokens(tk) if x["name"]=="aga screen open"]
    assert len(original_open)==1
    assert original_open[0]["function"]==12
    assert original_open[0]["signature"]=="00,0,0,0"
    assert unpack_from(">HH",parts[12],2)==(145,62656)
    checks+=8
    for name,*_ in ROUTES:
        row=next(x for x in walk_tokens(tk) if x["name"]==name)
        route=oldmeta["routes"][name]
        new_index=route["new"]+1
        assert row[route["role"]]==new_index
        assert unpack_from(">H",parts[new_index],2)[0]==P5AA_GROUP
        checks+=2

    assert len(pc16_displacements(parts))==len(pc16_displacements(op))+1
    assert meta["signed_pc16_max"]<32766
    assert pc16_displacements(parts)[EXPORT_STUB]==6
    checks+=3
    # The private AP20 stub must reach the P5i-export function in both
    # interpreter and a separated Compiler-like relocation model.
    assert dispatch_models(parts,B7_GROUP,meta["export_rbsr_offset"],
                           EXPORT_STUB)==2
    checks+=2
    # Unlike dispatch_models, execute the ACTUAL 68020 getter and verify
    # the runtime pointer. B7's native group is deliberately placed in
    # two different physical addresses with no absolute relocation.
    for base in (0x300000,0x500000):
        checks+=run_export_at(parts[B7_GROUP],getter,callback,base)

    assert dependency_audit()["blocker_count"]==10
    print("G5_P5AD_B7_RELOCATABLE_PRIVATE_EXPORT_MC68020_AP20_PASS",checks,dict(
        sha256=meta["sha256"],bytes=meta["bytes"],sections=meta["sections"],
        b7_group=B7_GROUP, b7_callback=callback, getter=getter,
        getter_offset=meta["export_rbsr_offset"],
        p5aa_group=P5AA_GROUP, native_bytes=meta["b7_native_bytes"],
        signed_pc16_max=meta["signed_pc16_max"],
        dispatch_models=2,actual_cpu_getter_placements=2,
        old_open=(12,145,62656), public_signature_count=119,
        public_routes_one_owner=6, legacy_blockers=10,
        gates="TARGETED AP20/MC68020 only; no true Runtime/Compiler/DMA",
        installable=False,
    ),flush=True)
    return checks


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",required=True,type=Path)
    p.add_argument("--reference-alpha14",required=True,type=Path)
    args=p.parse_args()
    check(args.vasm,args.reference_alpha14)
