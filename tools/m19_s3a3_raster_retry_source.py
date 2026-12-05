#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact source-linked I2h pre-write late-window reschedule.

The proven rollback image is the only parent. Reassemble each complete
width kernel from authenticated source and prove equality before making
the one same-size source substitution. Append only independent helper
code in LIFE; no binary-derived instructions and no historical changes.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from struct import unpack_from
from compiler_relocation import unpack_ap20, repack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import inspect, parse, token_role_issues
from m19_s2k_gate_identity import identity
from m19_s2f_clip_source import once
from build_m19_s2r_in_memory import assemble_bin
from m19_s3a3_public_mode_source import tail, RESERVE
import m19_s3a3_backend_source as backend

ROLLBACK_SHA='a5bb5f7ade89f985d336c72ae9977cf3aed0b448fec40813744bba19e3dd8784'
SOURCE='M19_S3A3_RASTER_RETRY_MC68020.s'
TARGETS={
    'TR_ENABLE':'i2h_enable',
    'TR_UNLOCK':'s3f_unlock',
    'TR_BUFFERS':'i2h_buffers',
    'TR_CHECK':'i2h_check',
    'TR_AFTER_WAIT':'i2h_after_wait',
    'TR_NO':'i2h_no',
    'TR_LOST':'i2h_lost',
}


def assembled(vasm, folder, source, tag):
    p=folder/'kernel.s'
    p.write_text(source,encoding='ascii')
    return assemble_bin(Path(vasm).resolve(),folder,p,tag+'.bin')


def variant_delta(vasm, folder, source, flat, width, life, start, size, end):
    prefix='i3c'+str(width)+'_'
    origin='s3x_backend'+str(width)
    late=prefix+'i2h_irq_late'
    names=list(TARGETS.values())+['i2h_irq_late','i2h_irq_lost']
    original=backend.variant(flat,width)
    # All symbols and the changed instructions come from the original
    # source. The trailer is assembly metadata, never executable code.
    trailer='\n    dc.l '+','.join(prefix+n+'-'+origin for n in names)+'\n'
    old=assembled(vasm,folder,original,'old'+str(width))
    labeled=assembled(vasm,folder,original+trailer,'labels'+str(width))
    assert labeled[:-4*len(names)]==old
    offsets=dict(zip(names,unpack_from('>'+str(len(names))+'I',labeled,len(old))))
    assert len(old)==size and life[start:start+size]==old
    assert offsets['i2h_irq_lost']-offsets['i2h_irq_late']==8
    # The only H_ACT reads after the wait are the original 0 / 2
    # dispatch. A private high-WORD counter cannot change their route.
    window=original[original.index(prefix+'i2h_after_wait:'):original.index(late+':')]
    assert [line.strip() for line in window.splitlines()
            if prefix+'H_ACT(' in line]==[
                'tst.l '+prefix+'H_ACT(a2)',
                'cmpi.l #2,'+prefix+'H_ACT(a2)']
    eq={name:start+offsets[label]-end for name,label in TARGETS.items()}
    helper,ho=tail(vasm,source/SOURCE,eq,('s3x_tr_late',))
    assert ho['s3x_tr_late']==0
    hook='retry_tail_'+str(width)
    a=late+':\n    bsr.w '+prefix+'i2h_enable\n    bra.w '+prefix+'i2h_unlock_no\n'
    b=late+':\n    bra.l '+hook+'\n    nop\n'
    changed=once(original,a,b)
    # Resolve the forward PC32 branch using a zero-only assembly
    # scaffold at the actual tail coordinate. Never copy scaffold bytes.
    delta=end-start
    assert delta>=len(old) and not delta&1
    linked=assembled(vasm,folder,changed+
        '\nretry_end_'+str(width)+':\n    dcb.b '+str(delta)+
        '-(retry_end_'+str(width)+'-'+origin+'),0\n'+hook+':\n    rts\n','new'+str(width))
    assert len(linked)==delta+2 and linked[len(old):delta]==bytes(delta-len(old))
    assert linked[delta:]==b'\x4e\x75'
    new=linked[:len(old)]
    at=offsets['i2h_irq_late']
    assert new[:at]==old[:at] and new[at+8:]==old[at+8:]
    assert new[at:at+8]!=old[at:at+8]
    print('M19_RASTER_RETRY_SOURCE_HOOK',width,start+at,end,len(helper),flush=True)
    return new,helper


