#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""One alpha.22 source-linked G6 integration candidate, in RAM only.

Real MC68020/AP20 source relink of alpha.20: Copper On snapshots the
extension-owned 6-byte CopIns into Exec AllocMem, Sprite checks exact
content and current ViewPort/CopList ownership, Off/Clear/Close/End retire
the snapshot via Exec FreeMem. Supports Count 2..1023; no fixed LOF
prefix, no simulated BPLCON4 profile, no 320x256x8 restriction.

This is NOT a blanket lock against asynchronous Intuition or DMA, and
must not be installed without the existing B/C/D qualification process.
"""
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from
from unittest.mock import patch

from audit_ap20 import parse, inspect, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR, unpack_ap20, repack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from build_m19_s2b_close_in_memory import PATCHES
from build_m19_s2r_in_memory import branch_target, START, END

import m19_g6_rgb4_relative_source as base
import m19_g6_alpha21_on_span_source as span
import m19_g6_alpha21_ucopins_native_source as ucop


# A2 points at g6_pin in CORE. The first 32 bytes are unchanged and
# still preserve the source-authenticated VM identity/ABI. This adds one
# CPU-owned buffer pointer and its exact size, plus the 4-byte cursor captured at On.
MIRROR_FIELDS = """
g6_mirror:
    dc.l 0,0,0  ; mirror, allocation length, CopPtr at On
"""

# The caller owns G6 PIN and sees a nonzero ViewPort only after success.
# The Copper is already active when this code runs; failure leaves the
# existing On's public return unchanged but revokes permission for Sprite.
CAPTURE = """
; AGA_NATIVE_MIN_CPU: MC68020
g6_mirror_capture:
    lea 32(a2),a0
    tst.l (a0)
    bne.w g6_mirror_capture_bad
    movea.l 8(a2),a0
    moveq #0,d2
    move.l 16(a0),40(a2)
    move.w 28(a0),d2
    cmpi.w #2,d2
    bcs.w g6_mirror_capture_bad
    cmpi.w #1023,d2
    bhi.w g6_mirror_capture_bad
    mulu.w #6,d2
    move.l d2,d0
    moveq #0,d1
    movea.l 4.w,a6
    jsr -198(a6)
    tst.l d0
    beq.w g6_mirror_capture_bad
    lea 32(a2),a0
    move.l d0,(a0)
    move.l d2,4(a0)
    movea.l d0,a1
    movea.l 12(a2),a0
    move.l d2,d1
    lsr.l #1,d1
    subq.w #1,d1
g6_mirror_copy:
    move.w (a0)+,(a1)+
    dbra d1,g6_mirror_copy
    ; Independently re-read every word before publishing.
    movea.l 12(a2),a0
    movea.l 32(a2),a1
    move.l d2,d1
    lsr.l #1,d1
    subq.w #1,d1
g6_mirror_initial_check:
    cmpm.w (a0)+,(a1)+
    bne.w g6_mirror_capture_bad
    dbra d1,g6_mirror_initial_check
    moveq #1,d0
    rts
g6_mirror_capture_bad:
    bsr.w g6_mirror_release
    moveq #0,d0
    rts

; Takes A2=the 32-byte PIN, preserving all ordinary scratch registers.
; Idempotent. Forget the pointer BEFORE Exec FreeMem, so cleanup cannot
; double-free an old block if a caller retries after a failed Off/Close.
g6_mirror_release:
    clr.l 40(a2)
    movem.l d0-d1/a0-a1/a6,-(sp)
    lea 32(a2),a0
    movea.l (a0),a1
    move.l a1,d1
    beq.s g6_mirror_release_done
    clr.l (a0)
    move.l 4(a0),d0
    clr.l 4(a0)
    movea.l 4.w,a6
    jsr -210(a6)
g6_mirror_release_done:
    movem.l (sp)+,d0-d1/a0-a1/a6
    rts
"""

VERIFY = """
    bsr.w g6_verify_mirror
    tst.l d0
    beq.w g6_revoke
    moveq #0,d0
    bra.w g6_return
