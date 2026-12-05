#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Logical CPR0 transaction; same checked gateway/core entry.
All changes are assembled source transforms, never binary patches.
"""
from hashlib import sha1,sha256
from pathlib import Path
from compiler_relocation import unpack_ap20
from m19_s2f_clip_source import once
from emit_m19_s2d_ext_close_slice import section
import m19_s3a3_checked_source as checked

PARENT_SHA=checked.PARENT_SHA
CHECKED_SHA='4807e59df3361a664ca982182f7ce6b14508c2b17ff3456965f15b5af8816cb9'
STAGE='I3c-logical'
TITLE=b'I3lgtest'
CORE_LABELS=checked.CORE_LABELS
# Read-only debugger/CPU trace coordinates. The existing assembler
# appends a symbol trailer, strips it and proves byte equality. No
# executable instructions, layouts or historical checkpoints change.
FIRST_LOW_TRACE_LABELS=(
    'AGSP_S3A3_LOGICAL','s3x_lr_palette','s3x_lr_pal_no',
    's3x_lr_xbase','s3x_lr_x_no','s3x_lr_stage_record','s3x_lr_stage_no',
    's3x_lr_lease','s3x_lr_send','s3x_lr_discard','s3x_lr_no',
    's3x_lr_pending','s3x_lr_out','s3x_le_guard_no','s3x_le_out',
    's3x_fr_build_no','s3x_fr_geometry','s3x_fr_pack_guard',
    's3x_fr_packed','s3x_fr_try','s3x_fr_no','s3x_fr_out',
    'i3c16_s3w_lost','i3c16_i2h_id_no','i3c16_i2h_irq_late',
    'i3c16_i2h_no','i3c16_i2h_pending',
)
LIFE_LABELS=checked.LIFE_LABELS+FIRST_LOW_TRACE_LABELS
prepare=checked.prepare
normalize=checked.normalize

def authenticated(path,digest):
    raw=Path(path).read_bytes()
    assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==digest,path
    return raw.decode('ascii')

def stage_source(source):
    s=authenticated(source/'M19_S3A3_EXCLUSIVE_STAGE_MC68020.s','331dc3df07904e25c0fbbc217ee85240cde0f90d')
    g=authenticated(source.parent/'m19_s2/M19_S2J_GEOMETRY_MC68020.s','e6509f85faa2e50db3ab5f129b718587e564eebb')
    return once(s,'    include "M19_S2J_GEOMETRY_MC68020.s"',g)

def life_source(source):
    s=checked.life_source(source)
    # Only the read-only owner shape gate is extended to count CPR0.
    # Initial detached allocation and live retirement keep strict empty guards.
    old=section(s,'    cmp.l (a4),d3\n    bne.w s3x_ow_guard_no\n','s3x_ow_cursor:')
    assert 's3x_ow_low1:' in old and 's3x_ow_low0:' in old
    s=once(s,old,'''    cmp.l d5,d6
    bne.w s3x_ow_guard_no
    bsr.l s3x_lr_schema
    rts

''')
    # Preserve the allocator/abort source verbatim; copy only its
    # context guard for an already-owned live pair with logical records.
    guard=section(s,'s3x_da_guard:\n','s3x_da_guard_no:\n')
    lo=section(guard,'    cmpi.l #6,(a4)\n','    movea.l 4.w,a6\n')
    guard=once(guard,lo,'    cmpi.l #8,(a4)\n    bhi.w s3x_da_guard_no\n')
    guard=guard.replace('s3x_da_guard','s3x_lr_live_guard').replace('s3x_da_cursor_ok','s3x_lr_live_cursor_ok')
    guard+='s3x_lr_live_guard_no:\n    moveq #0,d0\n    rts\n'
    s=once(s,'    bsr.l s3x_da_guard\n    tst.l d0\n    beq.w s3x_le_guard_no',
             '    bsr.l s3x_lr_live_guard\n    tst.l d0\n    beq.w s3x_le_guard_no')
    s=once(s,'U_RANGES equ 64','U_REQ equ 60\nU_RANGES equ 64')
    s=once(s,'AGSP_S3A3_CHECKED:\n','AGSP_S3A3_CHECKED:\n    cmpi.l #6,d0\n    beq.l AGSP_S3A3_LOGICAL\n')
    s=once(s,'s3x_ck_frame0:\n    moveq #0,d0',
             's3x_ck_frame0:\n    tst.l S3X_SLOT0+96(a0)\n    bne.w s3x_ck_no_pop\n'
             '    tst.l 52+6*228+96(a0)\n    bne.w s3x_ck_no_pop\n    moveq #0,d0')
    s=once(s,'s3x_ck_frame1:\n    moveq #1,d0',
             's3x_ck_frame1:\n    tst.l S3X_SLOT0+96(a0)\n    bne.w s3x_ck_no_pop\n'
             '    tst.l 52+6*228+96(a0)\n    bne.w s3x_ck_no_pop\n    moveq #1,d0')
    # Longer dispatch needs WORD branch forms in this one private entry.
    a=s.index('AGSP_S3A3_CHECKED:');b=s.index('s3x_up_audit:')
    import re
    s=s[:a]+re.sub(r'(?m)^(\s+b[a-z]+)\.s(\s+s3x_ck_\w+)',r'\1.w\2',s[a:b])+s[b:]
    s=once(s,'    suba.w #U_SIZE,sp\n','''    suba.w #U_SIZE,sp
    clr.l U_REQ(sp)
    cmpi.l #6,d0
    bne.s s3x_up_request_saved
    move.l a1,U_REQ(sp)
s3x_up_request_saved:
''')
    s=once(s,'    bcs.s s3x_up_os_slots\n    moveq #1,d0\n    bra.s s3x_up_unlock',
             '    bcs.s s3x_up_os_slots\n    bsr.l s3x_lr_ranges\n    bra.s s3x_up_unlock')
    # Reuse the exact signed/exclusive rectangle intersection from S2j.
    public=authenticated(source.parent/'m19_s2/M19_S2J_PUBLIC_MC68020.s','5ec464f6763b0b970a1601d05de8bc6b0c573dea')
    inter=section(public,'s2j_intersect:\n','s2j_current_key:\n')
    # Only the geometry helper, not the public command stack or p2i_no.
    inter=inter[:inter.index('s2j_int_yes:\n')]+section(inter,'s2j_int_yes:\n').split('    rts',1)[0]+'    rts\n'
    inter=inter.replace('s2j_int','s3x_lr_int').replace('p2i_no','s3x_lr_int_bad')
    inter+='s3x_lr_int_bad:\n    moveq #0,d0\n    rts\n'
    return s+'\n'+guard+'\n'+(source/'M19_S3A3_EXCLUSIVE_LOGICAL_MC68020.s').read_text(encoding='ascii')+'\n'+stage_source(source)+'\n'+inter

def relocate(core,child,labels,life_index,dispatcher_size):
    core,meta=checked.relocate(core,child,labels,life_index,dispatcher_size)
    meta.update(checked_logical_low=True,checked_live_palette=True,
                frame_logical_records=True,logical_public_hooks=False)
    return core,meta

def compare_linked(old_image,old_info,image,info):
    ot,old,_=unpack_ap20(old_image);nt,new,_=unpack_ap20(image)
    assert ot==nt and len(old)==len(new)
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==[142,143]
    assert len(new[142])==len(old[142])+32 and new[142][:-32]==old[142]
    assert new[143][:len(old[143])]==old[143]
    assert all(info['session_labels'][k]==v for k,v in old_info['session_labels'].items())

def compare_checked(old_image,old_info,image,info):
    assert sha256(old_image).hexdigest()==CHECKED_SHA and old_info['sha256']==CHECKED_SHA
    ot,old,_=unpack_ap20(old_image);nt,new,_=unpack_ap20(image)
    assert ot==nt and len(old)==len(new)
    assert len(new[142])==len(old[142])
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==[142,143]
    # Only exact AP20 offset operands may shift, no new CORE stubs.
    norm=bytearray(new[142])
    for key in ('owner','lease','frame','checked'):
        site=info[key+'_site']
        assert old_info[key+'_site']==site
        assert old[142][site:site+6][:4]==new[142][site:site+6][:4]
        norm[site+4:site+6]=old[142][site+4:site+6]
    assert bytes(norm)==old[142]
    cut=34+old_info['session_labels']['AGSP_S3A3_OWNER']
    assert new[143][:cut]==old[143][:cut]
    print('M19_LOGICAL_CHECKED_DELTA_PASS',flush=True)
