#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private G6 On-receipt span hardening experiment; never writes a Lib.

Build only through the authenticated m19_g6_rgb4_relative_source link.
Checks addressability of the OS structures before dereferencing pointers
while publishing PIN. It does NOT prove concurrent lifetime, OS ownership,
Copper layout independence, or DMA safety.
"""
from unittest.mock import patch

import m19_g6_rgb4_relative_source as relative_source

# Preserve original On dispatch and its ABI. Only the successful path to
# publishing the private PIN changes. These source anchors are exclusive.
ON_GUARDED = r"""
    movem.l d0-d1/a0-a4/a6,-(sp)
    ; AmigaOS-derived State and Screen. Do not dereference an unchecked
    ; non-NULL pointer, including after a successful RethinkDisplay.
    movea.l 456(a5),a4
    movea.l a4,a1
    moveq #11,d1
    bsr.w g6_on_span
    tst.l d0
    beq.w g6_no_pin
    movea.l (a4),a3
    movea.l 8(a4),a6
    movea.l a3,a1
    move.l #345,d1
    bsr.w g6_on_span
    tst.l d0
    beq.w g6_no_pin
    movea.l a6,a1
    moveq #53,d1
    bsr.w g6_on_span
    tst.l d0
    beq.w g6_no_pin
    lea 44(a3),a3
    lea g6_pin(pc),a2
    move.l 20(a3),d0
    beq.w g6_no_pin
    move.l d0,4(a2)
    movea.l d0,a0
    movea.l a0,a1
    moveq #11,d1
    bsr.w g6_on_span
    tst.l d0
    beq.w g6_no_pin
    move.l 4(a0),d0
    beq.w g6_no_pin
    move.l d0,8(a2)
    movea.l d0,a0
    movea.l a0,a1
    moveq #31,d1
    bsr.w g6_on_span
    tst.l d0
    beq.w g6_no_pin
    move.l 12(a0),d0
    beq.w g6_no_pin
    move.l d0,12(a2)
    movea.l d0,a1
    moveq #0,d1
    bsr.w g6_on_span
    tst.l d0
    beq.w g6_no_pin
    move.l a6,16(a2)
    move.l 34(a6),d0
    beq.w g6_no_pin
    move.l d0,20(a2)
    movea.l d0,a0
    movea.l a0,a1
    moveq #9,d1
    bsr.w g6_on_span
    tst.l d0
    beq.w g6_no_pin
    move.l 4(a0),d0
    beq.w g6_no_pin
    move.l d0,24(a2)
    movea.l d0,a1
    moveq #11,d1
    bsr.w g6_on_span
    tst.l d0
    beq.w g6_no_pin
    move.l 50(a6),d0
    beq.w g6_no_pin
    move.l d0,28(a2)
    movea.l d0,a1
    moveq #3,d1
    bsr.w g6_on_span
    tst.l d0
    beq.w g6_no_pin
    ; The final store alone publishes the receipt.
    move.l a3,(a2)
g6_no_pin:
    movem.l (sp)+,d0-d1/a0-a4/a6
g6_on_return:
    rts
; TypeOfMem validates both endpoints, not an allocation or lock.
; In: A1=first byte, D1=last offset. Preserves caller D1/D2/A0/A1/A6.
; Exec may trash D0/D1/A0/A1; do not assume these survive JSR.
g6_on_span:
    movem.l d1-d2/a0-a1/a6,-(sp)
    move.l d1,d2
    ; A mapped but odd address is not safe for WORD/LONG structures on 68k.
    move.l a1,d0
    btst #0,d0
    bne.s g6_on_span_bad
    movea.l 4.w,a6
    jsr -534(a6)
    tst.l d0
    beq.s g6_on_span_bad
    move.l 12(sp),d0
    add.l d2,d0
    bcs.s g6_on_span_bad
    movea.l d0,a1
    jsr -534(a6)
    tst.l d0
    beq.s g6_on_span_bad
    moveq #1,d0
    bra.s g6_on_span_done
g6_on_span_bad:
    moveq #0,d0
g6_on_span_done:
    movem.l (sp)+,d1-d2/a0-a1/a6
    rts
"""


def hardened_tail():
    original = relative_source.CORE_TAIL
    start = "    movem.l d0-d1/a0-a2/a6,-(sp)\n    movea.l 456(a5),a0\n"
    end = "g6_clear:\n"
    assert original.count(start) == original.count(end) == 1
    i, j = original.index(start), original.index(end)
    changed = original[:i] + ON_GUARDED.lstrip("\n") + original[j:]
    # The longer guarded success path exceeds signed 8-bit branch reach.
    # Preserve the same condition and return target using a WORD branch.
    short = "    bne.s g6_on_return\n"
    assert changed.count(short) == 1
    changed = changed.replace(short, "    bne.w g6_on_return\n")
    assert changed.count("g6_on_span:") == 1
    assert changed.count("g6_pin:") == 1
    assert changed.count("g6_no_pin:") == 1
    return changed


def build(vasm, reference, active, work):
    with patch.object(relative_source, "CORE_TAIL", hardened_tail()):
        return relative_source.build(vasm, reference, active, work)