def link_raster_retry(vasm, source_root, candidate):
    image,meta,view,info=candidate
    assert sha256(image).hexdigest()==ROLLBACK_SHA==meta['sha256']
    assert meta['first_low_rollback'] and not meta['installable']
    source=Path(source_root)/'src/native/m19_s3'
    _,parts,_=unpack_ap20(view)
    d=len(DISPATCH_V2);life=parts[143]
    flat=backend.flatten(source)
    patches=[];extra=b''
    with TemporaryDirectory(prefix='m19_raster_retry_') as tmp:
        folder=Path(tmp)
        for width in backend.WIDTHS:
            start=d+info['session_labels']['s3x_backend'+str(width)]
            nxt=d+info['session_labels'].get('s3x_backend'+str(width*2),
                                             info['session_labels']['s3x_backend_end'])
            size=nxt-start
            assert size>0
            new,helper=variant_delta(vasm,folder,source,flat,width,life,start,size,len(life)+len(extra))
            patches.append((start,size,new))
            extra+=helper
    assert extra

    def repack(parent,m):
        tok,old,title=unpack_ap20(parent)
        l=m.get('lifecycle_group',143);g=m['sprite_group']
        # Production and CPU-view LIFE may have different remapped
        # AP20 references outside these self-contained width kernels.
        assert len(old[l])==len(life)
        updated=bytearray(old[l])
        for start,size,new in patches:
            assert old[l][start:start+size]==life[start:start+size]
            updated[start:start+size]=new
        out=list(old);out[l]=bytes(updated)+extra
        assert [i for i,(a,b) in enumerate(zip(old,out)) if a!=b]==[l]
        assert all(len(p)<=MAX_UNIT_BYTES for p in out)
        links=pc16_displacements(out)
        reserve=min(RESERVE,MAX_UNIT_BYTES-len(out[l]),MAX_UNIT_BYTES-len(out[g]))&~1
        assert reserve>=8192
        trial=list(out)
        for k in (l,m['geometry_group'],g):
            trial[k]+=bytes(reserve)
            assert len(trial[k])<=MAX_UNIT_BYTES
        pc16_displacements(trial)
        for ps in (out,trial):
            assert all(0<len(ps[l])-s-2<32766 for s in m['geometry_sites'])
            delta=sum(map(len,ps[g:m['bob_group']]))-m['mixed_site']-2
            assert -32766<delta<32766 and not delta&1
        result=repack_ap20(parent,tok,out,title)
        audit=inspect(parse(result))
        assert not audit['issues'] and not token_role_issues(audit['tokens'])
        n=dict(m)
        n.update(identity(result),installable=False,raster_retry=True,
                 lifecycle_bytes=len(out[l]),lifecycle_free=MAX_UNIT_BYTES-len(out[l]),
                 geometry_pc16=[len(out[l])-s-2 for s in m['geometry_sites']],
                 pc16_max=max(map(abs,links.values())),rearm_reserve=reserve)
        return result,n

    newimage,newmeta=repack(image,meta)
    newview,newinfo=repack(view,info)
    print('M19_RASTER_RETRY_LINK',newmeta['sha256'],len(extra),newmeta['lifecycle_free'],
          'SOURCE_ONLY',flush=True)
    return newimage,newmeta,newview,newinfo


# Exact source-linked palette scan acceleration. The existing alpha.16
# builder and the separately qualified hidden-tail delta remain immutable.
SCAN_PARENT_SHA='d8f06f914cdd9171d5c360d4fe1c4cea7fc7932092038c7ebaab64828cc56f33'
SCAN_SITES=(('s3f_scan','a3','d6','s3f_scan_no'),
            ('i2f_scan','a1','d7','i2f_scan_missing'))


