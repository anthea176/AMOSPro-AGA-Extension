#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5p: RAM-ONLY isolated AP20 route proof for Bob/Off/Draw 128.

The source-built P5lo parent has a single P5d/P0f 128-object owner and
the REAL P5k public-ABI-shaped Bob/Off/Draw native entries. No public
token may use those entries until Open/End, B8, P1e/P2d and Close are
unified. This test-only HUNK image explores the AP20 RBSR/PC16 link:
append GetP and RBSR stubs adjacent to native group263, shift its index,
and update ONLY three token indices in RAM. The original source groups,
historical public stubs, private native and initial 119 signatures stay
intact. Never save, install or publish the resulting partial image.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from struct import pack,pack_into,unpack_from

from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from compiler_relocation import GETP,RBSR,repack_ap20,unpack_ap20
from build_m19_g5_p5lo_ap20_128_private_in_memory import (
    link as link_p5lo, NATIVE_GROUP, NEW_STUB
)
from build_m19_g5_p5k_ap20_128_private_in_memory import link as link_p5k
from m19_g5_p5lo_b8_clear_guard_recover_128_emit import emit as emit_p5lo

PARENT_SHA="3602c7a7b547d97ade04cd512a9dfae1d107e6a12de18ba919c8d51f936d1b5c"
PARENT_BYTES=226216
P5LO_SOURCE_BLOB="3eb234cdd2da1815b804835401a992d6f675fd1a"
# (AMOS name, signature, token role, private native entry)
ROUTES=(
    ("aga bob","I0,0,0,0","instruction","p5k_bob_set_entry"),
    ("aga bob off","I0","instruction","p5k_bob_off_entry"),
    ("aga bob draw","0","function","p5k_bob_draw_entry"),
)
RTS=bytes.fromhex("4e75")
TITLE=(b"AMOSPro AGA P5p STAGED Bob 128 AP20 RAM TEST ONLY\0"
       b"$VER: P5p partial token-routing experiment - NOT INSTALLABLE\0")
TITLE+=bytes(len(TITLE)&1)

def _pin_source():
    path=Path(__file__).with_name("m19_g5_p5lo_b8_clear_guard_recover_128_emit.py")
    raw=path.read_bytes()
    blob=sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if blob!=P5LO_SOURCE_BLOB:
        raise ValueError(f"G5-P5p P5lo source changed: {blob}")
    return blob

