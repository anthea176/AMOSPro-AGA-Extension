#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2b opt-in lifecycle/display source overlays. No AP20 activation.

Channel 1 simple only. The actual Get must use the V39/V40 same-width guard.
Callers must independently qualify the palette and integrate the shared
v12 registry. The original source and all active artefacts are untouched.
"""
from m19_s2f_clip_source import once
from m19_s3a1_lifecycle_source import blank_source as blank11, retire_source as retire11
from m19_s3a1_display_source import show as show11, frame as frame11
from m19_s3a1_display_source import sprite_retire as sprite_retire11

GUARD = 'M19_S3A2_POINTER_GUARD_MC68020.s'


def blank_source(s):
    s = blank11(s)
    s = once(s, '    cmpi.l #2,d6\n    bcs.w s2d_b_acquire_bad',
                '    cmpi.l #1,d6\n    bcs.w s2d_b_acquire_bad')
    s = once(s, '    moveq #4,d7\n    move.l d7,24(a3)         ; sticky BEFORE any OS attempt\n    jsr -930(a6)',
                '    moveq #4,d7\n'
                '    cmpi.l #1,d6\n    bne.w s3a2_get_old\n'
                '    bsr.w AGSP_S3A2_GET_ONE\n    tst.l d1\n'
                '    bne.w s2d_b_acquire_bad\n    bra.w s3a2_get_checked\n'
                's3a2_get_old:\n'
                '    move.l d7,24(a3)         ; sticky BEFORE any OS attempt\n'
                '    jsr -930(a6)\ns3a2_get_checked:')
    return s


def retire_source():
    return once(retire11(), '    cmpi.l #2,d6\n    bcs.w s2d_c_no',
                            '    cmpi.l #1,d6\n    bcs.w s2d_c_no')


def show(s):
    return once(show11(s), '    cmpi.l #2,d6\n    bcs.w s2d_c_bad',
                           '    cmpi.l #1,d6\n    bcs.w s2d_c_bad')


def frame(s):
    return once(frame11(s), '    cmpi.l #2,d6\n    bcs.w s2d_c_no',
                            '    cmpi.l #1,d6\n    bcs.w s2d_c_no')


def sprite_retire(s):
    return once(sprite_retire11(s), '    cmpi.l #2,d6\n    bcs.w s2d_c_no',
                                    '    cmpi.l #1,d6\n    bcs.w s2d_c_no')
