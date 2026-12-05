#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Close-only audit of a retired lower pair with live upper records.

The public mode/low parent is rebuilt and authenticated before applying
this source delta. State10 is NOT a live/public mutation permission.
Only positive native CloseScreen may dispose the retained CHIP blocks.
"""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import m19_s3a3_close_source as close
import m19_s3a3_public_mode_source as public
import m19_s3a3_logical_source as logical
from m19_s3a3_v14_checkpoint import linked
from m19_s2f_clip_source import once
from compiler_relocation import unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_s2k_gate_identity import identity

PARENT_SHA=close.PARENT_SHA
QUALIFIED_SHA='f734b2b5f7de030ea97bca072707c9977e916db493c5dddb42be56ab7b0e8766'
STAGE='I3c-retired-close'
TITLE=close.TITLE
CORE_LABELS=close.CORE_LABELS
LIFE_LABELS=close.LIFE_LABELS
prepare=close.prepare
normalize=close.normalize
relocate=close.relocate
compare_linked=close.compare_linked


def life_source(source):
    s=close.life_source(source)
    # Private stack-only operation discriminant. Existing op0..6
    # semantics stay intact; op10 is called only from Close/End.
    s=once(s,'U_REQ equ 60\nU_RANGES equ 64',
             'U_REQ equ 60\nU_AUDIT_OP equ 64\nU_RANGES equ 68')
    s=once(s,'    suba.w #U_SIZE,sp\n    clr.l U_REQ(sp)',
             '    suba.w #U_SIZE,sp\n    move.l d0,U_AUDIT_OP(sp)\n    clr.l U_REQ(sp)')
    s=once(s,'''    cmpi.l #4,S3X_PAIR(a4)
    bne.w s3x_up_unlock_no
    ori.b #2,d0
    bra.s s3x_up_mask
s3x_up_armed:''','''    cmpi.l #4,S3X_PAIR(a4)
    beq.s s3x_up_active_mask
    cmpi.l #10,S3X_PAIR(a4)
    bne.w s3x_up_unlock_no
    cmpi.l #10,U_AUDIT_OP(a2)
    bne.w s3x_up_unlock_no
    ; The retired state was committed only after native detach and
    ; release of reservation1. Reject any changed receipt or reattach.
    cmp.l S3X_PAIR+28(a4),d5
    bne.w s3x_up_unlock_no
    move.l S3X_PAIR+32(a4),d1
    or.l S3X_READY(a4),d1
    movea.l U_VP(a2),a1
    or.l 20(a1),d1
    bne.w s3x_up_unlock_no
    move.l S3X_SWAP(a4),d1
    cmpi.l #1,d1
    beq.s s3x_up_retired_phase
    cmpi.l #2,d1
    bne.w s3x_up_unlock_no
s3x_up_retired_phase:
    lea S3X_PAIR(a4),a1
    cmpa.l S3X_SWAP+4(a4),a1
    bne.w s3x_up_unlock_no
    move.l S3X_SWAP+24(a4),d1
    cmpi.l #1,d1
    bhi.w s3x_up_unlock_no
    lsl.l #3,d1
    lea S3X_SWAP+8(a4),a1
    adda.l d1,a1
    move.l (a1),d1
    cmp.l S3X_PAIR+36(a4),d1
    bne.w s3x_up_unlock_no
    move.l 4(a1),d1
    cmp.l S3X_PAIR+40(a4),d1
    bne.w s3x_up_unlock_no
    bra.s s3x_up_mask
s3x_up_active_mask:
    ori.b #2,d0
    bra.s s3x_up_mask
s3x_up_armed:''')
    # The ledger retains all four CHIP and two neutral allocation
    # extents. A retired UCL has already been freed: never inspect it.
    s=once(s,'''    move.l S3X_PAIR+32(a4),d0
    moveq #12,d1
    bsr.w s3x_up_span''','''    cmpi.l #10,S3X_PAIR(a4)
    beq.s s3x_up_records
    move.l S3X_PAIR+32(a4),d0
    moveq #12,d1
    bsr.w s3x_up_span''')
    s=once(s,'''    cmpi.l #2,d2
    bcs.s s3x_up_os_next
    move.l U_MASK(a2),d0''','''    cmpi.l #2,d2
    bcc.s s3x_up_os_check
    cmpi.l #1,d2
    bne.s s3x_up_os_next
    cmpi.l #10,S3X_PAIR(a4)
    bne.s s3x_up_os_next
s3x_up_os_check:
    move.l U_MASK(a2),d0''')
    # Close's audit can now verify retained, disjoint allocations as
    # well as live upper descriptors. The pair is not retired twice.
    s=once(s,'''    moveq #0,d0
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.w s3x_cl_no''','''    moveq #10,d0
    bsr.l s3x_up_audit
    cmpi.l #1,d0
    bne.w s3x_cl_no''')
    s=once(s,'''s3x_cl_pair_guard:
    ; Exact live list''','''s3x_cl_pair_guard:
    cmpi.l #10,S3X_PAIR(a4)
    beq.w s3x_cl_start
    ; Exact live list''')
    s=once(s,'''    tst.l S3X_PAIR(a4)
    beq.s s3x_cl_upper
    clr.l S3X_READY(a4)''','''    tst.l S3X_PAIR(a4)
    beq.s s3x_cl_upper
    cmpi.l #10,S3X_PAIR(a4)
    beq.s s3x_cl_upper
    clr.l S3X_READY(a4)''')
    # The retained-state proof expands this local branch range.
    s=once(s,'beq.s s3x_up_armed','beq.w s3x_up_armed')
    s=once(s,'beq.s s3x_up_active_mask','beq.w s3x_up_active_mask')
    return s


def build(vasm,alpha10,exact,source_root,cache):
    import sys
    old,oldmeta,qualified=public.build(vasm,alpha10,exact,source_root,cache)
    assert sha256(qualified[0]).hexdigest()==QUALIFIED_SHA
    historical,hmeta=linked(vasm,alpha10,exact,source_root,cache,logical)
    assert sha256(historical).hexdigest()==close.LOGICAL_SHA
    provisional,meta=linked(vasm,alpha10,exact,source_root,cache,sys.modules[__name__])
    geo,offsets=close.geometry_unit(vasm,source_root)
    candidate,cmeta=close.final_link(provisional,meta,historical,geo,offsets)
    ot,op,oz=unpack_ap20(old);nt,np,nz=unpack_ap20(candidate)
    assert (ot,oz)==(nt,nz) and len(op)==len(np)
    assert [i for i,(a,b) in enumerate(zip(op,np)) if a!=b]==[143]
    # Every CORE relay before checked's body remains exact; the
    # privately assembled LIFE relocation operands are source witnessed.
    assert cmeta['session_labels']['AGSP_S3A3_CHECKED']==oldmeta['session_labels']['AGSP_S3A3_CHECKED']
    cut=len(DISPATCH_V2)+oldmeta['session_labels']['s3x_backend_end']
    assert cmeta['session_labels']['s3x_backend_end']==oldmeta['session_labels']['s3x_backend_end']
    assert np[143][:cut]==op[143][:cut]
    out=public.link_public(vasm,candidate,cmeta,source_root,expected_parent_sha=sha256(candidate).hexdigest())
    assert out==public.link_public(vasm,candidate,cmeta,source_root,expected_parent_sha=sha256(candidate).hexdigest())
    print('M19_RETIRED_CLOSE_LINK',out[1]['sha256'],out[1]['unit142_free'],out[1]['lifecycle_free'],flush=True)
    return candidate,cmeta,out