def stage(parent:bytes,parent_report:dict)->tuple[bytes,dict]:
    _pin_source()
    before,meta=link_p5lo(parent,parent_report)
    if len(before)!=PARENT_BYTES or sha256(before).hexdigest()!=PARENT_SHA:
        raise ValueError("G5-P5p exact P5lo BUSY RAM parent drift")
    tokens,parts,_=unpack_ap20(before)
    if len(parts)!=NEW_STUB+1 or NATIVE_GROUP!=263:
        raise ValueError("G5-P5p unexpected original AP20 layout")
    old_api=inspect(parse(before))
    if old_api["issues"] or token_role_issues(old_api["tokens"]):
        raise ValueError("G5-P5p source public token metadata invalid")
    _,p5k=link_p5k(parent,parent_report)
    native,labels,_=emit_p5lo(
        p5k["selected_bank_delta"],p5k["b5_guard_delta"],
        meta["registered_b7_registry_delta"],
        meta["registered_b7_close_delta"],
        meta["registered_b7_swap_delta"],
        meta["original_guarded_close_delta"])
    if parts[NATIVE_GROUP]!=DISPATCH_V2+native:
        raise ValueError("G5-P5p exact source-native group263 drift")
    if len(parts[NATIVE_GROUP])>=MAX_UNIT_BYTES:
        raise ValueError("G5-P5p native P5lo group too large")

    # Prepare a temporary RBSR island before the original group263.
    # GetP belongs to the FOLLOWING entry, not to the previous token.
    island=[]
    old_to_new={}
    direct_reach={}
    old_starts=[]
    pos=0
    for part in parts:
        old_starts.append(pos)
        pos+=len(part)
    for name,sig,role,label in ROUTES:
        matches=[row for row in old_api["tokens"]
                 if row["name"]==name and row["signature"]==sig]
        if len(matches)!=1:
            raise ValueError(f"G5-P5p ambiguous public token {name}/{sig}")
        row=matches[0]
        old_index=row[role]
        other="function" if role=="instruction" else "instruction"
        if row[other]!=1 or not 1<old_index<NATIVE_GROUP:
            raise ValueError(f"G5-P5p unexpected historical {name} token shape")
        if not parts[old_index].startswith(RBSR):
            raise ValueError(f"G5-P5p old public {name} is not RBSR")
        if label not in labels or labels[label]&1:
            raise ValueError(f"G5-P5p unrecognized private native entry {label}")
        direct_reach[name]=old_starts[NATIVE_GROUP]-(old_starts[old_index]+2)
        if sig[1:]:
            island.append(GETP)
        new_index=NATIVE_GROUP+len(island)
        island.append(("RBSR",name,label))
        old_to_new[name]=dict(old=old_index,new=new_index,
                             role=role,signature=sig,offset=row["offset"],
                             native_offset=labels[label])
    added=len(island)
    new_group=NATIVE_GROUP+added
    if not added or new_group<=NATIVE_GROUP:
        raise ValueError("G5-P5p island cannot be empty")
    new_entries=[]
    for item in island:
        if item==GETP:
            new_entries.append(GETP)
        else:
            _,name,label=item
            new_entries.append(RBSR+pack(">HH",new_group,labels[label])+RTS)

    def remap_old_private_stub(part:bytes)->bytes:
        if not part.startswith(RBSR):
            return part
        if len(part) not in (8,12) or part[6:8]!=RTS:
            raise ValueError("G5-P5p unexpected private RBSR format")
        target,off=unpack_from(">HH",part,2)
        if target==NATIVE_GROUP:
            return RBSR+pack(">HH",new_group,off)+part[6:]
        if target>NATIVE_GROUP:
            raise ValueError("G5-P5p unexpected later native target")
        return part

    # Existing private P5k/P5j RBSR shims 257..262 are BEFORE group263.
    # Their target group number must move as well. Public entries 0..256
    # remain byte-exact and MUST NOT be redirected by this experiment.
    public_count=257
    private_prefix=[remap_old_private_stub(x)
                    for x in parts[public_count:NATIVE_GROUP]]
    updated=[*parts[:public_count],*private_prefix,*new_entries,
             parts[NATIVE_GROUP],
             *(remap_old_private_stub(x) for x in parts[NATIVE_GROUP+1:])]
    if len(updated)!=len(parts)+added:
        raise ValueError("G5-P5p staged AP20 section count mismatch")
    if updated[:public_count]!=parts[:public_count]:
        raise ValueError("G5-P5p legacy/public stubs changed")
    for idx in range(public_count,NATIVE_GROUP):
        old=parts[idx]
        new=updated[idx]
        if old.startswith(RBSR):
            old_group,old_off=unpack_from(">HH",old,2)
            new_group_ref,new_off=unpack_from(">HH",new,2)
            expected=new_group if old_group==NATIVE_GROUP else old_group
            if (new_group_ref,new_off)!=(expected,old_off):
                raise ValueError("G5-P5p private pre-native RBSR not rebased")
    if updated[new_group]!=parts[NATIVE_GROUP]:
        raise ValueError("G5-P5p native group changed")
    tk=bytearray(tokens)
    for name,_,role,_ in ROUTES:
        record=old_to_new[name]
        offset=record["offset"]+(0 if role=="instruction" else 2)
        pack_into(">H",tk,offset,record["new"])
    # The candidate is in memory only. We never modify the source parent
    # nor expose the mixed 64/128 consumer configuration for installation.
    candidate=repack_ap20(before,bytes(tk),updated,TITLE)
    tk2,sections,title=unpack_ap20(candidate)
    if (tk2!=bytes(tk) or sections!=updated or title!=TITLE
            or candidate!=repack_ap20(before,bytes(tk),updated,TITLE)):
        raise ValueError("G5-P5p HUNK roundtrip/non-determinism")
    audit=inspect(parse(candidate))
    if audit["issues"] or token_role_issues(audit["tokens"]):
        raise ValueError(f"G5-P5p staged token ABI failure: {audit['issues'][:3]}")
    old_rows=old_api["tokens"]
    new_rows=audit["tokens"]
    if (len(new_rows)!=len(old_rows) or
            sum(bool(row["signature"]) for row in new_rows)!=119):
        raise ValueError("G5-P5p public API signature count drift")
    for a,b in zip(old_rows,new_rows):
        if (a["name"],a["signature"])!=(b["name"],b["signature"]):
            raise ValueError("G5-P5p token command/signature changed")
        allowed=old_to_new.get(a["name"]) if a["signature"] else None
        for role in ("instruction","function"):
            expected=(allowed["new"] if allowed and role==allowed["role"]
                      else a[role])
            if b[role]!=expected:
                raise ValueError(f"G5-P5p unexpected token edit {a['name']}")
    shifted=pc16_displacements(updated)
    if any(abs(x)>=32766 for x in shifted.values()):
        raise ValueError("G5-P5p Compiler V2 PC16 overflow")
    for name,item in old_to_new.items():
        new_index=item["new"]
        if shifted[new_index]==0:
            raise ValueError("G5-P5p zero dispatch displacement")
        if updated[new_index]!=RBSR+pack(">HH",new_group,item["native_offset"])+RTS:
            raise ValueError("G5-P5p bad new RBSR stub")
    return candidate,dict(
        status="RAM_ONLY_PARTIAL_REBIND_NOT_INSTALLABLE",
        P5lo_parent_sha256=PARENT_SHA,
        P5lo_source_blob=P5LO_SOURCE_BLOB,
        sha256=sha256(candidate).hexdigest(),
        bytes=len(candidate),
        sections=len(updated),original_sections=len(parts),
        staged_group=new_group,source_group=NATIVE_GROUP,
        source_group_sha256=sha256(parts[NATIVE_GROUP]).hexdigest(),
        routes=old_to_new,
        direct_reach=direct_reach,
        pc16_max=max(abs(x) for x in shifted.values()),
        signature_count=119,
        public_128="BLOCKED: ten remaining legacy consumers; Open/End/Close not unified",
        installable=False,
        gates="AP20 RAM dispatch MODEL ONLY; no B/C/D or real DMA")

if __name__=="__main__":
    raise SystemExit("G5-P5p is a RAM-only staging helper. Use the exact test builder.")
