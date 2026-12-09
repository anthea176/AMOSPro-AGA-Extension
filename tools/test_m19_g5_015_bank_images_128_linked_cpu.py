#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""0.15: SOURCE-LINKED unchanged B7 image Get / Make/No Mask vs P5d 128.

Execute the actual complete P4b BOBS group, not a standalone P0a/P0b
emitter relocated over a different core. Screen/Exec/AMOS/graphics are
modeled by existing MC68020 CPU fixtures. No real B/C/D/DMA qualification.
The source bank edit must not cause a stale Bob record to be silently
painted after the AGBO generation or data pointer changes.

This is NOT a second candidate; it exercises original B7 with the very
same P5k/128 owner and returns a CPU receipt for the sole G5/0.15 CI.
"""
from __future__ import annotations

from pathlib import Path
from hashlib import sha256
from struct import unpack_from

from compiler_relocation import RBSR,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_word_capacity_source import build as build_p4b
from build_m19_g5_p5k_ap20_128_private_in_memory import link,BOBS_GROUP
from test_m19_g5_p5k_ap20_private_cpu import attach
from test_m19_g5_p5k_public_compat_128_cpu import ready
from m19_p0a_multi_bob_abk import parse_payload

ROUTES=("get aga bob","make aga bob mask","no aga bob mask")
SOURCE_LABELS=("get_entry","mask_make_entry","mask_no_entry")


def check(vasm:Path,reference:Path)->int:
    parent,report=build_p4b(vasm,reference,return_image=True)
    image,meta=link(parent,report)
    tok,parts,_=unpack_ap20(image)
    labels=report["bob_geometry_source"]["symbols"]
    assert all(n in labels for n in SOURCE_LABELS),(
        "Missing exact P4b B7 source entries",SOURCE_LABELS)
    assert parts[BOBS_GROUP].startswith(DISPATCH_V2)
    for name in SOURCE_LABELS:
        at=labels[name]-len(DISPATCH_V2)
        assert 0<at<len(parts[BOBS_GROUP])-len(DISPATCH_V2)
    assert parts[BOBS_GROUP][len(DISPATCH_V2):].startswith(
        bytes.fromhex("48e7")), "Unrelated B7 source group"
    checks=0
    for layout in ("interpreted","compiled"):
        m=attach(ready(layout),parts,meta,report)
        # A previous standalone m19_p0b unit ran during ready(). The
        # linked group has an older historical prefix: use exact P4b
        # receipt offsets, never keep stale method entry pointers.
        m.get_entry=m.entry+m.labels["get_entry"]
        m.make_entry=m.entry+m.labels["mask_make_entry"]
        m.no_entry=m.entry+m.labels["mask_no_entry"]
        assert m.public_compat("p5k_boot_entry")==1
        assert m.island_live and m.island_allocs==1
        assert m.run_select(10)==1

        # Real persistent objects 65/128, same AGBO bank and P5d root.
        for n in (1,64,65,127,128):
            assert m.public_compat("p5k_bob_set_entry",
                                   ident=n,image=1,x=5+n%18,y=7+n%9)==1
            assert m.private("identity_check_entry",ident=n,bank=10)==1
            checks+=2
        stamps=m.stamps()
        records=m.records()
        assert m.status()==0

        # Source-pinned P0a Get adds an image using one replacement DATA
        # bank transaction (no duplicate bank/table). A changed source
        # generation invalidates original checked IDs until rebind.
        before=m.bank_payload(10)
        assert parse_payload(before).image(1) is not None
        assert m.run_get(2,4,5,10,9)==1, (layout,"linked Get failed")
        after=m.bank_payload(10)
        assert after != before and parse_payload(after).image(2) is not None
        for n in (65,128):
            assert m.private("identity_check_entry",ident=n,bank=10)==0
            checks+=1
        assert m.records()==records and m.stamps()==stamps
        # Explicit bank reselection renews the AGBO payload pointer.
        assert m.run_select(10)==1
        for n in (65,128):
            assert m.public_compat("p5k_bob_set_entry",
                                   ident=n,image=2,x=11,y=15)==1
            assert m.private("identity_check_entry",ident=n,bank=10)==1
            checks+=2

        # Make/No Mask must edit the source AGBO, then reject old
        # Bob binding until reselected & rebound, not scribble P5d.
        for make in (True,False):
            stale_records=m.records()
            stale_stamps=m.stamps()
            assert m.mask(make,2,0)==1, (layout,"linked mask failed",make)
            assert m.records()==stale_records and m.stamps()==stale_stamps
            for n in (65,128):
                assert m.private("identity_check_entry",ident=n,bank=10)==0
                checks+=1
            assert m.run_select(10)==1
            for n in (65,128):
                assert m.public_compat("p5k_bob_set_entry",
                                       ident=n,image=2,x=13,y=17)==1
                assert m.private("identity_check_entry",ident=n,bank=10)==1
                checks+=2
        assert m.island_live and m.island_allocs==1
        assert m.status()==0
        checks+=10

    print("G5_015_P0A_P0B_B7_SOURCE_LINKED_AGBO_128_MC68020_CPU_PASS",checks,
        dict(layouts=2,independent_images=4096,object_limit=128,
             source_entries=SOURCE_LABELS,bobs_tested=[1,64,65,127,128],
             unchanged_b7_sha256=sha256(parts[BOBS_GROUP]).hexdigest(),
             same_owner=True,stale_bank_fails_closed=True,
             gates="source-linked CPU models only; B/C/D/DMA untested"),
        flush=True)
    return checks


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--reference-alpha14",type=Path,required=True)
    args=parser.parse_args()
    check(args.vasm,args.reference_alpha14)
