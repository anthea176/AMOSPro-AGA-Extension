#!/usr/bin/env python3
"""Verify approved G5B1 active TEST pair and exact G5A2 ancestry."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from subprocess import check_output
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from build_m21_g5b1_in_memory import G5B1_SHA
from verify_m21_g5a2_delivery import verify_pair as verify_g5a2

ROOT=Path(__file__).resolve().parents[1]
G5A2_BLOB="04cf9322fff38fc6826216bebe23eb3e574b7d1d"
ASC_PATH="tests/current/M21_G5B1_OBJECTS.asc"
ASC_SHA="e5e92ad533cffdb3a9ec15d71d53efcf0738f56834972ee1c68db49ad2718d52"

def verify_pair(image, good, root=ROOT, *, archived=False):
    root=Path(root)
    parent=check_output(["git","cat-file","blob",G5A2_BLOB],cwd=root)
    verify_g5a2(parent,good,root,archived=True)
    assert len(image)==264280 and sha256(image).hexdigest()==G5B1_SHA
    t,p,n=unpack_ap20(image); pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b"",b""]
    assert p[:280]==pp[:280] and len(p[280])==46386 and len(pp[280])==44954
    assert n==pn.replace(b"alpha.52G5A2",b"alpha.53G5B1")
    old,new=pp[280],p[280]
    keys={0x00FA7C40,0x00FA5B64,0x00FAF4FE,0x00FAF52E,0x00FAF55E,0x00FAEFE2}
    patched=bytearray(old); seen=set()
    for i in range(1398,1398+123*8,8):
        key=unpack_from('>I',old,i)[0]
        if key in keys:
            seen.add(key)
            assert len(old)<=1398+unpack_from('>i',new,i+4)[0]<len(new)
            patched[i+4:i+8]=new[i+4:i+8]
    assert seen==keys
    offsets=[i for i in range(len(old)-5) if old[i:i+6]==bytes.fromhex('203c0000035c')]
    assert len(offsets)==2
    for i in offsets: patched[i:i+6]=bytes.fromhex('203c00000b5c')
    assert bytes(patched)==new[:len(old)]
    a=inspect(parse(image));assert not a["issues"] and not token_role_issues(a["tokens"])
    rows=[r for r in walk_tokens(t) if r["signature"]]
    assert len(rows)==127 and len({r["name"] for r in rows})==126
    if archived:
        path=root/"tests/passed/M21_G5B1_OBJECTS.asc"
    else:
        assert sorted(p.name for p in (root/"tests/current").glob("*.asc"))==[Path(ASC_PATH).name]
        path=root/ASC_PATH
    raw=path.read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    return parent

if __name__=="__main__":
    verify_pair((ROOT/"dist/AMOSPro_AGA.Lib").read_bytes(),(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes())
    print("M21_G5B1_DELIVERY_PASS",G5B1_SHA,ASC_SHA)
