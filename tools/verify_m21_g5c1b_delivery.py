#!/usr/bin/env python3
"""Read-only exact alpha.62G5C1B TEST receipt."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from subprocess import check_output
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from verify_m21_g5c1a_delivery import verify_pair as verify_g5c1a
ROOT=Path(__file__).resolve().parents[1]
G5C1A_BLOB="67f70eaeb10a5ea41eb4861108d62774d03d4be9"
G5C1B_SHA="a4b4595653733379c96df222d1d4d170488f75031e7cbedfb6d7b0c8cd54c39c"
ASC_PATH="tests/current/M21_G5C1B_CAPTURE.asc"
ASC_SHA="fd12ebb795dd517cf88f6132e25d0268d9549f018a4128c6f96e5b9162e390b5"
def verify_pair(image,good,root=ROOT,*,archived=False):
    root=Path(root)
    parent=check_output(["git","cat-file","blob",G5C1A_BLOB],cwd=root)
    verify_g5c1a(parent,good,root,archived=True)
    assert len(image)==281236 and sha256(image).hexdigest()==G5C1B_SHA
    t,p,n=unpack_ap20(image);pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b"",b""]
    assert [i for i,(a,b) in enumerate(zip(pp,p)) if a!=b]==[203,280]
    assert n==pn.replace(b"alpha.61G5C1A",b"alpha.62G5C1B")
    old,new=pp[203],p[203]
    assert len(old)==38326 and len(new)==42086
    assert old[:20]==new[:20] and old[24:]==new[24:len(old)]
    assert 20+unpack_from(">i",new,20)[0]==len(old)
    assert len(pp[280])==55490 and len(p[280])==55922 and p[280][:len(pp[280])]==pp[280]
    assert sha256(p[203]).hexdigest()=="d2bef8b7bf74082e39a9d17e00c2bce3d4dd2372067440f97709060745088ae2"
    assert sha256(p[280]).hexdigest()=="abb451d6f17e621cf2fd5a33610fe168c52ed0e516b534af41e08dc79698187a"
    a=inspect(parse(image));assert not a["issues"] and not token_role_issues(a["tokens"])
    rows=[r for r in walk_tokens(t) if r["signature"]]
    assert len(rows)==127 and len({r["name"] for r in rows})==126
    if archived:
        path=root/"tests/passed/M21_G5C1B_CAPTURE.asc"
    else:
        assert sorted(p.name for p in (root/"tests/current").glob("*.asc"))==[Path(ASC_PATH).name]
        path=root/ASC_PATH
    raw=path.read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    return parent
if __name__=="__main__":
    verify_pair((ROOT/"dist/AMOSPro_AGA.Lib").read_bytes(),(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes())
    print("M21_G5C1B_DELIVERY_PASS",G5C1B_SHA,ASC_SHA)
