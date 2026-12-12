#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G6: source-linked ViewPort-relative Copper Wait. RAM only."""
from hashlib import sha1, sha256
from pathlib import Path
from struct import unpack_from

import build_m7_copper_raster_r18 as r18
from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import RBSR, repack_ap20, unpack_ap20
from m68k_emit import Code, D, A, M, POST

PARENT = "d90c25fb4e007fa40ba7f66100912e96a5116b2200a76700a851e653db6ba1ac"
R18_BLOB = "188bbc81d17c2508b2b54ecfa78b5509277c3052"
# NDK intuition/screens.i and graphics/view.h: six pointers, then
# signed DWidth and DHeight. UCopIns is the sixth pointer.
SC_VIEWPORT = 44
SC_DHEIGHT = SC_VIEWPORT + 26
assert r18.SC_UCOPINS == SC_VIEWPORT + 20


def wait_pair():
    raw = Path(r18.__file__).read_bytes()
    assert sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == R18_BLOB
    original, labels = r18.emit_append("wait")
    # Locate the unchanged CopList checks by rebuilding the original prefix.
    old = Code()
    r18.start(old, pop_first=True)
    for reg, limit in ((D(4), 255), (D(5), 222)):
        old.imm("cmp", limit, reg)
        old.branch(2, "bad")
    r18.owned(old, require_unsealed=True)
    r18.gfx_base(old)
    old.labels.update(labels)
    assert original.startswith(old.out())

    c = Code()
    c.raw("48e7efee")
    c.move(D(3), D(5))
    c.move(POST(3), D(4))
    # MOVE.L An,D0 sets Z. Bypass the two redundant TST.L instructions.
    for ptr in (M(5, r18.STATE_PTR), M(4)):
        c.move(ptr, A(4))
        c.move(A(4), D(0))
        c.branch(7, "bad")
    c.word(0x7000)                       # MOVEQ #0,D0
    c.move(M(4, SC_DHEIGHT), D(0), "w")
    c.branch(11, "bad")                  # BMI: negative WORD height
    c.alu("cmp", D(0), 4)
    c.branch(4, "bad")                   # BCC: unsigned V >= height, incl. V < 0
    c.imm("cmp", 222, D(5))
    c.branch(2, "bad")
    r18.owned(c, require_unsealed=True)
    c.move(M(5, r18.STATE_PTR), A(0))
    c.move(M(0, 8), A(6))
    c.move(A(6), D(0))                   # Same Z as TST.L in R18 gfx_base
    c.branch(7, "bad")
    c.labels.update(labels)
    prefix = c.out()
    assert len(prefix) == len(old.out())
    revised = prefix + original[len(prefix):]
    assert len(revised) == len(original) == 362
    return original, revised


def locate(tokens, parts):
    row, = [r for r in walk_tokens(tokens)
            if r["name"] == "aga copper wait" and r["signature"]]
    stub = parts[row["function"]]
    assert stub[:2] == RBSR and stub[6:8] == b'\x4e\x75'
    group, offset = unpack_from(">HH", stub, 2)
    assert parts[group].startswith(DISPATCH_V2)
    return group, offset + len(DISPATCH_V2)


def relink(parent):
    tokens, parts, title = unpack_ap20(parent)
    old, new = wait_pair()
    group, start = locate(tokens, parts)
    end = start + len(old)
    body = parts[group]
    assert body[start:end] == old
    revised = list(parts)
    revised[group] = body[:start] + new + body[end:]
    assert pc16_displacements(parts) == pc16_displacements(revised)
    image = repack_ap20(parent, tokens, revised, title)
    assert len(image) == len(parent)
    assert unpack_ap20(image) == (tokens, revised, title)
    audit = inspect(parse(image))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    return image


def build(vasm, reference):
    from m19_g5_ficon_min_source import build as build_icons
    parent = build_icons(vasm, reference)
    assert len(parent) == 194956 and sha256(parent).hexdigest() == PARENT
    assert len(unpack_ap20(parent)[1]) == 257
    result = relink(parent)
    print("G6 WAIT RAM", len(result), sha256(result).hexdigest(), flush=True)
    return result
