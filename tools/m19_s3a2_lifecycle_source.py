#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2b opt-in lifecycle/display source overlays. No AP20 activation.

Channel 1 simple only. The actual Get must use the V39+ same-width guard.
Callers must independently qualify the palette and integrate the shared
v12 registry. The original source and all active artefacts are untouched.
"""
import re
from m19_s2f_clip_source import once
from m19_s3a1_lifecycle_source import blank_source as blank11, retire_source as retire11
from m19_s3a1_display_source import show as show11, frame as frame11
from m19_s3a1_display_source import sprite_retire as sprite_retire11

GUARD = 'M19_S3A2_POINTER_GUARD_MC68020.s'


def without_graphics_ceiling(source):
    """Remove only known redundant major-version refusals.

    Keep V39 API minimum, LVO/structure/extent and ownership checks.
    Preserve the V39-specific ATTACH workaround.
    """
    ceiling = (r'(?m)^    cmpi\.w #40,20\(a[05]\)\n'
               r'    bhi\.[sw] (?:s2d_b_acquire_bad|s2d_c_bad|s2d_c_no|p2i_no|pf_no|s2d_ext_bad)\n')
    fixed, count = re.subn(ceiling, '', source)
    assert count > 0, 'expected inherited version ceiling absent'
    assert not re.search(r'cmpi\.w #40,20\(a[05]\)', fixed)
    return fixed


def inactive_shf_fallback(source, *, retire=False):
    """Preserve mapped LOF, snapshot identity, ownership and retire fences.

    A NULL/unmapped SHF is permitted only with a readable progressive
    View, no short CprList and both LACE bits clear. The legacy path
    for two mapped starts is unchanged. No inactive SHF is dereferenced.
    """
    if retire:
        snapshot, reject, label = '4(a2)', 's2d_r_verify_no', 's3a2_r_shf_ok'
    else:
        snapshot, reject, label = '92(a3)', 's2d_c_no', 's3a2_x_shf_ok'
    before = (
        f'    move.l {snapshot},d0\n'
        '    cmp.l 54(a5),d0\n'
        f'    bne.w {reject}\n'
        '    movea.l d0,a0\n'
        '    moveq #1,d0\n'
        '    bsr.w s2d_c_span\n'
        '    tst.l d0\n'
        f'    beq.w {reject}\n'
    )
    after = before.rsplit(f'    beq.w {reject}\n',1)[0]+(
        f'    bne.w {label}\n'
        '    ; VBlank cannot select SHF in a proven progressive View.\n'
        '    btst #2,159(a5)\n'
        f'    bne.w {reject}\n'
        '    movea.l 34(a5),a0\n'
        '    moveq #17,d0\n'
        '    bsr.w s2d_c_span\n'
        '    tst.l d0\n'
        f'    beq.w {reject}\n'
        '    cmpa.l 34(a5),a0\n'
        f'    bne.w {reject}\n'
        '    tst.l 8(a0)\n'
        f'    bne.w {reject}\n'
        '    btst #2,17(a0)\n'
        f'    bne.w {reject}\n'
        '    btst #2,159(a5)\n'
        f'    bne.w {reject}\n'
        f'{label}:\n'
    )
    return once(source,before,after)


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
    return without_graphics_ceiling(s).replace(
        '    ; Restrict read-only private layout to independently audited versions.\n',
        '    ; Validate the actual GfxBase extent and API minimum.\n')


def retire_source():
    s = without_graphics_ceiling(once(retire11(), '    cmpi.l #2,d6\n    bcs.w s2d_c_no',
                            '    cmpi.l #1,d6\n    bcs.w s2d_c_no'))
    return inactive_shf_fallback(s,retire=True)


def show(s):
    return without_graphics_ceiling(once(show11(s), '    cmpi.l #2,d6\n    bcs.w s2d_c_bad',
                           '    cmpi.l #1,d6\n    bcs.w s2d_c_bad'))


def frame(s):
    s = without_graphics_ceiling(once(frame11(s), '    cmpi.l #2,d6\n    bcs.w s2d_c_no',
                            '    cmpi.l #1,d6\n    bcs.w s2d_c_no'))
    return inactive_shf_fallback(s)


def sprite_retire(s):
    s = without_graphics_ceiling(once(sprite_retire11(s), '    cmpi.l #2,d6\n    bcs.w s2d_c_no',
                                    '    cmpi.l #1,d6\n    bcs.w s2d_c_no'))
    return inactive_shf_fallback(s,retire=True)
