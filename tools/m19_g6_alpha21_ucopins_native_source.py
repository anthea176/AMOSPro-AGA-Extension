#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private source-linked VASM experiment: UCopIns guard without LOF[558].

This never writes a Lib and is NOT an OS/DMA safety solution.
Only test fixtures can opt into G6_SIMULATED_PALETTE_PROFILE=1.
Default 0 => reject every Sprite call with active Copper, even valid
CopIns, because no trustworthy live OS BPLCON3/BPLCON4 profile exists.
Do not install, publish, or turn the fixture profile into an OS claim.
"""
from pathlib import Path
from unittest.mock import patch

import m19_g6_rgb4_relative_source as relative
import m19_g6_alpha21_on_span_source as on_span

G6_UCOPINS_GUARD = r"""
; AGA_NATIVE_MIN_CPU: MC68020
g6_attached:
    ; Ensure this 32-byte PIN was issued for this exact ViewPort.
    cmpa.l (a6),a0
    bne.w g6_revoke
    ; The original root-to-owner/screen checks precede this label.
    ; No fixed merged LOF prefix is used in this function.
    ; Corroborate the CopList and the published private receipt.
    move.l 20(a0),d0
    cmp.l 4(a6),d0
    bne.w g6_revoke
    ori.l #3,d0
    cmp.l 298(a0),d0
    bne.w g6_revoke
    movea.l 20(a0),a1
    moveq #11,d0
    bsr.w g6_span_a1
    beq.w g6_revoke
    tst.l (a1)
    bne.w g6_revoke
    move.l 4(a1),d0
    cmp.l 8(a6),d0
    bne.w g6_revoke
    cmp.l 8(a1),d0
    bne.w g6_revoke
    movea.l d0,a1
    moveq #31,d0
    bsr.w g6_span_a1
    beq.w g6_revoke
    tst.l (a1)
    bne.w g6_revoke
    cmpi.w #1024,30(a1)
    bne.w g6_revoke
    moveq #0,d3
    move.w 28(a1),d3
    cmpi.w #2,d3
    bcs.w g6_revoke
    cmpi.w #1023,d3
    bhi.w g6_revoke
    movea.l 12(a1),a2
    cmpa.l 12(a6),a2
    bne.w g6_revoke
    move.l d3,d0
    mulu.w #6,d0
    move.l a2,d1
    add.l d0,d1
    bcs.w g6_revoke
    cmp.l 16(a1),d1
    bne.w g6_revoke
    ; TypeOfMem endpoints protect this CPU read, NOT lifetime/DMA.
    movea.l a2,a1
    subq.l #1,d0
    bsr.w g6_span_a1
    beq.w g6_revoke
    ; The last item MUST be an explicit, intact 6-byte CEND.
    move.l d3,d0
    subq.l #1,d0
    mulu.w #6,d0
    movea.l a2,a1
    adda.l d0,a1
    cmpi.l #$00012710,(a1)
    bne.w g6_revoke
    cmpi.w #255,4(a1)
    bne.w g6_revoke
    ; Keep OS link identity checks to reject pointer relocation.
    ; Never examine an offset into the OS-produced LOF word stream.
    movea.l 16(a6),a3
    movea.l a3,a1
    move.l #159,d0
    bsr.w g6_span_a1
    beq.w g6_revoke
    movea.l 20(a6),a4
    movea.l a4,a1
    moveq #17,d0
    bsr.w g6_span_a1
    beq.w g6_revoke
    cmpa.l 34(a3),a4
    bne.w g6_revoke
    cmpa.l (a4),a0
    bne.w g6_revoke
    tst.l 8(a4)
    bne.w g6_revoke
    btst #2,17(a4)
    bne.w g6_revoke
    btst #2,159(a3)
    bne.w g6_revoke
    btst #2,33(a0)
    bne.w g6_revoke
    movea.l 24(a6),a1
    cmpa.l 4(a4),a1
    bne.w g6_revoke
    moveq #11,d0
    bsr.w g6_span_a1
    beq.w g6_revoke
    moveq #0,d0
    move.w 8(a1),d0
    cmpi.w #2,d0
    bcs.w g6_revoke
    cmpi.w #8192,d0
    bhi.w g6_revoke
    lsl.l #2,d0
    subq.l #1,d0
    movea.l 28(a6),a5
    cmpa.l 50(a3),a5
    bne.w g6_revoke
    cmpa.l 4(a1),a5
    bne.w g6_revoke
    movea.l a5,a1
    bsr.w g6_span_a1
    beq.w g6_revoke
    ; The ONLY native instruction-data parser is on extension-owned
    ; CopIns. D3 holds Count, including CEND; D1 is the DBRA index.
    move.l d3,d1
    subq.l #2,d1
    moveq #-1,d2
