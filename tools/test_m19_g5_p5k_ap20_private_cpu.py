#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5k: execute actual SOURCE-LINKED AP20 groups Bob248 + private263.

The real P4b parent is source built once; Python does NOT write a Lib.
The new AP20 private Bob/Off/Draw stubs are checked as Runtime and
Compiler V2 CPU models. The source-built native code bytes of groups
248/263 execute for 128 Bob metadata and pixel-exact Safe Blitter.
AmigaOS/AMOS/graphics and hardware Blitter remain MODELED (no B/C/D).
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from test_m5_generic import DR,AR,AMOS,STACK,STOP
from compiler_relocation import unpack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import inspect,parse,walk_tokens
from amos_link_test_support import relocate
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5k_ap20_128_private_in_memory import (
    link,NEW_GROUP,PRIVATE_KEYS,NEW_FIRST,BOBS_GROUP,AGA_GROUP,
)
from m19_g5_p5k_public_compat_128_emit import emit as emit_p5k
from test_m19_g5_p5k_public_compat_128_cpu import ready
from test_m19_p0j_public_draw_gate_a import dispatch_models
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_p0d_safe_bank_blit_native import oracle,SIZE


def linked_bank_select(m,bank):
    # The actual P4b Bob group contains a 7038-byte historical prefix
    # before the source-emitted P0a selector. The older standalone fixture
    # invokes at group byte zero; that would execute the WRONG entry after
    # AP20 group loading, despite a plausible numeric 1 return. Use the
    # exact P4b source receipt label within the linked V2 group.
    # m19_p0a_get_bob_emit.emit_get_bob() prefixes ALL P0a
    # bank-select symbols with "bank_" (including bank_bank_select).
    assert "bank_bank_select" in m.labels and m.labels["bank_bank_select"]>0
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x1200+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x40000+i*256)
    m.uc.reg_write(AR[5],AMOS)
    m.uc.reg_write(AR[3],0x58000)
    m.uc.reg_write(DR[3],bank&0xffffffff)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.entry+m.labels["bank_bank_select"],STOP,count=350000)
    except Exception as error:
        raise AssertionError(("P5k actual AP20 bank selection failed",
            bank,hex(m.uc.reg_read(UC_M68K_REG_PC)),str(error))) from error
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for r,value in before.items():
        if r not in (DR[2],DR[3]):
            assert m.uc.reg_read(r)==value,("linked P0a bank ABI",r)
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)


