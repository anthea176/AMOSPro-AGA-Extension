#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact read-only alpha.19 test candidate verification.

The source-built binary and 5,977 grouped native CPU checks are recorded by
run 48983748718, job 150662359624, source d98c73d785f6c7266b9cc91914d6eb1008fe5059.
This verifier does not claim WinUAE B/C/D, RGB24 or public Copper/Sprite coexistence.
"""
from hashlib import sha1, sha256
from pathlib import Path
from struct import unpack_from
from subprocess import check_output
from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from compiler_relocation import unpack_ap20, repack_ap20, RBSR
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements

ROOT=Path(__file__).resolve().parents[1]
G6_ALPHA19_SHA="e447ba6dc039d7405eed1b7ba4f71a059214c832fc5eeeaf50db817d249fc3b7"
G6_ALPHA19_BLOB="94d1fb7e5bd8184a09cb7fb37aa829fdd90695b1"
G6_ALPHA19_SIZE=194888
ALPHA14_REF="1a538c20f85e303776ebdd98a896f054a404ea9c"
SOURCE_REF="d98c73d785f6c7266b9cc91914d6eb1008fe5059"
ALPHA14_SHA="e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7"
LAST_GOOD_SHA="a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc"
ABK_SHA="b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0"


def historical(path, ref=ALPHA14_REF):
    return check_output(["git","show",ref+":"+path],cwd=ROOT)


def verify_library(raw,good,parent=None):
    assert len(raw)==G6_ALPHA19_SIZE and sha256(raw).hexdigest()==G6_ALPHA19_SHA
    assert sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==G6_ALPHA19_BLOB
    assert len(good)==136708 and sha256(good).hexdigest()==LAST_GOOD_SHA
    if parent is None:
        parent=historical("dist/AMOSPro_AGA.Lib")
    assert len(parent)==180636 and sha256(parent).hexdigest()==ALPHA14_SHA
    tok,parts,title=unpack_ap20(raw)
    oldtok,_,_=unpack_ap20(parent)
    assert len(parts)==257 and max(map(len,parts))==64042
    assert title==b"AMOSPro AGA 0.15.0-alpha.19 MC68020\0$VER: AMOSPro_AGA 0.15.0-alpha.19\0"
    rows=[r for r in walk_tokens(tok) if r["signature"]]
    signatures=[(r["name"],r["signature"]) for r in rows]
    assert signatures==[(r["name"],r["signature"]) for r in walk_tokens(oldtok) if r["signature"]]
    assert len(rows)==119 and len({r["name"] for r in rows})==118
    assert not any(r["name"]=="aga sprite exclusive" for r in rows)
    audit=inspect(parse(raw))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    assert all(len(p)<=MAX_UNIT_BYTES for p in parts)
    assert max(map(abs,pc16_displacements(parts).values()))==6390
    assert repack_ap20(raw,tok,parts,title)==raw
    return True


def source_closure(raw):
    """Match the remaining independently CPU-tested source routes in the
    exact final image, rather than confusing earlier parent passes with
    final byte identity. No external assembler needed for these emitters."""
    from m19_g5_ficon_min_source import ROUTES,emit_pair
    from m19_g5_cblock_geometry_source import pairs as cblock
    from build_m19_g23_multiplane_batch_candidate import COMMANDS
    from m19_g3_iff_to_chunky_dynamic_emit import emit_g3_iff_to_chunky
    from m19_g6_copper_capacity_source import pairs as copper
    tok,parts,_=unpack_ap20(raw)
    rows={r["name"]:r for r in walk_tokens(tok) if r["signature"]}
    def check(name,code):
        part=parts[rows[name]["function"]]
        if part.startswith(RBSR):
            g,off=unpack_from(">HH",part,2)
            assert parts[g].startswith(DISPATCH_V2)
            pos=off+len(DISPATCH_V2)
            assert parts[g][pos:pos+len(code)]==code,name
        else:
            assert part==code,name
    for name in ROUTES:
        check(name,emit_pair(name)[1])
    for name,_,native,_ in cblock():
        check(name,native)
    for name,emit,_,_ in COMMANDS:
        check(name,emit()[0])
    check("aga iff to chunky",emit_g3_iff_to_chunky()[0])
    for key,(_,native) in copper().items():
        check("aga copper "+key,native)
    print("G6 EXACT SOURCE ROUTES PASS",7+3+5+6,flush=True)
    # The complete builder dependency closure was executed twice in the
    # source run. These later commits must not change its native inputs.
    native_changed=check_output(["git","diff","--name-only",SOURCE_REF,"HEAD","--",
        "src/native/","src/generated/"],cwd=ROOT).decode().splitlines()
    assert not native_changed,native_changed
    changed=check_output(["git","diff","--name-only",SOURCE_REF,"HEAD","--","tools/"],cwd=ROOT).decode().splitlines()
    allowed={"tools/prepare_g6_test_campaign.py","tools/verify_g6_test_delivery.py",
        "tools/active_library.py","tools/test_readme_api_coverage.py","tools/build_aga_current.py"}
    assert set(changed)<=allowed,changed
    return True


def verify_asc(raw,bank):
    from prepare_g6_test_campaign import campaign,preflight
    assert len(bank)==8308 and sha256(bank).hexdigest()==ABK_SHA
    assert len(raw)==34077 and sha256(raw).hexdigest()=="5a3bf26a3ab90255370d58ce8b375efe7d9d6166b65e3007ac40af117c5f02c9"
    assert sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()=="b79b1991551d80323a121983587ab3083b945180"
    assert raw==campaign(G6_ALPHA19_SHA)
    preflight(raw)
    return True


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt",type=Path,required=True)
    args=parser.parse_args()
    raw=args.receipt.read_bytes()
    verify_library(raw,(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes(),
                   (ROOT/"dist/AMOSPro_AGA.Lib").read_bytes())
    source_closure(raw)
    print("G6 ALPHA19 EXACT BINARY AP20 SOURCE PREFLIGHT PASS",G6_ALPHA19_SHA,flush=True)
