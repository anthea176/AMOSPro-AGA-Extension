#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-linked actual CORE Close/End hooks, on exact logical parent."""
from hashlib import sha256
from struct import pack,pack_into,unpack_from
from pathlib import Path
from tempfile import TemporaryDirectory
from compiler_relocation import unpack_ap20,repack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import inspect,parse,walk_tokens,token_role_issues
from m19_s2k_gate_identity import identity
from m19_s3a3_v14_checkpoint import linked
from build_m19_s2r_in_memory import assemble_bin
from m19_s2f_clip_source import once
from emit_m19_s2d_ext_close_slice import section
import m19_s3a3_logical_source as logical

PARENT_SHA=logical.PARENT_SHA
LOGICAL_SHA='1c40b12ecd600381bee5329dfbcc7b4d5fb44439ea1c74d336f53429597b6dda'
STAGE='I3c-close'
TITLE=b'I3cltest'
CORE_LABELS=logical.CORE_LABELS+('s3x_close_bridge','s3x_post_pending')
GEO_LABELS=('i2e_stage','s3x_lr_intersect')
GEO_MARKERS=(bytes.fromhex('a55a53b3000b4e75'),bytes.fromhex('a55a53b3000c4e75'))
GEO_GROUP=144
RESERVE=16384
LIFE_LABELS=logical.LIFE_LABELS+('AGSP_S3A3_CLOSE','s3x_lr_schema','s3x_lr_live_guard')+GEO_LABELS
normalize=logical.normalize

def prepare(work,source,glue):
    logical.prepare(work,source,glue)
    p=work/glue
    s=p.read_text(encoding='ascii')
    old=section(s,'s3x_pre_live:\n','; Shared private proofs.')
    s=once(s,old,'''s3x_pre_live:
    moveq #7,d0
    bsr.w s3x_close_bridge
    bra.s s3x_pre_out
s3x_pre_no:
    move.l #-211,d0
s3x_pre_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

s3x_postclose:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a3,a4
    moveq #8,d0
    bsr.w s3x_close_bridge
    movem.l (sp)+,d1-d7/a0-a6
    rts

s3x_close_failed:
    movem.l d0-d1/a0-a4,-(sp)
    movea.l p2f_root(pc),a4
    move.l a4,d0
    beq.s s3x_fail_out
    moveq #9,d0
    bsr.w s3x_close_bridge
s3x_fail_out:
    movem.l (sp)+,d0-d1/a0-a4
    rts

; One existing checked AP20 entry; no additional relocation stub.
; A6 callback is stack-local, never retained across calls.
s3x_close_bridge:
    move.l a6,-(sp)
    movea.l a4,a0
    lea (L_UNIT142_0666C.l,pc),a3
    lea s3x_cursor_apply(pc),a6
    bsr.w s3x_checked_entry
    movea.l (sp)+,a6
    rts

; Real CloseScreen already succeeded, but reclaim did not. Keep
; library handles/root and never expose the dead Screen in State.
s3x_post_pending:
    clr.l (a2)
    bsr.w p2k_abort_close
    moveq #0,d0
    bra.w p2g_closed_return

''')
    p.write_text(s,encoding='ascii')
    p=work/'M19_S2B_CLOSE_RECLAIM_MC68020.s'
    s=once(p.read_text(encoding='ascii'),
           '    bmi.w p2k_close_unlink\n','    bmi.w s3x_post_pending\n')
    p.write_text(s,encoding='ascii')

def split_geometry(source):
    s=logical.life_source(source)
    geo=logical.stage_source(source)
    assert s.count(geo)==1
    at=s.index(geo)
    # Only independently assembled staging/geometry/rectangle helpers.
    # All their local references move together, unmodified.
    return s[:at],s[at:]

def life_source(source):
    s,_=split_geometry(source)
    s=once(s,'AGSP_S3A3_CHECKED:\n','''AGSP_S3A3_CHECKED:
    cmpi.l #7,d0
    bcs.s s3x_ck_old_ops
    cmpi.l #9,d0
    bls.l AGSP_S3A3_CLOSE
    moveq #0,d0
    rts
s3x_ck_old_ops:
''')
    s+='\n'+(source/'M19_S3A3_EXCLUSIVE_CLOSE_MC68020.s').read_text(encoding='ascii')
    for name,i in zip(GEO_LABELS,(11,12)):
        s+='\n'+name+':\n    dc.w $a55a,$53b3,$'+format(i,'04x')+'\n    rts\n'
    return s

def relocate(core,child,labels,life_index,dispatcher_size):
    core,meta=logical.relocate(core,child,labels,life_index,dispatcher_size)
    meta.update(exclusive_close_hooks=True,exclusive_postclose_quarantine=True,
                exclusive_close_public_token=False)
    return core,meta

