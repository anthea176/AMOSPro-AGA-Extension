#!/usr/bin/env python3
"""Verify approved G5A2 active TEST pair and exact G5A1 ancestry."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from subprocess import check_output
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from build_m21_g5a2_in_memory import G5A2_SHA
from verify_m21_g5a1_delivery import verify_pair as verify_g5a1

ROOT=Path(__file__).resolve().parents[1]
G5A1_BLOB="9b28a3d20298f9794f802c142ab4f9e7253a7406"
ASC_PATH="tests/current/M21_G5A2_BOB_BANK_FREE.asc"
ASC_SHA="cf964cfa8324ef34b75831827d562b091b081e212a83fb451ab23e1d052c1566"

def verify_pair(image, good, root=ROOT, *, archived=False):
    root=Path(root)
    parent=check_output(["git","cat-file","blob",G5A1_BLOB],cwd=root)
    verify_g5a1(parent,good,root,archived=True)
    assert len(image)==262848 and sha256(image).hexdigest()==G5A2_SHA
    t,p,n=unpack_ap20(image); pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b"",b""]
    assert p[:280]==pp[:280] and len(p[280])==44954 and len(pp[280])==44824
    assert n==pn.replace(b"alpha.51G5A1",b"alpha.52G5A2")
    old,new=pp[280],p[280]
    assert old[2302:2306]==new[2302:2306]==bytes.fromhex("00faefe2")
    assert old[:2306]==new[:2306] and old[2310:]==new[2310:len(old)]
    assert 1398+unpack_from(">i",old,2306)[0]==1372
    assert 1398+unpack_from(">i",new,2306)[0]==44824
    a=inspect(parse(image));assert not a["issues"] and not token_role_issues(a["tokens"])
    rows=[r for r in walk_tokens(t) if r["signature"]]
    assert len(rows)==127 and len({r["name"] for r in rows})==126
    if archived:
        path=root/"tests/passed/M21_G5A2_BOB_BANK_FREE.asc"
    else:
        assert sorted(p.name for p in (root/"tests/current").glob("*.asc"))==[Path(ASC_PATH).name]
        path=root/ASC_PATH
    raw=path.read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    return parent

if __name__=="__main__":
    verify_pair((ROOT/"dist/AMOSPro_AGA.Lib").read_bytes(),(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes())
    print("M21_G5A2_DELIVERY_PASS",G5A2_SHA,ASC_SHA)
