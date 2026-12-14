#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact alpha27 source witness + combined AGPC/Playfield RAM candidate.
No installed library, historical sources or test assets are modified.
"""
import argparse
import tempfile
from pathlib import Path
from struct import pack
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_g015_agpc_in_memory import ROOT,active,build as build_agpc,digest
from build_m19_s3a2_in_memory import assemble_bin,without_graphics_ceiling
from build_m19_s3a1_close_split_in_memory import ROOT_AT

ENTRY,GROUP=255,256
SRC=ROOT/"src/native/m19_s2"

def build(parent,vasm):
    agpc,receipt=build_agpc(parent)
    assert receipt["sha256"]=="41cec73dc8f793932b06fc946e47ee3e637c202bb3e31de28028ce5d0587d3b6"
    tok,old,title=unpack_ap20(agpc)
    assert len(old)==263 and ROOT_AT==63334
    assert old[145][ROOT_AT:ROOT_AT+16]==bytes.fromhex("00000000414753490001001000000000")
    assert old[ENTRY]==RBSR+pack(">HH",GROUP,0)+b"\x4e\x75"
    row,=[r for r in walk_tokens(tok) if r["name"]=="aga sprite playfield"]
    assert row["function"]==ENTRY
    with tempfile.TemporaryDirectory(prefix="g015_playfield_") as tmp:
        work=Path(tmp);master=work/"playfield.s"
        prefix="PF_CELL_DELTA equ "+str(ROOT_AT-0x1c2)+"\n"
        source=without_graphics_ceiling((SRC/"M19_S2G_PLAYFIELD_MC68020.s").read_text())
        master.write_text(prefix+source)
        original=DISPATCH_V2+assemble_bin(vasm,work,master,"prior.bin")
        assert original==old[GROUP], "exact alpha27 Playfield source witness mismatch"
        master.write_text(prefix+(SRC/"M19_G015_PLAYFIELD_MC68020.s").read_text())
        revised=DISPATCH_V2+assemble_bin(vasm,work,master,"revised.bin")
        assert revised==DISPATCH_V2+assemble_bin(vasm,work,master,"revised-second.bin")
    parts=list(old);parts[GROUP]=revised
    assert 0<len(revised)<=65534
    links=pc16_displacements(parts)
    assert links==pc16_displacements(old)
    image=repack_ap20(agpc,tok,parts,title)
    assert unpack_ap20(image)==(tok,parts,title)
    audit=inspect(parse(image))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    rows=[r for r in walk_tokens(tok) if r["signature"]]
    assert len(rows)==120 and len({r["name"] for r in rows})==119
    return image,dict(bytes=len(image),sha256=digest(image),parent=digest(parent),
        growth=len(image)-len(parent),old_pf_bytes=len(original),new_pf_bytes=len(revised),
        units=len(parts),max_pc16=max(map(abs,links.values())),installable=False)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    args=p.parse_args()
    parent=active()
    image,receipt=build(parent,args.vasm.resolve())
    assert build(parent,args.vasm.resolve())==(image,receipt) and active()==parent
    print("G015_COMBINED_SOURCE_LINK_PASS",receipt,flush=True)
