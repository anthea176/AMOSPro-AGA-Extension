#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5j-b: execute bytes from actual RAM AP20 group 248 and P5i group 258.

This goes beyond static AP20 relocation: run the group248 B7 callback's
MC68020 long PC-relative 13 helpers on Unicorn, connected to the group258
128-object external table and P5h preflight. Compare back bitplanes to
pixel oracle. All OS/AMOS/graphics and actual Blitter are still MOCKED.
No new public token, no actual Runtime/Compiler, no physical DMA.
"""
from __future__ import annotations

from unicorn import UC_HOOK_CODE
from amos_link_test_support import relocate
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import unpack_ap20
from m19_p0a_multi_bob_abk import parse_payload
from m19_g5_frame_paint_128_emit import emit as emit_p5i
from test_m19_g5_frame_paint_128_cpu import prepare as prepare_private
from test_m19_p0d_safe_bank_blit_native import oracle,SIZE
from test_m19_p0j_swap_barrier_gate_a import DB


def check(image:bytes,parent_meta:dict,link_meta:dict)->int:
    _token,parts,_title=unpack_ap20(image)
    assert len(parts)==259 and len(parts[248])==link_meta["bob_native_bytes"]
    assert parts[258][len(DISPATCH_V2):] and parts[258].startswith(DISPATCH_V2)
    src=parent_meta["bob_geometry_source"]["symbols"]
    group_bob=parts[248][len(DISPATCH_V2):]
    group_128=parts[258][len(DISPATCH_V2):]
    assert len(group_128)==8216
    # The fixture already installed this EXACT source-pinned AP20 P5i
    # code before object_open/binds. Reloading it afterwards would zero
    # object_root, lifecycle owner, and all 128 identity stamps, making
    # the test reject an otherwise valid frame for a test-only reason.
    assert group_128==emit_p5i()[0]
    checks=0
    for layout in ("interpreted","compiled"):
        # First use the existing independent, source-executed P5i fixture
        # to provision genuine AMOS/Exec mock banks and 128 private records.
        items=((1,10,5,7),(64,11,9,11),(65,10,17,13),
               (127,11,26,19),(128,10,-3,29))
        m=prepare_private(layout,items)
        assert not m.chip_live and not m.metadata
        front=tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)
        expected=m.read_back()
        for ident,bank,x,y in items:
            image1=parse_payload(m.bank_payload(bank)).image(1)
            expected=oracle(expected,image1,x,y)
        # Reinstall exact AP20 group data, byte-for-byte, *after* mock bank
        # capture created the source AGBO banks. No newly made source
        # stand-in is used for either drawn routine.
        m.uc.mem_write(m.entry,relocate(group_bob,m.entry,{},m.uc))
        for name,offset in src.items():
            m.labels[name]=offset-len(DISPATCH_V2)
        m.bridge_ptr=(m.entry+link_meta["b7_callback_local_offset"])
        assert m.get(m.bridge_ptr-4)==0x50354921
        assert bytes(m.uc.mem_read(m.bridge_ptr,4))==bytes.fromhex("48e7efee")
        m.uc.hook_del(m.callback_hook)
        m.callback_hook=m.uc.hook_add(UC_HOOK_CODE,m._bridge_hook,
            begin=m.bridge_ptr,end=m.bridge_ptr)
        assert m.status()==0
        assert not m.guard_visits
        result,visits=m.draw128(count=60000000)
        assert result==1,(
            "actual AP20 B7/P5i CPU result",layout,
            result,visits[-15:],m.calls[-12:],m.paint_blits[-12:],
            m.status())
        assert visits==[0,1,1,1,1,1,2],(layout,visits)
        assert m.read_back()==expected,(layout,"linked AP20 pixel mismatch")
        assert m.status()==2
        assert tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)==front
        assert m.swap_count==0 and m.native_swap_visits==0
        assert len(m.chip_live)==2 and m.chip_allocs==2
        assert sum(t[0] in ("BltMask","BltOpaque")
                   for t in m.paint_blits)==len(items)
        # Call actual G5 BOB group's guarded_swap_entry rather than the
        # original 22k P0j standalone one; clear B5 READY transaction.
        assert m.invoke_guard("swap")==1,(layout,"linked G5 guarded Swap")
        assert m.status()==0 and m.swap_count==1
        checks+=10

        # A fresh model with 128 ACTIVE slots, not just five high IDs.
        items128=tuple(
            (ident,10 if ident%2 else 11,
             (ident*7)%82-8,(ident*11)%58-6)
            for ident in range(1,129))
        m=prepare_private(layout,items128)
        expected=m.read_back()
        banks={b:parse_payload(m.bank_payload(b)).image(1) for b in (10,11)}
        for ident,bank,x,y in items128:
            expected=oracle(expected,banks[bank],x,y)
        m.uc.mem_write(m.entry,relocate(group_bob,m.entry,{},m.uc))
        for name,offset in src.items():
            m.labels[name]=offset-len(DISPATCH_V2)
        m.bridge_ptr=m.entry+link_meta["b7_callback_local_offset"]
        m.uc.hook_del(m.callback_hook)
        m.callback_hook=m.uc.hook_add(UC_HOOK_CODE,m._bridge_hook,
            begin=m.bridge_ptr,end=m.bridge_ptr)
        result,visits=m.draw128(count=90000000)
        assert result==1,(layout,"128-active AP20 groups",result,visits[-7:],
                         m.calls[-12:])
        assert len(visits)==130 and visits.count(1)==128
        assert m.read_back()==expected
        assert m.status()==2 and m.swap_count==0
        assert m.chip_allocs==2 and len(m.chip_live)==2
        checks+=5

    print("G5_P5J_ACTUAL_P4B_AP20_GROUP248_GROUP258_B7_128_MC68020_CPU_PASS",
          checks,{"placements":2,"original_b7_source":"P4b group248 native bytes",
                  "p5i":"P5j group258 original 128 private native bytes",
                  "128_active":True,"pixel_exact":True,
                  "OS":"MODELED","AMOS_REAL_BC":"NOT TESTED",
                  "public_128":"NOT LINKED"},flush=True)
    return checks
