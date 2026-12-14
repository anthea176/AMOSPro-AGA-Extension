#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-ABA P2e: source-relinked complete alpha.25 AP20 candidate, IN MEMORY.

Reconstruct the only 137 old-vs-active P2d differences from source:
  * 117 G5 geometry bytes in 37 authenticated windows
  * 16 G4 Get AGA Bob bytes, from exact MC68020 source
  * 2 G6 ERR262 BSR target bytes, from exact source labels
  * 2 L2 SafePort BNE target bytes, from exact source labels.

Re-assemble the exact L2 80-byte and G4/S2k 2334-byte tails using the
already project-pinned vasm 68020 Motorola assembler. The ORIGINAL
assembly MUST first reproduce alpha.25 bytes exactly. Only then link
their relocations against the recomposed P2d source and relocate 27
BOBS AP20 stubs plus the source-authenticated embedded Sprite/Bob RBSR.

A private AP20 HUNK is returned in RAM and checked by the official audit.
NEVER write a .Lib to dist/, never install, and never claim WinUAE Runtime B,
actual AMOS Compiler C or a physical Amiga qualification.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from subprocess import check_output
from struct import pack,pack_into,unpack_from
from tempfile import TemporaryDirectory
from collections import Counter

from audit_ap20 import parse,inspect,token_role_issues,walk_tokens
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_s2r_in_memory import assemble_bin
from build_m19_s2k_mixed_in_memory import CALLBACKS
from m19_p2a_public_bob_col_emit import IDENTITY_DELTA
from m19_p0a_get_bob_emit import emit_get_bob
from m19_g4_p0a_get_bob_emit import emit_g4_p0a_get_bob
from m19_g4_bob_resolve_source import tail_sources
from m19_g2384_sprite_bob_relocate import _route, SPRITE, MIXED, GET_BOB
from m19_g5_aba_p2d_full_layout_probe import source_native_probe
from m19_g5_aba_p2d_geometry_overlay import overlay_g5_geometry
from m19_g5_agbo_registry_full_source import (
    ROOT,ALPHA25_SHA,LAST_GOOD_SHA,P2D_SHA,BOB_GROUP,P2D_BASE,
    P2D_CONTEXT_DELTA,
)
from m19_p2d_bob_auto_update_emit import emit_bob_auto_update

L2_SRC=ROOT/'src/native/m19_p2d_l2/M19_L2_FIRST_BIND_TAIL_MC68020.s'
L2_BLOB='7ba22dbcefb0125919a67095b9ec22548181cca8'
L2_FIRST=60928
G4_FIRST=61008
ORIGINAL_GROUP=63342
SOURCE_OLD=53890
SOURCE_NEW=55858
G4_TAIL_BYTES=2334
L2_TAIL_BYTES=80
OLD_DIFFS=137
OLD_G4_BYTE_EDITS=16
BOUNDARY_PATTERN=bytes.fromhex('202c00140280000000016600')
L2_FAIL=0xC07A
L2_ROOT=0xDA10
assert (L2_FIRST,G4_FIRST,G4_FIRST-L2_FIRST)==(60928,61008,80)


def blob_id(path:Path):
    raw=path.read_bytes()
    return sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()


def bne_site(native:bytes):
    at=native.find(BOUNDARY_PATTERN)
    if at<0 or native.find(BOUNDARY_PATTERN,at+2)>=0:
        raise ValueError('L2 branch is not unique in source-emitted P2d')
    return at+len(BOUNDARY_PATTERN)-2


def target(native:bytes,site:int):
    if native[site:site+2]!=bytes.fromhex('6600'):
        raise ValueError('Expected source BNE.W at L2 branch')
    return site+2+unpack_from('>h',native,site+2)[0]


def branch(op:int,at:int,dest:int):
    delta=dest-at-2
    if not -32768<=delta<=32767 or delta%2 or delta==0:
        raise ValueError(('PC16 range violation',op,at,dest,delta))
    return pack('>Hh',op,delta)


