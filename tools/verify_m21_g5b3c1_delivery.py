#!/usr/bin/env python3
"""Read-only exact alpha.58G5B3C1 TEST receipt, source CI 53120921114."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from subprocess import check_output
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from verify_m21_g5b3b2_delivery import verify_pair as verify_g5b3b2

ROOT=Path(__file__).resolve().parents[1]
G5B3B2_BLOB="ecdee9f8d3ed1116e9ef949cd1d0484c4a6bbd7f"
G5B3C1_SHA="ba19b344ad0b7af4e2207c14d8380c6cb735cd13e978c2674d461f7f2495c319"
ASC_PATH="tests/current/M21_G5B3C1_COLLISION.asc"
ASC_SHA="241a3b0b571bc4dfe2152446ce15e9615a0e7d702c5056e56e81e3637371125a"

def verify_pair(image,good,root=ROOT,*,archived=False):
    root=Path(root)
    parent=check_output(["git","cat-file","blob",G5B3B2_BLOB],cwd=root)
    verify_g5b3b2(parent,good,root,archived=True)
    assert len(image)==271948 and sha256(image).hexdigest()==G5B3C1_SHA
    t,p,n=unpack_ap20(image);pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b"",b""]
    assert p[:280]==pp[:280] and len(p[280])==54052 and len(pp[280])==53370
    assert n==pn.replace(b"alpha.57G5B3B2",b"alpha.58G5B3C1")
    old,new=pp[280],p[280]
    assert old[2254:2258]==new[2254:2258]==bytes.fromhex("00faa4c6")
    assert 1398+unpack_from(">i",old,2258)[0]==1362
    assert 1398+unpack_from(">i",new,2258)[0]==53370
    patched=bytearray(old);patched[2258:2262]=new[2258:2262]
    assert bytes(patched)==new[:len(old)]
    a=inspect(parse(image));assert not a["issues"] and not token_role_issues(a["tokens"])
    rows=[r for r in walk_tokens(t) if r["signature"]]
    assert len(rows)==127 and len({r["name"] for r in rows})==126
    if archived:
        path=root/"tests/passed/M21_G5B3C1_COLLISION.asc"
    else:
        assert sorted(p.name for p in (root/"tests/current").glob("*.asc"))==[Path(ASC_PATH).name]
        path=root/ASC_PATH
    raw=path.read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    return parent

if __name__=="__main__":
    verify_pair((ROOT/"dist/AMOSPro_AGA.Lib").read_bytes(),(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes())
    print("M21_G5B3C1_DELIVERY_PASS",G5B3C1_SHA,ASC_SHA)
