#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Opt-in G4 public Sprite source adapter for S3a.2 alpha.14 ancestry.

Transform SOURCE copies after the verified S3a.2 overlays. Historical
builders/sources and the active Lib are never written. Not an AMOS runtime
or Compiler qualification. ColorMap must contain Sprite colors 16..31.
HAM/EHB/dual-playfield modes remain fail-closed pending their own checks.
"""

def replace_once(source: str, old: str, new: str) -> str:
    n = source.count(old)
    if n != 1:
        raise ValueError(f'G4 source ancestry mismatch: expected one, got {n}: {old[:80]!r}')
    return source.replace(old,new,1)


def pointer_guard(source: str) -> str:
    """Keep the complete S3a.2 channel-1 proof on variable ViewPorts.

    The private ViewPort has already passed the exact pointer and span
    checks in s3a2_pg_common. Its dimensions must remain within the same
    signed-WORD geometry domain as the validated G4 State. The caller
    checks their equality with State before entering this OS proof.
    No mode, Copper, palette, reservation or width-ownership guard changes.
    """
    return replace_once(source,
        '    cmpi.w #320,24(a4)\n'
        '    bne.w s3a2_pg_no\n'
        '    cmpi.w #256,26(a4)\n'
        '    bne.w s3a2_pg_no\n',
        '    moveq #0,d0\n'
        '    move.w 24(a4),d0\n'
        '    cmpi.w #16,d0\n'
        '    bcs.w s3a2_pg_no\n'
        '    cmpi.w #32767,d0\n'
        '    bhi.w s3a2_pg_no\n'
        '    move.w 26(a4),d0\n'
        '    ble.w s3a2_pg_no\n')

# State+12/+16/+20: dimensions and color count. ViewPort+24/+26:
# DWidth/DHeight; +32 Modes, +20 user Copper. ColorMap+2 Count.
# $5000=EXTENDED_MODE|SPRITES, not an exact display mode identity.
MODE = '''p2i_display_mode:
    move.l #-114,I_PHASE(a2)
    movem.l d1-d3,-(sp)
    movea.l I_STATE(a2),a0
    move.l 12(a0),d1
    cmpi.l #16,d1
    bcs.w g4_mode_fail
    cmpi.l #32767,d1
    bhi.w g4_mode_fail
    move.l 16(a0),d2
    tst.l d2
    beq.w g4_mode_fail
    cmpi.l #32767,d2
    bhi.w g4_mode_fail
    move.l 20(a0),d3
    cmpi.l #2,d3
    bcs.w g4_mode_fail
    cmpi.l #256,d3
    bhi.w g4_mode_fail
    move.l d3,d0
    subq.l #1,d0
    and.l d3,d0
    bne.w g4_mode_fail
    move.l #-115,I_PHASE(a2)
    movea.l I_VP(a2),a0
    moveq #0,d0
    move.w 24(a0),d0
    cmp.l d1,d0
    bne.w g4_mode_fail
    moveq #0,d0
    move.w 26(a0),d0
    cmp.l d2,d0
    bne.w g4_mode_fail
    move.w 32(a0),d0
    andi.w #$5000,d0
    cmpi.w #$5000,d0
    bne.w g4_mode_fail
    move.w 32(a0),d0
    andi.w #$0cc0,d0
    bne.w g4_mode_fail
    tst.l 20(a0)
    bne.w g4_mode_fail
    move.l #-116,I_PHASE(a2)
    movea.l 4(a0),a0
    moveq #52,d0
    bsr.w AGSP_I_SPAN
    tst.l d0
    beq.w g4_mode_fail
    cmpi.b #2,1(a0)
    bne.w g4_mode_fail
    moveq #0,d0
    move.w 2(a0),d0
    cmpi.l #32,d0
    bcs.w g4_mode_fail
    cmp.l d3,d0
    bcs.w g4_mode_fail
    move.l a0,I_CM(a2)
    moveq #1,d0
    bra.s g4_mode_return
g4_mode_fail:
    moveq #0,d0
g4_mode_return:
    movem.l (sp)+,d1-d3
    rts
'''

# Do not leave a saved A1 on the stack on the rejecting path.
NOW = '''    move.l a1,-(sp)
    movea.l I_STATE(a2),a1
    moveq #0,d0
    move.w 24(a0),d0
    cmp.l 12(a1),d0
    bne.w g4_now_bad
    moveq #0,d0
    move.w 26(a0),d0
    cmp.l 16(a1),d0
    bne.w g4_now_bad
    move.w 32(a0),d0
    andi.w #$5000,d0
    cmpi.w #$5000,d0
    bne.w g4_now_bad
    move.w 32(a0),d0
    andi.w #$0cc0,d0
    bne.w g4_now_bad
    movea.l (sp)+,a1
    bra.s g4_now_ok
g4_now_bad:
    movea.l (sp)+,a1
    bra.w p2i_no
g4_now_ok:
'''

def public(source: str) -> str:
    """Apply after historical S3a.2 public and S2j source overlays."""
    source = replace_once(source,
        'K_G_IN equ 504\nK_G_OUT equ 548\nI_FRAME equ 580',
        'K_G_IN equ 504\nK_G_OUT equ 556\nI_FRAME equ 588')
    i = source.index('p2i_display_mode:\n')
    j = source.index('p2k_root_reason:\n',i)
    old = source[i:j]
    if not all(p in old for p in (
            'cmpi.l #320,12(a0)', 'cmpi.l #256,16(a0)',
            'cmpi.l #256,20(a0)', 'cmpi.w #$5000,32(a0)',
            'cmpi.w #256,2(a0)')):
        raise ValueError('G4 display mode ancestor is not S3a.2')
    source = source[:i] + MODE + source[j:]
    return replace_once(source,
        '    cmpi.w #320,24(a0)\n    bne.w p2i_no\n'
        '    cmpi.w #256,26(a0)\n    bne.w p2i_no\n'
        '    cmpi.w #$5000,32(a0)\n    bne.w p2i_no\n',NOW)

def geometry_public(source: str) -> str:
    """After qualified S3a.2 geometry overlay; depends on G4 52B kernel."""
    source=replace_once(source,
        '    move.l #320,G_R(a0)\n    move.l #256,G_B(a0)\n    movea.l I_ROOT(a2),a4',
        '    movea.l I_STATE(a2),a4\n'
        '    move.l 12(a4),G_SW(a0)\n    move.l 16(a4),G_SH(a0)\n'
        '    move.l 12(a4),G_R(a0)\n    move.l 16(a4),G_B(a0)\n'
        '    movea.l I_ROOT(a2),a4')
    source=replace_once(source,'    cmpi.l #320,d2\n    bhi.w p2i_no',
                               '    cmp.l G_SW(a0),d2\n    bhi.w p2i_no')
    source=replace_once(source,'    cmpi.l #256,d3\n    bhi.w p2i_no',
                               '    cmp.l G_SH(a0),d3\n    bhi.w p2i_no')
    source=replace_once(source,
        '    bsr.w s2j_normalize\n    tst.l d0\n    beq.w p2i_end\n'
        '    bsr.w p2i_context\n    tst.l d0\n    beq.w p2i_end\n'
        '    bsr.w p2i_display_mode\n    tst.l d0\n    beq.w p2i_end\n'
        '    bsr.w s2d_pub_context_now\n    tst.l d0\n    beq.w p2i_end',
        '    bsr.w p2i_context\n    tst.l d0\n    beq.w p2i_end\n'
        '    bsr.w p2i_display_mode\n    tst.l d0\n    beq.w p2i_end\n'
        '    bsr.w s2d_pub_context_now\n    tst.l d0\n    beq.w p2i_end\n'
        '    bsr.w s2j_normalize\n    tst.l d0\n    beq.w p2i_end')
    source=replace_once(source,
        's2j_normalize_rect:\n    tst.l d4',
        's2j_normalize_rect:\n    movea.l I_STATE(a2),a0\n    tst.l d4')
    source=replace_once(source,'    cmpi.l #320,d2\n    bge.w s2j_norm_empty',
                               '    cmp.l 12(a0),d2\n    bge.w s2j_norm_empty')
    source=replace_once(source,'    cmpi.l #256,d3\n    bge.w s2j_norm_empty',
                               '    cmp.l 16(a0),d3\n    bge.w s2j_norm_empty')
    source=replace_once(source,'    cmpi.l #320,d4\n    ble.w s2j_norm_bottom\n    move.l #320,d4',
                               '    cmp.l 12(a0),d4\n    ble.w s2j_norm_bottom\n    move.l 12(a0),d4')
    source=replace_once(source,'    cmpi.l #256,d5\n    ble.w s2j_norm_pack\n    move.l #256,d5',
                               '    cmp.l 16(a0),d5\n    ble.w s2j_norm_pack\n    move.l 16(a0),d5')
    # No-active registry has a valid State from p2i_context, but used to
    # skip display_mode. It must revalidate numerical geometry itself.
    return replace_once(source,
        '    move.l #320,G_R(a0)\n    move.l #256,G_B(a0)\n    bsr.w s2j_intersect',
        '    movea.l I_STATE(a2),a4\n'
        '    move.l 12(a4),d0\n    cmpi.l #16,d0\n    bcs.w s2j_no_active_bad\n'
        '    cmpi.l #32767,d0\n    bhi.w s2j_no_active_bad\n'
        '    move.l 16(a4),d1\n    tst.l d1\n    beq.w s2j_no_active_bad\n'
        '    cmpi.l #32767,d1\n    bhi.w s2j_no_active_bad\n'
        '    move.l d0,G_SW(a0)\n    move.l d1,G_SH(a0)\n'
        '    move.l d0,G_R(a0)\n    move.l d1,G_B(a0)\n'
        '    movea.l I_ROOT(a2),a4\n'
        '    move.l W_G_LIMITLR(a4),d0\n'
        '    move.l W_G_LIMITTB(a4),d1\n'
        '    bsr.w s2j_intersect')

def sprite_desc(source: str) -> str:
    """Use the same State dimensions as S2j for published origins."""
    source=replace_once(source,'    move.l #320,d1\n    sub.l d4,d1',
        '    movea.l I_STATE(a2),a0\n    move.l 12(a0),d1\n'
        '    sub.l d4,d1\n    bmi.w s2k_sd_bad')
    return replace_once(source,'    move.l #256,d6\n    sub.l d5,d6',
        '    movea.l I_STATE(a2),a0\n    move.l 16(a0),d6\n'
        '    sub.l d5,d6\n    bmi.w s2k_sd_bad')


def first_show(source: str) -> str:
    """Generalize historical first publication and private context guards.

    The caller has already checked the AGA State/ViewPort geometry. The
    pinned receipt's ViewPort pointer is revalidated by s2d_c_span before
    its size is used; do not read an unvalidated or foreign pointer.
    The Sprite native height <=256 and 16/32/64 widths remain unchanged.
    Keep the OS vectors and ownership/neutrality checks. Hidden placement
    follows the validated ViewPort, including signed-WORD coordinate limits.
    """
    source=replace_once(source,
        's2d_c_width_ok:\n'
        '    move.l #320,d0\n'
        '    sub.l d4,d0\n'
        '    cmp.l d0,d2\n'
        '    bhi.w s2d_c_bad',
        's2d_c_width_ok:\n'
        '    movea.l 36(a3),a0\n'
        '    moveq #40,d0\n'
        '    bsr.w s2d_c_span\n'
        '    tst.l d0\n'
        '    beq.w s2d_c_bad\n'
        '    moveq #0,d0\n'
        '    move.w 24(a0),d0\n'
        '    cmp.l d4,d0\n'
        '    bcs.w s2d_c_bad\n'
        '    sub.l d4,d0\n'
        '    cmp.l d0,d2\n'
        '    bhi.w s2d_c_bad')
    # A0 still points to the pinned, span-checked ViewPort. No calls
    # or A0 writes occur between the width and height guard.
    source=replace_once(source,
        '    move.l #256,d0\n'
        '    sub.l d7,d0\n'
        '    cmp.l d0,d3\n'
        '    bhi.w s2d_c_bad',
        '    moveq #0,d0\n'
        '    move.w 26(a0),d0\n'
        '    cmp.l d7,d0\n'
        '    bcs.w s2d_c_bad\n'
        '    sub.l d7,d0\n'
        '    cmp.l d0,d3\n'
        '    bhi.w s2d_c_bad')
    source=replace_once(source,
        '    cmpi.w #320,24(a0)\n'
        '    bne.w s2d_c_no\n'
        '    cmpi.w #256,26(a0)\n'
        '    bne.w s2d_c_no\n'
        '    cmpi.w #$5000,32(a0)\n'
        '    bne.w s2d_c_no',
        '    moveq #0,d0\n'
        '    move.w 24(a0),d0\n'
        '    cmpi.l #16,d0\n'
        '    bcs.w s2d_c_no\n'
        '    cmpi.l #32767,d0\n'
        '    bhi.w s2d_c_no\n'
        '    moveq #0,d0\n'
        '    move.w 26(a0),d0\n'
        '    tst.l d0\n'
        '    beq.w s2d_c_no\n'
        '    cmpi.l #32767,d0\n'
        '    bhi.w s2d_c_no\n'
        '    move.w 32(a0),d0\n'
        '    andi.w #$5000,d0\n'
        '    cmpi.w #$5000,d0\n'
        '    bne.w s2d_c_no\n'
        '    move.w 32(a0),d0\n'
        '    andi.w #$0cc0,d0\n'
        '    bne.w s2d_c_no')
    # V40 simplesprites.asm 39.41 (blob 9795ab23dfb810f04511002fc05d20df48203027):
    # MoveSprite stores ss_y as WORD and hides only when signed y>DHeight,
    # or when (y >> LACE) + ss_height is negative (lines 1467..1478).
    # DHeight+1 preserves the historical 257 on a 256-line ViewPort.
    # At DHeight=32767, use -2*image_height-1, which also hides the shorter
    # blank and an attached partner, with or without LACE, without overflow.
    # Callers already validated/pinned VP and image_height in 1..256.
    # Preserve A0: hidden_refs still needs its Copper witness afterwards.
    source=replace_once(source,
        's2d_c_hide:\n'
        '    movea.l 36(a3),a0\n'
        '    moveq #0,d0\n'
        '    move.l #257,d1\n'
        '    jsr -426(a6)\n'
        '    rts',
        's2d_c_hide:\n'
        '    movea.l 36(a3),a0\n'
        '    bsr.w g4_hidden_y\n'
        '    move.l d0,d1\n'
        '    moveq #0,d0\n'
        '    jsr -426(a6)\n'
        '    rts\n'
        'g4_hidden_y:\n'
        '    move.l a0,-(sp)\n'
        '    movea.l 36(a3),a0\n'
        '    moveq #0,d0\n'
        '    move.w 26(a0),d0\n'
        '    addq.l #1,d0\n'
        '    cmpi.l #32767,d0\n'
        '    bls.s g4_hidden_y_return\n'
        '    move.l 60(a3),d0\n'
        '    add.l d0,d0\n'
        '    addq.l #1,d0\n'
        '    neg.l d0\n'
        'g4_hidden_y_return:\n'
        '    movea.l (sp)+,a0\n'
        '    rts')
    for register in ('a4','a2'):
        source=replace_once(source,
            f'    cmpi.w #257,8({register})\n'
            '    bne.w s2d_c_no',
            '    bsr.w g4_hidden_y\n'
            f'    cmp.w 8({register}),d0\n'
            '    bne.w s2d_c_no')
    return source


def frame(source: str) -> str:
    """G4 physical Sprite move/exchange uses current validated ViewPort size.

    Keep hardware sprite Height<=256 and 16/32/64 widths. The alpha.14
    S2d exchange and move paths call s2d_x_geometry with a pinned receipt.
    Preserve D1/A0 around the new ViewPort lookup; do not modify OS or DMA.
    """
    return replace_once(source,
        's2d_x_geometry:\n'
        '    move.l d4,d0\n'
        '    lsl.l #4,d0\n'
        '    neg.l d0\n'
        '    addi.l #320,d0\n'
        '    cmp.l d0,d2\n'
        '    bhi.w s2d_c_no\n'
        '    move.l #256,d0\n'
        '    sub.l d7,d0\n'
        '    cmp.l d0,d3\n'
        '    bhi.w s2d_c_no\n'
        '    moveq #1,d0\n'
        '    rts',
        's2d_x_geometry:\n'
        '    movem.l d1/a0,-(sp)\n'
        '    movea.l 36(a3),a0\n'
        '    moveq #40,d0\n'
        '    bsr.w s2d_c_span\n'
        '    tst.l d0\n'
        '    beq.w g4_xgeo_bad\n'
        '    moveq #0,d1\n'
        '    move.w 24(a0),d1\n'
        '    cmpi.l #16,d1\n'
        '    bcs.w g4_xgeo_bad\n'
        '    cmpi.l #32767,d1\n'
        '    bhi.w g4_xgeo_bad\n'
        '    move.l d4,d0\n'
        '    lsl.l #4,d0\n'
        '    sub.l d0,d1\n'
        '    bcs.w g4_xgeo_bad\n'
        '    cmp.l d1,d2\n'
        '    bhi.w g4_xgeo_bad\n'
        '    moveq #0,d0\n'
        '    move.w 26(a0),d0\n'
        '    tst.l d0\n'
        '    beq.w g4_xgeo_bad\n'
        '    cmpi.l #32767,d0\n'
        '    bhi.w g4_xgeo_bad\n'
        '    sub.l d7,d0\n'
        '    bcs.w g4_xgeo_bad\n'
        '    cmp.l d0,d3\n'
        '    bhi.w g4_xgeo_bad\n'
        '    moveq #1,d0\n'
        '    bra.s g4_xgeo_return\n'
        'g4_xgeo_bad:\n'
        '    moveq #0,d0\n'
        'g4_xgeo_return:\n'
        '    movem.l (sp)+,d1/a0\n'
        '    rts')