def arm_blit(code:bytearray,legacy:bytes,legacy_labels:dict,
             labels:dict,active_group:bytes):
    old_site=legacy_labels['public_blit_arm']
    old_src=branch(0x6100,old_site,legacy_labels['program_end_arm_entry'])
    old_fix=branch(0x6100,old_site,legacy_labels['b8_b7_arm_end_nodraw_entry'])
    if legacy[old_site:old_site+4]!=old_src:
        raise ValueError('G6 ERR262 source root differs')
    if active_group[P2D_BASE+old_site:P2D_BASE+old_site+4]!=old_fix:
        raise ValueError('alpha.25 G6 ERR262 witness differs')
    new_site=labels['public_blit_arm']
    if code[new_site:new_site+4]!=branch(
        0x6100,new_site,labels['program_end_arm_entry']):
        raise ValueError('new P2d Blit armer source mismatch')
    code[new_site:new_site+4]=branch(
        0x6100,new_site,labels['b8_b7_arm_end_nodraw_entry'])
    assert len({i for i,(a,b) in enumerate(zip(old_src,old_fix)) if a!=b})==2
    return old_site,new_site


def g4_capture(code:bytearray,legacy:bytes,old_labels:dict,
               labels:dict,active_group:bytes):
    old,ob=emit_get_bob()
    new,nb=emit_g4_p0a_get_bob()
    if len(old)!=4550 or len(new)!=4550 or ob!=nb:
        raise ValueError('G4 capture source/ABI drift')
    # Verify ALL 8 source-authenticated 68020 bounds, no opcode scans.
    diff=[i for i,(a,b) in enumerate(zip(old,new)) if a!=b]
    if len(diff)!=OLD_G4_BYTE_EDITS:
        raise ValueError('G4 exact 16-byte source diff disappeared')
    old_root=old_labels['get_entry']-ob['get_entry']
    new_root=labels['get_entry']-nb['get_entry']
    for i in diff:
        if legacy[old_root+i]!=old[i]:
            raise ValueError('G4 old P2d emitted source differs')
        if active_group[P2D_BASE+old_root+i]!=new[i]:
            raise ValueError('G4 active alpha25 witness differs')
        if code[new_root+i]!=old[i]:
            raise ValueError('G4 new-source expected pre-edit byte differs')
        code[new_root+i]=new[i]
    return (len(diff),old_root,new_root)


def l2_assembly(vasm:Path,relative_end:int,root:int,fail:int,cont:int):
    if blob_id(L2_SRC)!=L2_BLOB:
        raise ValueError('Verified MC68020 L2 assembler source was modified')
    # VASM needs actual section labels for PC-relative operands; absolute
    # EQU offsets are not linkable as PC references. Define the original
    # targets in a PRIVATE zero-filled assembly section and emit only
    # the tail after that section. Dummy bytes never enter the library.
    ordered=sorted(((cont,'L2_SelectResume'),(fail,'L_BOBS_0C07A'),
                    (root,'L_BOBS_0DA10')))
    if (len({position for position,name in ordered})!=3 or
        any(position<=0 or position>=relative_end or position&1
            for position,name in ordered)):
        raise ValueError('L2 local source symbol positions invalid')
    text='; AGA_NATIVE_MIN_CPU: MC68020\n'
    last=0
    for position,name in ordered:
        text+=f'    ds.b {position-last}\n{name}:\n'
        last=position
    text+=f'    ds.b {relative_end-last}\n'
    text+='    include "M19_L2_FIRST_BIND_TAIL_MC68020.s"\n'
    with TemporaryDirectory(prefix='g5_p2e_l2_') as folder:
        work=Path(folder)
        (work/'master.s').write_text(text,encoding='ascii')
        (work/L2_SRC.name).write_bytes(L2_SRC.read_bytes())
        out=assemble_bin(vasm,work,work/'master.s','l2_tail.bin')
    if len(out)!=relative_end+L2_TAIL_BYTES:
        raise ValueError(('L2 section/tail size changed',len(out),
                          relative_end+L2_TAIL_BYTES))
    if any(out[:relative_end]):
        raise ValueError('Temporary L2 label section was not zero-filled')
    return out[relative_end:]


def g4_assembly(vasm:Path,callbacks:dict[str,int],first:int):
    sources=tail_sources(callbacks,first,IDENTITY_DELTA)
    if set(sources)!={'master.s','M19_S2K_BOB_BRIDGE_MC68020.s',
                    'M19_G4_COLLISION_DYNAMIC_MC68020.s',
                    'M19_G4_BOB_RESOLVE_MC68020.s'}:
        raise ValueError('G4 source lineage differs')
    with TemporaryDirectory(prefix='g5_p2e_s2k_') as folder:
        work=Path(folder)
        for name,src in sources.items():
            (work/name).write_text(src,encoding='ascii')
        out=assemble_bin(vasm,work,work/'master.s','s2k_g4_tail.bin')
    if len(out)!=G4_TAIL_BYTES:
        raise ValueError(('S2k G4 tail source size changed',len(out)))
    return out


