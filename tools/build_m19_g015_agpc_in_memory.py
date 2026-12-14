#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""AGPC-only source overlay on the exact promoted alpha.27, in RAM.

Keep the old BOBS unit and all original RBSR/PC16 locations intact.
Rebind only the existing Cache Blit token to a new local AP20 island.
This is a non-installable development image, not a released alpha.28.
"""
from hashlib import sha256
from struct import pack, unpack_from
from pathlib import Path
from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from compiler_relocation import GETP, RBSR, repack_ap20, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from ap20_v2_island_dispatch import pc16_displacements
from m19_p28_agpc_ap20_emit import emit_agpc_ap20
from m19_g015_agpc_multiplane_emit import emit_agpc_multiplane_ap20

ROOT=Path(__file__).resolve().parents[1]
PARENT_SHA="ffaa3172b4f3c4c4afa86f1de687ecb1a7c041f717d9f58342c7729b0573af82"
OLD_ENTRY, OLD_GROUP, OLD_START, OLD_END=208,248,0x1464,0x1b7e
ENTRY,GROUP=261,262

def digest(raw):
    return sha256(raw).hexdigest()

def active():
    raw=(ROOT/"dist/AMOSPro_AGA.Lib").read_bytes()
    good=(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    assert len(raw)==201184 and digest(raw)==PARENT_SHA and good==raw
    return raw

def build(parent):
    assert len(parent)==201184 and digest(parent)==PARENT_SHA
    tok,old,title=unpack_ap20(parent)
    assert len(old)==260 and len(old[OLD_GROUP])==65310
    assert old[OLD_ENTRY]==RBSR+pack(">HH",OLD_GROUP,OLD_START-len(DISPATCH_V2))+b"\x4e\x75"
    original,_=emit_agpc_ap20()
    assert old[OLD_GROUP][OLD_START:OLD_END]==original
    rows=list(walk_tokens(tok))
    row,=[r for r in rows if r["name"]=="aga cache blit"]
    assert row["signature"]=="00,0,0,0" and row["function"]==OLD_ENTRY
    native,labels=emit_agpc_multiplane_ap20()
    parts=list(old)+[GETP,RBSR+pack(">HH",GROUP,0)+b"\x4e\x75",DISPATCH_V2+native]
    assert len(parts)==263 and parts[:260]==old
    assert all(0<=len(p)<=65534 for p in parts)
    nt=bytearray(tok)
    at=row["offset"]+2
    assert unpack_from(">H",nt,at)[0]==OLD_ENTRY
    nt[at:at+2]=pack(">H",ENTRY)
    nt=bytes(nt)
    expected=[dict(r) for r in rows]
    next(r for r in expected if r["name"]=="aga cache blit")["function"]=ENTRY
    assert list(walk_tokens(nt))==expected
    links=pc16_displacements(parts)
    assert all(links[i]==v for i,v in pc16_displacements(old).items())
    assert len(links)==len(pc16_displacements(old))+1
    assert title.count(b"alpha.27")==2
    title=title.replace(b"alpha.27",b"alpha.28")
    image=repack_ap20(parent,nt,parts,title)
    assert unpack_ap20(image)==(nt,parts,title)
    audit=inspect(parse(image))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    sig=[r for r in expected if r["signature"]]
    assert len(sig)==120 and len({r["name"] for r in sig})==119
    return image,dict(bytes=len(image),sha256=digest(image),parent=PARENT_SHA,
        growth=len(image)-len(parent),old_source_bytes=len(original),
        native_bytes=len(native),entry=ENTRY,group=GROUP,units=len(parts),
        max_pc16=max(map(abs,links.values())),installable=False)

if __name__=="__main__":
    parent=active()
    image,receipt=build(parent)
    assert build(parent)==(image,receipt) and active()==parent
    print("G015_AGPC_SOURCE_LINK_PASS",receipt,flush=True)