def attach(m,ps,meta,parent):
    src=parent["bob_geometry_source"]["symbols"]
    group_bob=ps[BOBS_GROUP][len(DISPATCH_V2):]
    group_128=ps[NEW_GROUP][len(DISPATCH_V2):]
    raw,labels,_=emit_p5k(meta["selected_bank_delta"],meta["b5_guard_delta"])
    assert group_128==raw
    # Change groups BEFORE boot, or the stateful owner/stamp table created
    # by boot would be erased on code reload. Both code units are copied
    # from the real AP20 HUNK output, not rebuilt in the CPU fixture.
    m.uc.mem_write(m.frame_base,relocate(group_128,m.frame_base,{},m.uc))
    m.frame_labels=labels
    m.uc.mem_write(m.entry,relocate(group_bob,m.entry,{},m.uc))
    # Unicorn 2.1.4 FAQ: host mem_write DOES NOT invalidate cached
    # translated CPU blocks. This fixture had already EXECUTED the old
    # standalone P0a Bank Select at the same memory base, so TB cache
    # instructions could cross new instruction boundaries in group248.
    # Invalidate BOTH modified code regions before restarting emulation.
    # This is a MODEL-ONLY reload fix, not a native Lib/runtime patch.
    m.uc.ctl_remove_cache(m.entry,m.entry+len(group_bob))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(group_128))
    for name,offset in src.items():
        m.labels[name]=offset-len(DISPATCH_V2)
    m.bridge_ptr=m.entry+meta["registered_b7_callback_offset"]-len(DISPATCH_V2)
    assert m.get(m.bridge_ptr-4)==0x50354921
    m.uc.hook_del(m.callback_hook)
    m.callback_hook=m.uc.hook_add(UC_HOOK_CODE,m._bridge_hook,
        begin=m.bridge_ptr,end=m.bridge_ptr)
    # The source-pinned P0a bank selector lives after the AP20 Bob248
    # historical prefix, NOT at the start of this group. Wire our fixture
    # to the true source label; NEVER patch the AP20 native code bytes.
    m.run_select=lambda bank: linked_bank_select(m,bank)
    visited=[]
    trace_hooks=[]
    instructions=[]
    select_pc=m.entry+m.labels["bank_bank_select"]
    def trace_cpu(uc,address,size,user):
        if len(instructions)<80:
            instructions.append((
                hex(address-select_pc),
                bytes(m.uc.mem_read(address,size)).hex(),
                hex(m.d(0)),hex(m.d(3)),
                hex(m.uc.reg_read(UC_M68K_REG_SR)),hex(m.a(0))))
    trace_hooks.append(m.uc.hook_add(UC_HOOK_CODE,trace_cpu,
                                    begin=select_pc,end=select_pc+250))
    for key in ("bank_bank_select","bank_existing","bank_flags_ok",
                "bank_commit","bank_done"):
        if key in m.labels:
            def capture(uc,address,size,user,key=key):
                visited.append((key,m.d(0),m.d(3),m.a(0),m.a(5)))
            addr=m.entry+m.labels[key]
            trace_hooks.append(m.uc.hook_add(UC_HOOK_CODE,capture,
                                             begin=addr,end=addr))
    calls_before=len(m.calls)
    try:
        selected=m.run_select(10)
    finally:
        for h in trace_hooks:m.uc.hook_del(h)
    assert selected==1,("P5k linked P0a bank selection returned 0",
        m.selected_triple(),m.calls[calls_before:][-30:],visited,
        m.find(10),m.bank_payload(10)[:32].hex(),
        "CPU trace",instructions,
        "Exec AttnFlags",bytes(m.uc.mem_read(0x20000+0x128,2)).hex(),
        "P0a source prologue",bytes(m.uc.mem_read(select_pc,16)).hex())
    assert int.from_bytes(m.selected_triple()[:4],"big")==10,(
        "AP20 P0a actual selection not stored",m.selected_triple())
    assert m.get(m.entry+m.labels["frame_guard_state"])==0
    assert m.status()==0
    return m


