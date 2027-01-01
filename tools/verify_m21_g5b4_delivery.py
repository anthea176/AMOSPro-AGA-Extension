#!/usr/bin/env python3
"""Read-only exact alpha.60G5B4 TEST receipt, source CI 53156442568."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from subprocess import check_output
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from verify_m21_g5b3c2_delivery import verify_pair as verify_g5b3c2

ROOT=Path(__file__).resolve().parents[1]
G5B3C2_BLOB="c802c470c79d9ee226c0545357d4e8d641953388"
G5B4_SHA="01e59d6344dbdf820ec3297feda0ef1664d0d65b66110b93e034f724b157eaef"
ASC_PATH="tests/current/M21_G5B4_BANK_EDIT.asc"
ASC_SHA="3db4a8792f7df6e3c0229d8e42e39b74d6a9f3c516e59b7fcfe9efab49ff3a92"

def verify_pair(image,good,root=ROOT,*,archived=False):
    root=Path(root)
    parent=check_output(["git","cat-file","blob",G5B3C2_BLOB],cwd=root)
    verify_g5b3c2(parent,good,root,archived=True)
    assert len(image)==273384 and sha256(image).hexdigest()==G5B4_SHA
    t,p,n=unpack_ap20(image);pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b"",b""]
    assert p[:280]==pp[:280] and len(p[280])==55490 and len(pp[280])==54442
    assert n==pn.replace(b"alpha.59G5B3C2",b"alpha.60G5B4")
    old,new=pp[280],p[280]
    routes={2238:(0xfa868e,1362,54442),2246:(0xfa86bc,1292,54484)}
    patched=bytearray(old)
    for off,(key,prev,target) in routes.items():
        assert old[off:off+4]==new[off:off+4]==key.to_bytes(4,"big")
        assert 1398+unpack_from(">i",old,off+4)[0]==prev
        assert 1398+unpack_from(">i",new,off+4)[0]==target
        patched[off+4:off+8]=new[off+4:off+8]
    assert bytes(patched)==new[:len(old)]
    a=inspect(parse(image));assert not a["issues"] and not token_role_issues(a["tokens"])
    rows=[r for r in walk_tokens(t) if r["signature"]]
    assert len(rows)==127 and len({r["name"] for r in rows})==126
    if archived:
        path=root/"tests/passed/M21_G5B4_BANK_EDIT.asc"
    else:
        assert sorted(p.name for p in (root/"tests/current").glob("*.asc"))==[Path(ASC_PATH).name]
        path=root/ASC_PATH
    raw=path.read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    return parent

if __name__=="__main__":
    verify_pair((ROOT/"dist/AMOSPro_AGA.Lib").read_bytes(),(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes())
    print("M21_G5B4_DELIVERY_PASS",G5B4_SHA,ASC_SHA)
