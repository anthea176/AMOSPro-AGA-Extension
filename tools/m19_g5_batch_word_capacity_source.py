#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P4b: remove provisional 512 Batch ceiling within proven UWORD multiply domain.

The retained historical MULU.W 16x16->32 computes 20*Count exactly for
1<=Count<=65535. A larger LONG Count must be rejected before multiplication
to prevent low-word aliasing. Within this bound, only an exact AMOS DATA bank
payload of HEADER+STRIDE*Count records is accepted. No arbitrary 512 cap.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from struct import unpack_from

from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_batch_capacity_source import build as build_p4a,source_pair,SOURCE_BLOB

ROOT=Path(__file__).resolve().parents[1]
PARENT_SHA="c692e10f0288c7334254b139efd376e31c503b4130e4cb70c031947c3bfe2573"
PARENT_BYTES=194956
WORD_MAX=65535
FORMER_MAX=512
HEADER=16
STRIDE=20
MAX_PAYLOAD=HEADER+STRIDE*WORD_MAX

def variant():
    old,mid,labels,at=source_pair()
    source_path=ROOT/"tools/m19_bob_batch_emit.py"
    raw=source_path.read_bytes()
    assert sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==SOURCE_BLOB
    source=raw.decode("utf-8")
    marker="MAX_BOBS = 256"
    assert source.count(marker)==1
    namespace={"__name__":"_g5_p4b_proven_source","__file__":str(source_path)}
    exec(compile(source.replace(marker,"MAX_BOBS = 65535"),str(source_path),"exec"),namespace)
    new,newlabels=namespace["emit_bob_batch"]()
    assert labels==newlabels and len(old)==len(mid)==len(new)
    prefix=labels["backend_image"]
    assert old[prefix:]==mid[prefix:]==new[prefix:]
    assert mid[at:at+6]==bytes.fromhex("0c8000000200")
    assert new[at:at+6]==bytes.fromhex("0c800000ffff")
    assert new==mid[:at]+new[at:at+6]+mid[at+6:]
    assert [i for i,(a,b) in enumerate(zip(mid,new)) if a!=b]==[at+4,at+5]
    assert MAX_PAYLOAD==1310716 and MAX_PAYLOAD < 0x1000000
    return mid,new,labels,at

def link(parent,report):
    assert len(parent)==PARENT_BYTES and sha256(parent).hexdigest()==PARENT_SHA
    assert report["sha256"]==PARENT_SHA
    tokens,parts,title=unpack_ap20(parent)
    assert len(parts)==257
    rows={r["name"]:r for r in walk_tokens(tokens) if r["signature"]}
    row=rows["aga bob batch"]
    assert (row["function"],row["instruction"],row["signature"])==(206,1,"00,0")
    stub=parts[206]
    assert stub[:2]==RBSR and stub[6:8]==bytes.fromhex("4e75")
    group,offset=unpack_from(">HH",stub,2)
    assert (group,offset)==(248,0)
    mid,new,labels,at=variant()
    start=offset+len(DISPATCH_V2)
    prefix=labels["backend_image"]
    assert parts[group][start:start+prefix]==mid[:prefix]
    updated=[bytearray(x) for x in parts]
    updated[group][start+at+4:start+at+6]=new[at+4:at+6]
    assert bytes(updated[group][start:start+prefix])==new[:prefix]
    assert bytes(updated[group][start+prefix:])==parts[group][start+prefix:]
    newparts=[bytes(x) for x in updated]
    assert [i for i,(a,b) in enumerate(zip(parts,newparts)) if a!=b]==[248]
    assert sum(a!=b for before,after in zip(parts,newparts) for a,b in zip(before,after))==2
    assert pc16_displacements(newparts)==pc16_displacements(parts)
    image=repack_ap20(parent,tokens,newparts,title)
    assert len(image)==len(parent) and unpack_ap20(image)==(tokens,newparts,title)
    audit=inspect(parse(image))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    assert len([r for r in walk_tokens(tokens) if r["signature"]])==119
    out=dict(report)
    out.update(sha256=sha256(image).hexdigest(),bytes=len(image),
        previous_g5p4a_sha256=PARENT_SHA,
        batch_word_capacity=dict(group=248,route_entry=206,
            source_git_blob=SOURCE_BLOB,old_max=FORMER_MAX,
            exact_mulu_word_max=WORD_MAX,
            max_payload_bytes=MAX_PAYLOAD,
            header_bytes=HEADER,record_bytes=STRIDE,
            modified_bytes=2,
            comparison_offsets=(start+at+4,start+at+5),
            bank_envelope_exact=True,private_painters_unchanged=True),
        qualification="G5-P4b targeted MC68020 CPU pending; no Runtime/Compiler/DMA")
    return image,out

def build(vasm,reference_alpha14=None,*,return_image=False):
    parent,report=build_p4a(vasm,reference_alpha14,return_image=True)
    image,meta=link(parent,report)
    return (image,meta) if return_image else meta

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--reference-alpha14",type=Path,required=True)
    args=parser.parse_args()
    print("G5_P4B_BATCH_WORD_CAPACITY_SOURCE_PASS",build(args.vasm,args.reference_alpha14),flush=True)
