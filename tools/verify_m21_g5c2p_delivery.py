#!/usr/bin/env python3
"""Read-only receipt for alpha.64G5C2PR2, Gate A run 53284279846."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import DISPATCH_V2,pc16_displacements
from build_quad_compiler_alpha35 import compiler_source_index

ROOT=Path(__file__).resolve().parents[1]
PARENT_BLOB="cb63c3281e3fb0e5b6004040f48a93a172c6209d"
PARENT_SHA="a4b4595653733379c96df222d1d4d170488f75031e7cbedfb6d7b0c8cd54c39c"
IMAGE_SHA="26d13e7acb567bb6dbb4319f47d569df08aaa190ec2c9e05beeb8f3857b292fb"
GOOD_SHA="393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9"
BENCH_SHA="20c4a6e1ac602e2fd300c92257b93d38f27c934ddc2dc1677e6203c428333d44"
def verify(image,parent,good,bench):
    assert len(parent)==281236 and sha256(parent).hexdigest()==PARENT_SHA
    assert len(image)==281780 and sha256(image).hexdigest()==IMAGE_SHA
    assert len(good)==203680 and sha256(good).hexdigest()==GOOD_SHA
    assert sha256(bench).hexdigest()==BENCH_SHA
    t,p,n=unpack_ap20(image);pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b"",b""]
    assert n==pn.replace(b"alpha.62G5C1B",b"alpha.64G5C2PR2")
    assert [i for i in range(len(p)) if p[i]!=pp[i]]==[203,275,277,279,280]
    assert p[203][:38326]==pp[203][:38326]
    assert len(p[203])==42086 and sha256(p[203]).hexdigest()=="52e5ad3ad8420e66da98592d184170f80e43129475264955cf84439ca85852cb"
    assert len(p[280])==56464 and sha256(p[280]).hexdigest()=="0bbcebfe94d1b13f04d87b775f181f799f0b61ed2dc0b24b3cc59723a58c868a"
    # Exact three generated RBSR stubs, source Gate A receipt.
    assert [p[i].hex() for i in (275,277,279)]==["fe3101186bb24e75","fe3101186bb64e75","fe3101186bba4e75"]
    assert p[280][27604:27616].hex()=="6000f9026000fe086000fe32"
    shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and part[18:20]==b"\x60\xff" else part for part in p]
    pc16_displacements(shape)
    rows=[r for r in walk_tokens(t) if r["signature"]]
    assert len(rows)==127 and len({r["name"] for r in rows})==126
    for r in rows:
        for field in ("instruction","function"):
            for errors in (True,False):assert compiler_source_index(r[field],len(p),errors)==r[field]
    a=inspect(parse(image));assert not a["issues"] and not token_role_issues(a["tokens"])
if __name__=="__main__":
    from verify_m21_g5c1b_delivery import verify_pair as verify_g5c1b
    parent=check_output(["git","cat-file","blob",PARENT_BLOB],cwd=ROOT)
    good=(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    verify_g5c1b(parent,good,ROOT)
    image=(ROOT/"dist/AMOSPro_AGA.Lib").read_bytes()
    rejected=check_output(["git","cat-file","blob","d51b098f66d3446776498d16b18b0d0ac7064b22"],cwd=ROOT)
    assert sha256(rejected).hexdigest()=="77a36d35e95db18b2248aa8d1c0f638a28d4e370181734dcbb7974c50192ce28"
    t,p,n=unpack_ap20(image);rt,rp,rn=unpack_ap20(rejected)
    assert t==rt and [i for i in range(len(p)) if p[i]!=rp[i]]==[275,277,279]
    assert n==rn.replace(b"alpha.63G5C2P",b"alpha.64G5C2PR2")
    verify(image,parent,good,
           (ROOT/"tests/proto/m21_g5c2p/M21_G5C2P_OWNER.asc").read_bytes())
    print("M21_G5C2P_DELIVERY_PASS",IMAGE_SHA,BENCH_SHA)
