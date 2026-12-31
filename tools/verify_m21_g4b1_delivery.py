#!/usr/bin/env python3
"""Verify approved G4B1 active TEST pair and exact G4A ancestry."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from struct import unpack_from
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from build_m21_g4b1_in_memory import G4B1_SHA
from verify_m21_g4a_delivery import verify_pair as verify_g4a

ROOT=Path(__file__).resolve().parents[1]
G4A_BLOB="ff58f1e141f91d3a53600ef0785546372a37c21b"
ASC_PATH="tests/current/M21_G4B1_FONT.asc"
ASC_SHA="f2040798f008c4c9324eaceb444b73a22a1c29a11a67bb5f98ff4d1c33cb1fb1"

def verify_pair(image, good, root=ROOT, *, archived=False):
    root=Path(root)
    parent=check_output(["git","cat-file","blob",G4A_BLOB],cwd=root)
    verify_g4a(parent,good,root,archived=True)
    assert len(image)==261576 and sha256(image).hexdigest()==G4B1_SHA
    t,p,n=unpack_ap20(image); pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b"",b""]
    assert p[:280]==pp[:280] and len(p[280])==43684 and len(pp[280])==42976
    assert n==pn.replace(b"alpha.48G4A",b"alpha.49G4B1")
    old,new=pp[280],p[280]
    assert old[1774:1778]==new[1774:1778]==bytes.fromhex("0092512e")
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==[253,*range(946,952),987,*range(1778,1782),*range(42390,42394)]
    for i,before,after in ((250,"00000350","0000035c"),(946,"24482c780004","61ff0000a6bc"),(984,"00000350","0000035c"),(1778,"ffffffd2","0000a26a"),(42390,"4eaeff3a","610004bc")):
        assert old[i:i+len(bytes.fromhex(before))]==bytes.fromhex(before)
        assert new[i:i+len(bytes.fromhex(after))]==bytes.fromhex(after)
    a=inspect(parse(image)); assert not a["issues"] and not token_role_issues(a["tokens"])
    rows=[r for r in walk_tokens(t) if r["signature"]]
    assert len(rows)==127 and len({r["name"] for r in rows})==126
    if archived:
        path=root/"tests/passed/M21_G4B1_FONT.asc"
    else:
        assert sorted(p.name for p in (root/"tests/current").glob("*.asc"))==[Path(ASC_PATH).name]
        assert not list((root/"tests/current").glob("G3B_*.IFF"))
        path=root/ASC_PATH
    raw=path.read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    return parent

if __name__=="__main__":
    verify_pair((ROOT/"dist/AMOSPro_AGA.Lib").read_bytes(),(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes())
    print("M21_G4B1_DELIVERY_PASS",G4B1_SHA,ASC_SHA)