g6_uc_item:
    moveq #0,d0
    move.w (a2)+,d0
    beq.w g6_uc_move
    cmpi.w #1,d0
    bne.w g6_revoke
    moveq #0,d4
    move.w (a2)+,d4
    cmpi.w #255,d4
    bhi.w g6_revoke
    cmp.w 26(a0),d4
    bcc.w g6_revoke
    moveq #0,d5
    move.w (a2)+,d5
    cmpi.w #222,d5
    bhi.w g6_revoke
    btst #0,d5
    bne.w g6_revoke
    swap d4
    move.w d5,d4
    cmp.l d2,d4
    ble.w g6_revoke
    move.l d4,d2
    bra.w g6_uc_next
g6_uc_move:
    move.w (a2)+,d4
    cmpi.w #$180,d4
    bcs.w g6_revoke
    cmpi.w #$1be,d4
    bhi.w g6_revoke
    btst #0,d4
    bne.w g6_revoke
    move.w (a2)+,d5
    cmpi.w #$0fff,d5
    bhi.w g6_revoke
    ; Only a TEST-ATTESTED profile can permit COLOR00..COLOR15.
    ; NO real hardware register read or OS ownership guarantee exists.
    ifne G6_SIMULATED_PALETTE_PROFILE
    cmpi.w #$19e,d4
    bhi.w g6_revoke
    endc
g6_uc_next:
    dbra d1,g6_uc_item
    cmpi.l #$00012710,(a2)+
    bne.w g6_revoke
    cmpi.w #255,(a2)+
    bne.w g6_revoke
    ; Check for source position drift during the scan (not a lock).
    move.l d3,d0
    mulu.w #6,d0
    add.l 12(a6),d0
    cmpa.l d0,a2
    bne.w g6_revoke
    ifne G6_SIMULATED_PALETTE_PROFILE
    ; Positive result is ONLY for the explicitly mocked OS profile.
    moveq #0,d0
    bra.w g6_return
    else
    ; Unknown BPLCON3/BPLCON4 and OS Sprite ownership -> fail closed.
    bra.w g6_revoke
    endc
"""

def source_transform(source: str, simulated_palette_profile: bool) -> str:
    start = "g6_attached:\n"
    end = "g6_revoke:\n"
    assert source.count(start) == source.count(end) == 1
    before, after = source.split(start, 1)
    _, suffix = after.split(end, 1)
    transformed = (
        "G6_SIMULATED_PALETTE_PROFILE equ %d\n" %
        int(simulated_palette_profile) +
        before + G6_UCOPINS_GUARD.lstrip("\n") + end + suffix)
    assert transformed.count("g6_span_a1:") == 1
    assert transformed.count("g6_revoke:") == 1
    assert transformed.count("g6_uc_item:") == 1
    assert "addi.w #558" not in transformed and "g6_bank:" not in transformed
    assert "cmpi.w #8192,8(a1)" not in transformed
    return transformed


def build(vasm: Path, reference: Path, active: bytes, work: Path,
          *, simulated_palette_profile: bool = False):
    """Build from pinned source; never write private output outside temp work."""
    # The actual link consumes the assembled master, not the guard file.
    # Hook the source-linked original_link callback, AFTER relative_sprite_link
    # writes its source and BEFORE the pinned link assembles the master.
    original_relative_link = relative.relative_sprite_link
    patched = []

    def before_guard_link(z, folder, asm, v, original_link):
        def amended_original_link(z2, folder2, source, v2):
            assert Path(source).name == "g6_relative_guard.s", source
            raw = Path(source).read_text(encoding="ascii")
            revised = source_transform(raw, simulated_palette_profile)
            Path(source).write_text(revised, encoding="ascii")
            patched.append(Path(source).name)
            return original_link(z2, folder2, source, v2)
        return original_relative_link(z, folder, asm, v, amended_original_link)

    with patch.object(relative, "relative_sprite_link", before_guard_link), \
         patch.object(relative, "CORE_TAIL", on_span.hardened_tail()):
        binary, info, offsets = relative.build(
            vasm, reference, active, work)
    assert patched == ["g6_relative_guard.s"], patched
    info["simulated_palette_profile"] = simulated_palette_profile
    return binary, info, offsets
