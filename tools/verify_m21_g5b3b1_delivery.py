#!/usr/bin/env python3
"""Read-only exact alpha.56G5B3B1 TEST receipt, source CI 53031220978."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from subprocess import check_output
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from build_m21_g5b3b1_in_memory import G5B3B1_SHA,KEYS,PREFIX
from build_m21_g5b3a_in_memory import KEYS as G5B3A_KEYS
from build_m21_g5b2_in_memory import G5B2_KEYS
from verify_m21_g5b3a_delivery import verify_pair as verify_g5b3a

ROOT=Path(__file__).resolve().parents[1]
G5B3A_BLOB="3397ccfb4fecce149325d00b0b59d729726a304e"
ASC_PATH="tests/current/M21_G5B3B1_PLANES.asc"
ASC_SHA="a2c6be53ca8fc2d5934f1e51c76d9d88b875238172ac073281c8e99c62e62c5e"

def verify_pair(image,good,root=ROOT,*,archived=False):
    root=Path(root)
    parent=check_output(["git","cat-file","blob",G5B3A_BLOB],cwd=root)
    verify_g5b3a(parent,good,root,archived=True)
    assert len(image)==269924 and sha256(image).hexdigest()==G5B3B1_SHA
    t,p,n=unpack_ap20(image);pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b"",b""]
    assert p[:280]==pp[:280] and len(p[280])==52028 and len(pp[280])==51894
    assert n==pn.replace(b"alpha.55G5B3A",b"alpha.56G5B3B1")
    old,new=pp[280],p[280]
    patched=bytearray(old[:PREFIX]);changed=set()
    for i in range(1398,1398+123*8,8):
        assert old[i:i+4]==new[i:i+4]
        key=unpack_from(">I",old,i)[0]
        if old[i+4:i+8]!=new[i+4:i+8]:
            assert key in G5B2_KEYS|G5B3A_KEYS|KEYS
            assert PREFIX<=1398+unpack_from(">i",new,i+4)[0]<len(new)
            patched[i+4:i+8]=new[i+4:i+8];changed.add(key)
    assert KEYS<=changed
    for i in (248,982):
        assert old[i:i+6]==bytes.fromhex("203c00001004")
        patched[i:i+6]=bytes.fromhex("203c00001044")
    assert bytes(patched)==new[:PREFIX]
    a=inspect(parse(image));assert not a["issues"] and not token_role_issues(a["tokens"])
    rows=[r for r in walk_tokens(t) if r["signature"]]
    assert len(rows)==127 and len({r["name"] for r in rows})==126
    if archived:
        path=root/"tests/passed/M21_G5B3B1_PLANES.asc"
    else:
        assert sorted(p.name for p in (root/"tests/current").glob("*.asc"))==[Path(ASC_PATH).name]
        path=root/ASC_PATH
    raw=path.read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    return parent

if __name__=="__main__":
    verify_pair((ROOT/"dist/AMOSPro_AGA.Lib").read_bytes(),(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes())
    print("M21_G5B3B1_DELIVERY_PASS",G5B3B1_SHA,ASC_SHA)
