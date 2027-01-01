#!/usr/bin/env python3
"""Read-only exact alpha.61G5C1A TEST receipt, source CI 53188442756."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from subprocess import check_output
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from verify_m21_g5b4_delivery import verify_pair as verify_g5b4
ROOT=Path(__file__).resolve().parents[1]
G5B4_BLOB="59cf17b4d85850df9ad40aee58565c9b4183d250"
G5C1A_SHA="1dd83f629b5ff580071df691f68d60fe3edcbb22c8a6e08041bcf25c192b94da"
ASC_PATH="tests/current/M21_G5C1A_AGSP_BANK.asc"
ASC_SHA="6fd6a21ce00fa22a7d84d2d402f630c7ee04bed1d07fadba9579b9f5227b7430"
def verify_pair(image,good,root=ROOT,*,archived=False):
    root=Path(root)
    parent=check_output(["git","cat-file","blob",G5B4_BLOB],cwd=root)
    verify_g5b4(parent,good,root,archived=True)
    assert len(image)==277044 and sha256(image).hexdigest()==G5C1A_SHA
    t,p,n=unpack_ap20(image);pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b"",b""]
    assert p[:203]==pp[:203] and p[204:]==pp[204:]
    assert n==pn.replace(b"alpha.60G5B4",b"alpha.61G5C1A")
    old,new=pp[203],p[203]
    assert len(old)==34668 and len(new)==38326
    assert old[:20]==new[:20] and old[24:]==new[24:len(old)]
    assert 20+unpack_from(">i",old,20)[0]==34598
    assert 20+unpack_from(">i",new,20)[0]==34668
    a=inspect(parse(image));assert not a["issues"] and not token_role_issues(a["tokens"])
    rows=[r for r in walk_tokens(t) if r["signature"]]
    assert len(rows)==127 and len({r["name"] for r in rows})==126
    if archived:
        path=root/"tests/passed/M21_G5C1A_AGSP_BANK.asc"
    else:
        assert sorted(p.name for p in (root/"tests/current").glob("*.asc"))==[Path(ASC_PATH).name]
        path=root/ASC_PATH
    raw=path.read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    return parent
if __name__=="__main__":
    verify_pair((ROOT/"dist/AMOSPro_AGA.Lib").read_bytes(),(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes())
    print("M21_G5C1A_DELIVERY_PASS",G5C1A_SHA,ASC_SHA)
