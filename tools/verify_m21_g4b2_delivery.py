#!/usr/bin/env python3
"""Verify approved G4B2 active TEST pair and exact G4B1 ancestry."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from build_m21_g4b2_in_memory import G4B2_SHA
from verify_m21_g4b1_delivery import verify_pair as verify_g4b1

ROOT=Path(__file__).resolve().parents[1]
G4B1_BLOB="5b051c55fa99f1b6d2e8a8b440c6d3dfaef35854"
ASC_PATH="tests/current/M21_G4B2_BANKFONT.asc"
ASC_SHA="68856b123a727f139fd320a3cd9e70322f2b1172f0eb2b0812e237469be34609"
FONT_SHA="f47218c4cec07ac342a3f85a3fc112a8e35754201a20ec6b7650cf9d01c16308"

def verify_pair(image, good, root=ROOT, *, archived=False):
    root=Path(root)
    parent=check_output(["git","cat-file","blob",G4B1_BLOB],cwd=root)
    verify_g4b1(parent,good,root,archived=True)
    assert len(image)==262676 and sha256(image).hexdigest()==G4B2_SHA
    t,p,n=unpack_ap20(image); pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b"",b""]
    assert p[:280]==pp[:280] and len(p[280])==44782 and len(pp[280])==43684
    assert n==pn.replace(b"alpha.49G4B1",b"alpha.50G4B2")
    old,new=pp[280],p[280]
    for at,key in ((1782,"009252ec"),(1838,"00927856")):
        assert old[at:at+4]==new[at:at+4]==bytes.fromhex(key)
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==[950,951,*range(1786,1790),*range(1842,1846),*range(43258,43262)]
    for i,before,after in ((946,"61ff0000a6bc","61ff0000aaee"),(1786,"ffffffd2","0000a52e"),(1842,"ffffff86","0000a53a"),(43258,"226a0350","60000578")):
        assert old[i:i+len(bytes.fromhex(before))]==bytes.fromhex(before)
        assert new[i:i+len(bytes.fromhex(after))]==bytes.fromhex(after)
    a=inspect(parse(image));assert not a["issues"] and not token_role_issues(a["tokens"])
    rows=[r for r in walk_tokens(t) if r["signature"]]
    assert len(rows)==127 and len({r["name"] for r in rows})==126
    assert sha256((root/"tests/current/Hwarf1252S.abk").read_bytes()).hexdigest()==FONT_SHA
    if archived:
        path=root/"tests/passed/M21_G4B2_BANKFONT.asc"
    else:
        assert sorted(p.name for p in (root/"tests/current").glob("*.asc"))==[Path(ASC_PATH).name]
        path=root/ASC_PATH
    raw=path.read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    return parent

if __name__=="__main__":
    verify_pair((ROOT/"dist/AMOSPro_AGA.Lib").read_bytes(),(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes())
    print("M21_G4B2_DELIVERY_PASS",G4B2_SHA,ASC_SHA)
