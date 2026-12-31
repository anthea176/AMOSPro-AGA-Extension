#!/usr/bin/env python3
"""Verify approved G5A1 active TEST pair and exact G4B2 ancestry."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from subprocess import check_output
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from build_m21_g5a1_in_memory import G5A1_SHA
from verify_m21_g4b2_delivery import verify_pair as verify_g4b2

ROOT=Path(__file__).resolve().parents[1]
G4B2_BLOB="0aac376c473920db24ff4eb28eb11998e8f8068e"
ASC_PATH="tests/current/M21_G5A1_BOB_MASK.asc"
ASC_SHA="625a87f979800d0a04e18c62ec022576e6873303629526a6a9d65587ffa9219e"

def verify_pair(image, good, root=ROOT, *, archived=False):
    root=Path(root)
    parent=check_output(["git","cat-file","blob",G4B2_BLOB],cwd=root)
    verify_g4b2(parent,good,root,archived=True)
    assert len(image)==262716 and sha256(image).hexdigest()==G5A1_SHA
    t,p,n=unpack_ap20(image); pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b"",b""]
    assert p[:280]==pp[:280] and len(p[280])==44824 and len(pp[280])==44782
    assert n==pn.replace(b"alpha.50G4B2",b"alpha.51G5A1")
    old,new=pp[280],p[280]
    assert old[2182:2186]==new[2182:2186]==bytes.fromhex("00fa2d30")
    assert old[:2186]==new[:2186] and old[2190:]==new[2190:len(old)]
    assert 1398+unpack_from(">i",old,2186)[0]==1372
    assert 1398+unpack_from(">i",new,2186)[0]==44782
    a=inspect(parse(image));assert not a["issues"] and not token_role_issues(a["tokens"])
    rows=[r for r in walk_tokens(t) if r["signature"]]
    assert len(rows)==127 and len({r["name"] for r in rows})==126
    if archived:
        path=root/"tests/passed/M21_G5A1_BOB_MASK.asc"
    else:
        assert sorted(p.name for p in (root/"tests/current").glob("*.asc"))==[Path(ASC_PATH).name]
        path=root/ASC_PATH
    raw=path.read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    return parent

if __name__=="__main__":
    verify_pair((ROOT/"dist/AMOSPro_AGA.Lib").read_bytes(),(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes())
    print("M21_G5A1_DELIVERY_PASS",G5A1_SHA,ASC_SHA)
