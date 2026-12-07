#!/usr/bin/env python3
"""Verify G2+G3 seven source routines in one exact alpha.14-derived AP20 image.

No file written, no AMOS Runtime/Compiler claim. The active Lib and the
protected LAST_GOOD must stay byte-for-byte unchanged.
"""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from audit_ap20 import parse,inspect,walk_tokens
from compiler_relocation import unpack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_g23_multiplane_batch_candidate import build
from build_m19_g2_ficon_multiplane_candidate import ROOT,PARENT_SHA

COMMANDS=("aga f icon","aga f blit","aga f icon capture",
          "aga c2p open","aga c2p blit","aga c2p zoom","aga c2p convert")


def main():
    old=(ROOT/"dist/AMOSPro_AGA.Lib").read_bytes()
    good=(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    assert sha256(old).hexdigest()==PARENT_SHA
    before=[(r["name"],r["signature"]) for r in
            walk_tokens(unpack_ap20(old)[0]) if r["signature"]]
    signatures=[]
    for opt in (False,True):
        raw,meta=build(old,opt020=opt)
        assert build(old,opt020=opt)==(raw,meta)
        tok,parts,title=unpack_ap20(raw)
        rows=[r for r in walk_tokens(tok) if r["signature"]]
        assert [(r["name"],r["signature"]) for r in rows]==before
        assert meta["public_names"]==118 and meta["signatures"]==119
        assert meta["ap20_entries"]==len(parts)
        assert len(meta["g2"])==3 and len(meta["g3"])==4
        assert set(COMMANDS)=={r["name"] for r in meta["g2"]+meta["g3"]}
        assert all(len(p)<=MAX_UNIT_BYTES for p in parts)
        for item in meta["g2"]+meta["g3"]:
            row=next(x for x in rows if x["name"]==item["name"])
            assert 0<row["function"]<len(parts)
            # Later island insertion rebases earlier group indices; the
            # authoritative reference is the FINAL token and Rbsr payload,
            # not a stage-local group number retained in debug metadata.
            index=row["function"]
            if item.get("strategy")=="replace_unique_direct_native":
                assert not parts[index].startswith(RBSR)
                assert parts[index].startswith(bytes.fromhex("48e7"))
            else:
                assert parts[index].startswith(RBSR)
                group,offset=unpack_from(">HH",parts[index],2)
                assert 0<group<len(parts) and offset==0
                assert parts[group].startswith(DISPATCH_V2)
        assert b"G23-batch" in title
        assert not inspect(parse(raw))["issues"]
        assert meta["maximum_pc16"]==max(map(
            abs,pc16_displacements(parts).values()))
        signatures.append(meta["image_sha256"])
    assert signatures[0]!=signatures[1]
    assert (ROOT/"dist/AMOSPro_AGA.Lib").read_bytes()==old
    assert (ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()==good
    print("G23 SEVEN ROUTINES SINGLE AP20 SOURCE GATE A PASS",
          len(parts),"entries, 118 commands, 119 signatures",
          "four C2P + three FICON")
    print("Gate A only; no installed binary changed; B/C/D NOT RUN")


if __name__=="__main__":
    main()
