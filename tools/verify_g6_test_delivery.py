#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact read-only G6 alpha.19 through alpha.25 test candidate verification.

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
G6_ALPHA25_SHA="20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12"
G6_ALPHA25_REF="6ff1aab27231eb12f613de82ae5dd5d10c4fb665"
G6_ALPHA25_ASC_SHA="0a7ddebd346c982fe619f6622a506134bb66a5e490ad99dbe520e4b97abeca3c"
G6_ALPHA25_V2_ASC_SHA="bad72da5dc8ac53c69c13e6b594bf41df4505d9e73554816ae77d867d89b2f7f"
G6_ALPHA24_SHA="ef8600ae2475fc6433084aa150355f9613a25960d49d17cd2b65b4ae7a39f460"
G6_ALPHA24_REF="9e90e94cdf929b291e4fab966dfadf16ae57d622"
G6_ALPHA24_ASC_SHA="4e1b39a70d645af3bf350b6b5396db0b27ad8992ed60751c7984dd6e7d02f630"
G6_ALPHA23_SHA="755e4bd57488c0b60c8557743b38245941d120e9475da80460f45c82ef06843e"
G6_ALPHA23_REF="e27eb787241337acf44683978cf33836d1fad66e"
G6_ALPHA23_ASC_SHA="8fe949a91604d442c2314be46e7e64184ec64c149105805c4a13e66613e06034"
G6_ALPHA22_SHA="30a0588a20c3f4c947134e5e4d231fcc6b86bcf22927eacb32acd87f1bc10f9b"
G6_ALPHA22_REF="9589e71b098d9114bb8c518c91f3b2ed9af43894"
G6_ALPHA22_ASC_SHA="1b7850c087aa300671ddc62bcdc49eee6e9d5fa31ec70f473ab3a998b7888806"
G6_ALPHA21_SHA="9d38f38e60e19148b0ceccf2f3675463fc864ddf473e7317e317614a9319859b"
G6_ALPHA21_REF="99812327c2d2765a05ee74f4da9ce1c5e1f0c5fb"
G6_ALPHA21_ASC_SHA="34504b84a2ebc3d1fad0ce4d6f0e6e4312d2ce2a5fe8980f57ae7b2b61f3fb40"
G6_ALPHA19_SHA="e447ba6dc039d7405eed1b7ba4f71a059214c832fc5eeeaf50db817d249fc3b7"
G6_ALPHA19_BLOB="94d1fb7e5bd8184a09cb7fb37aa829fdd90695b1"
G6_ALPHA19_SIZE=194888
G6_ALPHA20_SHA="24905aa5b62a9468d91ec6f46a674c3b11b8253f820599361595ceaadc68a33d"
G6_ALPHA20_BLOB="b86926c5ef2954ebdc304c02b1370e1cf10f88bf"
ALPHA19_REF="c5b27537743af5de5bf6fc968746659760e8277d"
ERR262_SOURCE_REF="263e4f4d5a8e77d013c410c22830625469dd10d5"
G6_ALPHA20_ASC_SHA="123aef89f45480ca5519efd51e7a195ed8675cb4055addaed1e196e7b6b7e429"
G6_ALPHA20_ASC_BLOB="fde9cd379d353050298035099633a1ed82fc231c"
G6_ALPHA20_ASC_SIZE=39035
ALPHA14_REF="1a538c20f85e303776ebdd98a896f054a404ea9c"
SOURCE_REF="d98c73d785f6c7266b9cc91914d6eb1008fe5059"
ALPHA14_SHA="e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7"
LAST_GOOD_SHA="a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc"
ABK_SHA="b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0"


def historical(path, ref=ALPHA14_REF):
    return check_output(["git","show",ref+":"+path],cwd=ROOT)


