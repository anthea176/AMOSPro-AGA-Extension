#!/usr/bin/env python3
"""Gate A: 8th public routine IFF in one in-memory G23-derived AP20 image.

Validate public ABI, native replacement/island wiring, determinism and
protection of alpha.14, LAST_GOOD and the existing sprite regression.
No WinUAE Runtime B, AMOS Compiler C or physical hardware D.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from audit_ap20 import parse,inspect,walk_tokens
from compiler_relocation import unpack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_g23_multiplane_batch_candidate import build as build_g23
from build_m19_g238_iff_dynamic_candidate import build as build_g238,NAME
from build_m19_g2_ficon_multiplane_candidate import ROOT,PARENT_SHA


def main():
    before=(ROOT/"dist/AMOSPro_AGA.Lib").read_bytes()
    protected=(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    asc=(ROOT/"tests/current/SPRITE_PUBLIC.asc").read_bytes()
    assert sha256(before).hexdigest()==PARENT_SHA
    versions=[]
    for opt020 in (False,True):
        previous,old=build_g23(before,opt020=opt020)
        new,meta=build_g238(before,opt020=opt020)
        assert build_g238(before,opt020=opt020)==(new,meta)
        tokens,parts,title=unpack_ap20(new)
        otokens,oldparts,_=unpack_ap20(previous)
        rows=list(walk_tokens(tokens))
        oldrows=list(walk_tokens(otokens))
        assert [(r["name"],r["signature"]) for r in rows]==[
            (r["name"],r["signature"]) for r in oldrows]
        assert meta["public_names"]==118 and meta["signatures"]==119
        assert meta["entries"]==len(parts)
        assert len(meta["g2"])==3 and len(meta["g3"])==4
        targets=[r for r in rows if r["name"]==NAME and r["signature"]]
        assert len(targets)==1 and targets[0]["signature"]=="02,0"
        row=targets[0]
        if meta["iff"]["strategy"]=="replace_unique_direct_native":
            assert len(parts)==len(oldparts)
            assert parts[row["function"]]!=oldparts[row["function"]]
            assert all(parts[i]==oldparts[i] for i in range(len(parts))
                       if i!=row["function"])
        else:
            assert len(parts)==len(oldparts)+1
            assert parts[row["function"]].startswith(RBSR)
            group,offset=unpack_from(">HH",parts[row["function"]],2)
            assert offset==0 and parts[group].startswith(DISPATCH_V2)
        assert b"G238-iff" in title
        assert not inspect(parse(new))["issues"]
        assert meta["max_pc16"]==max(map(
            abs,pc16_displacements(parts).values()))
        versions.append(meta["sha256"])
    assert versions[0]!=versions[1]
    assert (ROOT/"dist/AMOSPro_AGA.Lib").read_bytes()==before
    assert (ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()==protected
    assert (ROOT/"tests/current/SPRITE_PUBLIC.asc").read_bytes()==asc
    print("G238 8 ROUTINES SINGLE AP20 SOURCE GATE A PASS",
          len(parts),"entries, 118 commands/119 signatures",
          "full source-derived IFF with fixed legacy ABI")
    print("Active .Lib and regression ASC protected; Runtime B/Compiler C NOT RUN")


if __name__=="__main__":
    main()
