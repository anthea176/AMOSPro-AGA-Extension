#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P4a: raise only BOB1 Batch descriptor count, in authenticated P3 RAM candidate.

No bank/image format, slot table, public ABI or compiled unit sizes change.
The complete legacy and new Batch emitters are regenerated from pinned source;
the already-qualified P2/P3 private AGAPIC backend is kept byte-exact.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from struct import unpack_from

from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_cblock_geometry_source import build as build_p3

ROOT=Path(__file__).resolve().parents[1]
PARENT_SHA="ce66eac9a0e3be62b678260a59408aa178663668a6b967d5ba0a65d454c3399e"
PARENT_BYTES=194956
SOURCE_BLOB="548b1c94bfba7ef6bfc5834aa4ae3c759b664b90"
OLD_COUNT=256
NEW_COUNT=512

def source_pair():
    raw=(ROOT/"tools/m19_bob_batch_emit.py").read_bytes()
    blob=b"blob "+str(len(raw)).encode()+b"\0"+raw
    assert sha1(blob).hexdigest()==SOURCE_BLOB,"Batch source was changed"
    text=raw.decode("utf-8")
    marker="MAX_BOBS = 256"
    assert text.count(marker)==1
    def emit(source):
        ns={"__name__":"_g5_batch_capacity","__file__":str(ROOT/"tools/m19_bob_batch_emit.py")}
        exec(compile(source,ns["__file__"],"exec"),ns)
        return ns["emit_bob_batch"]()
    old,old_labels=emit(text)
    new,new_labels=emit(text.replace(marker,"MAX_BOBS = 512"))
    assert old_labels==new_labels and len(old)==len(new)
    prefix=old_labels["backend_image"]
    assert prefix==new_labels["backend_image"]
    assert old[prefix:]==new[prefix:],"Image/FICON backends must stay equal"
    diff=[i for i,(a,b) in enumerate(zip(old,new)) if a!=b]
    assert len(diff)==1 or len(diff)==2,(diff[:10],len(diff))
    # 68020 CMPI.L #256,D0 -> #512,D0, in the public count check.
    old_opcode=bytes.fromhex("0c8000000100")
    new_opcode=bytes.fromhex("0c8000000200")
    at=old.find(old_opcode)
    assert at>=0 and old[:prefix].count(old_opcode)==1
    assert new==old[:at]+new_opcode+old[at+len(old_opcode):]
    assert diff==[at+4],diff
    return old,new,old_labels,at

def link(parent,report):
    assert len(parent)==PARENT_BYTES and sha256(parent).hexdigest()==PARENT_SHA
    assert report["sha256"]==PARENT_SHA
    tokens,groups,title=unpack_ap20(parent)
    assert len(groups)==257
    rows={r["name"]:r for r in walk_tokens(tokens) if r["signature"]}
    row=rows["aga bob batch"]
    assert row["function"]==206 and row["instruction"]==1 and row["signature"]=="00,0"
    stub=groups[206]
    assert stub[:2]==RBSR and stub[6:8]==bytes.fromhex("4e75")
    group,offset=unpack_from(">HH",stub,2)
    assert (group,offset)==(248,0)
    old,new,labels,patch=source_pair()
    start=offset+len(DISPATCH_V2)
    assert groups[group][start:start+labels["backend_image"]]==old[:labels["backend_image"]]
    assert groups[group][start+patch:start+patch+6]==old[patch:patch+6]
    updated=[bytearray(g) for g in groups]
    updated[group][start+patch+4]=new[patch+4]
    assert bytes(updated[group][start:start+labels["backend_image"]])==new[:labels["backend_image"]]
    assert bytes(updated[group][start+labels["backend_image"]:])==groups[group][start+labels["backend_image"]:]
    updated=[bytes(g) for g in updated]
    assert [i for i,(a,b) in enumerate(zip(groups,updated)) if a!=b]==[248]
    assert sum(a!=b for before,after in zip(groups,updated) for a,b in zip(before,after))==1
    assert pc16_displacements(updated)==pc16_displacements(groups)
    image=repack_ap20(parent,tokens,updated,title)
    assert len(image)==len(parent) and unpack_ap20(image)==(tokens,updated,title)
    audit=inspect(parse(image))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    assert len([r for r in walk_tokens(tokens) if r["signature"]])==119
    out=dict(report)
    out.update(sha256=sha256(image).hexdigest(),bytes=len(image),
               previous_g5p3_sha256=PARENT_SHA,
               batch_capacity_source=dict(source_git_blob=SOURCE_BLOB,
                    group=248,route_entry=206,comparison_byte_offset=start+patch+4,
                    old_count=OLD_COUNT,new_count=NEW_COUNT,
                    changed_bytes=1,descriptor_stride=20,header=16,
                    old_source_bytes=len(old),native_tail_preserved=True),
               qualification="G5-P4a source CPU targeted; OS modeled; RAM only")
    return image,out

def build(vasm,reference_alpha14=None,*,return_image=False):
    parent,report=build_p3(vasm,reference_alpha14,return_image=True)
    image,meta=link(parent,report)
    return (image,meta) if return_image else meta

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--reference-alpha14",type=Path,required=True)
    a=parser.parse_args()
    print("G5_P4A_BATCH_SOURCE_LINK_PASS",build(a.vasm,a.reference_alpha14),flush=True)