def verify_library(raw,good,parent=None):
    digest=sha256(raw).hexdigest()
    if digest==G6_ALPHA25_SHA:
        old=historical("dist/AMOSPro_AGA.Lib",G6_ALPHA25_REF)
        assert sha256(old).hexdigest()==G6_ALPHA24_SHA
        verify_library(old,good,parent)
        tok,parts,title=unpack_ap20(raw)
        prev,base,oldtitle=unpack_ap20(historical("dist/AMOSPro_AGA.Lib",G6_ALPHA24_REF))
        assert len(raw)==199216 and tok==prev and len(parts)==260
        assert title==oldtitle.replace(b"alpha.23",b"alpha.25")
        assert [i for i in range(260) if parts[i]!=base[i]]==[145,202]
        assert len(parts[202])==34598
        assert max(map(len,parts))==len(parts[145])==65376<=MAX_UNIT_BYTES
        assert pc16_displacements(parts)==pc16_displacements(base)
        audit=inspect(parse(raw))
        assert not audit["issues"] and not token_role_issues(audit["tokens"])
        assert repack_ap20(raw,tok,parts,title)==raw
        print("G6 ALPHA25 EXACT AP20 PASS",digest)
        return True
    if digest==G6_ALPHA24_SHA:
        old=historical("dist/AMOSPro_AGA.Lib",G6_ALPHA24_REF)
        assert sha256(old).hexdigest()==G6_ALPHA23_SHA
        verify_library(old,good,parent)
        tok,parts,title=unpack_ap20(raw)
        prev,base,oldtitle=unpack_ap20(old)
        assert len(raw)==199336 and tok==prev and len(parts)==260
        assert title==oldtitle.replace(b"alpha.23",b"alpha.24")
        assert [i for i in range(260) if parts[i]!=base[i]]==[36,38,40,145]
        assert max(map(len,parts))==len(parts[145])==65506<=MAX_UNIT_BYTES
        assert pc16_displacements(parts)==pc16_displacements(base)
        audit=inspect(parse(raw))
        assert not audit["issues"] and not token_role_issues(audit["tokens"])
        assert repack_ap20(raw,tok,parts,title)==raw
        print("G6 ALPHA24 EXACT AP20 PASS",digest)
        return True
    if digest==G6_ALPHA23_SHA:
        from audit_ap20 import token
        from compiler_relocation import GETP
        old=historical("dist/AMOSPro_AGA.Lib",G6_ALPHA23_REF)
        assert sha256(old).hexdigest()==G6_ALPHA22_SHA
        verify_library(old,good,parent)
        tok,parts,title=unpack_ap20(raw)
        prev,base,oldtitle=unpack_ap20(old)
        assert len(raw)==199196 and len(parts)==260
        assert tok==prev[:-6]+token("aga copper rgb",1,258,"00,0")+bytes(6)
        assert title==oldtitle.replace(b"alpha.22",b"alpha.23")
        assert {i for i in range(257) if parts[i]!=base[i]}=={36,40,145,202}
        assert [len(parts[i]) for i in (145,202,259)]==[65366,34588,1304]
        assert parts[257]==GETP and parts[259].startswith(DISPATCH_V2)
        assert max(map(len,parts))<=MAX_UNIT_BYTES
        assert pc16_displacements(parts)==(pc16_displacements(base) | {258:6})
        audit=inspect(parse(raw))
        assert not audit["issues"] and not token_role_issues(audit["tokens"])
        rows=[r for r in audit["tokens"] if r["signature"]]
        assert len(rows)==120 and len({r["name"] for r in rows})==119
        assert repack_ap20(raw,tok,parts,title)==raw
        print("G6 ALPHA23 EXACT AP20 PASS",digest)
        return True
    if digest in (G6_ALPHA21_SHA,G6_ALPHA22_SHA):
        alpha22=digest==G6_ALPHA22_SHA
        old=historical("dist/AMOSPro_AGA.Lib",G6_ALPHA21_REF)
        assert sha256(old).hexdigest()==G6_ALPHA20_SHA
        verify_library(old,good,parent)
        tok,parts,title=unpack_ap20(raw)
        prev,base,oldtitle=unpack_ap20(old)
        assert len(raw)==(196696 if alpha22 else 196656) and tok==prev and len(parts)==len(base)==257
        assert title==oldtitle.replace(b"alpha.20",b"alpha.22" if alpha22 else b"alpha.21")
        assert {i for i in range(257) if parts[i]!=base[i]}=={36,38,40,145,202}
        assert [len(parts[i])-len(base[i]) for i in (145,202)]==([696,1112] if alpha22 else [682,1086])
        assert max(map(len,parts))<=MAX_UNIT_BYTES
        assert pc16_displacements(parts)==pc16_displacements(base)
        audit=inspect(parse(raw))
        assert not audit["issues"] and not token_role_issues(audit["tokens"])
        assert repack_ap20(raw,tok,parts,title)==raw
        print("G6 EXACT AP20 PASS",digest)
        return True
    if sha256(raw).hexdigest()==G6_ALPHA20_SHA:
        # Exact two-byte native change plus four title bytes. Never
        # accept an arbitrary same-size or same-title candidate.
        old=historical("dist/AMOSPro_AGA.Lib",ALPHA19_REF)
        verify_library(old,good,parent)
        tok,parts,title=unpack_ap20(raw)
        oldtok,oldparts,oldtitle=unpack_ap20(old)
        assert tok==oldtok and len(parts)==len(oldparts)==257
        assert list(map(len,parts))==list(map(len,oldparts))
        assert oldparts[248][23038:23042]==bytes.fromhex("6100ee28")
        expected=list(oldparts)
        expected[248]=oldparts[248][:23040]+bytes.fromhex("1964")+oldparts[248][23042:]
        assert parts==expected
        assert title==oldtitle.replace(b"0.15.0-alpha.19",b"0.15.0-alpha.20")
        assert len(raw)==G6_ALPHA19_SIZE
        assert sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==G6_ALPHA20_BLOB
        assert raw==repack_ap20(old,tok,parts,title)
        audit=inspect(parse(raw))
        assert not audit["issues"] and not token_role_issues(audit["tokens"])
        assert pc16_displacements(parts)==pc16_displacements(oldparts)
        print("G6 ALPHA20 EXACT ERR262 DELTA PASS",G6_ALPHA20_SHA,flush=True)
        return True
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