def exercise(ps,meta,parent):
    checks=0
    for layout in ("interpreted","compiled"):
        m=attach(ready(layout),ps,meta,parent)
        assert m.public_compat("p5k_boot_entry")==1,(layout,"boot")
        assert m.island_live and m.island_allocs==1
        items=((1,10,5,7),(64,11,9,11),(65,10,17,13),
               (127,11,26,19),(128,10,-3,29))
        before=m.read_back()
        expected=before
        front=tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)
        for ident,bank,x,y in items:
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                                   ident=ident,image=1,x=x,y=y)==1, (layout,ident)
            expected=oracle(expected,parse_payload(m.bank_payload(bank)).image(1),
                            x,y)
        assert m.public_compat("p5k_bob_draw_entry",count=60000000)==1
        assert m.read_back()==expected
        assert m.status()==2 and m.b7_paints==5 and m.swap_count==0
        assert tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)==front
        assert m.public_compat("p5k_bob_off_entry",ident=128)==0
        assert m.invoke_guard("swap")==1 and m.status()==0
        assert m.public_compat("p5k_bob_off_entry",ident=128)==1
        assert m.private("identity_check_entry",ident=128,bank=10)==0
        checks+=10

        items128=tuple((ident,10 if ident%2 else 11,
                        (ident*7)%82-8,(ident*11)%58-6)
                       for ident in range(1,129))
        m=attach(ready(layout),ps,meta,parent)
        assert m.public_compat("p5k_boot_entry")==1
        expected=m.read_back()
        bank_images={bank:parse_payload(m.bank_payload(bank)).image(1)
                     for bank in (10,11)}
        for ident,bank,x,y in items128:
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                                   ident=ident,image=1,x=x,y=y)==1,(layout,ident)
            expected=oracle(expected,bank_images[bank],x,y)
        assert m.public_compat("p5k_bob_draw_entry",count=90000000)==1
        assert len(m.guard_visits)==130 and m.b7_paints==128
        assert m.read_back()==expected and m.status()==2
        assert m.chip_allocs==2 and len(m.chip_live)==2
        assert m.swap_count==0
        checks+=7

        # Exact G5 P4b selected-bank state is checked against Bnk.GetAdr;
        # corruption refuses any single-object update before stamp edits.
        m=attach(ready(layout),ps,meta,parent)
        assert m.public_compat("p5k_boot_entry")==1
        selected=m.entry+m.labels["bank_active_state"]
        bank_ptr=m.get(selected+4)
        backup=m.records(),m.stamps()
        m.put(selected+4,bank_ptr+4)
        assert m.public_compat("p5k_bob_set_entry",ident=128)==0
        assert (m.records(),m.stamps())==backup
        m.put(selected+4,bank_ptr)
        assert m.public_compat("p5k_bob_set_entry",ident=128)==1
        checks+=4

    print("G5_P5K_ACTUAL_P4B_AP20_BOB248_PUBLIC_SHAPED_GROUP263_MC68020_CPU_PASS",
          checks,{"two_placements":True,"128_active":True,
                  "same_p5d_table_and_stamp":True,"pixel_exact":True,
                  "public_token":"NOT REBOUND","OS_BLITTER":"MODELED"},flush=True)
    return checks


def check(vasm,ref):
    parent,parent_meta=build_p4b(vasm,ref,return_image=True)
    raw,meta=link(parent,parent_meta)
    assert raw==link(parent,parent_meta)[0] # deterministic RAM link
    assert sha256(raw).hexdigest()==meta["sha256"]
    tok,ps,title=unpack_ap20(raw)
    assert len(ps)==NEW_GROUP+1 and len(ps[AGA_GROUP])==64042
    assert len(ps[BOBS_GROUP])==63986 and ps[NEW_GROUP].startswith(DISPATCH_V2)
    assert len(ps[NEW_GROUP])<MAX_UNIT_BYTES
    audit=inspect(parse(raw))
    assert not audit["issues"] and len([t for t in walk_tokens(tok) if t["signature"]])==119
    assert all(t["function"]<257 and t["instruction"]<257
               for t in walk_tokens(tok))
    pc16=pc16_displacements(ps)
    assert max(map(abs,pc16.values()))<32766
    for i,(name,_) in enumerate(PRIVATE_KEYS):
        stub=ps[NEW_FIRST+i]
        assert stub.startswith(RBSR)
        assert unpack_from(">HH",stub,2)==(
            NEW_GROUP,meta["private_offsets"][name])
    checks=9
    for i,(_,_) in enumerate(PRIVATE_KEYS):
        checks+=dispatch_models(ps,NEW_GROUP,
                    meta["private_offsets"][PRIVATE_KEYS[i][0]],NEW_FIRST+i)
    checks+=exercise(ps,meta,parent_meta)
    print("G5_P5K_AP20_128_PUBLIC_SHAPED_PRIVATE_LINK_MC68020_PASS",checks,dict(
        sha256=meta["sha256"],bytes=meta["bytes"],
        sections=meta["ap20_sections"],private_group=NEW_GROUP,
        private_128_bytes=meta["private_native_bytes"],
        PC16=meta["pc16_max"],source_bob248=meta["bob_bytes"],
        public="UNCHANGED 64; B8/P1e/P2d/Close STILL NOT LINKED",
        system="Gate A TARGETED; B/C/D NOT RUN"),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    a=p.parse_args()
    check(a.vasm,a.reference_alpha14)