def palette_group_source():
    """Only canonical COLOR00..31 register words; ignore their data words.

    No cache, checksum or assumed palette content. All 32 register words
    are compared in order, and any mismatch returns 0 before any skip.
    Caller has checked that 32 complete instructions remain in the span.
    D1 is scratch/result, all other registers preserved.
    """
    lines=['palette32_check:']
    for i in range(32):
        operand='(a0)' if not i else f'{4*i}(a0)'
        lines.append(f'    cmpi.w #${0x180+2*i:04x},{operand}')
        lines.append('    bne.w palette32_no')
    return '\n'.join(lines+['    moveq #1,d1','    rts',
        'palette32_no:','    moveq #0,d1','    rts','palette32_end:',''])


def scan_variant_delta(vasm,folder,source,flat,width,old_life,life,start,size,
                       retry_end,extra):
    """Prove both historical and retried width kernels before editing.

    Assemble new hooks from original source, not a byte decoder. The
    original retry hook is retained exactly. The common helper is
    appended only once, followed by two independent bounded loops per
    width. All other source coordinates and bytes are unchanged.
    """
    prefix='i3c'+str(width)+'_'
    origin='s3x_backend'+str(width)
    original=backend.variant(flat,width)
    retry,helper=variant_delta(vasm,folder,source,flat,width,old_life,
                               start,size,retry_end)
    assert retry==life[start:start+size]
    assert life[retry_end:retry_end+len(helper)]==helper
    labeled=original
    anchors=[]
    names=[]
    for scan,ptr,count,missing in SCAN_SITES:
        loop=prefix+scan+'_loop'
        end=prefix+scan+'_end'
        cont=prefix+scan+'_fast_continue'
        hook=prefix+scan+'_fast_gate'
        anchor=(loop+':\n    move.l ('+ptr+')+,d0\n'
                '    cmpi.l #$fffffffe,d0\n    beq.w '+end+'\n')
        labeled=once(labeled,anchor,anchor+cont+':\n')
        anchors.append((anchor,loop,end,cont,hook,ptr,count,prefix+missing))
        names.extend((loop,cont))
    trailer='\n    dc.l '+','.join(n+'-'+origin for n in names)+'\n'
    old=assembled(vasm,folder,original,'scan-old'+str(width))
    labeled_raw=assembled(vasm,folder,labeled+trailer,'scan-labels'+str(width))
    assert old==old_life[start:start+size] and len(old)==size
    assert labeled_raw[:size]==old and len(labeled_raw)==size+4*len(names)
    offsets=dict(zip(names,unpack_from('>'+str(len(names))+'I',labeled_raw,size)))
    changed=labeled
    tails=[]
    for anchor,loop,end,cont,hook,ptr,count,missing in anchors:
        assert offsets[cont]==offsets[loop]+12
        changed=once(changed,anchor,loop+':\n    bra.l '+hook+'\n    nop\n    nop\n    nop\n')
        # A partial/noncanonical group is processed by the original path.
        tails.append(f"""
{hook}:
    cmpi.l #32,{count}
    bcs.s {hook}_slow
    cmpi.w #$0180,({ptr})
    bne.s {hook}_slow
    move.l a0,-(sp)
    movea.l {ptr},a0
    bsr.l palette32_check
    movea.l (sp)+,a0
    tst.l d1
    beq.s {hook}_slow
    lea 128({ptr}),{ptr}
    subi.l #32,{count}
    bne.s {hook}
    bra.l {missing}
{hook}_slow:
    move.l ({ptr})+,d0
    cmpi.l #$fffffffe,d0
    beq.l {end}
    bra.l {cont}
""")
    common=len(life)-start
    target=common+len(extra)
    suffix=('\npalette_scan_scaffold:\n    dcb.b '+str(common)+
            '-(palette_scan_scaffold-'+origin+'),0\n'+palette_group_source())
    if extra:
        suffix+=('palette_scan_pad:\n    dcb.b '+str(target)+
                 '-(palette_scan_pad-'+origin+'),0\n')
    names+=['palette32_check','palette32_end']+[a[4] for a in anchors]
    trailer='\n    dc.l '+','.join(n+'-'+origin for n in names)+'\n'
    full=assembled(vasm,folder,changed+suffix+''.join(tails)+trailer,
                   'scan-fast'+str(width))
    body=full[:-4*len(names)]
    newoff=dict(zip(names,unpack_from('>'+str(len(names))+'I',full,len(body))))
    assert all(newoff[k]==v for k,v in offsets.items())
    assert newoff['palette32_check']==common
    assert body[size:common]==bytes(common-size)
    shared_end=newoff['palette32_end']
    assert common<shared_end<=len(body)
    if extra:
        assert shared_end<=target
        assert body[common:shared_end]==extra[:shared_end-common]
        assert body[shared_end:target]==bytes(target-shared_end)
        assert newoff[anchors[0][4]]==target
    else:
        assert newoff[anchors[0][4]]==shared_end
    verify=bytearray(old)
    out=bytearray(retry)
    for _,loop,_,cont,_,_,_,_ in anchors:
        a,b=offsets[loop],offsets[cont]
        assert retry[a:b]==old[a:b]
        verify[a:b]=out[a:b]=body[a:b]
    assert bytes(verify)==body[:size]
    assert len(out)==size
    print('M19_PALETTE_SCAN_SOURCE_HOOKS',width,
          [start+offsets[a[1]] for a in anchors],len(body)-target,flush=True)
    return bytes(out),body[target:],len(helper)