g6_verify_mirror:
    ; The structural UCopList/VP checks and source span have PASSED.
    ; Compare all 6*Count live bytes to the private On snapshot.
    ; This checks RGB4 drift even when its encoding remains valid.
    movem.l d1-d2/a0-a2,-(sp)
    lea 32(a6),a1
    movea.l (a1),a2
    move.l a2,d0
    beq.w g6_verify_mirror_bad
    move.l d3,d2
    mulu.w #6,d2
    cmp.l 4(a1),d2
    bne.w g6_verify_mirror_bad
    movea.l a2,a1
    move.l d2,d0
    subq.l #1,d0
    bsr.w g6_span_a1
    beq.w g6_verify_mirror_bad
    movea.l 12(a6),a0
    movea.l 32(a6),a1
    move.l d2,d1
    lsr.l #1,d1
    subq.w #1,d1
g6_verify_mirror_word:
    cmpm.w (a0)+,(a1)+
    bne.w g6_verify_mirror_bad
    dbra d1,g6_verify_mirror_word
    moveq #1,d0
    bra.s g6_verify_mirror_done
g6_verify_mirror_bad:
    moveq #0,d0
g6_verify_mirror_done:
    movem.l (sp)+,d1-d2/a0-a2
    rts
"""


def _section(source, a, b, alter):
    assert source.count(a) == source.count(b) == 1, (a, b)
    start, stop = source.index(a), source.index(b)
    assert start < stop, (a, b)
    return source[:start] + alter(source[start:stop]) + source[stop:]


def _replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def integrated_tail():
    s = span.hardened_tail()
    s = _replace_once(
        s, "g6_pin:\n    dc.l 0,0,0,0,0,0,0,0\n",
        "g6_pin:\n    dc.l 0,0,0,0,0,0,0,0\n" + MIRROR_FIELDS)

    # Guarded On preserves D2 across the new copy/allocation.
    original = "    movem.l d0-d1/a0-a4/a6,-(sp)\n"
    assert s.count(original) == 1
    s = s.replace(original, "    movem.l d0-d2/a0-a4/a6,-(sp)\n")
    restore = "    movem.l (sp)+,d0-d1/a0-a4/a6\n"
    assert s.count(restore) == 1
    s = s.replace(restore, "    movem.l (sp)+,d0-d2/a0-a4/a6\n")
    s = _replace_once(s, "    move.l a3,(a2)\n",
                      "    bsr.w g6_mirror_capture\n"
                      "    tst.l d0\n"
                      "    beq.w g6_no_pin\n"
                      "    move.l a3,(a2)\n")

    # Free stale snapshot on a new On, and on every successful Clear/Off.
    def release_before_original(block):
        assert block.count("    clr.l (a2)\n") == 1
        return block.replace("    clr.l (a2)\n",
                             "    clr.l (a2)\n"
                             "    bsr.w g6_mirror_release\n")
    for start, stop in (("g6_on:\n", "g6_clear:\n"),
                        ("g6_clear:\n", "g6_off:\n"),
                        ("g6_off:\n", "g6_busy:\n")):
        s = _section(s, start, stop, release_before_original)
    for start, stop in (("g6_close:\n", "g6_end:\n"),
                        ("g6_end:\n", "g6_init:\n")):
        def replace_close(b):
            old = ("    move.l a0,-(sp)\n"
                   "    lea g6_pin(pc),a0\n"
                   "    clr.l (a0)\n"
                   "    movea.l (sp)+,a0\n")
            new = ("    move.l a2,-(sp)\n"
                   "    lea g6_pin(pc),a2\n"
                   "    clr.l (a2)\n"
                   "    bsr.w g6_mirror_release\n"
                   "    movea.l (sp)+,a2\n")
            assert b.count(old) == 1
            return b.replace(old, new)
        s = _section(s, start, stop, replace_close)

    def replace_init(b):
        old = ("    move.l a0,-(sp)\n"
               "    lea g6_pin(pc),a0\n"
               "    clr.l (a0)\n"
               "    movea.l (sp)+,a0\n")
        new = ("    move.l a2,-(sp)\n"
               "    lea g6_pin(pc),a2\n"
               "    clr.l (a2)\n"
               "    bsr.w g6_mirror_release\n"
               "    movea.l (sp)+,a2\n")
        assert b.count(old) == 1
        return b.replace(old, new)
    s = _section(s, "g6_init:\n", "g6_tail_end:\n", replace_init)
    s = _replace_once(s, "g6_tail_end:\n", CAPTURE + "\ng6_tail_end:\n")
    assert s.count("g6_mirror_release:") == 1
    assert s.count("g6_mirror_capture:") == 1
    assert s.count("g6_pin:") == 1
    return s


def integrated_guard(source):
    text = ucop.source_transform(source, True)
    assert text.count("G6_SIMULATED_PALETTE_PROFILE equ 1\n") == 1
    text = text.replace("G6_SIMULATED_PALETTE_PROFILE equ 1\n",
                        "; AGA_NATIVE_MIN_CPU: MC68020\n")
    # Keep ALL public COLOR00..COLOR31 inputs; do not silently make the
    # general API a 16-color-only test. Conflicts with Sprite pens remain
    # a color-management issue, not a reason to take OS DMA ownership.
    fence = ("    ifne G6_SIMULATED_PALETTE_PROFILE\n"
             "    cmpi.w #$19e,d4\n"
             "    bhi.w g6_revoke\n"
             "    endc\n")
    text = _replace_once(text, fence, "")
    profile = ("    ifne G6_SIMULATED_PALETTE_PROFILE\n"
               "    ; Positive result is ONLY for the explicitly mocked OS profile.\n"
               "    moveq #0,d0\n"
               "    bra.w g6_return\n"
               "    else\n"
               "    ; Unknown BPLCON3/BPLCON4 and OS Sprite ownership -> fail closed.\n"
               "    bra.w g6_revoke\n"
               "    endc\n")
    text = _replace_once(text, profile, VERIFY)
    text = _replace_once(text, "    movea.l a6,a0\n    moveq #31,d0\n",
                         "    movea.l a6,a0\n    moveq #43,d0\n")
    # V2 graphics.library 40.24: cursor on CEND, MOVE uses low address
    # word $F180. The old model used end-exclusive and $0180. Do not
    # mask arbitrary addresses or normalize bytes in the mirror.
    text = _replace_once(text, "    cmp.l 16(a1),d1\n    bne.w g6_revoke\n", """
    move.l 16(a1),d4
    cmp.l 40(a6),d4
    bne.w g6_revoke
    cmp.l d4,d1
    beq.s g6_cursor_ok
    subq.l #6,d1
    cmp.l d4,d1
    bne.w g6_revoke
