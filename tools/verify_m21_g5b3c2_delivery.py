#!/usr/bin/env python3
"""Read-only exact alpha.59G5B3C2 TEST receipt, source CI 53126596808."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from subprocess import check_output
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from verify_m21_g5b3c1_delivery import verify_pair as verify_g5b3c1

ROOT=Path(__file__).resolve().parents[1]
G5B3C1_BLOB="40951ec0c718401734cfd3ff47c7635dc49a0033"
G5B3C2_SHA="fd0775cf134623001756c5fbd77d53d940d3c3e7d7b71323a6fb109b4f935481"
ASC_PATH="tests/current/M21_G5B3C2_AUTO_UPDATE.asc"
ASC_SHA="15a9d3c4faf30bb58bd52d05f82bb55cdebce4739479c31e083b19771641c7d9"

def verify_pair(image,good,root=ROOT,*,archived=False):
    root=Path(root)
    parent=check_output(["git","cat-file","blob",G5B3C1_BLOB],cwd=root)
    verify_g5b3c1(parent,good,root,archived=True)
    assert len(image)==272340 and sha256(image).hexdigest()==G5B3C2_SHA
    t,p,n=unpack_ap20(image);pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b"",b""]
    assert p[:280]==pp[:280] and len(p[280])==54442 and len(pp[280])==54052
    assert n==pn.replace(b"alpha.58G5B3C1",b"alpha.59G5B3C2")
    old,new=pp[280],p[280]
    routes={1406:(0xfabd94,46466,54270),2198:(0xfa7872,46572,54106),
            2294:(0xfaee7a,46580,54116),2286:(0xfaee16,46588,54126),2278:(0xfabd1a,1276,54052)}
    patched=bytearray(old)
    for off,(key,prev,target) in routes.items():
        assert old[off:off+4]==new[off:off+4]==key.to_bytes(4,"big")
        assert 1398+unpack_from(">i",old,off+4)[0]==prev
        assert 1398+unpack_from(">i",new,off+4)[0]==target
        patched[off+4:off+8]=new[off+4:off+8]
    for off in (248,982):
        assert old[off:off+6]==bytes.fromhex("203c00002084")
        assert new[off:off+6]==bytes.fromhex("203c0000208c")
        patched[off+2:off+6]=new[off+2:off+6]
    assert bytes(patched)==new[:len(old)]
    a=inspect(parse(image));assert not a["issues"] and not token_role_issues(a["tokens"])
    rows=[r for r in walk_tokens(t) if r["signature"]]
    assert len(rows)==127 and len({r["name"] for r in rows})==126
    if archived:
        path=root/"tests/passed/M21_G5B3C2_AUTO_UPDATE.asc"
    else:
        assert sorted(p.name for p in (root/"tests/current").glob("*.asc"))==[Path(ASC_PATH).name]
        path=root/ASC_PATH
    raw=path.read_bytes()
    assert raw.isascii() and sha256(raw).hexdigest()==ASC_SHA
    return parent

if __name__=="__main__":
    verify_pair((ROOT/"dist/AMOSPro_AGA.Lib").read_bytes(),(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes())
    print("M21_G5B3C2_DELIVERY_PASS",G5B3C2_SHA,ASC_SHA)
