#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P12: source-only v15 consumer compatibility gate, NEVER a Lib builder.

Read the precise authored source closure and identify remaining v14-linked
paths. Passing this AUDIT deliberately DOES NOT authorize an AP20 link,
publication, or cleanup of any Copper/CHIP DMA resource.
"""
from pathlib import Path
from hashlib import sha1
import json
import m19_s3a3_v15_root_source as v15
import m19_s3a3_slot0_source as v14
import m19_s3a3_registry_source as v13
from m19_s3a1_lifecycle_source import S2,S3

REPO=Path(__file__).resolve().parents[1]
NATIVE=REPO/"src/native/m19_s3"
SHA={
    "tools/m19_s3a3_v15_root_source.py":"2c18b219043e5bc67ef9bd7cb3fff6d74fe3d18d",
    "tools/m19_s3a3_v14_checkpoint.py":"e12d869ccf23a1741ded9bc4b79e5a11df5dbaa9",
    "tools/m19_s3a3_dispatch_source.py":"14a13ddae303600529671e5dc5e8c9917f017059",
    "tools/m19_s3a3_slot0_source.py":"a040f319a9f9dec0fb6b4366515f1c312eb427de",
    "src/native/m19_s2/M19_S2B_PERSIST_ROOT_MC68020.s":"7904e4f8c18a4ea91a96aea536e6b7d26004833e",
    "src/native/m19_s3/M19_S3A3_EXCLUSIVE_ROOT_MC68020.s":"c8c6b6ce12a876c71da27bcc63f6e2373090726f",
    "src/native/m19_s3/M19_S3A3_EXCLUSIVE_SLOT0_GUARD_MC68020.s":"25b3f2a6e64a55000374cc9afe6ec4c7360ab0bc",
    "src/native/m19_s3/M19_S3A3_FIRST_LOW_OS_BRIDGE_MC68020.s":"4a7c8d9264ab1951828ac7dde8ed5882324bcc71",
    "src/native/m19_s3/M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s":"17586aad81bbb61469372b53ff2b52c1556165e9",
    "src/native/m19_s3/M19_S3A3_FIRST_LOW_UCL_CANCEL_MC68020.s":"cffe141671baef6ae2ee16d6f959a6061d1eb490",
    "src/native/m19_s3/M19_S3A3_FIRST_LOW_LOF_WITNESS_MC68020.s":"aceef72bf673ecd052fc984bd72a213834f564db",
    "src/native/m19_s3/M19_S3A3_HANDOFF_P2_MC68020.s":"9f832fdec3d25b79dd1e5baf8c0f9981cdd88ed6",
}

def git_blob(data):
    return sha1(b"blob "+str(len(data)).encode()+b"\x00"+data).hexdigest()

def once(s,fragment):
    if s.count(fragment)!=1:
        raise AssertionError(("critical source fragment count",fragment,s.count(fragment)))

def inspect(sources):
    """Audit the exact source handoff. No mutation, no package export."""
    for path,sha in SHA.items():
        data=sources.get(path)
        if not isinstance(data,bytes) or git_blob(data)!=sha:
            raise AssertionError(("source provenance mismatch",path))
    decode=lambda path:sources[path].decode("ascii")
    cp=decode("tools/m19_s3a3_v14_checkpoint.py")
    disp=decode("tools/m19_s3a3_dispatch_source.py")
    owner=decode("src/native/m19_s3/M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s")
    cancel=decode("src/native/m19_s3/M19_S3A3_FIRST_LOW_UCL_CANCEL_MC68020.s")
    witness=decode("src/native/m19_s3/M19_S3A3_FIRST_LOW_LOF_WITNESS_MC68020.s")
    p2=decode("src/native/m19_s3/M19_S3A3_HANDOFF_P2_MC68020.s")
    p4=decode("src/native/m19_s3/M19_S3A3_FIRST_LOW_OS_BRIDGE_MC68020.s")
    assert (v15.TAG,v15.NAMED_BYTES,v15.ROOT_BYTES,v15.OWNER_PTR)==(
        0x000f0858,2136,2080,2076)
    assert (v14.TAG,v14.NAMED_BYTES,v14.ROOT_BYTES)==(
        0x000e0854,2132,2076)
    once(owner,"P5_SLOT     equ 2076")
    once(owner,"P5_TAG      equ $000f0858")
    once(cancel,'    include "M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s"')
    once(witness,'    include "M19_S3A3_FIRST_LOW_UCL_CANCEL_MC68020.s"')
    once(p4,'    include "M19_S3A3_HANDOFF_P2_MC68020.s"')
    once(p2,"P2_RETIRE:")
    assert p2.split("P2_RETIRE:",1)[1].split("P2_END:",1)[0].count("moveq #0,d0")==1
    # Provenance and exact field spans of ALL source-emitted v15 fragments.
    root=v15.transform(v13.ROOT,(S2/v13.ROOT).read_text(encoding="ascii"))
    reg=v15.transform(v13.REG,(S2/v13.REG).read_text(encoding="ascii"))
    tail=(NATIVE/v13.TAIL).read_text(encoding="ascii")
    check=v15.check_source((S3/v13.CHECK).read_text(encoding="ascii"),tail)
    tail=v15.tail_source(tail)
    guard=v15.guard_source((NATIVE/v14.GUARD).read_text(encoding="ascii"))
    plan=v15.plan_source((NATIVE/v14.PLAN).read_bytes())
    for name,s,token in (
        ("ROOT",root,"move.l #$000f0858,52(a3)"),
        ("REG",reg,"addi.l #2080,d0"),
        ("CHECK",check,"cmpi.l #$000f0858,52(a0)"),
        ("TAIL",tail,"S3X_OWNER_PTR equ 2076"),
        ("GUARD",guard,"moveq #(S3X_SLOT0_BYTES/4)+1,d1"),
        ("PLAN",plan,"cmpi.l #$000f0858,-4(a0)"),
    ):
        once(s,token)
    once(root,"move.w #506,d0 ; 507 longs: seven records, globals, receipts, slot0, P5 owner")
    once(root,"move.l #2136,d0")
    once(check,"move.l #2136,d1")
    once(tail,"S3X_TAIL_BYTES equ 424")
    once(tail,"S3X_ROOT_BYTES equ 2080")
    once(plan,"S3A_REC_END equ S3X_ROOT_BYTES")
    assert "P4_P2_MAGIC     equ $50324832" in p4
    # Crucial: historical observer still installs V14 transforms and its
    # public dispatch still uses that observer. NOT safe to link V15 owner.
    once(cp,"import m19_s3a3_slot0_source as v14")
    once(cp,"v14.check_source(")
    once(cp,"parent.registry=lambda name:v14.transform(")
    once(disp,"from m19_s3a3_v14_checkpoint import with_schema")
    assert "from m19_s3a3_v15_root_source import" not in disp
    assert "M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s" not in disp
    assert "M19_S3A3_FIRST_LOW_UCL_CANCEL_MC68020.s" not in disp
    return {
        "stage":"M19_S3a3_P12_V15_CONSUMER_PREFLIGHT",
        "source_emitted_v15_fragments_checked":6,
        "new_owner_root_offset":v15.OWNER_PTR,
        "named_bytes":v15.NAMED_BYTES,
        "source_provenance_matches":len(SHA),
        "private_owner_fragment_consistent":True,
        "v14_checkpoint_still_linked_in_historical_dispatch":True,
        "active_ap20_migration_completed":False,
        "p2_dma_retirement_authorized":False,
        "v15_safe_to_link_ap20":False,
        "v15_safe_to_release_dma_resources":False,
        "blocking_reasons":[
            "v14_checkpoint_with_schema_and_dispatch_not_migrated",
            "v15_root_not_wired_in_authoritative_AP20_builder",
            "P4_P5_P7_P8_not_integrated_with_public_AMOS_dispatch",
            "alpha17_Runtime_B_fail_minus206",
            "hardware_Copper_DMA_retirement_not_proven",
        ],
    }

def audit():
    return inspect({p:(REPO/p).read_bytes() for p in SHA})

if __name__=="__main__":
    report=audit()
    assert report["source_emitted_v15_fragments_checked"]==6
    assert not report["v15_safe_to_link_ap20"]
    assert not report["v15_safe_to_release_dma_resources"]
    print(json.dumps(report,indent=2,sort_keys=True))
    print("M19_P12_V15_CONSUMER_PREFLIGHT_PASS_BLOCKS_AP20")