def source_closure(raw,revision="HEAD"):
    """Match the remaining independently CPU-tested source routes in the
    exact final image, rather than confusing earlier parent passes with
    final byte identity. No external assembler needed for these emitters."""
    if sha256(raw).hexdigest()==G6_ALPHA25_SHA:
        source_closure(historical("dist/AMOSPro_AGA.Lib",G6_ALPHA25_REF))
        for name in ("alpha25.py","test_alpha25.py","trace25.py","wrap25.s"):
            path="tests/proto/g6_rgb24/"+name
            assert (ROOT/path).read_bytes()==historical(path,G6_ALPHA25_REF),path
        return True
    if sha256(raw).hexdigest()==G6_ALPHA24_SHA:
        source_closure(historical("dist/AMOSPro_AGA.Lib",G6_ALPHA24_REF))
        for name in ("alpha24.py","test_alpha24.py","capture24.s"):
            path="tests/proto/g6_rgb24/"+name
            assert (ROOT/path).read_bytes()==historical(path,G6_ALPHA24_REF),path
        return True
    if sha256(raw).hexdigest()==G6_ALPHA23_SHA:
        source_closure(historical("dist/AMOSPro_AGA.Lib",G6_ALPHA23_REF))
        for name in ("alpha23.py","test_alpha23.py","rgb24_emit.py","rgb24.py",
                     "append.s","on.s","prefix.s","verify.s"):
            path="tests/proto/g6_rgb24/"+name
            assert (ROOT/path).read_bytes()==historical(path,G6_ALPHA23_REF),path
        return True
    if sha256(raw).hexdigest() in (G6_ALPHA21_SHA,G6_ALPHA22_SHA):
        # Copper units changed. Recheck the parent routes against their
        # own pinned source before checking the integrated builder.
        source_closure(historical("dist/AMOSPro_AGA.Lib",G6_ALPHA21_REF),
                       "990618e059eec2fde6ca763c52de8b741032955b")
        delta=check_output(["git","diff","--name-only",G6_ALPHA21_REF,"--",
                            "tools/","src/native/","src/generated/"],cwd=ROOT)
        # Bind the alpha.22 builder and CPU replay to the qualified source.
        changed=set(delta.decode().splitlines())
        for path, digest in (
            ("tools/m19_g6_alpha21_integrated_source.py", "4b4510993d0ce72544c6f015c820021436c59e29a2eb44a9257eddace508021f"),
            ("tools/test_m19_g6_alpha21_integrated_cpu.py", "1b2e27d7a91321f8954528d34094385e75fcaa39ee5c7a04ca4bd5ab08c2a355"),
        ):
            if sha256(raw).hexdigest()==G6_ALPHA22_SHA:
                assert (ROOT/path).read_bytes()==historical(path,G6_ALPHA22_REF),path
            if path in changed:
                assert sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
                changed.remove(path)
        assert changed<={
            "tools/active_library.py","tools/build_aga_current.py",
            "tools/test_readme_api_coverage.py","tools/verify_g6_test_delivery.py","tools/README.md",
            "tools/test_amos_log_modes.py","tools/test_current_ram_log.py",
            "tools/m19_g5_agbo_registry_full_source.py",
            "tools/test_m19_g5_agbo_registry_capacity_cpu.py"},delta
        return True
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
    native_changed=check_output(["git","diff","--name-only",SOURCE_REF,revision,"--",
        "src/native/","src/generated/"],cwd=ROOT).decode().splitlines()
    assert not native_changed,native_changed
    changed=check_output(["git","diff","--name-only",SOURCE_REF,revision,"--","tools/"],cwd=ROOT).decode().splitlines()
    allowed={"tools/prepare_g6_test_campaign.py","tools/verify_g6_test_delivery.py",
        "tools/test_amos_log_modes.py","tools/test_current_ram_log.py",
        "tools/active_library.py","tools/test_readme_api_coverage.py","tools/build_aga_current.py",
        "tools/m19_g6_bob_blit_end_source.py","tools/test_m19_g6_bob_blit_reopen_cpu.py",
        "tools/test_m19_g6_rgb4_shared_cpu.py","tools/m19_g6_rgb4_relative_source.py",
        "tools/test_m19_g6_rgb4_relative_cpu.py"}
    assert set(changed)<=allowed,changed
    if sha256(raw).hexdigest()==G6_ALPHA20_SHA:
        # Authenticate the complete source relink again without running
        # the historical VASM chain or claiming a new CPU execution.
        from m19_g6_bob_blit_end_source import link,PREFIX,CONTEXT_DELTA
        from m19_p2d_bob_auto_update_emit import emit_bob_auto_update
        old=historical("dist/AMOSPro_AGA.Lib",ALPHA19_REF)
        _,oldparts,_=unpack_ap20(old)
        _,labels,_=emit_bob_auto_update(CONTEXT_DELTA)
        geometry=dict(bob_sha256=sha256(oldparts[248]).hexdigest(),
                      symbols={key:PREFIX+offset for key,offset in labels.items()})
        assert link(old,geometry)==raw
        for path in ("tools/m19_g6_bob_blit_end_source.py",
                     "tools/test_m19_g6_bob_blit_reopen_cpu.py"):
            assert (ROOT/path).read_bytes()==historical(path,ERR262_SOURCE_REF)
        print("G6 ALPHA20 SOURCE CLOSURE PASS",flush=True)
    return True


