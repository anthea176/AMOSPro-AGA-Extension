#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Integrated source-only mixed-depth AGBO painter on the stage-1 image.

Equal depth retains the native Blitter path. Mixed depth uses clipped
68020 memory bitfields on the validated Safe back page, no Chip allocation.
"""
from build_primitives_in_memory import alpha30_reference
from hashlib import sha256
from struct import pack, pack_into, unpack_from
from m68k_emit import A, D, I, M, Code
from opt020_p1d_fragment_emit import bitfield_dynamic
from mixed_depth_in_memory import ROOT, build as build_stage1, batch, load_emitter
from m19_g5_bob_geometry_source import PINS, variant, once
from m19_g5_aba_p2e_source_link import P2D_BASE, source_native_probe, overlay_g5_geometry
from compiler_relocation import unpack_ap20, repack_ap20
from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements

STAGE1_SHA = "42958018271be2b0fcff44f1126cf4e2ee346e1457b14540e93fbf55708ce2f9"
GROUP = 250
ARENA = 34


def pinned(name):
    raw = (ROOT / 'tools' / (name + '.py')).read_bytes()
    assert sha256(raw).hexdigest() == PINS[name], name
    return variant(name, raw.decode())


def emit_cpu_mixed(c, S, G, B, L, *, planes=False):
    # Reuse the already validated 384-byte private frame.
    # All fields are longs, disjoint from the historical frame locals.
    # Call the existing per-Bob plane selection with default RP mask $ff.
    c.move(I(255,'w'), M(4,64+24), 'b')
    if planes:
        G('logical_ptr',A(0)); c.move(M(0,27),M(4,64+24),'b')
    L('plane_selection_call')
    c.raw('61ff00000000')  # BSR.L relocated to same-island p2c_apply_planes
    c.move(I(0),D(0)); c.move(M(4,64+24),D(0),'b')
    S(D(0),'selection')
    G('gfx',A(6)); c.call_os(-228)  # WaitBlit before CPU access
    S(I(0),'plane')
    L('mixed_plane')
    G('plane',D(6)); G('dstdepth',D(7)); c.alu('cmp',D(7),6); B(4,'ok')
    G('selection',D(0))
    c.word(0x0d00)  # BTST D6,D0
    B(7,'mixed_next_plane')
    # Source plane pointer, or zero for high planes.
    S(I(0),'srcrow')
    G('depth',D(7)); c.alu('cmp',D(7),6); B(4,'mixed_zero_source')
    c.move(D(6),D(0)); c.shift(0,2,left=True); c.move(A(4),D(1))
    c.alu('add',D(0),1); c.move(D(1),A(0)); c.move(M(0,8),D(0))
    S(D(0),'srcrow')
    L('mixed_zero_source')
    G('dst',A(0)); c.move(D(6),D(0)); c.shift(0,2,left=True)
    c.move(A(0),D(1)); c.alu('add',D(0),1); c.move(D(1),A(0))
    c.move(M(0,8),D(0)); S(D(0),'dstrow')
    # Row origin offsets. MULU.W covers the established UWORD axes/stride.
    G('sy',D(0)); G('stride',D(1)); c.word(0xc0c1)
    G('srcrow',D(1)); c.tst(D(1)); B(7,'mixed_no_src_row')
    c.alu('add',D(0),1); S(D(1),'srcrow')
    L('mixed_no_src_row')
    G('mask',D(1)); c.tst(D(1)); B(7,'mixed_no_mask_row')
    c.alu('add',D(0),1)
    L('mixed_no_mask_row')
    S(D(1),'maskrow')
    G('dy',D(0)); G('dst_stride',D(1)); c.word(0xc0c1)
    G('dstrow',D(1)); c.alu('add',D(1),0); S(D(0),'dstrow')
    G('ch',D(0)); S(D(0),'rows')
    L('mixed_row')
    G('sx',D(0)); S(D(0),'srcbit')
    G('dx',D(0)); S(D(0),'dstbit')
    G('cw',D(0)); S(D(0),'remaining')
    L('mixed_chunk')
    G('remaining',D(2)); c.imm('cmp',16,D(2)); B(3,'mixed_chunk_width')
    c.move(I(16),D(2))
    L('mixed_chunk_width')
    G('srcbit',D(0)); G('dstbit',D(1))
    G('srcrow',A(0)); c.move(I(0),D(4)); c.move(A(0),D(5)); c.tst(D(5))
    B(7,'mixed_source_ready')
    c.raw(bitfield_dynamic(0xe9c0,0,4,0,2).hex())
    L('mixed_source_ready')
    G('maskrow',A(2)); c.move(A(2),D(5)); c.tst(D(5))
    B(7,'mixed_store')
    c.raw(bitfield_dynamic(0xe9c0,2,3,0,2).hex())
    c.tst(D(3)); B(7,'mixed_chunk_next')
    G('dstrow',A(1))
    c.raw(bitfield_dynamic(0xe9c0,1,5,1,2).hex())
    c.word(0xbb44)  # EOR.W D5,D4
    c.alu('and',D(3),4,'w')
    c.word(0xbb44)
    L('mixed_store')
    G('dstrow',A(1))
    c.raw(bitfield_dynamic(0xefc0,1,4,1,2).hex())
    L('mixed_chunk_next')
    for key in ('srcbit','dstbit'):
        G(key,D(0)); c.alu('add',D(2),0); S(D(0),key)
    G('remaining',D(0)); c.alu('sub',D(2),0); S(D(0),'remaining')
    B(6,'mixed_chunk')
    for key,stride in (('srcrow','stride'),('maskrow','stride'),('dstrow','dst_stride')):
        G(key,D(0)); c.tst(D(0)); B(7,'mixed_advance_'+key)
        G(stride,D(1)); c.alu('add',D(1),0); S(D(0),key)
        L('mixed_advance_'+key)
    G('rows',D(0)); c.quick(1,D(0),sub=True); S(D(0),'rows'); B(6,'mixed_row')
    L('mixed_next_plane')
    G('plane',D(0)); c.quick(1,D(0)); S(D(0),'plane'); B(0,'mixed_plane')


def private_pair():
    name='m19_p0d_private_blit_emit'
    s=pinned(name)
    guard="G('depth', D(1)); c.alu('cmp', D(1), 0); B(6, 'reject')"
    old=once(s,guard,"G('depth', D(1)); c.alu('cmp', D(1), 0); L('depth_branch'); B(6, 'reject')")
    old_raw,old_labels=load_emitter(name,old)['emit_private_bob_blit']()
    s=once(s,guard,"""G('depth', D(1)); c.alu('cmp', D(1), 0)
    L('mixed_resume')  # entered after original CMP, flags preserved by BNE
    B(5,'reject')
    c.imm('cmp',8,D(0)); B(2,'reject')
    S(D(0),'dstdepth')""")
    s=once(s,"G('depth', D(0)); c.imm('cmp', i+1, D(0)); B(5, skip)",
             "G('dstdepth', D(0)); c.imm('cmp', i+1, D(0)); B(5, skip)")
    start=s.index('    # InitRastPort initializes')
    end=s.index("    L('ok')",start)
    s=s[:start]+"    emit_cpu_mixed(c,S,G,B,L)\n"+s[end:]
    scope=load_emitter(name,s,emit_cpu_mixed=emit_cpu_mixed)
    scope['F'].update(dstdepth=308,selection=312,plane=316,srcrow=320,
                      dstrow=324,maskrow=328,rows=332,srcbit=336,dstbit=340,remaining=344)
    new,new_labels=scope['emit_private_bob_blit']()
    return old_raw,old_labels,new,new_labels


def mark_gate(name,fn,entry,guard,condition):
    s=pinned(name)
    old=once(s,guard,guard.replace('B(6,','L("mixed_guard"); B(6,'))
    raw,labels=load_emitter(name,old)[fn]()
    at=labels['mixed_guard']
    return at-labels[entry], raw[at:at+4], condition


def build(parent):
    stage1,_=build_stage1(parent)
    assert sha256(stage1).hexdigest()==STAGE1_SHA
    tokens,parts,title=unpack_ap20(stage1)
    bob=bytearray(parts[GROUP])
    original,labels,*_=source_native_probe()
    original,_=overlay_g5_geometry(original,labels)
    # The entire old Batch backend has been detached by stage 1. It is
    # standalone, and has no callbacks from the chained P2d native source.
    old_batch,_=batch()
    assert bob[ARENA:ARENA+len(old_batch)]==old_batch
    assert all(not (part[:2]==b'\xfe1' and
        int.from_bytes(part[2:4],'big')==GROUP and
        int.from_bytes(part[4:6],'big')<len(old_batch)) for part in parts)
    old,ol,new,nl=private_pair()
    resume=nl['mixed_resume']
    replacement=bytearray(new[resume:])
    # All BSR.W / branches after resume remain in this tail.
    call=nl['plane_selection_call']-resume
    hook=P2D_BASE+labels['p2c_apply_planes']
    pack_into('>i',replacement,call+2,hook-(ARENA+call+2))
    assert len(replacement)<=len(old_batch)
    bob[ARENA:ARENA+len(replacement)]=replacement
    base=P2D_BASE+labels['private_bob_blit_entry']
    at=base+ol['depth_branch']
    assert bob[at:at+4]==old[ol['depth_branch']:ol['depth_branch']+4]
    assert bob[at:at+4]==original[at-P2D_BASE:at-P2D_BASE+4]
    pack_into('>Hh',bob,at,0x6600,ARENA-(at+2))
    # Source-pinned depth gates, equal-size condition changes only.
    gates=(
        ('m19_p0d_safe_bank_blit_emit','emit_safe_bank_blit','draw_live_image_resolved',
         "c.alu('cmp',D(1),0); B(6,'draw_reject')",5),
        ('m19_p0j_frame_image_preflight_emit','emit_image_preflight','image_frame_preflight_entry',
         "G('depth',D(0));c.alu('cmp',D(1),0);B(6,'img_gate_return')",2),
    )
    for name,fn,entry,guard,condition in gates:
        offset,expected,cond=mark_gate(name,fn,entry,guard,condition)
        pos=P2D_BASE+labels[entry]+offset
        assert bob[pos:pos+4]==expected==original[pos-P2D_BASE:pos-P2D_BASE+4]
        if entry=='draw_live_image_resolved':
            # Before Safe or painting, require real inactive bitmap depth
            # to agree with the already validated state. Keep equal-depth
            # DMA painter unchanged. D0=state depth, D1=source depth.
            from m19_p0d_safe_bank_blit_emit import F
            reject=pos+2+unpack_from('>h',expected,2)[0]
            helper_at=ARENA+len(replacement)
            helper=Code()
            helper.branch(5,'refuse')  # flags from original CMP
            helper.move(M(4,F['bitmap']),A(0))
            helper.move(I(0),D(1)); helper.move(M(0,5),D(1),'b')
            helper.alu('cmp',D(1),0)
            helper.branch(6,'refuse')
            ok_site=len(helper.b); helper.raw('60000000')
            helper.label('refuse')
            bad_site=len(helper.b); helper.raw('60000000')
            raw=bytearray(helper.out())
            pack_into('>h',raw,ok_site+2,pos+4-(helper_at+ok_site+2))
            pack_into('>h',raw,bad_site+2,reject-(helper_at+bad_site+2))
            pack_into('>Hh',bob,pos,0x6000,helper_at-(pos+2))
            assert len(replacement)+len(raw)<=len(old_batch)
            bob[helper_at:helper_at+len(raw)]=raw
            replacement.extend(raw)
        else:
            bob[pos]=0x60|cond
    before=parts[GROUP]
    allowed=set(range(ARENA,ARENA+len(replacement))) | set(range(at,at+4))
    # Gate sites are source labels verified in the loop; only those bytes
    # and the detached Batch arena are mutable.
    for name,fn,entry,guard,condition in gates:
        offset,_,_=mark_gate(name,fn,entry,guard,condition)
        pos=P2D_BASE+labels[entry]+offset
        allowed.update(range(pos,pos+4))
    assert len(bob)==len(before) and all(a==b or i in allowed
                                        for i,(a,b) in enumerate(zip(before,bob)))
    parts[GROUP]=bytes(bob)
    image=repack_ap20(stage1,tokens,parts,title)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    assert pc16_displacements(parts)
    return image,dict(bytes=len(image),sha256=sha256(image).hexdigest(),
                      mixed_tail_bytes=len(replacement),source_only=True)


if __name__=='__main__':
    print('MIXED_AGBO_SOURCE',build(alpha30_reference())[1])
