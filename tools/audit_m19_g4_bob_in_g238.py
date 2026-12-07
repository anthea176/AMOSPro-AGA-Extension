#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G4 read-only source proof: identify existing Get AGA Bob and bank owner
inside SHA-pinned alpha.14-derived G238 AP20, without disassembly or writes.

A scan is NOT authority to edit a binary. Production source replacement
requires matching the exact verified original emitter excluding only the
relocated in-unit LEA displacement, and proving no other RBSR points into
the replacement span.
"""
from __future__ import annotations
from hashlib import sha256
from struct import unpack_from
from compiler_relocation import unpack_ap20,RBSR
from audit_ap20 import walk_tokens,inspect,parse
from compiler_bridge_v2_probe import DISPATCH_V2
from build_m19_g238_iff_dynamic_candidate import build as build_g238
from m19_bobs_capture_emit import emit_get_bob
from m19_g4_bobs_capture_emit import emit_g4_get_bob
from m19_bobs_ap20_feasibility import emit_bank_select
from m19_p0a_get_bob_emit import emit_get_bob as emit_p0a

NAMES=("aga bob bank","get aga bob","aga bob","aga bob draw",
       "aga bob update","aga bob auto update")


def probe(parts,entry):
    if entry.startswith(RBSR) and len(entry)>=8:
        return ("rbsr",)+unpack_from(">HH",entry,2)
    return ("direct",len(entry),entry[:12].hex())


def main():
    image,meta=build_g238()
    tok,parts,title=unpack_ap20(image)
    rows=list(walk_tokens(tok))
    print("G4 AP20 SHA",sha256(image).hexdigest(),
          "entries",len(parts),"signed names",
          len([r for r in rows if r["signature"]]),flush=True)
    for r in rows:
        if r["name"] in NAMES and r["signature"]:
            i=r["instruction"] if r["instruction"] not in (0,1) else r["function"]
            print("G4 TOKEN",r["name"],r["signature"],
                  "entry",i,"instruction",r["instruction"],
                  "function",r["function"],
                  "redirect",probe(parts,parts[i]),flush=True)
    p0a,plab=emit_p0a()
    print("G4 P0A EMITTER",len(p0a),sha256(p0a).hexdigest(),
          "get_entry",plab["get_entry"],flush=True)
    for i,part in enumerate(parts):
        found=part.find(p0a[:24])
        if found<0:continue
        origin=part[found:found+len(p0a)]
        diffs=[j for j in range(len(p0a))
               if j>=len(origin) or origin[j]!=p0a[j]]
        print("G4 P0A CANDIDATE",i,"offset",found,
              "candidate_len",len(origin),"diffs",len(diffs),
              "first",diffs[:30],flush=True)
    old,lab=emit_get_bob()
    new,_=emit_g4_get_bob()
    bank,banklabels=emit_bank_select()
    print("G4 SOURCES",len(old),len(new),"bytes",
          "bank",len(bank),"oldSHA",sha256(old).hexdigest(),
          "newSHA",sha256(new).hexdigest(),flush=True)
    word_at=lab["selection_reference"]+2
    print("G4 PATCHED LEA",word_at,old[word_at-2:word_at+2].hex(),
          "bank_selected",banklabels["selected_bank"],flush=True)
    anchors=(old[:12],old[12:22],bank[:14])
    for n,marker in enumerate(anchors):
        locations=[]
        for i,p in enumerate(parts):
            at=p.find(marker)
            if at>=0:
                locations.append((i,at,len(p)))
        print("G4 PROVENANCE",n,"matches",locations[:14],flush=True)
    # Byte-for-byte source equivalence of the old capture except its
    # specific PC-relative selection-word operand. Do not ignore other edits.
    for i,p in enumerate(parts):
        start=0
        while True:
            at=p.find(old[:12],start)
            if at<0:break
            candidate=p[at:at+len(old)]
            diffs=[j for j in range(len(old))
                    if j>=len(candidate) or candidate[j]!=old[j]]
            print("G4 CAPTURE CAND",i,at,
                  "length",len(candidate),
                  "diff_count",len(diffs),"first",diffs[:14],
                  "only_lea",set(diffs)<={word_at,word_at+1},
                  flush=True)
            start=at+1
    print("G4 AUDIT COMPLETE; NO BINARY MODIFIED",flush=True)

if __name__=="__main__":
    main()