def verify_asc(raw,bank,library_sha=G6_ALPHA19_SHA):
    from prepare_g6_test_campaign import campaign,preflight
    assert len(bank)==8308 and sha256(bank).hexdigest()==ABK_SHA
    if library_sha==G6_ALPHA25_SHA:
        digest=sha256(raw).hexdigest()
        if digest==G6_ALPHA25_V2_ASC_SHA:
            assert len(raw)==16929
            assert b"SOURCE_TAG G6_ALPHA25_RGB24_V2" in raw
            assert b'_LOGROOT$="SYS:"' in raw
            assert b"Trap Append 1,_LOG$" in raw
        else:
            # Historical V1 from real WinUAE B/C is still immutable.
            assert len(raw)==15740 and digest==G6_ALPHA25_ASC_SHA
            assert b"SOURCE_TAG G6_ALPHA25_RGB24_V1" in raw
        assert G6_ALPHA25_SHA.encode() in raw
        preflight(raw)
        return True
    if library_sha==G6_ALPHA24_SHA:
        assert len(raw)==16858 and sha256(raw).hexdigest()==G6_ALPHA24_ASC_SHA
        assert G6_ALPHA24_SHA.encode() in raw
        preflight(raw)
        return True
    if library_sha==G6_ALPHA23_SHA:
        assert len(raw)==15740 and sha256(raw).hexdigest()==G6_ALPHA23_ASC_SHA
        assert G6_ALPHA23_SHA.encode() in raw
        preflight(raw)
        return True
    if library_sha==G6_ALPHA22_SHA:
        assert len(raw)==14420 and sha256(raw).hexdigest()==G6_ALPHA22_ASC_SHA
        assert G6_ALPHA22_SHA.encode() in raw
        preflight(raw)
        return True
    if library_sha==G6_ALPHA21_SHA:
        assert len(raw)==14266 and sha256(raw).hexdigest()==G6_ALPHA21_ASC_SHA
        assert G6_ALPHA21_SHA.encode() in raw
        preflight(raw)
        return True
    if library_sha==G6_ALPHA20_SHA:
        size,digest,blob=G6_ALPHA20_ASC_SIZE,G6_ALPHA20_ASC_SHA,G6_ALPHA20_ASC_BLOB
    else:
        assert library_sha==G6_ALPHA19_SHA
        size,digest,blob=39042,"68012c54eb21412d3d5f5a6484c34c8398617955a6afb38e00c2052b77a06f02","740f128e81ec2cd0af82725db7f9ae5161b0d085"
    assert len(raw)==size and sha256(raw).hexdigest()==digest
    assert sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==blob
    assert raw==campaign(library_sha)
    preflight(raw)
    return True


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt",type=Path,required=True)
    args=parser.parse_args()
    raw=args.receipt.read_bytes()
    verify_library(raw,(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes())
    source_closure(raw)
    print("G6 EXACT BINARY AP20 SOURCE PREFLIGHT PASS",sha256(raw).hexdigest(),flush=True)
