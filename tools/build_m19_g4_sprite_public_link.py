#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G4: authenticate alpha.14 Sprite from original source, then link G2384.

Historical source builders are read-only providers, not modified. No dist
write, Lib activation, Runtime, AMOS Compiler or hardware qualification.
"""
from __future__ import annotations
import argparse, re, shutil, tempfile
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from build_m19_g2384_bob_dynamic_candidate import build as build_g2384
from build_m19_s2d_in_memory import build_s2d,assemble_bin
from build_m19_s3a2_in_memory import (
    sprite_source as historical_sprite_source, registry,REG,PERSIST,
    CHECK,PLAN,GUARD,BLANK,S3,SLOT,KEYS,blank_source,show,frame,
    sprite_retire,priority,public,geometry_public,without_graphics_ceiling,
    audit_no_graphics_ceiling,write,read,
)
from m19_g4_sprite_public_source import (
    public as g4_public,geometry_public as g4_geometry,
    sprite_desc as g4_sprite_desc,
    first_show as g4_first_show,frame as g4_frame,
    pointer_guard as g4_pointer_guard,
)
from m19_s2f_clip_source import once

ROOT=Path(__file__).resolve().parents[1]
G4=ROOT/'src/native/m19_g4'
ACTIVE_SHA='e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7'
SPRITE_GROUP=194
RESERVE=16384
COUNTS=(3,2,1,1)

def g4_sprite_source(vasm,folder,master,native,meta):
    with tempfile.TemporaryDirectory(prefix='g4_sprite_public_') as tmp:
        work=Path(tmp)/'source'
        shutil.copytree(folder,work)
        write(work/REG,registry(REG))
        write(work/PERSIST,registry(PERSIST))
        for name in (CHECK,PLAN,GUARD):
            shutil.copyfile(S3/name,work/name)
        updates=(
            (GUARD,g4_pointer_guard),
            ('M19_S2D_PUBLIC_MC68020.s',lambda s:g4_public(public(s))),
            (BLANK,blank_source),
            ('M19_S2F_PREPARE_PLANES_MC68020.s',without_graphics_ceiling),
            ('M19_S2D_EXT_HIDDEN_SHOW_MC68020.s',lambda s:g4_first_show(show(s))),
            ('M19_S2D_EXT_FRAME_MC68020.s',lambda s:g4_frame(frame(s))),
            ('M19_S2D_EXT_RETIRE_MC68020.s',sprite_retire),
            ('M19_S2G_PRIORITY_MC68020.s',priority),
            ('M19_S2J_PUBLIC_MC68020.s',lambda s:g4_geometry(geometry_public(s))),
            ('M19_S2K_SPRITE_DESC_MC68020.s',g4_sprite_desc),
        )
        for name,fn in updates:
            path=work/name
            write(path,fn(read(path)))
        shutil.copyfile(G4/'M19_G4_SPRITE_GEOMETRY_DYNAMIC_MC68020.s',
                        work/'M19_S2J_GEOMETRY_MC68020.s')
        kernel=read(G4/'M19_G4_COLLISION_DYNAMIC_MC68020.s')
        kernel=re.sub(r'\b(?:C|F)_[A-Z_]+\b',
                      lambda m:'S2K_'+m[0],kernel)
        write(work/'s2k_kernel.s',kernel)
        m=work/master.name
        source=once(read(m),'    include "M19_S2D_PUBLIC_MC68020.s"\n',
                    's3a_pub_entry:\n    include "M19_S2D_PUBLIC_MC68020.s"\n')
        anchors=('    include "M19_S2I_AGSP_EDIT_MC68020.s"\n',
                 '    bra.w s2j_flip\n    bra.w s2j_limit\n',
                 '    bra.w s2k_public_sprite\n','    bra.w s2k_public_mixed\n')
        for n,anchor in enumerate(anchors):
            source=once(source,anchor,'s3a_offset_'+str(n)+':\n'+anchor)
        # Compile-time symbol receipts for real CPU tests. These constants
        # are stripped, so AP20 native bytes never contain test metadata.
        marks=('p2i_display_mode','s2j_normalize','s2j_intersect',
               's2k_sprite_desc','AGSP_I_SPAN','AGSP_S2J_GEOMETRY',
               's2d_pub_preget','s2d_pub_context_now','s2d_pub_palette',
               's2d_pub_expect','s2d_pub_retire_failed','s2d_pub_new_root',
               'g4_hidden_y','AGSP_S3A2_POINTER_PROOF',
               'AGSP_S3A2_GET_ONE','AGSP_S2D_ACQUIRE_BLANK_PAIR',
               'AGSP_S3A2_POINTER_RECEIPT')
        source+='\n    dc.l '+','.join('s3a_offset_'+str(n)+'-s3a_pub_entry'
                                     for n in range(4))+'\n'
        source+='    dc.l '+','.join(marks)+'\n'
        write(m,source)
        audit_no_graphics_ceiling(m)
        raw=assemble_bin(vasm,work,m,'g4_sprite.bin')
        table_bytes=16+4*len(marks)
        offsets=dict(zip(KEYS,(meta['at']+x for x in
                               unpack_from('>4I',raw,len(raw)-table_bytes))))
        receipts=dict(zip(marks,unpack_from('>'+str(len(marks))+'I',
                            raw,len(raw)-4*len(marks))))
        raw=raw[:-table_bytes]
        assert raw[:meta['at']]==native[:meta['at']]
        assert raw.endswith(SLOT) and raw.count(SLOT)==1
        assert all(0<=p<len(raw) and p%2==0 for p in receipts.values())
        for key in KEYS:
            assert raw[offsets[key]:offsets[key]+2]==b'\x60\x00',key
        return DISPATCH_V2+raw,offsets,receipts

def build(vasm, reference_alpha14=None, *, return_image=False):
    vasm=Path(vasm).resolve()
    active=(Path(reference_alpha14) if reference_alpha14 is not None
            else ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    assert sha256(active).hexdigest()==ACTIVE_SHA
    tokens,installed,_=unpack_ap20(active)
    assert len(installed)==249 and len(installed[SPRITE_GROUP])==32474
    assert installed[SPRITE_GROUP].startswith(DISPATCH_V2)
    tail=installed[SPRITE_GROUP][-len(SLOT):]
    assert tail[:2]==RBSR and tail[6:]==b'\x4e\x75'
    bob_group,bob_at=unpack_from('>HH',tail,2)
    assert bob_group==240 and bob_at>32767

    state={}
    def observe(folder,master,native,meta):
        assert not state
        prior,old_offsets=historical_sprite_source(
            vasm,folder,master,native,meta)
        prior=prior[:-len(SLOT)]+tail
        assert prior==installed[SPRITE_GROUP],(
            'STOP: S3a.2 source does not reproduce active alpha.14')
        new,new_offsets,receipts=g4_sprite_source(vasm,folder,master,native,meta)
        assert new.endswith(SLOT) and len(new)<=MAX_UNIT_BYTES
        state.update(old=prior,new=new[:-len(SLOT)]+tail,
                     old_offsets=old_offsets,new_offsets=new_offsets,meta=meta,
                     code_receipts=receipts)

    # The qualified historical builder is invoked solely to provide its
    # already source-backed assembler/include tree to the observer.
    build_s2d(vasm,hotspots=True,clipping=True,priority=True,
              ergonomics=True,bank_edit=True,geometry=True,
              sprite_collision=True,sprite_mixed=True,
              sprite_source_observer=observe)
    assert state
    parent,meta=build_g2384(parent=active)
    tok,parts,title=unpack_ap20(parent)
    assert len(parts)==257,('unexpected G2384 entries',len(parts))
    api=lambda raw:[(entry['name'],entry['signature'])
                    for entry in walk_tokens(raw)]
    assert api(tok)==api(tokens), 'G2384 changed public command names/signatures'
    # G2384 inserts AP20 entries and renumbers native groups. Locate
    # the exact source-proven Sprite unit by its code, not index 194.
    candidates=[i for i,p in enumerate(parts)
                if p.startswith(DISPATCH_V2) and len(p)==len(state['old'])
                and p[:-len(SLOT)]==state['old'][:-len(SLOT)]]
    assert len(candidates)==1,('G2384 changed Sprite code outside relocation',
                               candidates,[(i,len(p)) for i,p in enumerate(parts)
                                           if len(p)==len(state['old'])])
    sprite_group=candidates[0]
    candidate_tail=parts[sprite_group][-len(SLOT):]
    assert candidate_tail[:2]==RBSR and candidate_tail[6:]==b'\x4e\x75'
    new_bob_group,new_bob_at=unpack_from('>HH',candidate_tail,2)
    assert sprite_group<new_bob_group<len(parts) and new_bob_at>32767
    bob_receipt=meta['embedded_sprite_bob_relocation']
    assert (sprite_group,new_bob_group,new_bob_at)==(
        bob_receipt['sprite_group'],bob_receipt['bob_group'],
        bob_receipt['bob_offset'])
    assert parts[new_bob_group].startswith(DISPATCH_V2)
    assert len(DISPATCH_V2)+new_bob_at<len(parts[new_bob_group])
    new=list(parts)
    new[sprite_group]=state['new'][:-len(SLOT)]+candidate_tail
    remap={}
    for key,n in zip(KEYS,COUNTS):
        old,new_at=state['old_offsets'][key],state['new_offsets'][key]
        for j in range(n):
            old_site,new_site=old+4*j,new_at+4*j
            assert old_site not in remap
            remap[old_site]=new_site
    seen=set()
    for i,stub in enumerate(parts):
        if not stub.startswith(RBSR):continue
        group,offset=unpack_from('>HH',stub,2)
        if group!=sprite_group:continue
        if offset in remap:
            new[i]=RBSR+pack('>HH',group,remap[offset])+stub[6:]
            seen.add(offset)
        else:
            assert offset<state['meta']['at']+36,(i,offset)
    assert seen==set(remap),(seen,remap)
    assert all(len(p)<=MAX_UNIT_BYTES for p in new)
    assert all(a==b for i,(a,b) in enumerate(zip(parts,new))
               if i!=sprite_group and not a.startswith(RBSR))
    links=pc16_displacements(new)
    trial=list(new);trial[sprite_group]+=bytes(RESERVE)
    assert len(trial[sprite_group])<=MAX_UNIT_BYTES
    reserve_links=pc16_displacements(trial)
    site=len(new[sprite_group])-len(SLOT)
    def internal(units):
        displacement=sum(map(len,units[sprite_group:new_bob_group]))-site-2
        assert displacement%2==0 and -32766<displacement<32766
        return displacement
    direct=internal(new);reserved=internal(trial)
    assert (direct,reserved)==(bob_receipt['sprite_bob_pc16'],
                               bob_receipt['reserve_sprite_bob_pc16'])
    image=repack_ap20(parent,tok,new,title)
    assert unpack_ap20(image)==(tok,new,title)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    assert [(r['name'],r['signature'],r['instruction'],r['function'])
            for r in walk_tokens(tok)]==[
           (r['name'],r['signature'],r['instruction'],r['function'])
            for r in walk_tokens(unpack_ap20(image)[0])]
    assert sha256(active).hexdigest()==ACTIVE_SHA
    if reference_alpha14 is not None:
        from active_library import S2K_SHA
        assert sha256((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()).hexdigest()==S2K_SHA
    else:
        assert (ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()==active
    report=dict(sha256=sha256(image).hexdigest(),bytes=len(image),
                sprite_group=sprite_group,bob_group=new_bob_group,
                sprite_bytes=len(new[sprite_group]),
                sprite_free=MAX_UNIT_BYTES-len(new[sprite_group]),
                alpha14_source='BYTE EXACT',public_stubs=len(seen),
                internal_pc16=direct,reserve_internal_pc16=reserved,
                pc16_max=max(map(abs,links.values())),
                reserve_pc16=max(map(abs,reserve_links.values())),
                entries=len(new),installable=False,
                gates_B_C_D='NOT RUN',source_symbols=state['code_receipts'],
                public_offsets=state['new_offsets'],
                sprite_tail_site=site,bob_tail_offset=new_bob_at,
                embedded_core_lifecycle_relocation=meta['embedded_core_lifecycle_relocation'],
                embedded_sprite_bob_relocation=bob_receipt)
    if return_image:
        return image,report
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--reference-alpha14',type=Path)
    args=p.parse_args()
    result=build(args.vasm,args.reference_alpha14)
    print('G4_PUBLIC_ALPHA14_G2384_LINK_PASS',result,flush=True)