def compare_linked(old_image,old_info,image,info):
    ot,old,_=unpack_ap20(old_image);nt,new,_=unpack_ap20(image)
    assert ot==nt and len(old)==len(new)
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==[142,143]
    assert info['unit142_free']>=0 and info['lifecycle_free']>=16384
    # Authenticated v14 ancestor. Every backend and original lifetime
    # body is exact up to the start of the already source-linked owner.
    cut=34+old_info['session_labels']['s3x_backend_end']
    assert new[143][:cut]==old[143][:cut]
    assert info['registry_version']==14 and info['record_slots']==8

def compare_logical(old_image,old_info,image,info):
    assert sha256(old_image).hexdigest()==LOGICAL_SHA
    ot,old,_=unpack_ap20(old_image);nt,new,_=unpack_ap20(image)
    assert ot==nt and len(old)==len(new)
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]==[142,143]
    a,b=old_info['session_labels'],info['session_labels']
    cut=a['s3x_select']
    assert b['s3x_select']==cut
    norm=bytearray(new[142][:cut])
    # Only three legacy call/branch operands and the cursor prologue
    # branch target may differ ahead of the actual integration glue.
    for key in ('s3x_postclose','s3x_close_failed'):
        site=a[key+'_call']
        assert b[key+'_call']==site
        assert new[142][site:site+2]==old[142][site:site+2]==b'\x61\x00'
        assert site+2+unpack_from('>h',new[142],site+2)[0]==b[key]
        norm[site:site+4]=old[142][site:site+4]
    site=a['s3x_postclose_call']+6
    assert old[142][site:site+2]==new[142][site:site+2]==b'\x6b\x00'
    assert site+2+unpack_from('>h',new[142],site+2)[0]==b['s3x_post_pending']
    norm[site:site+4]=old[142][site:site+4]
    site=a['ENTRY_UNIT142_0652C']
    assert old[142][site:site+2]==new[142][site:site+2]==b'\x60\xff'
    assert site+2+unpack_from('>i',new[142],site+2)[0]==b['s3x_cursor_public']
    norm[site:site+6]=old[142][site:site+6]
    assert bytes(norm)==old[142][:cut]
    cut=34+a['AGSP_S3A3_CHECKED']
    assert a['AGSP_S3A3_CHECKED']==b['AGSP_S3A3_CHECKED']
    norm=bytearray(new[143][:cut])
    shifts=[]
    for label in ('s3x_lr_schema','s3x_lr_live_guard'):
        target=b[label]+34
        sites=[at for at in range(34,cut-5,2)
               if norm[at:at+2]==old[143][at:at+2]==b'\x61\xff'
               and at+2+unpack_from('>i',norm,at+2)[0]==target]
        assert len(sites)==1,(label,sites)
        site=sites[0]
        shift=target-(site+2+unpack_from('>i',old[143],site+2)[0])
        assert 0<shift<64
        shifts.append(shift)
        norm[site+2:site+6]=old[143][site+2:site+6]
    assert shifts[0]==shifts[1]
    assert bytes(norm)==old[143][:cut]
    print('M19_CLOSE_LOGICAL_DELTA_PASS',flush=True)

def geometry_unit(vasm,source_root):
    _,src=split_geometry(Path(source_root)/'src/native/m19_s3')
    with TemporaryDirectory(prefix='m19_close_geo_') as tmp:
        folder=Path(tmp);p=folder/'geometry.s'
        head='; AGA_NATIVE_MIN_CPU: MC68020\ns3x_geo_start:\n'
        p.write_text(head+src+'\n    dc.l '+','.join(x+'-s3x_geo_start' for x in GEO_LABELS)+'\n',encoding='ascii')
        raw=assemble_bin(Path(vasm).resolve(),folder,p,'geometry-labels.bin')
        offsets=unpack_from('>2I',raw,len(raw)-8)
        p.write_text(head+src,encoding='ascii')
        geo=assemble_bin(Path(vasm).resolve(),folder,p,'geometry.bin')
        assert geo==raw[:-8]==assemble_bin(Path(vasm).resolve(),folder,p,'geometry-again.bin')
        assert offsets[0]==4 and 0<offsets[0]<offsets[1]<len(geo)
        assert not any(v&1 for v in offsets)
        return geo,offsets

