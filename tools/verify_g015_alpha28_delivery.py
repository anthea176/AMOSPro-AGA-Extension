#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact alpha.28 authorized test delivery, no native execution or writes.

Source-linked combined candidate: CI 49417348315, exact strict campaign
preflight 49418433588, byte-identical read-only preparation 49486672671.
Do not infer B/C/D from these source/CPU receipts.
"""
from pathlib import Path
from struct import pack
from subprocess import check_output
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from compiler_relocation import GETP,RBSR,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from ap20_v2_island_dispatch import pc16_displacements
from verify_g015_alpha27_delivery import (
    verify_library as verify_alpha27, ALPHA27_SHA, ROOT, digest, blob_id,
)
from m19_g015_agpc_multiplane_emit import emit_agpc_multiplane_ap20
from prepare_g015_alpha28_bc_v2 import generate,ASC,LOW,PINS,V2_SHA,V2_BLOB,V2_BYTES
from amos_preflight import analyze_source

ALPHA28_SHA="393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9"
LIB_BLOB="99d6dd029f828e66bc14088e746a89d5f2405015"
ASC_SHA=V2_SHA
ASC_BLOB=V2_BLOB
LOW_SHA="77ee1421d60b3bb7964000c455d16460eadfae32850593c1b4b36cc19d369fcd"
LOW_BLOB="6d8735ae4dd1f5d097df4d6a39446d4f1a1d3152"
GOOD_BLOB="5260bb38bc85bfdb89969fc65dbfa73d83fdb934"
EXPECTED=dict(pf=55,pixels=76,cache_ok=78,cache_refused=16,open_close=11,swaps=20)

def historical_alpha27(root=ROOT):
    raw=check_output(["git","show","f25178a163e3c78ac49ae73e12ce9644d0189ad2:dist/AMOSPro_AGA_LAST_GOOD.Lib"],cwd=root)
    assert len(raw)==201184 and digest(raw)==ALPHA27_SHA and blob_id(raw)==GOOD_BLOB
    return raw

def verify_library(raw,protected,root=ROOT):
    # The lineage witness is fixed in Git, not the moving LAST_GOOD slot.
    prior=historical_alpha27(root)
    if digest(protected)==ALPHA28_SHA:
        assert protected==raw and blob_id(protected)==LIB_BLOB
    else:
        assert protected==prior
    verify_alpha27(prior,prior,root)
    assert len(raw)==203680 and digest(raw)==ALPHA28_SHA and blob_id(raw)==LIB_BLOB
    tok,parts,title=unpack_ap20(raw)
    oldtok,old,oldtitle=unpack_ap20(prior)
    assert title==oldtitle.replace(b"alpha.27",b"alpha.28")
    assert len(old)==260 and len(parts)==263
    assert all(parts[i]==old[i] for i in range(260) if i!=256)
    assert len(old[256])==1766 and len(parts[256])==2244
    assert parts[255]==RBSR+pack(">HH",256,0)+b"\x4e\x75"
    body,_=emit_agpc_multiplane_ap20()
    assert parts[260:]==[GETP,RBSR+pack(">HH",262,0)+b"\x4e\x75",DISPATCH_V2+body]
    row,=[r for r in walk_tokens(oldtok) if r["name"]=="aga cache blit"]
    assert row["function"]==208
    at=row["offset"]+2
    assert oldtok[at:at+2]==pack(">H",208)
    assert tok==oldtok[:at]+pack(">H",261)+oldtok[at+2:]
    links=pc16_displacements(parts)
    assert all(links[k]==v for k,v in pc16_displacements(old).items())
    assert len(links)==len(pc16_displacements(old))+1 and max(map(abs,links.values()))==6390
    audit=inspect(parse(raw))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    rows=[r for r in walk_tokens(tok) if r["signature"]]
    assert len(rows)==120 and len({r["name"] for r in rows})==119
    print("G015_ALPHA28_EXACT_LIBRARY_PASS",len(raw),digest(raw),LIB_BLOB,flush=True)
    return True

def verify_asc(raw):
    assert len(raw)==V2_BYTES and raw.isascii() and digest(raw)==ASC_SHA
    assert blob_id(raw)==ASC_BLOB
    source=raw.decode("ascii")
    assert "SOURCE_TAG G015_ALPHA28_RESIDUAL_V2" in source
    assert ALPHA28_SHA in source
    assert 'Print #1,"PRG_STATE ";_PRG;" RUN_MODE ";_MODE$' in source
    assert 'Print #1,"MEM EXPLICIT_DELTA CHIP ";Chip Free-_CHIP1;" FAST ";Fast Free-_FAST1' in source
    assert 'Print #1,"VIS_SEQUENCE ";_VIS_OK;" OPENED ";_OPENED;" CLOSED ";_CLOSED' in source
    assert "If _ERR=0 and _CLEAN_ERR=0 and _OPENED=11 and _CLOSED=11 and _CACHE_STAGED=3" in source
    assert source.count("Trap Load _FILE$,20")==3 and source.count("Erase 20")==4
    assert 'Print #1,"CHIP_BANKS_STAGED ";_CACHE_STAGED' in source
    for bank in (10,11,13):
        assert source.count(f"Trap Reserve As Chip Data {bank},360")==1
    assert 'Print #1,"CALL Aga Cache Blit(10,17,17,0) RC ";_RC;" EXPECT 1"' in source
    assert "If _PF_OK=55 and _PIXEL_OK=76 and _VIS_OK=2 and _SWAPS=20" in source
    assert "READY_FOR_END" not in source
    assert source.count("Aga Screen Open(")==11 and source.count("Aga Screen Close")==12
    assert '\nEnd\n\n_PIX1:\nData ' in source
    assert "Trap Open Out 1,_LOG$" in source and source.count("Trap Close 1")==1
    assert 'Print #1,"VERDICT PASS"' in source and 'Print #1,"VERDICT FAIL"' in source
    names=["G015_A28_UNKNOWN.TXT"]
    assert '_MODE$="UNKNOWN" : _LOG$="SYS:G015_A28_UNKNOWN.TXT"' in source
    for state,mode in ((0,"INTERPRETED"),(1,"RUNTIME"),(-1,"COMPILED")):
        name=f"G015_A28_{mode}.TXT"
        assert f'If _PRG={state}\n   _MODE$="{mode}" : _LOG$="SYS:{name}"\nEnd If' in source
        names.append(name)
    assert len(set(names))==4 and all(len(n)<=30 for n in names)
    return names

def verify_campaign(root=ROOT):
    current=Path(root)/"tests/current"
    assert [p.name for p in current.glob("*.asc")]==[ASC]
    raw=(current/ASC).read_bytes()
    low=(current/LOW).read_bytes()
    verify_asc(raw)
    assert len(low)==380 and digest(low)==LOW_SHA and blob_id(low)==LOW_BLOB
    assert all(blob_id((current/n).read_bytes())==pin for n,pin in PINS.items())
    generated,fixture,expected=generate()
    assert (raw,low,EXPECTED)==(generated,fixture,expected)
    assert not analyze_source(current/ASC,strict_target=True)
    print("G015_ALPHA28_EXACT_ASC_RESOURCES_PASS",len(raw),digest(raw),EXPECTED,flush=True)
    return True

if __name__=="__main__":
    verify_library((ROOT/"dist/AMOSPro_AGA.Lib").read_bytes(),
                   (ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes())
    verify_campaign()
