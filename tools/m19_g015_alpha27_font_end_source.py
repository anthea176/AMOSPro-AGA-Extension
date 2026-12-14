#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-linked alpha.27 font cleanup on the exact alpha.26 parent, RAM only.

The S2b reclaim source calls CloseScreen directly in p2g_end_close;
p2g_public_close already calls the R83 source-owned font close helper.
Assemble the original and revised four-byte call in their actual section
positions, including the complete existing helper as a source witness.
No disassembly-generated code, no change to the historical builders,
no Lib export or installation. The parent must have been reproduced by
the existing alpha25/P2e builder chain before this overlay can run.
"""
from hashlib import sha1, sha256
from pathlib import Path
from struct import unpack_from
from tempfile import TemporaryDirectory

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import repack_ap20, unpack_ap20
from build_m19_s2r_in_memory import assemble_bin

ROOT = Path(__file__).resolve().parents[1]
ALPHA26 = "3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be"
P2E = "0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe"
ALPHA14 = "e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7"
CORE = 145
HELPER = 0x52ca
END_DISPATCH, PUBLIC_DISPATCH = 0x128, 0x886
END, PUBLIC = 0xd00e, 0xd026
RECLAIM_SOURCE = ROOT / "src/native/m19_s2/M19_S2B_CLOSE_RECLAIM_MC68020.s"
HELPER_SOURCE = ROOT / "src/native/m19_p2d/M19_UNIT142_R83_HELPER_052CA_MC68020.s"


def pinned(path, blob):
    raw = path.read_bytes()
    assert sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest() == blob
    return raw.decode("ascii")


def branch_target(core, at, opcode):
    assert core[at:at+2] == opcode
    return at+2+unpack_from(">i", core, at+2)[0]


def source_call(vasm, core):
    reclaim = pinned(RECLAIM_SOURCE,"e72bc36e384d7911df38a77df70231f91af76889")
    helper = pinned(HELPER_SOURCE,"5105fb2762457961c0f17ea937c446aa3d02cbd2")
    old = "p2g_end_close:\n    jsr -66(a6)           ; Intuition CloseScreen, real BOOL in D0\n"
    public = "p2g_public_close:\n    bsr.l ENTRY_LEGACY_HELPER_052CA_00000\n"
    assert reclaim.count(old) == reclaim.count(public) == 1
    assert branch_target(core,END_DISPATCH,b"\x60\xff") == END
    assert branch_target(core,PUBLIC_DISPATCH,b"\x60\xff") == PUBLIC
    assert branch_target(core,PUBLIC,b"\x61\xff") == HELPER
    # The source-owned helper preserves A0/A2/A6, queries/releases the
    # R38-owned font, then forwards the actual CloseScreen BOOL in D0.
    # Place only labels for its external dependencies in a dummy section.
    # These zeros are NOT copied to the library.
    prefix = ("; AGA_NATIVE_MIN_CPU: MC68020\n"
              "    ds.b $52ae\nL_UNIT142_052AE:\n"
              "    ds.b $52ca-$52ae\n"+helper+
              "\nL_UNIT142_05302:\n    ds.b $56a6-$5302\n"
              "L_UNIT142_056A6:\n    ds.b $d00e-$56a6\n")
    new = "p2g_end_close:\n    bsr.w ENTRY_LEGACY_HELPER_052CA_00000\n"
    with TemporaryDirectory(prefix="aga_font_end_source_") as folder:
        work = Path(folder)
        master = work/"font_end.s"
        out = []
        for n, fragment in enumerate((old,new)):
            master.write_text(prefix+fragment,encoding="ascii")
            assembled = assemble_bin(vasm,work,master,"font_end_"+str(n)+".bin")
            assert len(assembled) == END+4
            assert assembled[HELPER:0x5302] == core[HELPER:0x5302]
            out.append(assembled[END:])
    assert out[0] == core[END:END+4] == b"\x4e\xae\xff\xbe"
    assert out[1] == b"\x61\x00\x82\xba"
    assert END+2+unpack_from(">h",out[1],2)[0] == HELPER
    return out[1]


def link(parent, reproduced_p2e, reference14, vasm):
    assert len(parent) == 201184 and sha256(parent).hexdigest() == ALPHA26
    assert sha256(reproduced_p2e).hexdigest() == P2E
    assert sha256(reference14).hexdigest() == ALPHA14
    tokens,parts,title = unpack_ap20(parent)
    oldtok,oldparts,oldtitle = unpack_ap20(reproduced_p2e)
    assert (tokens,parts) == (oldtok,oldparts)
    assert title == oldtitle.replace(b"alpha.25",b"alpha.26")
    core = parts[CORE]
    legacy = unpack_ap20(reference14)[1][142]
    assert len(parts)==260 and len(core)==65376
    for start,stop in ((0x118,0x138),(0x876,0x896),
                       (HELPER,0x5302),(END,PUBLIC+24)):
        assert core[start:stop] == legacy[start:stop]
    call = source_call(Path(vasm).resolve(),core)
    updated = list(parts)
    updated[CORE] = core[:END]+call+core[END+4:]
    delta = [i for i,(a,b) in enumerate(zip(core,updated[CORE])) if a!=b]
    assert delta == list(range(END,END+4))
    assert [i for i,(a,b) in enumerate(zip(parts,updated)) if a!=b] == [CORE]
    assert tuple(map(len,parts)) == tuple(map(len,updated))
    assert pc16_displacements(parts) == pc16_displacements(updated)
    assert title.count(b"alpha.26") == 2
    newtitle = title.replace(b"alpha.26",b"alpha.27")
    candidate = repack_ap20(parent,tokens,updated,newtitle)
    assert len(candidate) == len(parent)
    assert unpack_ap20(candidate) == (tokens,updated,newtitle)
    assert sum(a!=b for a,b in zip(parent,candidate)) == 6
    audit = inspect(parse(candidate))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    rows = [r for r in walk_tokens(tokens) if r["signature"]]
    assert len(rows)==120 and len({r["name"] for r in rows})==119
    print("G015_ALPHA27_FONT_END_SOURCE_LINK_PASS",
          {"candidate_sha256":sha256(candidate).hexdigest(),
           "bytes":len(candidate),"core":CORE,"site":hex(END),
           "helper":hex(HELPER),"old":"4eaeffbe","new":call.hex(),
           "native_bytes_changed":4,"title_bytes_changed":2,
           "api_signatures":120,"units":260,"core_free":65534-len(core),
           "bobs_free":65534-len(parts[248]),"no_installation":True},flush=True)
    return candidate