def link_palette_scan(vasm,source_root,rollback,candidate):
    """Source only: combine exact hidden-tail parent with faster scans."""
    image,meta,view,info=candidate
    assert sha256(image).hexdigest()==meta['sha256']==SCAN_PARENT_SHA
    assert meta['hidden_retired_tail'] and meta['raster_retry'] and not meta['installable']
    oldimage,oldmeta,oldview,oldinfo=rollback
    assert sha256(oldimage).hexdigest()==oldmeta['sha256']==ROLLBACK_SHA
    source=Path(source_root)/'src/native/m19_s3'
    life=unpack_ap20(view)[1][143]
    old_life=unpack_ap20(oldview)[1][143]
    flat=backend.flatten(source)
    d=len(DISPATCH_V2)
    extra=b''
    patches=[]
    retry_end=len(old_life)
    with TemporaryDirectory(prefix='m19_palette_scan_') as tmp:
        folder=Path(tmp)
        for width in backend.WIDTHS:
            key='s3x_backend'+str(width)
            nextkey='s3x_backend'+str(width*2) if width!=64 else 's3x_backend_end'
            start=d+info['session_labels'][key]
            size=info['session_labels'][nextkey]-info['session_labels'][key]
            assert start==d+oldinfo['session_labels'][key]
            assert size==oldinfo['session_labels'][nextkey]-oldinfo['session_labels'][key]
            new,addition,retry_size=scan_variant_delta(
                vasm,folder,source,flat,width,old_life,life,start,size,retry_end,extra)
            patches.append((start,size,new))
            extra+=addition
            retry_end+=retry_size
    # The previously qualified hidden ViewPort helper is retained.
    assert retry_end+80==len(life) and extra

    def repack(parent,m):
        tok,old,title=unpack_ap20(parent)
        l=m.get('lifecycle_group',143);g=m['sprite_group']
        prior=old[l]
        assert len(prior)==len(life)
        updated=bytearray(prior)
        for start,size,new in patches:
            assert prior[start:start+size]==life[start:start+size]
            updated[start:start+size]=new
        out=list(old);out[l]=bytes(updated)+extra
        assert [i for i,(a,b) in enumerate(zip(old,out)) if a!=b]==[l]
        assert all(len(p)<=MAX_UNIT_BYTES for p in out)
        links=pc16_displacements(out)
        reserve=min(RESERVE,MAX_UNIT_BYTES-len(out[l]),MAX_UNIT_BYTES-len(out[g]))&~1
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
        n.update(identity(result),installable=False,palette_scan_fast=True,
                 palette_group_offset=len(life),lifecycle_bytes=len(out[l]),
                 lifecycle_free=MAX_UNIT_BYTES-len(out[l]),
                 geometry_pc16=[len(out[l])-s-2 for s in m['geometry_sites']],
                 pc16_max=max(map(abs,links.values())),rearm_reserve=reserve)
        return result,n

    newimage,newmeta=repack(image,meta)
    newview,newinfo=repack(view,info)
    print('M19_PALETTE_SCAN_LINK',newmeta['sha256'],len(extra),
          newmeta['lifecycle_free'],'SOURCE_ONLY',flush=True)
    return newimage,newmeta,newview,newinfo