g6_cursor_ok:
""")
    text = _replace_once(text, "g6_uc_move:\n    move.w (a2)+,d4\n", """
g6_uc_move:
    move.w (a2)+,d4
    cmpi.w #$f180,d4
    bcs.s g6_color_offset
    subi.w #$f000,d4
g6_color_offset:
""")
    assert "G6_SIMULATED_PALETTE_PROFILE" not in text
    assert "addi.w #558" not in text
    assert text.count("g6_verify_mirror:") == 1
    return text


def _append_core(image, info, work, vasm):
    """Same source-qualified CORE retarget, allowing the additional
    owner-managed heap code within the established 2048-byte budget."""
    tok, groups, title = unpack_ap20(image)
    assert info["core_group"] == base.CORE
    assert info["lifecycle_group"] == base.LIFE
    assert info["root"] == base.ROOT_AT
    assert len(groups[base.CORE]) == base.PIN_AT
    core = groups[base.CORE]
    assert core[base.ROOT_AT:base.ROOT_AT+16] == bytes.fromhex(
        "00000000414753490001001000000000")
    assert core[base.INIT_TAIL:base.INIT_TAIL+8] == base.INIT_BYTES
    assert [site for site, _ in PATCHES] == [0x9d4, 0x9dc]
    close, end = [branch_target(core, site) for site, _ in PATCHES]
    assert START <= close < END and START <= end < END and close != end
    originals = {}
    for key, (_, body) in base.pairs().items():
        group, pos = base.route(tok, groups, key)
        assert group == base.CORE and core[pos:pos+len(body)] == body
        originals[key] = pos
    asm = work / "g6_alpha21_integrated_core.s"
    definitions = {
        "G6_ROOT_FROM_PIN": base.ROOT_AT - base.PIN_AT,
        "G6_ORIGINAL_CLEAR": originals["clear"] - base.PIN_AT,
        "G6_ORIGINAL_ON": originals["on"] - base.PIN_AT,
        "G6_ORIGINAL_OFF": originals["off"] - base.PIN_AT,
        "G6_ORIGINAL_CLOSE": close - base.PIN_AT,
        "G6_ORIGINAL_END": end - base.PIN_AT,
    }
    asm.write_text("".join("%s equ %d\n" % x for x in definitions.items())
                   + base.CORE_TAIL, encoding="ascii")
    raw = base.g.assemble_bin(vasm, work, asm, "g6_alpha21_integrated_core.bin")
    offsets = dict(zip(("clear", "on", "off", "close", "end", "init"),
                       (base.PIN_AT + x for x in unpack_from(
                           ">6I", raw, len(raw)-24))))
    tail = raw[:-24]
    assert tail[:base.PIN_BYTES] == bytes(base.PIN_BYTES)
    assert tail[base.PIN_BYTES:base.PIN_BYTES+12] == bytes(12)
    assert all(base.PIN_AT + base.PIN_BYTES <= x < base.PIN_AT+len(tail)
               and x % 2 == 0 for x in offsets.values())
    assert len(tail) <= 1024, len(tail)
    assert len(core)+len(tail) <= MAX_UNIT_BYTES
    revised = bytearray(core)
    for (site, _), key in zip(PATCHES, ("close", "end")):
        assert revised[site:site+2] == b"\x60\xff"
        assert revised[site+6:site+8] == b"\x4e\x71"
        revised[site:site+6] = base.bra_long(site, offsets[key])
    revised[base.INIT_TAIL:base.INIT_TAIL+6] = base.bra_long(
        base.INIT_TAIL, offsets["init"])
    assert revised[base.INIT_TAIL+6:base.INIT_TAIL+8] == base.INIT_BYTES[6:]
    restored = bytearray(revised)
    for site in (base.INIT_TAIL, *[site for site, _ in PATCHES]):
        restored[site:site+6] = core[site:site+6]
    assert restored == core
    parts = list(groups)
    parts[base.CORE] = bytes(revised)+tail
    for key in ("clear", "on", "off"):
        row, = [r for r in walk_tokens(tok)
                if r["name"] == "aga copper " + key and r["signature"]]
        index = row["function"]
        assert parts[index][:2] == RBSR
        assert unpack_from(">HH", parts[index], 2) == (
            base.CORE, originals[key]-len(DISPATCH_V2))
        parts[index] = (RBSR + pack(">HH", base.CORE,
                                   offsets[key]-len(DISPATCH_V2))
                        + parts[index][6:])
    info = dict(info)
    info["unit142"] = len(parts[base.CORE])
    info["lifecycle_pc16"] = [
        sum(map(len, parts[base.CORE:base.LIFE]))-site-2
        for site in info["lifecycle_sites"]]
    assert all(0 < x < 32766 and x % 2 == 0 for x in info["lifecycle_pc16"])
    links = pc16_displacements(parts)
    assert links == pc16_displacements(groups)
    native_growth = len(tail) + info["g6_delta"]
    assert native_growth <= 2048, ("G6_ALPHA22_BUDGET", native_growth)
    assert len(parts[base.CORE]) <= 65534
    assert b"alpha.20" in title
    title = title.replace(b"alpha.20", b"alpha.22")
    assert len(title) % 2 == 0
    result = repack_ap20(image, tok, parts, title)
    audit = inspect(parse(result))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    print("G6_ALPHA22_INTEGRATED_IMAGE", len(result),
          sha256(result).hexdigest(),
          "core growth", len(tail), "sprite growth", info["g6_delta"],
          "budget", native_growth, "reserve", 2048-native_growth,
          "PC16 max", max(map(abs, links.values())), flush=True)
    info["g6_core_growth"] = len(tail)
    info["g6_total_growth"] = native_growth
    return result, info, offsets


def build(vasm: Path, reference: Path, active: bytes, work: Path):
    """One private complete alpha.22 image, no production file output."""
    orig_link = base.relative_sprite_link
    patched = []

    def instrumented_link(z, folder, asm, v, original_link):
        def final_link(z2, folder2, source, v2):
            assert source.name == "g6_relative_guard.s"
            text = source.read_text(encoding="ascii")
            source.write_text(integrated_guard(text), encoding="ascii")
            patched.append(source.name)
            return original_link(z2, folder2, source, v2)
        return orig_link(z, folder, asm, v, final_link)

    with patch.object(base, "relative_sprite_link", instrumented_link), \
         patch.object(base, "CORE_TAIL", integrated_tail()), \
         patch.object(base, "append_core", _append_core):
        image, info, offsets = base.build(vasm, reference, active, work)
    assert patched == ["g6_relative_guard.s"], patched
    info["integrated_source"] = True
    return image, info, offsets