def final_link(provisional,meta,old,geo,offsets):
    tok,parts,title=unpack_ap20(provisional)
    _,oldparts,_=unpack_ap20(old)
    assert oldparts[143].endswith(geo), 'geometry extraction must be byte-exact'
    assert len(parts)==249
    # AP20 remap exactly as the already-qualified S3a.1 Close split.
    # No public token targets the new private geometry unit.
    mp={i:i+int(i>=GEO_GROUP) for i in range(len(parts))}
    life=parts[143]
    sites=[len(DISPATCH_V2)+meta['session_labels'][x] for x in GEO_LABELS]
    assert sites==[len(life)-16,len(life)-8]
    for marker,site,off in zip(GEO_MARKERS,sites,offsets):
        assert life.count(marker)==1 and life[site:site+8]==marker
        life=life.replace(marker,RBSR+pack('>HH',GEO_GROUP,off)+b'\x4e\x75')
    out=[]
    for i,part in enumerate(parts):
        if i==143:
            out.extend((life,DISPATCH_V2+geo));continue
        if part.startswith(RBSR):
            g,off=unpack_from('>HH',part,2)
            part=RBSR+pack('>HH',mp[g],off)+part[6:]
        elif part.startswith(DISPATCH_V2):
            # The only cross-unit references in established code are
            # CORE->LIFE and Sprite->Bob; prove every other unit has none.
            refs=[at for at in range(0,len(part)-1,2) if part[at:at+2]==RBSR]
            if i==142:
                assert all(unpack_from('>H',part,at+2)[0]==143 for at in refs)
            elif i==meta['sprite_group']:
                at=meta['mixed_site']
                assert refs==[at]
                g,off=unpack_from('>HH',part,at+2)
                assert g==meta['bob_group']
                part=part[:at]+RBSR+pack('>HH',mp[g],off)+part[at+6:]
            else:
                assert not refs,(i,refs)
        out.append(part)
    nt=bytearray(tok)
    for row in walk_tokens(tok):
        pack_into('>HH',nt,row['offset'],mp[row['instruction']],mp[row['function']])
    nt=bytes(nt)
    rows=list(walk_tokens(nt))
    assert len(rows)==len(list(walk_tokens(tok)))
    for a,b in zip(walk_tokens(tok),rows):
        assert (b['name'],b['signature'],b['instruction'],b['function'])==(
            a['name'],a['signature'],mp[a['instruction']],mp[a['function']])
        assert GEO_GROUP not in (b['instruction'],b['function'])
    assert len(out)==250 and all(len(x)<=MAX_UNIT_BYTES for x in out)
    assert all(out[mp[i]]==p for i,p in enumerate(parts)
               if i not in (143,meta['sprite_group']) and not p.startswith(RBSR))
    disp=[len(life)-s-2 for s in sites]
    assert disp==[14,6]
    links=pc16_displacements(out)
    trial=list(out)
    for i in (143,GEO_GROUP,mp[meta['sprite_group']]):
        trial[i]+=bytes(RESERVE)
        assert len(trial[i])<=MAX_UNIT_BYTES
    # Simulate the future reserve BEFORE the tail stubs, as in the
    # historical split. This does not change LIFE->adjacent distance.
    reserve_links=pc16_displacements(trial)
    out_image=repack_ap20(provisional,nt,out,title)
    audit=inspect(parse(out_image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    info=dict(meta)
    for k in ('new_group','playfield_entry','playfield_group','private_entry',
              'sprite_collision_entry','sprite_select_entry','sprite_capture_entry',
              'sprite_mixed_entry','sprite_group','bob_group'):
        if k in info:info[k]=mp[info[k]]
    for k in ('remapped','ergonomics_entries','bank_edit_entries','geometry_entries'):
        if k in info:info[k]={name:mp[i] for name,i in info[k].items()}
    info.update(identity(out_image),entries=250,geometry_group=GEO_GROUP,
                geometry_bytes=len(out[GEO_GROUP]),geometry_free=MAX_UNIT_BYTES-len(out[GEO_GROUP]),
                geometry_sites=sites,geometry_offsets=list(offsets),geometry_pc16=disp,
                pc16_max=max(map(abs,links.values())),
                reserve_pc16=max(map(abs,reserve_links.values())),
                geometry_exact=True,installable=False)
    return out_image,info

def link_close(vasm,alpha10,exact,source_root,cache):
    import sys
    variant=sys.modules[__name__]
    old,oldinfo=linked(vasm,alpha10,exact,source_root,cache,logical)
    provisional,meta=linked(vasm,alpha10,exact,source_root,cache,variant)
    compare_logical(old,oldinfo,provisional,meta)
    geo,offsets=geometry_unit(vasm,source_root)
    image,info=final_link(provisional,meta,old,geo,offsets)
    assert (image,info)==final_link(provisional,meta,old,geo,offsets)
    print('M19_CLOSE_GEOMETRY_EXACT_SPLIT_PASS',len(geo),info['lifecycle_free'],info['geometry_free'],flush=True)
    return image,info
