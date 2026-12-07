#!/usr/bin/env python3
"""G2384: source-proven P0a Bob integrated into one G238 AP20 memory image.

Native delta contains exactly eight source-authored 4096->32767 CMP.L
immediate operands in the original P0a AGBO unit, plus two source-proven
embedded CORE->LIFE and one Sprite->Bob RBSR group-index changes after
G2/G23 reindexing.
All other AP20 units and the public grammar remain unchanged. Do not write
a library or alter LAST_GOOD. B/C/D remain distinct.
"""
from __future__ import annotations

from hashlib import sha256
from struct import unpack_from,pack
from audit_ap20 import parse,inspect,walk_tokens
from compiler_relocation import unpack_ap20,RBSR
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_g238_iff_dynamic_candidate import build as build_g238
from build_m19_g2384_bob_dynamic_candidate import build as build_g2384,NAME,SIGNATURE
from build_m19_g2_ficon_multiplane_candidate import ROOT,PARENT_SHA
from m19_p0a_get_bob_emit import emit_get_bob
from m19_g4_p0a_get_bob_emit import emit_g4_p0a_get_bob
from m19_g2384_core_lifecycle_relocate import TAIL,SITES


def main():
    before=(ROOT/"dist/AMOSPro_AGA.Lib").read_bytes()
    good=(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    asc=(ROOT/"tests/current/SPRITE_PUBLIC.asc").read_bytes()
    abk=(ROOT/"tests/current/AGSP_HOTSPOT_TEST.ABK").read_bytes()
    assert sha256(before).hexdigest()==PARENT_SHA
    versions=[]
    for opt020 in (False,True):
        prior,_=build_g238(before,opt020=opt020)
        new,meta=build_g2384(before,opt020=opt020)
        assert build_g2384(before,opt020=opt020)==(new,meta)
        tok,parts,title=unpack_ap20(new)
        oldtok,older,_=unpack_ap20(prior)
        assert tok==oldtok and len(parts)==len(older)==257
        assert meta["names"]==118 and meta["signatures"]==119
        assert meta["changed_ceilings"]==8 and len(meta["changed_offsets"])==16
        assert 0<max(map(abs,pc16_displacements(parts).values()))<32766
        assert b"G2384-bob" in title
        api=list(walk_tokens(tok))
        found=[r for r in api if r["name"]==NAME and r["signature"]==SIGNATURE]
        assert len(found)==1
        instruction=found[0]["instruction"]
        group,offset=unpack_from(">HH",parts[instruction],2)
        assert parts[instruction].startswith(RBSR)
        assert group==meta["group"] and offset==meta["entry_offset"]
        assert meta["entry"]==instruction
        link=meta["embedded_core_lifecycle_relocation"]
        core,life=link["core_group"],link["life_group"]
        sprite_link=meta["embedded_sprite_bob_relocation"]
        sprite=sprite_link["sprite_group"]
        assert sprite_link["bob_group"]==group
        assert core not in (group,life) and parts[life].startswith(
            bytes.fromhex("598f48e78080206f"))
        changed_groups={i for i,(before,after) in enumerate(zip(older,parts))
                        if before!=after}
        assert changed_groups=={group,core,sprite},changed_groups
        assert all(parts[i]==older[i] for i in range(len(parts))
                   if i not in (group,core,sprite))
        assert len(parts[core])==len(older[core])
        delta=[i for i,(a,b) in enumerate(zip(older[core],parts[core]))
               if a!=b]
        assert delta==[TAIL+3,TAIL+11],(
            "Only two verified embedded RBSR group WORDs may change",delta)
        assert link["group_operands_changed"]==delta
        for site,entry in zip(SITES,(0,4)):
            assert parts[core][site:site+8]==(
                RBSR+pack(">HH",life,entry)+bytes.fromhex("4e75"))
        sprite_site=sprite_link["sprite_tail_site"]
        assert len(parts[sprite])==len(older[sprite])
        sprite_delta=[i for i,(a,b) in enumerate(zip(older[sprite],parts[sprite]))
                      if a!=b]
        assert sprite_delta==sprite_link["group_operands_changed"]==[sprite_site+3]
        assert parts[sprite][sprite_site:]==(
            RBSR+pack(">HH",group,sprite_link["bob_offset"])+bytes.fromhex("4e75"))
        assert (sprite_link["sprite_bob_pc16"],
                sprite_link["reserve_sprite_bob_pc16"])==(310,16694)
        assert len(parts[group])==len(older[group])==meta["group_bytes"]
        oldsrc,ol=emit_get_bob()
        newsrc,nl=emit_g4_p0a_get_bob()
        assert ol==nl and len(oldsrc)==len(newsrc)==meta["native_bytes"]
        first=meta["first"]
        assert older[group][first:first+len(oldsrc)]==oldsrc
        assert parts[group][first:first+len(newsrc)]==newsrc
        assert older[group][:first]==parts[group][:first]
        assert older[group][first+len(oldsrc):]==parts[group][first+len(newsrc):]
        assert not inspect(parse(new))["issues"]
        assert len([r for r in api if r["signature"]])==119
        versions.append(meta["sha256"])
    assert versions[0]!=versions[1],"OPT020 marker changed without image change"
    for path,saved in (("dist/AMOSPro_AGA.Lib",before),
                       ("dist/AMOSPro_AGA_LAST_GOOD.Lib",good),
                       ("tests/current/SPRITE_PUBLIC.asc",asc),
                       ("tests/current/AGSP_HOTSPOT_TEST.ABK",abk)):
        assert (ROOT/path).read_bytes()==saved,("protected path mutated",path)
    print("G2384 NINE CORRECTED PUBLIC ROUTINES SOURCE AP20 GATE A PASS",
          len(parts),"entries, 118 commands, 119 signatures",
          "exact 8 CMP.L screen/bank geometry ceilings")
    print("Only P0a AGBO, two embedded CORE/LIFE links and one Sprite/Bob link changed",
          "Runtime B / Compiler C / physical D NOT RUN")


if __name__=="__main__":
    main()