def callbacks_for(labels):
    return {key:P2D_BASE+labels[name] for key,name in CALLBACKS.items()}


def build_candidate(vasm:Path):
    vasm=Path(vasm).resolve()
    if not vasm.is_file():
        raise ValueError('Cannot find project-pinned vasm executable')
    canonical=(ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    active=canonical
    from verify_g5_g6_alpha26_delivery import ALPHA26_SHA, BASE_REF
    if sha256(canonical).hexdigest()==ALPHA26_SHA:
        # After the author-approved alpha.26 activation the SOURCE parent
        # remains the exact alpha.25 bytes at a frozen Git ref, never a
        # second installable library or a disassembly.
        active=check_output(
            ['git','show',BASE_REF+':dist/AMOSPro_AGA.Lib'],cwd=ROOT)
    good=(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes()
    if (len(active)!=199216 or sha256(active).hexdigest()!=ALPHA25_SHA
        or len(good)!=136708 or sha256(good).hexdigest()!=LAST_GOOD_SHA):
        raise ValueError('STOP: protected canonical files/source base changed')

    tokens,parts,title=unpack_ap20(active)
    if len(parts)!=260 or len(parts[BOB_GROUP])!=ORIGINAL_GROUP:
        raise ValueError('STOP: unexpected AP20 groups')
    bob=parts[BOB_GROUP]
    legacy,old_labels,old_service=emit_bob_auto_update(P2D_CONTEXT_DELTA)
    if len(legacy)!=SOURCE_OLD or sha256(legacy).hexdigest()!=P2D_SHA:
        raise ValueError('STOP: historic P2d source SHA changed')
    if sum(a!=b for a,b in zip(legacy,bob[P2D_BASE:L2_FIRST]))!=OLD_DIFFS:
        raise ValueError('STOP: unknown alpha25 source modifications')

    native,labels,new_service,oldsize=source_native_probe()
    if oldsize!=SOURCE_OLD or len(native)!=SOURCE_NEW:
        raise ValueError('STOP: new P2d source ancestry changed')
    wide,geometry=overlay_g5_geometry(native,labels)
    if (geometry['components'],geometry['windows'],
        geometry['changed_bytes'])!=(13,37,117):
        raise ValueError('STOP: G5 source geometry coverage changed')
    work=bytearray(wide)
    g4_info=g4_capture(work,legacy,old_labels,labels,bob)
    arm_info=arm_blit(work,legacy,old_labels,labels,bob)

    old_site,new_site=bne_site(legacy),bne_site(native)
    # Both original source branches target the same emitted selector
    # continuation. Only trusted source-label movement may change offsets.
    old_dest=target(legacy,old_site)
    new_dest=target(native,new_site)
    delta=SOURCE_NEW-SOURCE_OLD
    if (old_dest+P2D_BASE!=L2_FAIL or
        new_dest!=old_dest+delta or new_site!=old_site+delta):
        raise ValueError(('L2 source-offset/branch target moved unexpectedly',
                          old_dest,new_dest,old_site,new_site,delta))
    old_group_site=P2D_BASE+old_site
    new_group_site=P2D_BASE+new_site
    if bob[old_group_site:old_group_site+4]!=branch(
        0x6600,old_group_site,L2_FIRST):
        raise ValueError('Original alpha25 L2 branch is not source-linked')
    new_l2_first=P2D_BASE+len(work)
    if new_l2_first!=L2_FIRST+delta:
        raise ValueError('L2 relocation offset/length drift')
    work[new_site:new_site+4]=branch(0x6600,new_group_site,new_l2_first)

    # Re-assemble BOTH historical original tails byte-exact. No byte
    # modification to alpha25 may be accepted before these witnesses PASS.
    old_l2=l2_assembly(vasm,L2_FIRST,L2_ROOT,L2_FAIL,old_group_site+4)
    if old_l2!=bob[L2_FIRST:G4_FIRST]:
        raise ValueError('L2 source fails to reproduce alpha25 suffix')
    old_callbacks=callbacks_for(old_labels)
    old_g4=g4_assembly(vasm,old_callbacks,G4_FIRST)
    if old_g4!=bob[G4_FIRST:]:
        raise ValueError('G4 S2k source fails to reproduce alpha25 suffix')

    # Source-symbol anchored relocations, not stale patching:
    # $DA10 is the old P2d service root and maps to the new label;
    # $C07A is the old *emitted* BNE target, mapped by source equality.
    if P2D_BASE+old_labels['p2d_service_root']!=L2_ROOT:
        raise ValueError('L2 service root source label not authentic')
    root_new=P2D_BASE+labels['p2d_service_root']
    fail_new=P2D_BASE+new_dest
    if bytes(legacy[old_dest:old_dest+12])!=bytes(native[new_dest:new_dest+12]):
        raise ValueError('L2 exact source failure target body differs')
    new_l2=l2_assembly(vasm,new_l2_first,root_new,fail_new,new_group_site+4)
    new_g4_first=new_l2_first+len(new_l2)
    if new_g4_first!=G4_FIRST+delta:
        raise ValueError('New G4 tail entry not source aligned')
    new_callbacks=callbacks_for(labels)
    # G4 mixed Sprite/Bob source emits explicit lookup from prior P2d
    # API. It is RELOCATED, not silently retargeted to a new ABI.
    new_g4=g4_assembly(vasm,new_callbacks,new_g4_first)

    new_bob=(bob[:P2D_BASE]+bytes(work)+new_l2+new_g4)
    if len(new_bob)!=65310 or len(new_bob)>MAX_UNIT_BYTES:
        raise ValueError(('BOBS AP20 size overflow',len(new_bob)))
    if new_bob[:P2D_BASE]!=bob[:P2D_BASE]:
        raise ValueError('BOBS early prefix modified unexpectedly')

    updated=list(parts)
    affected=[]
    service=[];service_by_label=[];unaffected=[]
    for i,stub in enumerate(parts):
        if stub[:2]!=RBSR:continue
        group,offset=unpack_from('>HH',stub,2)
        if group!=BOB_GROUP:continue
        full=len(DISPATCH_V2)+offset
        if full<P2D_BASE:
            unaffected.append(i)
            continue
        if not P2D_BASE<=full<L2_FIRST:
            raise ValueError(('Unmapped public AP20 Bob tail target',i,full))
        old_native=full-P2D_BASE
        known=[name for name,at in old_labels.items() if at==old_native]
        if known:
            new_pos={labels[name] for name in known if name in labels}
            if len(new_pos)!=1:
                raise ValueError(('Ambiguous new Bob source label',i,known))
            new_native=new_pos.pop()
            if i in (242,243,244,245,246,247):
                service_by_label.append(i)
        else:
            if old_native<old_service or i not in (242,243,244,245,246,247):
                raise ValueError(('Unqualified source AP20 Bob stub',i,old_native))
            # The B8 fifth code is re-emitted by the exact source graph.
            # Its public getter offsets are unchanged *within the service*.
            new_native=new_service+(old_native-old_service)
            if new_native>=len(work):
                raise ValueError(('Getter position off B8 native source',i,new_native))
            service.append(i)
        new_full=P2D_BASE+new_native
        new_offset=new_full-len(DISPATCH_V2)
        if not 0<=new_offset<65536:
            raise ValueError(('AP20 unsigned offset out of range',i,new_offset))
        # Entrypoints do not all use MOVEM prologues: public Bob Off
        # deliberately starts with MOVE.L D0,-(SP). Require the exact
        # source-linked first instruction bytes instead of guessing an ABI
        # signature shared by all functions.
        if new_bob[new_full:new_full+4]!=bob[full:full+4]:
            raise ValueError(('AP20 target entry prologue differs',i,full,new_full,
                              bob[full:full+8].hex(),new_bob[new_full:new_full+8].hex()))
        updated[i]=stub[:4]+pack('>H',new_offset)+stub[6:]
        if updated[i]!=stub:affected.append((i,offset,new_offset))
    all_bob_stubs=[i for i,stub in enumerate(parts)
                   if stub[:2]==RBSR and unpack_from('>H',stub,2)[0]==BOB_GROUP]
    unchanged_stubs=[i for i in all_bob_stubs if updated[i]==parts[i]]
    if (len(all_bob_stubs)!=27 or len(affected)!=19 or
        len(service)!=5 or service_by_label!=[243] or
        set(service+service_by_label)!=set(range(242,248)) or
        len(unaffected)!=2 or len(unchanged_stubs)!=8):
        raise ValueError(('AP20 expected 19 retargets / 6 source getter paths / 2 prefix stubs drift',
                          affected,service,service_by_label,unaffected))

    # One embedded inline RBSR from the original Sprite native unit
    # points at G4/S2k Bob tail, not through the public token directory.
    mixed_entry,sprite_index,mixed_offset=_route(tokens,parts,MIXED)
    sprite_entry,sprite_by_main,_=_route(tokens,parts,SPRITE)
    get_entry,bob_by_get,_=_route(tokens,parts,GET_BOB)
    if sprite_index!=sprite_by_main or bob_by_get!=BOB_GROUP or sprite_index>=BOB_GROUP:
        raise ValueError(('Public source Sprite/Bob group ancestry diverged',
                          mixed_entry,sprite_index,sprite_entry,sprite_by_main,bob_by_get))
    sprite=parts[sprite_index]
    original_link=(RBSR+pack('>HH',BOB_GROUP,G4_FIRST-len(DISPATCH_V2))
                   +bytes.fromhex('4e75'))
    if sprite[-8:]!=original_link:
        raise ValueError('Source-authenticated embedded Sprite-Bob RBSR drift')
    updated[sprite_index]=(sprite[:-8]+RBSR+pack('>HH',BOB_GROUP,
                             new_g4_first-len(DISPATCH_V2))+bytes.fromhex('4e75'))
    if updated[sprite_index][:-8]!=sprite[:-8]:
        raise ValueError('Sprite source changed outside embedded S2k RBSR')
    updated[BOB_GROUP]=new_bob
    if any((part!=old and i not in (BOB_GROUP,sprite_index)
            and i not in {x[0] for x in affected})
           for i,(old,part) in enumerate(zip(parts,updated))):
        raise ValueError('Unauthorized AP20 native unit change')
    if pc16_displacements(updated)!=pc16_displacements(parts):
        raise ValueError('AP20 inter-island signed PC16 moved unexpectedly')
    candidate=repack_ap20(active,tokens,updated,title)
    check_token,check_parts,check_title=unpack_ap20(candidate)
    if check_token!=tokens or check_title!=title or check_parts!=updated:
        raise ValueError('AP20 HUNK roundtrip changed public ABI')
    audit=inspect(parse(candidate))
    if audit['issues'] or token_role_issues(audit['tokens']):
        raise ValueError(('AP20 official audit found issues',audit['issues']))
    if sum(bool(r['signature']) for r in walk_tokens(tokens))!=120:
        raise ValueError('Alpha25 public token signatures changed')
    # After alpha.26 activation the source reference is the historical
    # alpha.25 parent, but the canonical installed test Lib is alpha.26.
    # Comparing the current file against the *historical parent* would
    # always fail even if the build touched nothing. Guard canonical and
    # LAST_GOOD independently, without granting any write permission.
    if ((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()!=canonical or
        (ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes()!=good):
        raise ValueError('Canonical or LAST_GOOD changed during in-memory link')

    report={
       'candidate_bytes':len(candidate),
       'candidate_sha256':sha256(candidate).hexdigest(),
       'active_parent_sha256':ALPHA25_SHA,
       'native_new_bytes':len(native),'wide_g5_source_sha256':geometry['wide_geometry_sha256'],
       'bob_unit_bytes':len(new_bob),'bob_remaining':MAX_UNIT_BYTES-len(new_bob),
       'public_BOBS_rbsr':len(all_bob_stubs),'public_unchanged_stubs':unchanged_stubs,
       'public_remapped_stubs':len(affected),
       'service_stubs_by_relative_offset':service,
       'service_stubs_by_source_label':service_by_label,
       'unchanged_prefix_stubs':unaffected,
       'embedded_sprite_bob_rbsr_relinked':True,
       'sprite_native_group':sprite_index,'mixed_public_entry':mixed_entry,
       'native_g5_edits':117,'native_g4_edits':g4_info[0],
       'l2_tail_reassembled_exact':True,'g4_tail_reassembled_exact':True,
       'old_s2k_tail_sha256':sha256(old_g4).hexdigest(),
       'new_s2k_tail_sha256':sha256(new_g4).hexdigest(),
       'api_signatures':120,'ap20_groups':len(parts),
       'source_l2_old_bne':old_group_site,
       'source_l2_new_bne':new_group_site,
       'source_blit_old':P2D_BASE+arm_info[0],
       'source_blit_new':P2D_BASE+arm_info[1],
       'no_installation':True,'gates':'AP20 STATIC; B/C/D NOT RUN',
    }
    print('G5_P2E_AP20_SOURCE_RELINK_PASS',report,flush=True)
    return candidate,report


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm',required=True,type=Path)
    args=parser.parse_args()
    build_candidate(args.vasm)
