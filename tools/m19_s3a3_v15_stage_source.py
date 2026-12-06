#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P13: stage coherent v15 ROOT, REG, CHECK and LIFE source in memory.

Use the SAME real v14 emitted source closure that the historical
checkpoint uses, then replace only schema-dependent source fragments
through verified P6 v15 transforms. No native Lib, AP20 or export.
"""
from pathlib import Path
from hashlib import sha256
import json
import m19_s3a3_v15_root_source as v15
import m19_s3a3_slot0_source as v14
import m19_s3a3_registry_source as v13
import m19_s3a3_backend_source as backend
from m19_s3a1_lifecycle_source import S2,S3

REPO=Path(__file__).resolve().parents[1]
NATIVE=REPO/"src/native/m19_s3"
MAGIC_V15="$000f0858"

def generate():
    """Return original v14 and staged v15 source in memory, no filesystem writes."""
    tail=(NATIVE/v13.TAIL).read_text(encoding="ascii")
    guard=(NATIVE/v14.GUARD).read_text(encoding="ascii")
    plan=(NATIVE/v14.PLAN).read_bytes()
    base_root=(S2/v13.ROOT).read_text(encoding="ascii")
    base_reg=(S2/v13.REG).read_text(encoding="ascii")
    base_check=(S3/v13.CHECK).read_text(encoding="ascii")
    base_life=backend.life_source(NATIVE)
    old={
       "ROOT":v14.transform(v13.ROOT,base_root),
       "REG":v14.transform(v13.REG,base_reg),
       "CHECK":v14.check_source(base_check,tail),
       "LIFE":v14.life_source(NATIVE),
    }
    old_tail=v14.tail_source(base_life)
    old_plan=v14.plan_source(plan)
    expected=old_tail+"\n"+guard+"\ns3x_plan_start:\n"+old_plan
    assert old["LIFE"]==expected,"historical v14 LIFE emitter changed"
    new={
       "ROOT":v15.transform(v13.ROOT,base_root),
       "REG":v15.transform(v13.REG,base_reg),
       "CHECK":v15.check_source(base_check,tail),
       "LIFE":(v15.tail_source(base_life)+"\n"+
              v15.guard_source(guard)+"\ns3x_plan_start:\n"+
              v15.plan_source(plan)),
    }
    assert len(new)==len(old)==4
    return old,new

def validate(old,new):
    assert set(old)==set(new)=={"ROOT","REG","CHECK","LIFE"}
    assert (v15.NAMED_BYTES,v15.ROOT_BYTES,v15.OWNER_PTR,v15.TAG)==(
        2136,2080,2076,0x000f0858)
    checks={
        "ROOT":("move.l #2136,d0","move.l #$000f0858,52(a3)",
                "move.w #506,d0 ; 507 longs: seven records, globals, receipts, slot0, P5 owner"),
        "REG":("addi.l #2080,d0",),
        "CHECK":("cmpi.l #$000f0858,52(a0)","move.l #2136,d1",
                 "S3X_OWNER_PTR equ 2076"),
        "LIFE":("S3X_OWNER_PTR equ 2076",
                "S3X_TAIL_BYTES equ 424",
                "moveq #(S3X_SLOT0_BYTES/4)+1,d1",
                "cmpi.l #$000f0858,-4(a0)"),
    }
    for k,fragments in checks.items():
        assert new[k]!=old[k],("not migrated",k)
        for fragment in fragments:
            assert new[k].count(fragment)==1,(k,fragment,new[k].count(fragment))
    # No instructions in the historical native inputs are modified:
    # these strings exist only in the transient source package.
    return dict(
        stage="M19_S3A3_P13_V15_IN_MEMORY_SOURCE_STAGE",
        source_fragments=list(new),
        source_sha256={k:sha256(new[k].encode("ascii")).hexdigest() for k in sorted(new)},
        native_source_provenance="v13/v14 authored emitters + verified v15 transformations",
        in_memory=True,ap20_link_executed=False,installable=False,
        abi_link_verified=False,hardware_dma_retirement_proven=False,
        safe_to_link_public_ap20=False,safe_to_free_any_stream=False,
    )

def stage():
    old,new=generate()
    return validate(old,new)

if __name__=="__main__":
    print(json.dumps(stage(),sort_keys=True,indent=2))
    print("M19_P13_V15_IN_MEMORY_SOURCE_STAGE_PASS_NOT_AP20")
