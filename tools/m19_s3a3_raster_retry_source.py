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
