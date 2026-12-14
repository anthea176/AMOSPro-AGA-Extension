#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Read-only delivery receipt, exact source-CI alpha.27, no new native build.

The VASM overlay tools/m19_g015_alpha27_font_end_source.py was executed
twice per job in CI 49403443493 (8/8 PASS). Reproduce only that
source-certified fixed-length delta for installation identity checks.
Never write dist/ or distribute a second Lib.
"""
from pathlib import Path
from hashlib import sha256
from subprocess import check_output
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from compiler_relocation import unpack_ap20,repack_ap20
from ap20_v2_island_dispatch import pc16_displacements
from verify_g5_g6_alpha26_delivery import (
    verify_library as verify_parent, digest, blob_id, ALPHA26_SHA,
    LAST_GOOD_SHA, ABK_SHA, ROOT,
)

PARENT_REF = "d498796c41899f7a85c371850ba186839601d329"
ALPHA27_SHA = "ffaa3172b4f3c4c4afa86f1de687ecb1a7c041f717d9f58342c7729b0573af82"
ASC_BLOB = "ee5e7612dc6f3b3319fc9a6f28ce72fca4f3303a"
ASC_NAME = "G015_ALPHA27_TRANSVERSAL.asc"
ASC_SIZE = 47548
CORE, SITE = 145, 0xd00e
OLD, NEW = bytes.fromhex("4eaeffbe"), bytes.fromhex("610082ba")
FONT_BLOB = "f2dab9a5a8fba5eee17670bb72ebb92eeab1f3dd"

def source_parent(root=ROOT):
    raw=check_output(["git","show",PARENT_REF+":dist/AMOSPro_AGA.Lib"],cwd=root)
    assert len(raw)==201184 and digest(raw)==ALPHA26_SHA
    return raw

def historical_l2b(root=ROOT):
    """The alpha26/27 source-chain witness is fixed, not the moving slot."""
    raw = check_output(["git","show",PARENT_REF+":dist/AMOSPro_AGA_LAST_GOOD.Lib"],cwd=root)
    assert len(raw) == 136708 and digest(raw) == LAST_GOOD_SHA
    assert blob_id(raw) == "2809b4b409eea9e234df1b96bf2b08bd393d8c85"
    return raw

def candidate_from_receipt(parent, protected, root=ROOT):
    # The only authorized successor of L2b is this exact alpha27.
    # Preserve the old parent's byte/hash checks against immutable Git data.
    old_good = historical_l2b(root)
    if digest(protected) == ALPHA27_SHA:
        assert len(protected) == 201184
    else:
        assert protected == old_good, "unknown protected slot"
    verify_parent(parent,old_good,root)
    tok,parts,title=unpack_ap20(parent)
    assert len(parts)==260 and len(parts[CORE])==65376
    core=parts[CORE]
    assert core[SITE:SITE+4]==OLD
    revised=list(parts)
    revised[CORE]=core[:SITE]+NEW+core[SITE+4:]
    assert title.count(b"alpha.26")==2
    newtitle=title.replace(b"alpha.26",b"alpha.27")
    raw=repack_ap20(parent,tok,revised,newtitle)
    assert len(raw)==201184 and digest(raw)==ALPHA27_SHA
    if digest(protected) == ALPHA27_SHA:
        assert protected == raw, "promoted slot differs from exact candidate"
    assert unpack_ap20(raw)==(tok,revised,newtitle)
    assert pc16_displacements(parts)==pc16_displacements(revised)
    assert sum(a!=b for a,b in zip(raw,parent))==6
    audit=inspect(parse(raw))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    rows=[r for r in walk_tokens(tok) if r["signature"]]
    assert len(rows)==120 and len({r["name"] for r in rows})==119
    return raw

def verify_library(raw, protected, root=ROOT):
    assert raw==candidate_from_receipt(source_parent(root),protected,root)
    print("G015_ALPHA27_EXACT_LIBRARY_PASS",len(raw),digest(raw),flush=True)
    return True

def verify_asc(raw, sprite, font):
    assert raw.isascii() and len(raw)==ASC_SIZE and blob_id(raw)==ASC_BLOB
    assert digest(sprite)==ABK_SHA and len(sprite)==8308
    assert len(font)==12726 and blob_id(font)==FONT_BLOB
    assert b"SOURCE_TAG G015_ALPHA27_TRANSVERSAL_V1" in raw
    assert ALPHA27_SHA.encode("ascii") in raw
    assert b'Print #1,"VERDICT READY_FOR_END"' in raw
    assert raw.count(b"Bank Swap 10,11")==2
    assert b'_RC=Aga Bank Font Select(25)' in raw
    assert raw.endswith(b"End\n")
    print("G015_ALPHA27_EXACT_ASC_RESOURCES_PASS",len(raw),digest(raw),ASC_BLOB,flush=True)
    return True

if __name__=="__main__":
    root=ROOT
    active=(root/"dist/AMOSPro_AGA.Lib").read_bytes()
    good=(root/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    expected=candidate_from_receipt(source_parent(root),good)
    current=root/"tests/current"
    if digest(active)==ALPHA26_SHA:
        assert active==source_parent(root)
        assert [p.name for p in current.glob("*.asc")]==["G5_G6_ALPHA26.asc"]
        path=root/"tests/proto/g015_alpha27"/ASC_NAME
        print("G015_ALPHA27_PREACTIVATION_RECEIPT_PASS",len(expected),digest(expected),flush=True)
    else:
        verify_library(active,good)
        assert [p.name for p in current.glob("*.asc")]==[ASC_NAME]
        path=current/ASC_NAME
    verify_asc(path.read_bytes(),(current/"AGSP_HOTSPOT_TEST.ABK").read_bytes(),
               (current/"Hwarf1252S.abk").read_bytes())
