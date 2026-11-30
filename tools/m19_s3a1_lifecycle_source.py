#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S3a.1 P2b.1: v11 blank/Get and Retire/Reclaim source overlays.

Reuse the qualified v10 V39/V40 OS contracts and compact retirement
body. No binary-derived native code. These fragments are not installed.
A simple uses relative receipt bit 0 for its physical channel 2..7.
15/31 remain publication phases; only attached has ownership bit 1.
The caller holds the v11 named borrow and proves complete registry
ownership, context, palette, allocation provenance and disjointness.
"""
import re
from pathlib import Path
from emit_m19_s2d_ext_close_slice import emit, section
from m19_s2f_clip_source import once

REPO=Path(__file__).resolve().parents[1]
S2=REPO/'src/native/m19_s2'
S3=REPO/'src/native/m19_s3'
BLANK='M19_S2D_EXT_BLANK_CHANNELS_MC68020.s'


def word_branches(s, namespace):
    # The source changes extend local distances. Explicit WORD branches
    # retain the same conditions and targets, independent of optimization.
    return re.sub(r'(?m)^([ \t]+b[a-z]+)\.s([ \t]+'+namespace+r'\w+)',r'\1.w\2',s)


def blank_source(source):
    for old,new in (
        ('    move.l d0,d7\n    lea S2D_B_TAG(a3),a1',
         '    move.l d0,d7\n    cmpi.l #2,d5\n    bne.w s3a_b_att_alloc\n'
         '    moveq #0,d1\n    bra.w s2d_b_alloc_return\n'
         's3a_b_att_alloc:\n    lea S2D_B_TAG(a3),a1'),
        ('    cmpi.l #2,d6\n    beq.s s2d_b_channel_ok\n'
         '    cmpi.l #4,d6\n    beq.s s2d_b_channel_ok\n'
         '    cmpi.l #6,d6\n    bne.w s2d_b_acquire_bad\n'
         's2d_b_channel_ok:\n    moveq #3,d0',
         '    cmpi.l #2,d6\n    bcs.w s2d_b_acquire_bad\n'
         '    cmpi.l #7,d6\n    bhi.w s2d_b_acquire_bad\n'
         '    moveq #1,d0\n    cmpi.l #2,d5\n    beq.w s2d_b_channel_ok\n'
         '    btst #0,d6\n    bne.w s2d_b_acquire_bad\n'
         '    moveq #3,d0\ns2d_b_channel_ok:'),
        ('    move.l 8(a3),d1\n    beq.w s2d_b_acquire_bad\n',
         '    move.l 8(a3),d1\n    cmpi.l #4,d5\n    beq.w s3a_b_att_ptr\n'
         '    tst.l d1\n    bne.w s2d_b_acquire_bad\n    bra.w s3a_b_tags\n'
         's3a_b_att_ptr:\n    tst.l d1\n    beq.w s2d_b_acquire_bad\n'),
        ('    cmp.l d0,d1\n    beq.w s2d_b_acquire_bad\n    movea.l sp,a1',
         '    cmp.l d0,d1\n    beq.w s2d_b_acquire_bad\n'
         's3a_b_tags:\n    movea.l sp,a1'),
        ('    btst d6,S2D_B_RESERVED(a5)\n    beq.w s2d_b_quarantine\n'
         '    ; The OS may have yielded',
         '    btst d6,S2D_B_RESERVED(a5)\n    beq.w s2d_b_quarantine\n'
         '    btst d6,S2D_B_SOFT(a5)\n    bne.w s2d_b_quarantine\n'
         '    cmpi.l #2,d5\n    beq.w s3a_b_success\n'
         '    ; The OS may have yielded'),
        ('    cmp.w 10(a2),d0\n    bne.s s2d_b_quarantine\n    moveq #1,d0',
         '    cmp.w 10(a2),d0\n    bne.s s2d_b_quarantine\n'
         's3a_b_success:\n    moveq #1,d0'),
    ):
        source=once(source,old,new)
    # The inherited comments describe a two-blank/two-Get ABI. Replace
    # only its introductory contract, not the audited V39 repair.
    first='    bra.w AGSP_S2D_ALLOC_BLANK_PAIR\n'
    source=section(source,first)
    source=('; AGA_NATIVE_MIN_CPU: MC68020\n'
            '; v11: same private entry names, simple allocates ONE blank,\n'
            '; returns D0=blank, D1=0; attached allocates both as before.\n'
            '; Get success state5 simple (one confirmed), state7 attached.\n'
            '; Failure/quarantine and width arbitration remain sticky.\n'
            '; Caller proves pinned receipt/allocations and live context.\n'+source)
    return word_branches(source,'s2d_b_')


def retire_source():
    s=emit(compact=True)
    for old,new in (
        ('s2d_r_state_ok:\n    move.l 12(a3),d4',
         's2d_r_state_ok:\n    bsr.w s3a_life_state\n    tst.l d0\n'
         '    beq.w s2d_c_no\n    move.l 12(a3),d4'),
        ('    cmpi.l #2,d6\n    beq.s s2d_r_channel\n'
         '    cmpi.l #4,d6\n    beq.s s2d_r_channel\n'
         '    cmpi.l #6,d6\n    bne.w s2d_c_no\ns2d_r_channel:',
         '    cmpi.l #2,d6\n    bcs.w s2d_c_no\n'
         '    cmpi.l #7,d6\n    bhi.w s2d_c_no\n'
         '    cmpi.l #2,d5\n    beq.w s2d_r_channel\n'
         '    btst #0,d6\n    bne.w s2d_c_no\ns2d_r_channel:'),
        ('    tst.l 8(a3)\n    beq.w s2d_c_no\n    tst.l 52(a3)',
         '    tst.l 52(a3)'),
        ('    beq.s s2d_r_require_att\n    tst.l 56(a3)',
         '    beq.s s2d_r_require_att\n    tst.l 8(a3)\n'
         '    bne.w s2d_c_no\n    tst.l 56(a3)'),
        ('s2d_r_require_att:\n    tst.l 56(a3)',
         's2d_r_require_att:\n    tst.l 8(a3)\n'
         '    beq.w s2d_c_no\n    tst.l 56(a3)'),
        ('    andi.l #3,d2\n    move.l 84(a3),d3',
         '    andi.l #3,d2\n    cmpi.l #2,d5\n    bne.w s3a_r_mask_kind\n'
         '    andi.l #1,d2\ns3a_r_mask_kind:\n    move.l 84(a3),d3'),
        ('    bsr.w s2d_r_one\n    tst.l d0\n    beq.s s2d_r_verify_no\n'
         '    moveq #1,d0',
         '    bsr.w s2d_r_one\n    tst.l d0\n    beq.s s2d_r_verify_no\n'
         '    cmpi.l #2,d5\n    beq.w s2d_r_verify_return\n'
         '    moveq #1,d0'),
    ):
        s=once(s,old,new)
    # State/journal checks are EXACTLY the common P2a policy, with local
    # labels in the Lifecycle unit. Do not copy the registry range walk:
    # scan proves all ranges before drain, and the per-receipt validator
    # retains its original span, alias, width and graphics checks.
    policy=(S3/'M19_S3A1_REGISTRY_CHECK_MC68020.s').read_text(encoding='ascii')
    state=section(policy,'s3a_reg_state:\n','; A2 borrowed root. Scan ALL known used descriptor/Chip/cache spans\n')
    state=state.replace('s3a_reg_','s3a_life_')
    return word_branches(s,'s2d_r_')+'\n'+state
