#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-linked public mutation dispatch from the exact typed-query parent.

No installation/activation. Both eight-channel public allocation and
remaining live mixed/rearm obligations must be proved before release.
"""
import json,re,shutil,tempfile
from pathlib import Path
from struct import pack,unpack_from
from hashlib import sha256
from m19_s2f_clip_source import once
import m19_s3a3_query_source as query
from compiler_relocation import RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_s3a3_v14_checkpoint import with_schema

QUALIFIED='c4dc1f3b462bd81b1d00dbab069e7e91e356ee615d47e66f951cc06b54edca78'
MUTATION_SHA='c9d346a1067d4738cdd638427aa0f03cc77d83832709f0d29caad3f5094e0623'
MIXED_MOVE_SHA='82377ab37d2990c39c50d75a6d8590f85b38a1d1fca0a9fd1c531ddc7592630e'
UPPER_FRAME='M19_S3A3_PUBLIC_UPPER_FRAME_MC68020.s'
MIXED_FRAME_SHA='827d9ceceeaf9117b4f5264a5fc70ca863a20dfea612e2e1a9966d672eb2b4e1'
UPPER_RETIRE='M19_S3A3_PUBLIC_UPPER_RETIRE_MC68020.s'
MIXED_RETIRE_SHA='2819db3fc8fd55342b32e6dfc51e355a1b38c1a3189c4234d4ca579a9d2c6667'
UPPER_ACQUIRE='M19_S3A3_PUBLIC_UPPER_ACQUIRE_MC68020.s'
MIXED_ACQUIRE_SHA='7d67c376b0807912ac59a8fba53a2a1216c063ca831a9533261c73fbacc5be2b'
REARM='M19_S3A3_EXCLUSIVE_REARM_MC68020.s'
PRIVATE_REARM_SHA='148e4f46e1c7f203fbba6c4525a7a5ddf27d1f2f8288a4186ae9a5851b21840f'
PUBLIC_REARM='M19_S3A3_PUBLIC_REARM_MC68020.s'
REARM_PUBLIC_LIFE='M19_S3A3_EXCLUSIVE_REARM_PUBLIC_MC68020.s'
PUBLIC_REARM_SHA='d114d0ad24a6d8d3511f23c1f2356d7a06b13fd84507233dd2f8975a89c35af0'
RETIRED_UPPER='M19_S3A3_PUBLIC_RETIRED_UPPER_MC68020.s'
RETIRED_UPPER_LIFE='M19_S3A3_EXCLUSIVE_RETIRED_UPPER_MC68020.s'
RETIRED_UPPER_SHA='14340a9cafe1bf94389be8a997e838d5369dd9d5bba9030fef1a8e44540b0316'
UPPER_ATTACHED='M19_S3A3_PUBLIC_UPPER_ATTACHED_MC68020.s'

def link_hidden_retired_tail(vasm,source_root,candidate):
    """SOURCE-ONLY Pair10 upper guard; exact alpha.16 is the only parent.

    Reassemble the complete existing retired-upper LIFE tail, prove
    equality, substitute only its six-byte VP.Next guard, and append
    a read-only bounded hidden-tail proof from the existing witness.
    Leave private rearm, live exclusive publication, DB and all
    historical source checkpoints byte-exact. No activation.
    """
    from hashlib import sha1
    from compiler_relocation import unpack_ap20,repack_ap20
    from compiler_bridge_v2_probe import MAX_UNIT_BYTES
    from ap20_v2_island_dispatch import pc16_displacements
    from audit_ap20 import inspect,parse,token_role_issues
    from m19_s2k_gate_identity import identity
    image,meta,view,info=candidate
    parent_sha='7c57385a831b79ffacbcbb0aeb7e2e1c7368326d1c45ee6114c854937e7263d7'
    assert sha256(image).hexdigest()==meta['sha256']==parent_sha
    assert meta['raster_retry'] and meta['first_low_rollback']
    assert meta['retired_db_page'] and not meta['installable']
    d=len(DISPATCH_V2)
    _,parts,_=unpack_ap20(view)
    life=parts[143]
    source=Path(source_root)/'src/native/m19_s3'
    start=d+info['retired_upper_source_start']
    size=info['retired_upper_source_bytes']
    assert d<start<start+size<=len(life)
    for k in ('retired_upper_source_start','retired_upper_source_bytes',
              'retired_upper_old_rearm','retired_db_entry'):
        assert meta[k]==info[k]
    labels=info['session_labels']
    # Match the entire original op9/10/11 bridge, not only op11.
    # AGSP_S3A3_OWNER is the op10 cancel dependency; REARM_LABELS
    # supplies the other external coordinates used by the same source.
    eq={k:d+labels[k]-start for k in REARM_LABELS+('AGSP_S3A3_OWNER',)}
    eq['RP_OLD_REARM']=d+info['retired_upper_old_rearm']-start
    # Match the original retired-upper builder, including DB page.
    original=retired_upper_life_source(source,retired_db=True)
    guard=('    ; First tranche restricts to a single active ViewPort.\n'
           '    tst.l (a0)\n    bne.w s3x_ru_raw_no\n')
    labeled=once(original,guard,
        's3x_ru_tail_hook:\n'+guard+'s3x_ru_tail_continue:\n')
    names=('s3x_rp_entry','s3x_ru_entry','s3x_ru_tail_hook',
           's3x_ru_tail_continue','s3x_ru_raw_no')
    # Reuse the already qualified hidden-tail algorithm, not a new
    # interpretation of the ViewPort fields. TypeOfMem span is the
    # exact existing namespaced helper, under task Forbid, not Disable.
    witness=(source/'M19_S3A3_EXCLUSIVE_WITNESS_MC68020.s').read_bytes()
    assert sha1(b'blob '+str(len(witness)).encode()+b'\0'+witness).hexdigest()==(
        '67bbc5e6395e02abf6e0cddef77ce3a38112f43e')
    witness=witness.decode('ascii')
    loop=witness[witness.index('s3w_tail:\n'):witness.index('s3w_tail_ok:\n')]
    loop=loop.replace('s3w_tail_ok','s3x_ru_tail_accept')
    loop=loop.replace('s3w_lost','s3x_ru_tail_reject')
    loop=loop.replace('s3w_tail','s3x_ru_tail_next')
    loop=once(loop,'    bsr.w s3f_type\n','    bsr.l i3c16_s3f_type\n')
    assert 's3w_' not in loop
    helper=('s3x_ru_tail_gate:\n'
            '    movem.l d0-d1/d6/a0,-(sp)\n'
            '    moveq #15,d6\n'+loop+
            's3x_ru_tail_accept:\n'
            '    movem.l (sp)+,d0-d1/d6/a0\n'
            '    bra.l s3x_ru_tail_continue\n'
            's3x_ru_tail_reject:\n'
            '    movem.l (sp)+,d0-d1/d6/a0\n'
            '    bra.l s3x_ru_raw_no\n')
    with tempfile.TemporaryDirectory(prefix='m19_hidden_retired_tail_') as tmp:
        p=Path(tmp)/REARM_PUBLIC_LIFE
        p.write_text(labeled,encoding='ascii')
        old,offsets=query.public.tail(vasm,p,eq,names)
        assert len(old)==size and old==life[start:start+size]
        assert offsets['s3x_rp_entry']==0
        assert start+offsets['s3x_ru_entry']==d+info['retired_db_entry']
        at=offsets['s3x_ru_tail_hook']
        assert offsets['s3x_ru_tail_continue']==at+6
        delta=len(life)-start
        changed=once(labeled,guard,'    bra.l s3x_ru_tail_gate\n')
        # The zero scaffold is NEVER included in the output.
        changed+='\ns3x_ru_delta_end:\n    dcb.b '+str(delta)+(
            '-(s3x_ru_delta_end-s3xp_origin),0\n')+helper
        p.write_text(changed,encoding='ascii')
        assembled,new_offsets=query.public.tail(vasm,p,eq,names+('s3x_ru_tail_gate',))
        assert all(new_offsets[k]==v for k,v in offsets.items())
        assert new_offsets['s3x_ru_tail_gate']==delta
        assert assembled[size:delta]==bytes(delta-size)
        new,extra=assembled[:size],assembled[delta:]
        assert new[:at]==old[:at] and new[at+6:]==old[at+6:]
        assert new[at:at+6]!=old[at:at+6] and extra

    def repack(parent,m):
        tok,old_parts,title=unpack_ap20(parent)
        l=m.get('lifecycle_group',143);g=m['sprite_group']
        prior=old_parts[l]
        assert len(prior)==len(life) and prior[start:start+size]==old
        out=list(old_parts)
        out[l]=prior[:start]+new+prior[start+size:]+extra
        assert [i for i,(a,b) in enumerate(zip(old_parts,out)) if a!=b]==[l]
        assert out[l][:start+at]==prior[:start+at]
        assert out[l][start+at+6:len(prior)]==prior[start+at+6:]
        assert all(len(p)<=MAX_UNIT_BYTES for p in out)
        links=pc16_displacements(out)
        reserve=min(query.public.RESERVE,MAX_UNIT_BYTES-len(out[l]),
                    MAX_UNIT_BYTES-len(out[g]))&~1
        assert reserve>=8192
        trial=list(out)
        for k in (l,m['geometry_group'],g):
            trial[k]+=bytes(reserve)
            assert len(trial[k])<=MAX_UNIT_BYTES
        pc16_displacements(trial)
        for ps in (out,trial):
            assert all(0<len(ps[l])-s-2<32766 for s in m['geometry_sites'])
            gap=sum(map(len,ps[g:m['bob_group']]))-m['mixed_site']-2
            assert -32766<gap<32766 and not gap&1
        result=repack_ap20(parent,tok,out,title)
        audit=inspect(parse(result))
        assert not audit['issues'] and not token_role_issues(audit['tokens'])
        n=dict(m)
        n.update(identity(result),hidden_retired_tail=True,installable=False,
                 lifecycle_bytes=len(out[l]),lifecycle_free=MAX_UNIT_BYTES-len(out[l]),
                 geometry_pc16=[len(out[l])-s-2 for s in m['geometry_sites']],
                 pc16_max=max(map(abs,links.values())),rearm_reserve=reserve)
        return result,n
    newimage,newmeta=repack(image,meta)
    newview,newinfo=repack(view,info)
    print('M19_HIDDEN_RETIRED_TAIL_LINK',newmeta['sha256'],
          'hook',start+at,'helper',len(life),'bytes',len(extra),
          'LIFE_free',newmeta['lifecycle_free'],'SOURCE_ONLY',flush=True)
    return newimage,newmeta,newview,newinfo


REARM_LABELS=('s3x_up_audit','s3x_ow_owner','s3x_ow_cursor','s3x_ow_new_span',
              's3x_ow_disjoint','s3x_ow_pair_call','s3x_ow_context_call','s3x_ow_swap_call',
              's3x_le_banks','s3x_le_startup','s3x_le_other_ptrs','AGSP_S3A3_LEASE',
              's3x_le_guard',
              'i3c16_s3f_type','i3c16_s3f_lock','i3c16_s3f_unlock',
              'i3c16_s3r_context','i3c32_s3r_context','i3c64_s3r_context','i3c16_s3r_scan')
SOURCE='M19_S3A3_PUBLIC_MUTATION_MC68020.s'
STAMP='M19_S3A3_PUBLIC_MUTATION_STAMP_MC68020.s'
MARKER=bytes.fromhex('a55a53b3000d4e75')


def core_tail(vasm,source_root,info,core):
    code,labels=query.public.tail(vasm,source_root/'src/native/m19_s3'/STAMP,
        {'XP_COORDINATE_ORIGIN':-2},('s3xp_query_stamp','s3xp_low_entry'))
    assert code==b'S3Q1'+MARKER and labels=={'s3xp_query_stamp':0,'s3xp_low_entry':4}
    marker=RBSR+pack('>HH',143,info['public_low_offset'])+b'\x4e\x75'
    return code.replace(MARKER,marker),{'XP_LOW_DELTA':len(core)+4-info['session_labels']['L_UNIT142_001C2'],
        'XP_PLAN_DELTA':info['session_labels']['s3x_plan_entry']-info['session_labels']['L_UNIT142_001C2'],
        'XP_BACK_DELTA':info['backend_site']-info['session_labels']['L_UNIT142_001C2']}


def overlay(s,ergo,body,equates,source_root,*,mixed=False,upper_frame=False,upper_retire=False,upper_acquire=False,public_rearm=False,retired_upper=False,upper_attached=False,retired_db=False,focus=False):
    s=query.overlay(s,ergo,body,equates)
    n=int(re.search(r'(?m)^I_FRAME equ (\d+)$',s).group(1))
    s=once(s,'I_FRAME equ '+str(n),
           f'XP_MODE equ {n}\nXP_WIDTH equ {n+4}\nXP_MASK equ {n+8}\n'
           f'XP_OP equ {n+12}\nXP_TARGET equ {n+16}\nXP_REQ equ {n+20}\nI_FRAME equ {n+64}')
    s=once(s,'p2i_zero:\n    clr.l XP_TYPED(a2)\n',
           'p2i_zero:\n    clr.l XP_TYPED(a2)\n    clr.l XP_MODE(a2)\n'
           '    clr.l XP_TARGET(a2)\n    clr.l XP_WIDTH(a2)\n    clr.l XP_MASK(a2)\n')
    # All p2i_init clients use ID lookup; bank editing uses p2i_zero.
    s=once(s,'p2i_init:\n    bsr.w p2i_zero\n','p2i_init:\n    bsr.w p2i_zero\n    move.l #1,XP_TYPED(a2)\n')
    s=once(s,'p2i_live:\n','p2i_live:\n    tst.l XP_MODE(a2)\n    beq.s s3xp_enter_legacy\n    moveq #1,d0\n    rts\ns3xp_enter_legacy:\n')
    s=once(s,'    ; Only the successful typed audit permits these record reads.\n',
           '    move.l #1,XP_MODE(a2)\n    move.l d7,XP_WIDTH(a2)\n    move.l d5,XP_MASK(a2)\n'
           '    ; Only the successful typed audit permits these record reads.\n')
    # Zero ID requests are global/Bank Free, not an empty-slot lookup.
    s=once(s,'    move.l I_ID(a2),d0\n    lea 52(a4),a0\n    moveq #6,d6\ns3xp_query_find:',
           '    move.l I_ID(a2),d0\n    bne.s s3xp_query_find_start\n'
           '    suba.l a0,a0\n    bra.s s3xp_query_found\ns3xp_query_find_start:\n'
           '    lea 52(a4),a0\n    moveq #6,d6\ns3xp_query_find:')
    # Only the typed borrowed UCL exception; all foreign UCL still refused.
    s=once(s,'    tst.l 20(a0)             ; no user Copper list in S1\n    bne.w p2i_no',
           '    bsr.l s3xp_ucl\n    tst.l d0\n    beq.w p2i_no')
    s=once(s,'    tst.l 20(a0)\n    bne.w p2i_no\n    move.l I_CM(a2),d0',
           '    bsr.l s3xp_ucl\n    tst.l d0\n    beq.w p2i_no\n    move.l I_CM(a2),d0')
    s=once(s,'s2d_pub_new:\n    move.l #-120,I_PHASE(a2)\n    bsr.w s2d_pub_bank\n    tst.l d0\n    beq.w p2i_end\n',
           's2d_pub_new:\n    move.l #-120,I_PHASE(a2)\n    bsr.w s2d_pub_bank\n    tst.l d0\n    beq.w p2i_end\n'
           '    tst.l XP_MODE(a2)\n    beq.s s3xp_new_legacy\n'
           '    move.l #-206,I_PHASE(a2)\n    bsr.l s3xp_pick_new\n    tst.l d0\n    beq.w p2i_end\n'
           '    cmpi.l #2,W_CH(a2)\n    bcs.l s3xp_new_low\ns3xp_new_legacy:\n')
    s=once(s,'    move.l #-206,I_PHASE(a2)\n    bsr.w s2d_pub_pick\n    tst.l d0\n    beq.w p2i_end\n',
           '    tst.l XP_MODE(a2)\n    bne.s s3xp_pick_done\n'
           '    move.l #-206,I_PHASE(a2)\n    bsr.w s2d_pub_pick\n    tst.l d0\n    beq.w p2i_end\ns3xp_pick_done:\n')
    s=once(s,'s2d_pub_active:\n    movea.l I_REC(a2),a4\n',
           's2d_pub_active:\n    movea.l I_REC(a2),a4\n'
           '    tst.l XP_MODE(a2)\n    beq.s s3xp_active_legacy\n'
           '    cmpi.l #$43505230,32(a4)\n    beq.l s3xp_active_low\n'
           '    movea.l I_ROOT(a2),a0\n    tst.l 1844(a0)\n    bne.w p2i_end\ns3xp_active_legacy:\n')
    s=once(s,'    bsr.w AGSP_S3A2_PALETTE_BASE\n','    bsr.l s3xp_palette_base\n')
    s=once(s,'    ; Lookup of an absent ID is a valid idempotent Off.\n',
           '    tst.l XP_MODE(a2)\n    bne.l s3xp_off\n'
           '    ; Lookup of an absent ID is a valid idempotent Off.\n')
    s=once(s,'p2i_bank_free:\n','p2i_bank_free:\n')
    s=once(s,'    clr.l I_ID(a2)\n    bsr.w p2i_zero\n    cmpi.l #5,I_BANK(a2)',
           '    clr.l I_ID(a2)\n    bsr.w p2i_zero\n    move.l #1,XP_TYPED(a2)\n    cmpi.l #5,I_BANK(a2)')
    s=once(s,'    moveq #3,d0\n    move.l I_BANK(a2),d1\n    bsr.w AGSP_S2B_DRAIN',
           '    tst.l XP_MODE(a2)\n    bne.l s3xp_free_bank\n'
           '    moveq #3,d0\n    move.l I_BANK(a2),d1\n    bsr.w AGSP_S2B_DRAIN')
    # Existing OS error cleanup must never use the classical drain on
    # a borrowed exclusive root, or clear the lifetime cell.
    s=once(s,'p2m_release_record:\n',
           'p2m_release_record:\n    tst.l XP_MODE(a2)\n    beq.s s3xp_release_legacy\n'
           '    movea.l I_REC(a2),a0\n    move.l a0,d0\n    beq.w p2i_no\n'
           '    bra.l s3xp_retire_upper\ns3xp_release_legacy:\n')
    native=(source_root/'src/native/m19_s3'/SOURCE).read_text(encoding='ascii')
    marker='; I3c MIXED_MOVE_BEGIN\n'
    assert native.count(marker)==1
    if mixed:
        s=once(s,'    tst.l 1844(a0)\n    bne.w p2i_end\ns3xp_active_legacy:',
                 '    tst.l 1844(a0)\n    bne.l s3xp_upper_move\ns3xp_active_legacy:')
    else:
        native=native[:native.index(marker)].removesuffix('\n')
    if upper_frame:
        assert mixed
        s,native=upper_frame_overlay(s,native)
        native+='\n'+(source_root/'src/native/m19_s3'/UPPER_FRAME).read_text(encoding='ascii')
    if upper_retire:
        assert upper_frame
        native=upper_retire_overlay(native,source_root)
    if upper_acquire:
        assert upper_retire
        s,native=upper_acquire_overlay(s,native,source_root)
    if public_rearm:
        assert upper_acquire
        s=once(s,'    jsr (a6)\n    cmpi.l #1,d0\n    bne.s s3xp_query_no',
               '    bsr.l s3xp_rp_audit\n    cmpi.l #1,d0\n    bne.s s3xp_query_no')
        native=once(native,'    jsr (a6)\n    cmpi.l #1,d0\n    bne.s s3xp_submit_pending',
                    '    bra.l s3xp_rp_submit\ns3xp_submit_result:\n'
                    '    cmpi.l #1,d0\n    bne.s s3xp_submit_pending')
        native+='\n'+(source_root/'src/native/m19_s3'/PUBLIC_REARM).read_text(encoding='ascii')
    if retired_upper:
        assert public_rearm
        s=once(s,f'I_FRAME equ {n+64}',f'XP_RU equ {n+64}\nI_FRAME equ {n+96+(40 if retired_db else 0)}')
        s=once(s,'p2i_zero:\n    clr.l XP_TYPED(a2)\n',
               'p2i_zero:\n    clr.l XP_TYPED(a2)\n    clr.l XP_RU(a2)\n')
        native=retired_upper_overlay(native,source_root)
    if upper_attached:
        assert retired_upper
        native=upper_attached_overlay(native,source_root)
    if focus:
        assert retired_db and upper_attached
        # Opt in at the actual write commands, not read-only getters
        # or collision queries. The value 1 retains the old typed audit.
        for anchor in ('    bsr.w p2i_init\n    move.l #1,I_KIND(a2)',
                       '    bsr.w p2i_init\n    tst.l d0\n    beq.w p2i_end\n    bsr.w p2i_context'):
            s=once(s,anchor,anchor.replace('    bsr.w p2i_init\n',
                '    bsr.w p2i_init\n    move.l #2,XP_TYPED(a2)\n'))
        s=once(s,'    clr.l I_ID(a2)\n    bsr.w p2i_zero\n    move.l #1,XP_TYPED(a2)',
                 '    clr.l I_ID(a2)\n    bsr.w p2i_zero\n    move.l #2,XP_TYPED(a2)')
        native=once(native,'    jmp (a6)\ns3xp_rp_retired:\n',
            '    jsr (a6)\n    cmpi.l #1,d0\n    bne.s s3xp_fc_audit_done\n'
            '    cmpi.l #2,XP_TYPED(a2)\n    bne.s s3xp_fc_audit_done\n'
            '    cmpi.l #4,1676(a4)\n    bne.s s3xp_fc_audit_done\n'
            '    movem.l d1-d7/a0-a6,-(sp)\n    moveq #14,d6\n'
            '    bra.s s3xp_fc_audit_relay\ns3xp_fc_audit_done:\n    rts\n'
            's3xp_rp_retired:\n')
        native=once(native,'s3xp_rp_retired:\n    movem.l d1-d7/a0-a6,-(sp)\n',
            's3xp_rp_retired:\n    movem.l d1-d7/a0-a6,-(sp)\n'
            '    moveq #9,d6\ns3xp_fc_audit_relay:\n')
        native=once(native,'    moveq #9,d0\n    move.l d7,d1\n',
            '    move.l d6,d0\n    move.l d7,d1\n')
    return s+'\n'+native+'\n'


def upper_attached_overlay(native,source_root):
    native=once(native,'    cmpi.l #2,I_TYPE(a2)\n    bne.w s3xp_acq_no',
        '    cmpi.l #2,I_TYPE(a2)\n    beq.s s3xp_att_choice_ok\n'
        '    cmpi.l #4,I_TYPE(a2)\n    bne.w s3xp_acq_no\n'
        '    move.l W_CH(a2),d0\n    cmpi.l #2,d0\n    bcs.w s3xp_acq_no\n'
        '    cmpi.l #6,d0\n    bhi.w s3xp_acq_no\n'
        '    btst #0,d0\n    bne.w s3xp_acq_no\ns3xp_att_choice_ok:')
    native=once(native,'    moveq #56,d1\ns3xp_acq_zero:',
        '    moveq #56,d1\n    cmpi.l #4,I_TYPE(a2)\n    bne.s s3xp_acq_zero\n'
        '    moveq #113,d1\ns3xp_acq_zero:')
    native=once(native,'    cmpi.l #2,16(a4)\n    bne.w s3xp_get_bad',
        '    cmpi.l #4,16(a4)\n    beq.l s3xp_att_get\n'
        '    cmpi.l #2,16(a4)\n    bne.w s3xp_get_bad')
    native=once(native,'    cmpi.l #5,24(a4)\n    bne.w s3xp_show_bad',
        '    cmpi.l #4,16(a4)\n    beq.l s3xp_att_show\n'
        '    cmpi.l #5,24(a4)\n    bne.w s3xp_show_bad')
    native=once(native,'    move.l #31,24(a4)\n    bsr.l s3xp_upper_guard\n    cmpi.l #1,d0\n    bne.w s3xp_show_bad',
        's3xp_att_show_commit:\n    move.l #31,24(a4)\n'
        '    bsr.l s3xp_upper_guard\n    cmpi.l #1,d0\n    bne.w s3xp_show_bad')
    # Before any frame reference or reclamation, prove the actual
    # Copper producers as well as the strict context (also for simple).
    start=native.index('s3xp_frame_ref:\n')
    end=native.index('s3xp_off_mixed:\n',start)
    frame=native[start:end]
    assert frame.count('    bsr.l s3xp_upper_pair_only\n')==4
    frame=frame.replace('    bsr.l s3xp_upper_pair_only\n','    bsr.l s3xp_ret_proof\n')
    native=native[:start]+frame+native[end:]
    return native+'\n'+(source_root/'src/native/m19_s3'/UPPER_ATTACHED).read_text(encoding='ascii')


def retired_upper_overlay(native,source_root):
    # Reuse the complete mixed upper implementation. Only its context
    # proof and derived low reservation bit depend on Pair4/Pair10.
    native=once(native,'    cmpi.l #4,1676(a0)\n    bne.w p2i_end',
        '    cmpi.l #4,1676(a0)\n    beq.s s3xp_ru_move_ok\n'
        '    cmpi.l #10,1676(a0)\n    bne.w p2i_end\ns3xp_ru_move_ok:')
    native=once(native,'s3xp_guard_common:\n    movea.l I_ROOT(a2),a4\n',
        's3xp_guard_common:\n    movea.l I_ROOT(a2),a4\n'
        '    cmpi.l #10,1676(a4)\n    beq.l s3xp_ru_guard\n')
    native=once(native,'s3xp_ret_proof:\n    movem.l d1-d7/a0-a6,-(sp)\n',
        's3xp_ret_proof:\n    movem.l d1-d7/a0-a6,-(sp)\n'
        '    movea.l I_ROOT(a2),a4\n    cmpi.l #10,1676(a4)\n'
        '    bne.s s3xp_ru_live_proof\n    bsr.l s3xp_upper_pair_only\n'
        '    bra.w s3xp_ret_proof_out\ns3xp_ru_live_proof:\n')
    mask='    ori.b #3,d0\n    cmp.b 166(a6),d0'
    assert native.count(mask)==2
    native=native.replace(mask,'    bsr.l s3xp_ru_mask\n    cmp.b 166(a6),d0')
    native=once(native,'    dbra d7,s3xp_bank_mixed_next\n    move.l #3,XP_OP(a2)',
        '    dbra d7,s3xp_bank_mixed_next\n    cmpi.l #10,1676(a4)\n'
        '    beq.w p2i_success\n    move.l #3,XP_OP(a2)')
    native=once(native,'    dbra d7,s3xp_bank_retire\n    tst.l 1844(a4)',
        '    dbra d7,s3xp_bank_retire\n    cmpi.l #10,1676(a4)\n'
        '    beq.w p2i_success\n    tst.l 1844(a4)')
    return native+'\n'+(source_root/'src/native/m19_s3'/RETIRED_UPPER).read_text(encoding='ascii')


def upper_frame_overlay(s,native):
    # Reuse the exact S2j public bank, raster, staging and metadata
    # paths. Only the effectful upper calls are redirected, and only
    # under the typed exclusive borrow. The classic path stays exact.
    for a,b in (
        ('    bne.l s3xp_upper_move\ns3xp_active_legacy:',
         '    bne.l s3xp_frame_active\ns3xp_active_legacy:'),
        ('    bsr.w AGSP_S2D_EXT_DROP_STAGE\n',
         '    bsr.l s3xp_frame_drop\n'),
        ('    bsr.w AGSP_S2D_EXT_EXCHANGE\n',
         '    bsr.l s3xp_frame_exchange\n'),
        ('    bsr.w s2h_commit_anchor\n    movea.l I_REC(a2),a4\n    move.l W_R_IMAGE(a4),d0',
         '    bsr.l s3xp_frame_anchor\n    movea.l I_REC(a2),a4\n    move.l W_R_IMAGE(a4),d0'),
        ('s2d_pub_move:\n','s2d_pub_move:\n    bsr.l s3xp_is_mixed\n    bne.l s3xp_frame_finish\n'),
        ('s2d_pub_active_failed:\n','s2d_pub_active_failed:\n    bsr.l s3xp_is_mixed\n    bne.l s3xp_frame_failure\n'),
        ('s2d_pub_retire_failed:\n','s2d_pub_retire_failed:\n    bsr.l s3xp_is_mixed\n    bne.l s3xp_frame_failure\n'),
    ):s=once(s,a,b)
    # Share the qualified guard. Only the transient exchange checks may
    # omit the record audit (the target has state15/stage2 in flight).
    # All normal and post-effect calls still use the full typed audit.
    native=once(native,'s3xp_upper_guard:\n    movem.l d1-d7/a0-a6,-(sp)\n',
        's3xp_upper_guard:\n    movem.l d1-d7/a0-a6,-(sp)\n'
        '    moveq #1,d6\n    bra.s s3xp_guard_common\n'
        's3xp_upper_pair_only:\n    movem.l d1-d7/a0-a6,-(sp)\n'
        '    moveq #0,d6\ns3xp_guard_common:\n')
    native=once(native,'    ; Check the actual upper/low descriptors, cache spans and OS masks.\n',
        '    movea.l I_STATE(a2),a3\n    adda.l #XP_CACHE_DELTA,a3\n'
        '    tst.l d6\n    beq.s s3xp_guard_pair\n'
        '    ; Check the actual upper/low descriptors, cache spans and OS masks.\n')
    native=once(native,'    ; Strict I2g action1 (no rebind/recovery).',
        's3xp_guard_pair:\n    ; Strict I2g action1 (no rebind/recovery).')
    return s,native



def upper_retire_overlay(native,source_root):
    # Only route explicit Off/Bank Free. Legacy error cleanup and the
    # pair-retired path keep their existing conservative behavior.
    native=once(native,'    tst.l 1844(a0)\n    bne.w p2i_end\n    movea.l a4,a0\n    bsr.w s3xp_retire_upper',
        '    tst.l 1844(a0)\n    bne.l s3xp_off_mixed\n    movea.l a4,a0\n    bsr.w s3xp_retire_upper')
    native=once(native,'    tst.l 1844(a4)\n    bne.w p2i_end\ns3xp_bank_find_next:',
        '    tst.l 1844(a4)\n    bne.l s3xp_bank_mixed\ns3xp_bank_find_next:')
    native=once(native,'s3xp_finish:\n    movea.l a2,a0',
        's3xp_finish:\n    bsr.l s3xp_bank_partial\n    movea.l a2,a0')
    # Reuse the exact P12 producer scanners, not a second binary-derived
    # implementation. Their sole external equate is the v14 swap offset.
    source=(source_root/'src/native/m19_s3'/'M19_S3A3_EXCLUSIVE_LEASE_MC68020.s').read_text(encoding='ascii')
    guards=source[source.index('s3x_le_startup:\n'):]
    assert guards.count('S3X_SWAP')==1 and 's3x_le_other_ptrs:' in guards
    guards=guards.replace('s3x_le_','s3xp_ret_').replace('S3X_SWAP','1796')
    return native+'\n'+(source_root/'src/native/m19_s3'/UPPER_RETIRE).read_text(encoding='ascii')+'\n'+guards



def upper_acquire_overlay(s,native,source_root):
    # All prior source-linked variants reconstruct byte-for-byte.
    # Initial upper allocation uses the existing historical OS route.
    # Only the borrowed live-pair exception uses the new transaction.
    native=once(native,'    tst.l 1844(a0)\n    bne.w s3xp_pick_no\n    subq.l #2,d0',
        '    tst.l 1844(a0)\n    beq.s s3xp_acq_pick_classic\n'
        '    bsr.l s3xp_acq_choice\n    tst.l d0\n    beq.w s3xp_pick_no\n'
        '    move.l W_CH(a2),d0\ns3xp_acq_pick_classic:\n    subq.l #2,d0')
    for a,b in (
        ('    clr.l XP_TARGET(a2)\n    clr.l XP_WIDTH(a2)',
         '    clr.l XP_OP(a2)\n    clr.l XP_TARGET(a2)\n    clr.l XP_WIDTH(a2)'),
        ('    movea.l I_ROOT(a2),a0\n    tst.l (a0)\n    bne.w s2d_pub_owner',
         '    bsr.l s3xp_acq_before_record\n    tst.l d0\n    beq.w s2d_pub_private\n'
         '    movea.l I_ROOT(a2),a0\n    tst.l (a0)\n    bne.w s2d_pub_owner'),
        ('    bsr.w s2d_pub_preget\n','    bsr.l s3xp_acq_preget\n'),
        ('    bsr.w AGSP_S2D_ACQUIRE_BLANK_PAIR\n','    bsr.l s3xp_acq_get\n'),
        ('    bsr.w AGSP_S2D_EXT_FIRST_SHOW\n','    bsr.l s3xp_acq_show\n'),
    ):s=once(s,a,b)
    return s,native+'\n'+(source_root/'src/native/m19_s3'/UPPER_ACQUIRE).read_text(encoding='ascii')


def revise_sprite(vasm,source_root,cache,parts,meta,equates,*,mixed=False,upper_frame=False,upper_retire=False,upper_acquire=False,public_rearm=False,retired_upper=False,upper_attached=False,retired_db=False,focus=False):
    import build_m19_s3a2_in_memory as parent
    cache,source_root=Path(cache),Path(source_root)
    sp=json.loads((cache/'sprite.json').read_text())
    folder=cache/'sprite';master=folder/sp['master']
    native=(cache/'sprite.raw').read_bytes()
    sg=meta['sprite_group']
    def build():
        raw,offsets=parent.sprite_source(vasm,folder,master,native,sp['meta'])
        assert raw[:-len(parent.SLOT)]==parts[sg][:-len(parent.SLOT)]
        assert all(offsets[k]==meta[k] for k in offsets)
        old,geometry=parent.public,parent.geometry_public
        ergo=(folder/query.ERGO).read_text(encoding='ascii')
        body=(source_root/'src/native/m19_s3'/query.QUERY).read_text(encoding='ascii')
        def geom(s):
            s=geometry(s)
            if focus:
                s=once(s,'    bsr.w p2i_init\n    move.l (sp)+,K_MODE(a2)',
                    '    bsr.w p2i_init\n    move.l #2,XP_TYPED(a2)\n    move.l (sp)+,K_MODE(a2)')
            s=once(s,'    bsr.w p2i_zero\n    cmpi.l #64,I_ID(a2)',
                   '    bsr.w p2i_zero\n    move.l #'+str(2 if focus else 1)+',XP_TYPED(a2)\n    cmpi.l #64,I_ID(a2)')
            s=once(s,'s2j_limit_linked:\n    bsr.w p2i_live\n    tst.l d0\n    beq.w p2i_end\n',
                   's2j_limit_linked:\n    bsr.w p2i_live\n    tst.l d0\n    beq.w p2i_end\n'
                   '    tst.l XP_MODE(a2)\n    bne.l s3xp_limit_public\n')
            return s
        with tempfile.TemporaryDirectory(prefix='m19_public_dispatch_') as tmp:
            work=Path(tmp)/'sprite';shutil.copytree(folder,work)
            p=work/'M19_S2K_SPRITE_PUBLIC_MC68020.s'
            s=once(p.read_text(encoding='ascii'),'    bsr.w AGSP_S2B_SCAN\n','    bsr.l s3xp_second_scan\n')
            p.write_text(s,encoding='ascii')
            if upper_attached:
                # The two source-witnessed backwards calls now exceed
                # PC16. MC68020 supports PC32; no AP20 island move.
                p=work/'s2i_guarded_commit.s'
                s=p.read_text(encoding='ascii')
                for target,count in (('AGSP_P1C_VALIDATE',1),('AGSP_I_SPAN',4)):
                    call='    bsr.w '+target+'\n'
                    assert s.count(call)==count
                    s=s.replace(call,'    bsr.l '+target+'\n')
                p.write_text(s,encoding='ascii')
            try:
                parent.public=lambda s:overlay(old(s),ergo,body,equates,source_root,mixed=mixed,upper_frame=upper_frame,upper_retire=upper_retire,upper_acquire=upper_acquire,public_rearm=public_rearm,retired_upper=retired_upper,upper_attached=upper_attached,retired_db=retired_db,focus=focus)
                parent.geometry_public=geom
                return parent.sprite_source(vasm,work,work/master.name,native,sp['meta'])
            finally:parent.public,parent.geometry_public=old,geometry
    raw,offsets=with_schema(parent,source_root,build)
    assert raw.endswith(parent.SLOT) and raw.count(parent.SLOT)==1
    return raw,offsets


def build(vasm,alpha10,exact,source_root,cache):
    import sys
    import m19_s3a3_public_db_source as db
    labels=query.retired.LIFE_LABELS
    core_labels=query.retired.CORE_LABELS
    query.retired.LIFE_LABELS=labels+tuple(k for k in REARM_LABELS if k not in labels)
    query.retired.CORE_LABELS=core_labels+tuple(k for k in db.CORE_LABELS if k not in core_labels)
    try:
        _,_,(image,meta,view,info)=query.retired.build(vasm,alpha10,exact,source_root,cache)
    finally:
        query.retired.LIFE_LABELS=labels
        query.retired.CORE_LABELS=core_labels
    old=query.link_query(vasm,source_root,cache,image,meta,view,info)
    assert sha256(old[0]).hexdigest()==QUALIFIED
    result=query.link_query(vasm,source_root,cache,image,meta,view,info,
                            variant=sys.modules[__name__])
    assert result==query.link_query(vasm,source_root,cache,image,meta,view,info,
                                    variant=sys.modules[__name__])
    assert sha256(result[0]).hexdigest()==MUTATION_SHA
    print('M19_PUBLIC_MUTATION_PARENT_PASS',result[1]['sha256'],flush=True)
    from types import SimpleNamespace
    variant=SimpleNamespace(core_tail=core_tail,
        revise_sprite=lambda *a:revise_sprite(*a,mixed=True))
    mixed=query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    assert mixed==query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    assert sha256(mixed[0]).hexdigest()==MIXED_MOVE_SHA
    print('M19_PUBLIC_MIXED_MOVE_PARENT_PASS',mixed[1]['sha256'],flush=True)
    variant=SimpleNamespace(core_tail=core_tail,
        revise_sprite=lambda *a:revise_sprite(*a,mixed=True,upper_frame=True))
    frames=query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    assert frames==query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    assert sha256(frames[0]).hexdigest()==MIXED_FRAME_SHA
    print('M19_PUBLIC_MIXED_FRAME_PARENT_PASS',frames[1]['sha256'],flush=True)
    variant=SimpleNamespace(core_tail=core_tail,
        revise_sprite=lambda *a:revise_sprite(*a,mixed=True,upper_frame=True,upper_retire=True))
    retired=query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    assert retired==query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    assert sha256(retired[0]).hexdigest()==MIXED_RETIRE_SHA
    print('M19_PUBLIC_MIXED_RETIRE_PARENT_PASS',retired[1]['sha256'],flush=True)
    variant=SimpleNamespace(core_tail=core_tail,
        revise_sprite=lambda *a:revise_sprite(*a,mixed=True,upper_frame=True,upper_retire=True,upper_acquire=True))
    acquired=query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    assert acquired==query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    print('M19_PUBLIC_MIXED_ACQUIRE_LINK',acquired[1]['sha256'],flush=True)
    assert sha256(acquired[0]).hexdigest()==MIXED_ACQUIRE_SHA
    result=link_rearm(vasm,source_root,*acquired)
    assert result==link_rearm(vasm,source_root,*acquired)
    assert sha256(result[0]).hexdigest()==PRIVATE_REARM_SHA
    variant=SimpleNamespace(core_tail=core_tail,
        revise_sprite=lambda *a:revise_sprite(*a,mixed=True,upper_frame=True,
            upper_retire=True,upper_acquire=True,public_rearm=True))
    sprite=query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    assert sprite==query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    out=link_public_rearm(vasm,source_root,acquired,result,sprite)
    assert out==link_public_rearm(vasm,source_root,acquired,result,sprite)
    assert sha256(out[0]).hexdigest()==PUBLIC_REARM_SHA
    variant=SimpleNamespace(core_tail=core_tail,
        revise_sprite=lambda *a:revise_sprite(*a,mixed=True,upper_frame=True,
            upper_retire=True,upper_acquire=True,public_rearm=True,retired_upper=True))
    upper=query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    assert upper==query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    final=link_public_rearm(vasm,source_root,acquired,result,upper,retired_upper=True)
    assert final==link_public_rearm(vasm,source_root,acquired,result,upper,retired_upper=True)
    assert sha256(final[0]).hexdigest()==RETIRED_UPPER_SHA
    variant=SimpleNamespace(core_tail=core_tail,
        revise_sprite=lambda *a:revise_sprite(*a,mixed=True,upper_frame=True,
            upper_retire=True,upper_acquire=True,public_rearm=True,retired_upper=True,upper_attached=True))
    attached=query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    assert attached==query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    candidate=link_public_rearm(vasm,source_root,acquired,result,attached,retired_upper=True)
    # The LIFE service and CORE relay are byte-identical to the
    # authenticated retired-upper parent. Only Sprite and its stubs
    # differ, already checked by link_public_rearm.
    from compiler_relocation import unpack_ap20
    before=unpack_ap20(final[0])[1]
    after=unpack_ap20(candidate[0])[1]
    assert before[142:144]==after[142:144]
    print('M19_PUBLIC_UPPER_ATTACHED_LINK',candidate[1]['sha256'],flush=True)
    linked_db=db.link_db(vasm,source_root,candidate)
    assert linked_db==db.link_db(vasm,source_root,candidate)
    assert sha256(linked_db[0]).hexdigest()=='fa7d38ef00035d648a4088c3a4182cd98530a152d7bb76c70bea481a7a0454fa'
    # Qualify the exact former image first. The retained-DB variant
    # changes only the new source-composed rearm/context/Swap services
    # and the private public-Sprite stack frame, never old releases.
    private_db=link_rearm(vasm,source_root,*acquired,retired_db=True)
    assert private_db==link_rearm(vasm,source_root,*acquired,retired_db=True)
    variant=SimpleNamespace(core_tail=core_tail,
        revise_sprite=lambda *a:revise_sprite(*a,mixed=True,upper_frame=True,
            upper_retire=True,upper_acquire=True,public_rearm=True,retired_upper=True,
            upper_attached=True,retired_db=True))
    sprite_db=query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    assert sprite_db==query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    retained=link_public_rearm(vasm,source_root,acquired,private_db,sprite_db,
                               retired_upper=True,retired_db=True)
    assert retained==link_public_rearm(vasm,source_root,acquired,private_db,sprite_db,
                                         retired_upper=True,retired_db=True)
    final_db=db.link_db(vasm,source_root,retained,retired_db=True)
    assert final_db==db.link_db(vasm,source_root,retained,retired_db=True)
    ot,op,oz=unpack_ap20(linked_db[0]);nt,np,nz=unpack_ap20(final_db[0])
    assert (ot,oz)==(nt,nz) and len(op)==len(np)
    c=final_db[1]['core_group']
    l=final_db[1]['lifecycle_group']
    g=final_db[1]['sprite_group']
    assert (c,l,g)==tuple(linked_db[1][k] for k in ('core_group','lifecycle_group','sprite_group'))
    for i,(a,b) in enumerate(zip(op,np)):
        if a==b or i in (c,l,g):continue
        assert a[:2]==b[:2]==RBSR and unpack_from('>H',a,2)[0]==g
        assert a[:4]==b[:4] and a[6:]==b[6:]
    assert sha256(final_db[0]).hexdigest()=='2be9b1b09882d82b004faf4724b78073af1a450399fa793f6243a92b7acf948b'
    variant=SimpleNamespace(core_tail=core_tail,
        revise_sprite=lambda *a:revise_sprite(*a,mixed=True,upper_frame=True,
            upper_retire=True,upper_acquire=True,public_rearm=True,retired_upper=True,
            upper_attached=True,retired_db=True,focus=True))
    sprite_focus=query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    assert sprite_focus==query.link_query(vasm,source_root,cache,image,meta,view,info,variant=variant)
    focus_parent=link_public_rearm(vasm,source_root,acquired,private_db,sprite_focus,
                                   retired_upper=True,retired_db=True)
    assert focus_parent==link_public_rearm(vasm,source_root,acquired,private_db,sprite_focus,
                                          retired_upper=True,retired_db=True)
    focus_db=db.link_db(vasm,source_root,focus_parent,retired_db=True,focus=True)
    assert focus_db==db.link_db(vasm,source_root,focus_parent,retired_db=True,focus=True)
    ot,op,oz=unpack_ap20(final_db[0]);nt,np,nz=unpack_ap20(focus_db[0])
    assert (ot,oz)==(nt,nz) and len(op)==len(np)
    for i,(a,b) in enumerate(zip(op,np)):
        if a==b or i in (c,l,g):continue
        assert a[:2]==b[:2]==RBSR and unpack_from('>H',a,2)[0]==g
        assert a[:4]==b[:4] and a[6:]==b[6:]
    return focus_db


def link_rearm(vasm,source_root,image,meta,view,info,*,retired_db=False):
    """Append a private op8 only; no new token or CORE allocation."""
    from compiler_relocation import unpack_ap20,repack_ap20
    from compiler_bridge_v2_probe import MAX_UNIT_BYTES
    from ap20_v2_island_dispatch import pc16_displacements
    from audit_ap20 import inspect,parse,token_role_issues
    from m19_s2k_gate_identity import identity
    assert sha256(image).hexdigest()==MIXED_ACQUIRE_SHA
    d=len(DISPATCH_V2)
    _,parts,_=unpack_ap20(view)
    size=len(parts[143])
    eq={k:d+info['session_labels'][k]-size for k in REARM_LABELS}
    eq['RR_OLD_LOW']=d+info['public_low_offset']-size
    source=Path(source_root)/'src/native/m19_s3'
    if retired_db:
        with tempfile.TemporaryDirectory(prefix='m19_rearm_db_') as tmp:
            p=Path(tmp)/REARM
            p.write_text(rearm_db_source((source/REARM).read_text(encoding='ascii'),source),encoding='ascii')
            code,off=query.public.tail(vasm,p,eq,('s3x_rr_entry',))
    else:
        code,off=query.public.tail(vasm,source/REARM,eq,('s3x_rr_entry',))
    assert off['s3x_rr_entry']==0
    target=size-d
    def repack(parent,m):
        tok,parts,title=unpack_ap20(parent)
        c=m.get('core_group',142);l=m.get('lifecycle_group',143)
        site=m['public_low_site'];old=m['public_low_offset']
        marker=RBSR+pack('>HH',l,old)+b'\x4e\x75'
        assert len(parts[l])==size and parts[c][site:site+8]==marker
        out=list(parts)
        out[c]=parts[c][:site]+RBSR+pack('>HH',l,target)+b'\x4e\x75'+parts[c][site+8:]
        out[l]=parts[l]+code
        assert out[l][:size]==parts[l] and len(out[c])==len(parts[c])
        assert all(len(p)<=MAX_UNIT_BYTES for p in out)
        links=pc16_displacements(out)
        # This delta consumes some of the reserved LIFE space; test the
        # remaining reserve explicitly, not the former unconsumed 16K.
        reserve=min(query.public.RESERVE,MAX_UNIT_BYTES-len(out[l]))&~1
        assert reserve>=12288
        trial=list(out)
        for k in (l,m['geometry_group'],m['sprite_group']):
            trial[k]+=bytes(reserve)
            assert len(trial[k])<=MAX_UNIT_BYTES
        pc16_displacements(trial)
        for ps in (out,trial):
            assert all(0<len(ps[l])-s-2<32766 for s in m['geometry_sites'])
            g=m['sprite_group']
            delta=sum(map(len,ps[g:m['bob_group']]))-m['mixed_site']-2
            assert -32766<delta<32766 and not delta&1
        result=repack_ap20(parent,tok,out,title)
        audit=inspect(parse(result))
        assert not audit['issues'] and not token_role_issues(audit['tokens'])
        n=dict(m)
        n.update(identity(result),public_low_offset=target,private_rearm=True,
                 lifecycle_bytes=len(out[l]),lifecycle_free=MAX_UNIT_BYTES-len(out[l]),
                 geometry_pc16=[len(out[l])-s-2 for s in m['geometry_sites']],
                 pc16_max=max(map(abs,links.values())),rearm_reserve=reserve,
                 public_rearm=False,installable=False)
        if retired_db:n['retired_db_page']=True
        return result,n
    newimage,newmeta=repack(image,meta)
    newview,newinfo=repack(view,info)
    print('M19_PRIVATE_REARM_LINK',newmeta['sha256'],len(code),newmeta['rearm_reserve'],flush=True)
    return newimage,newmeta,newview,newinfo


def link_public_rearm(vasm,source_root,acquired,private,sprite,*,retired_upper=False,retired_db=False):
    """Combine the independently source-assembled Sprite delta with the
    exact private rearm LIFE and a source-linked op9/10 bridge."""
    from compiler_relocation import unpack_ap20,repack_ap20
    from compiler_bridge_v2_probe import MAX_UNIT_BYTES
    from ap20_v2_island_dispatch import pc16_displacements
    from audit_ap20 import inspect,parse,token_role_issues
    from m19_s2k_gate_identity import identity
    assert sha256(acquired[0]).hexdigest()==MIXED_ACQUIRE_SHA
    if retired_db:
        assert retired_upper and private[1]['retired_db_page']
        assert sha256(private[0]).hexdigest()==private[1]['sha256']
    else:
        assert sha256(private[0]).hexdigest()==PRIVATE_REARM_SHA
    d=len(DISPATCH_V2)
    pi=private[3]
    size=len(unpack_ap20(private[2])[1][143])
    labels=pi['session_labels']
    eq={k:d+labels[k]-size for k in ('s3x_up_audit','s3x_le_guard',
        'i3c16_s3f_lock','i3c16_s3f_unlock','AGSP_S3A3_OWNER')}
    eq['RP_OLD_REARM']=d+pi['public_low_offset']-size
    source=Path(source_root)/'src/native/m19_s3'
    if retired_upper:
        for k in REARM_LABELS:
            eq[k]=d+labels[k]-size
        with tempfile.TemporaryDirectory(prefix='m19_retired_upper_') as tmp:
            p=Path(tmp)/REARM_PUBLIC_LIFE
            p.write_text(retired_upper_life_source(source,retired_db=retired_db),encoding='ascii')
            names=('s3x_rp_entry','s3x_ru_entry') if retired_db else ('s3x_rp_entry',)
            code,off=query.public.tail(vasm,p,eq,names)
    else:
        code,off=query.public.tail(vasm,source/REARM_PUBLIC_LIFE,eq,('s3x_rp_entry',))
    assert off['s3x_rp_entry']==0
    target=size-d
    def repack(parent,m,priv,pm,rev,rm):
        tok,old,title=unpack_ap20(parent)
        pt,pp,pz=unpack_ap20(priv)
        rt,rp,rz=unpack_ap20(rev)
        assert tok==pt==rt and title==pz==rz and len(old)==len(pp)==len(rp)
        c=m.get('core_group',142);l=m.get('lifecycle_group',143);g=m['sprite_group']
        assert [i for i,(a,b) in enumerate(zip(old,pp)) if a!=b]==[c,l]
        for i,(a,b) in enumerate(zip(old,rp)):
            if a==b or i==g:continue
            assert a[:2]==b[:2]==RBSR and unpack_from('>H',a,2)[0]==g
            assert a[:4]==b[:4] and a[6:]==b[6:]
        assert old[c]==rp[c] and old[l]==rp[l] and old[g]!=rp[g]
        site=pm['public_low_site'];oldoff=pm['public_low_offset']
        marker=RBSR+pack('>HH',l,oldoff)+b'\x4e\x75'
        assert len(pp[l])==size and pp[c][site:site+8]==marker
        out=list(rp)
        out[c]=pp[c][:site]+RBSR+pack('>HH',l,target)+b'\x4e\x75'+pp[c][site+8:]
        out[l]=pp[l]+code
        assert out[l][:size]==pp[l] and len(out[c])==len(pp[c])
        assert all(len(p)<=MAX_UNIT_BYTES for p in out)
        links=pc16_displacements(out)
        reserve=min(query.public.RESERVE,MAX_UNIT_BYTES-len(out[l]))&~1
        assert reserve>=12288
        trial=list(out)
        for k in (l,m['geometry_group'],g):
            trial[k]+=bytes(reserve)
            assert len(trial[k])<=MAX_UNIT_BYTES
        pc16_displacements(trial)
        for ps in (out,trial):
            assert all(0<len(ps[l])-s-2<32766 for s in m['geometry_sites'])
            delta=sum(map(len,ps[g:m['bob_group']]))-rm['mixed_site']-2
            assert -32766<delta<32766 and not delta&1
        result=repack_ap20(priv,tok,out,title)
        audit=inspect(parse(result))
        assert not audit['issues'] and not token_role_issues(audit['tokens'])
        n=dict(rm)
        n.update(identity(result),public_low_offset=target,private_rearm=True,
                 lifecycle_bytes=len(out[l]),lifecycle_free=MAX_UNIT_BYTES-len(out[l]),
                 geometry_pc16=[len(out[l])-s-2 for s in m['geometry_sites']],
                 pc16_max=max(map(abs,links.values())),rearm_reserve=reserve,
                 public_rearm=True,retired_upper=retired_upper,installable=False)
        if retired_db:
            n['retired_db_page']=True
            n['retired_db_entry']=target+off['s3x_ru_entry']
            # Source coordinates only; never part of the AP20 payload.
            n['retired_upper_source_start']=target
            n['retired_upper_source_bytes']=len(code)
            n['retired_upper_old_rearm']=pi['public_low_offset']
        return result,n
    newimage,newmeta=repack(*acquired[:2],*private[:2],*sprite[:2])
    newview,newinfo=repack(*acquired[2:],*private[2:],*sprite[2:])
    print('M19_PUBLIC_RETIRED_UPPER_LINK' if retired_upper else 'M19_PUBLIC_REARM_LINK',
          newmeta['sha256'],len(code),newmeta['rearm_reserve'],flush=True)
    return newimage,newmeta,newview,newinfo


def rearm_db_source(s,source):
    # The former no-DB guard is replaced only in the new variant.
    # Both raw callers must capture/compare the page receipt before
    # any effect, after the complete existing off-list scan.
    s=once(s,'    tst.l 32(a2)\n    bne.w s3x_rr_raw_no\n','')
    s=once(s,'    lea -28(sp),sp\n','    lea -68(sp),sp\n')
    s=once(s,'    lea 28(sp),sp\n','    lea 68(sp),sp\n')
    s=once(s,'    move.l d0,24(a2)\n    bsr.l i3c16_s3f_unlock\n',
        '    move.l d0,24(a2)\n    movea.l 456(a5),a0\n    lea 28(a2),a1\n'
        '    moveq #0,d0\n    bsr.l s3x_rr_page\n    cmpi.l #1,d0\n'
        '    bne.w s3x_rr_unlock_no\n    bsr.l i3c16_s3f_unlock\n')
    s=once(s,'    cmp.w 8(a0),d0\n    bne.s s3x_rr_same_no\n    moveq #1,d0\n',
        '    cmp.w 8(a0),d0\n    bne.s s3x_rr_same_no\n'
        '    movea.l 456(a5),a0\n    lea 28(a2),a1\n'
        '    moveq #1,d0\n    bsr.l s3x_rr_page\n')
    return s+'\n'+(source/'M19_S3A3_RETIRED_DB_PAGE_MC68020.s').read_text(encoding='ascii')


def retired_upper_life_source(source,*,retired_db=False):
    # Source-exact context prefix from the qualified owner. Its later
    # receipt scan requires state31 and is intentionally not called
    # during a state15/state4/5 target transition. Full audit at entry
    # and exit remains mandatory. Never copy a binary or a shadow root.
    owner=(source/'M19_S3A3_EXCLUSIVE_OWNER_MC68020.s').read_text(encoding='ascii')
    a=owner.index('s3x_ow_owner:\n')
    z=owner.index("    ; Verify the caller's claimed mask against the actual six records.",a)
    prefix=owner[a:z]
    assert set(re.findall(r'\bS3X_[A-Z_]+\b',prefix))=={
        'S3X_ANCHOR_BYTES','S3X_SESSION','S3X_RESERVED'}
    prefix=prefix.replace('s3x_ow_','s3x_ru_')+'    moveq #1,d0\n    rts\ns3x_ru_guard_no:\n    moveq #0,d0\n    rts\n'
    rearm=(source/REARM).read_text(encoding='ascii')
    if retired_db:rearm=rearm_db_source(rearm,source)
    eqs='\n'.join(re.findall(r'(?m)^RR_[A-Z]+ equ [0-9]+$',rearm))
    assert len(eqs.splitlines())==8
    raw=rearm[rearm.index('s3x_rr_same:\n'):]
    raw=raw.replace('s3x_rr_','s3x_ru_')
    raw=once(raw,'    bsr.l s3x_ow_owner\n','    bsr.l s3x_ru_owner\n')
    raw=once(raw,'    tst.l RR_READY(a4)\n    bne.w s3x_ru_raw_no\n',
        '    tst.l RR_READY(a4)\n    bne.w s3x_ru_raw_no\n'
        '    cmp.l RR_J(a4),d7\n    bne.w s3x_ru_raw_no\n'
        '    tst.l RR_PAIR+32(a4)\n    bne.w s3x_ru_raw_no\n'
        '    move.l RR_CTL(a4),d0\n    cmpi.l #1,d0\n    beq.s s3x_ru_retired_phase\n'
        '    cmpi.l #2,d0\n    bne.w s3x_ru_raw_no\ns3x_ru_retired_phase:\n'
        '    lea 1420(a4),a0\n    lea 1848(a4),a1\n    moveq #56,d1\n'
        's3x_ru_empty_lows:\n    tst.l (a0)+\n    bne.w s3x_ru_raw_no\n'
        '    tst.l (a1)+\n    bne.w s3x_ru_raw_no\n    dbra d1,s3x_ru_empty_lows\n')
    life=(source/REARM_PUBLIC_LIFE).read_text(encoding='ascii')
    life=once(life,'    bra.l RP_OLD_REARM\n',
        '    cmpi.l #11,d0\n    beq.l s3x_ru_entry\n    bra.l RP_OLD_REARM\n')
    upper=(source/RETIRED_UPPER_LIFE).read_text(encoding='ascii')
    if retired_db:
        upper=once(upper,'    move.l d0,24(a2)\n    move.l #1,-4(a2)\n',
            '    move.l d0,24(a2)\n    movea.l 456(a5),a0\n    lea 28(a2),a1\n'
            '    moveq #0,d0\n    bsr.l s3x_ru_page\n    cmpi.l #1,d0\n'
            '    bne.w s3x_ru_unlock\n    move.l #1,-4(a2)\n')
    return (life+'\n'+upper+
        '\nS3X_ANCHOR_BYTES equ 2132\nS3X_SESSION equ 1656\nS3X_RESERVED equ 1840\n'+
        eqs+'\n'+prefix+'\n'+raw)
