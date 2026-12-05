#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Connect actual public X/Y/Image/Layer entries to the typed v14 audit.

No new AMOS token. The classic getter still uses the original scanner.
Only these four read-only entries opt in; all old mutation/collision
clients still reject the exclusive registry. Do not install this image.
"""
import json,re
from pathlib import Path
from struct import pack,unpack_from
from hashlib import sha256
from compiler_relocation import unpack_ap20,repack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from m19_s2f_clip_source import once
from m19_s2k_gate_identity import identity
from m19_s3a3_v14_checkpoint import with_schema
import m19_s3a3_public_mode_source as public
import m19_s3a3_retired_close_source as retired

NAMES=('aga x sprite','aga y sprite','aga i sprite','aga sprite layer')
STAMP='M19_S3A3_PUBLIC_QUERY_STAMP_MC68020.s'
QUERY='M19_S3A3_PUBLIC_QUERY_MC68020.s'
ERGO='M19_S2H_ERGONOMICS_MC68020.s'


def overlay(s,ergo,body,equates):
    # The frame is private to the reassembled Sprite unit. Add one
    # zero-initialized opt-in field without moving any prior field.
    m=re.findall(r'(?m)^I_FRAME equ (\d+)$',s)
    assert len(m)==1,m
    n=int(m[0])
    s=once(s,'I_FRAME equ '+str(n),
           'XP_TYPED equ '+str(n)+'\nI_FRAME equ '+str(n+4))
    s=once(s,'p2i_zero:\n','p2i_zero:\n    clr.l XP_TYPED(a2)\n')
    s=once(s,'''    movea.l a3,a0
    move.l I_ID(a2),d0
    bsr.w AGSP_S2B_SCAN''','''    tst.l XP_TYPED(a2)
    beq.s s3xp_query_legacy
    tst.l 1656(a3)
    beq.s s3xp_query_legacy
    bra.l s3xp_query_live
s3xp_query_legacy:
    movea.l a3,a0
    move.l I_ID(a2),d0
    bsr.w AGSP_S2B_SCAN''')
    a=ergo.index('s2h_get:\n')
    c=ergo.index('s2h_get_x:',a)
    getter=ergo[a:c]
    getter=once(getter,'    bsr.w p2i_init\n','    bsr.w p2i_init\n    move.l #1,XP_TYPED(a2)\n')
    # MOVE.L modifies CCR; preserve the explicit historical TST of D0.
    ergo=ergo[:a]+getter+ergo[c:]
    s=once(s,'    include "'+ERGO+'"\n',ergo+'\n')
    return s+'\n'+equates+'\n'+body+'\n'


def revise_sprite(vasm,source_root,cache,parts,meta,equates):
    import build_m19_s3a2_in_memory as parent
    cache=Path(cache);source_root=Path(source_root)
    sp=json.loads((cache/'sprite.json').read_text())
    folder=cache/'sprite';master=folder/sp['master']
    native=(cache/'sprite.raw').read_bytes()
    sg=meta['sprite_group']
    def build():
        raw,offsets=parent.sprite_source(vasm,folder,master,native,sp['meta'])
        assert raw[:-len(parent.SLOT)]==parts[sg][:-len(parent.SLOT)]
        assert all(offsets[k]==meta[k] for k in offsets)
        old=parent.public
        ergo=(folder/ERGO).read_text(encoding='ascii')
        body=(source_root/'src/native/m19_s3'/QUERY).read_text(encoding='ascii')
        try:
            parent.public=lambda s:overlay(old(s),ergo,body,equates)
            return parent.sprite_source(vasm,folder,master,native,sp['meta'])
        finally:
            parent.public=old
    raw,offsets=with_schema(parent,source_root,build)
    assert raw.endswith(parent.SLOT) and raw.count(parent.SLOT)==1
    return raw,offsets


def link_query(vasm,source_root,cache,image,meta,view,info,*,variant=None):
    tok,old,title=unpack_ap20(view)
    rt,rp,rz=unpack_ap20(image)
    sg=info['sprite_group'];core=old[142]
    labels=info['session_labels'];d=len(DISPATCH_V2)
    stamp,off=public.tail(vasm,Path(source_root)/'src/native/m19_s3'/STAMP,
                          {'XP_COORDINATE_ORIGIN':-2},('s3xp_query_stamp',))
    assert stamp==b'S3Q1' and off['s3xp_query_stamp']==0
    state=labels['L_UNIT142_001C2']
    eq='\n'.join(f'{name} equ {delta}' for name,delta in (
        ('XP_STAMP_DELTA',len(core)-state),
        ('XP_CACHE_DELTA',labels['L_UNIT142_0666C']-state),
        ('XP_CHECK_DELTA',info['checked_site']-state)))
    revise=revise_sprite
    if variant:
        stamp,more=variant.core_tail(vasm,Path(source_root),info,core)
        eq+='\n'+'\n'.join(f'{name} equ {delta}' for name,delta in more.items())
        revise=variant.revise_sprite
    raw,offsets=revise(vasm,source_root,cache,old,info,eq)
    assert (raw,offsets)==revise(vasm,source_root,cache,old,info,eq)
    # First nine historical entries keep their exact branch positions;
    # every downstream public stub is moved by a witnessed source label.
    move={}
    for key,count in zip(('bank_edit_at','geometry_at','sprite_collision_at','sprite_mixed_at'),(3,2,1,1)):
        for i in range(count):move[info[key]+4*i]=offsets[key]+4*i
    def repack(parent,parts,tokens,z,m):
        out=list(parts);g=m['sprite_group'];c=m.get('core_group',142)
        extra=stamp
        if variant:
            # Same source marker, remapped into the real AP20 group.
            assert extra[4:]==RBSR+pack('>HH',143,info['public_low_offset'])+b'\x4e\x75'
            extra=extra[:4]+RBSR+pack('>HH',m.get('lifecycle_group',143),m['public_low_offset'])+b'\x4e\x75'
        out[c]=parts[c]+extra
        assert len(out[c])<=MAX_UNIT_BYTES
        oldsite=m['mixed_site'];site=len(raw)-8
        out[g]=raw[:-8]+parts[g][oldsite:oldsite+8]
        assert out[g][-8:]==RBSR+pack('>HH',m['bob_group'],m['bob_at'])+b'\x4e\x75'
        changed=set()
        for i,p in enumerate(parts):
            if not p.startswith(RBSR):continue
            target,offset=unpack_from('>HH',p,2)
            if target!=g:continue
            if offset in move:
                out[i]=RBSR+pack('>HH',g,move[offset])+p[6:]
                changed.add(offset)
            else:assert offset<m['sprite_at']+36,(i,offset)
        assert changed==set(move)
        assert all(len(p)<=MAX_UNIT_BYTES for p in out)
        links=pc16_displacements(out)
        trial=list(out)
        for k in (m.get('lifecycle_group',143),m['geometry_group'],g):
            trial[k]+=bytes(public.RESERVE)
            assert len(trial[k])<=MAX_UNIT_BYTES
        pc16_displacements(trial)
        for ps in (out,trial):
            delta=sum(map(len,ps[g:m['bob_group']]))-site-2
            assert -32766<delta<32766 and not delta&1
        result=repack_ap20(parent,tokens,out,z)
        audit=inspect(parse(result));assert not audit['issues'] and not token_role_issues(audit['tokens'])
        n=dict(m);n.update(offsets)
        n.update(identity(result),mixed_site=site,sprite_unit_bytes=len(out[g]),
                 sprite_group_free=MAX_UNIT_BYTES-len(out[g]),
                 unit142=len(out[c]),unit142_free=MAX_UNIT_BYTES-len(out[c]),
                 pc16_max=max(map(abs,links.values())),public_typed_query=True,
                 public_sprite_dispatch=False,installable=False)
        for k in ('lifecycle','cursor','slot0'):
            n[k+'_pc16']=[len(out[c])-j-2 for j in m[k+'_sites']]
        for k in ('session','backend','owner','lease','frame','checked'):
            n[k+'_pc16']=len(out[c])-m[k+'_site']-2
        n['query_stamp_offset']=len(core)
        if variant:
            n.update(public_low_site=len(core)+4,
                     public_low_pc16=len(out[c])-len(core)-6,
                     public_mutation_source=True)
        return result,n
    newview,newinfo=repack(view,old,tok,title,info)
    newimage,newmeta=repack(image,rp,rt,rz,meta)
    assert unpack_ap20(newimage)[0]==rt and unpack_ap20(newview)[0]==tok
    print('M19_PUBLIC_QUERY_LINK',newmeta['sha256'],newmeta['sprite_unit_bytes'],flush=True)
    return newimage,newmeta,newview,newinfo


def build(vasm,alpha10,exact,source_root,cache):
    _,_,(image,meta,view,info)=retired.build(vasm,alpha10,exact,source_root,cache)
    return link_query(vasm,source_root,cache,image,meta,view,info)
