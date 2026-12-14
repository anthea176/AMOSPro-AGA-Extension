#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2f: exact P2e AP20 public RBSR route CPU tests and named alpha.26 preview.

Build the exact 201184-byte source-linked P2e in memory from pinned alpha25,
then independently execute each selected public native dispatcher under
the two pre-existing MC68020 Runtime/Compiler MEMORY MODELS. This tests
the AP20 entry/handoff, not command semantics or real AMOS Interpreter/
Compiler. Copper/Sprite/G6 preservation is independently byte-compared.

Prepare a distinct alpha.26 title ONLY IN MEMORY. Do not write .Lib, change
the active alpha.25, promote LAST_GOOD, change the public token table,
or imply Runtime B / true Compiler C / Amiga D qualification.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from audit_ap20 import parse,inspect,walk_tokens,token_role_issues
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from test_m19_p1a_getters_gate_a import dispatch_models
from m19_g5_aba_p2e_source_link import build_candidate
from m19_g5_agbo_registry_full_source import ROOT,ALPHA25_SHA,BOB_GROUP

ORIGINAL='0.15.0-alpha.25'
NAMED='0.15.0-alpha.26'
SOURCE_CANDIDATE_SHA='0afc118308c5f47cb9fd15c94b1dbfa3ee6bbd1435600f045544553f2653fafe'
NAMED_CANDIDATE_SHA='3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be'
BOBS_PUBLIC=27
RELINKED=19
G6_PREFIX=('aga copper ', 'aga sprite ')
OLD_TITLE=ORIGINAL.encode('ascii')
NEW_TITLE=NAMED.encode('ascii')
assert len(OLD_TITLE)==len(NEW_TITLE)


def named_preview(candidate:bytes):
    tok,parts,title=unpack_ap20(candidate)
    if title.count(OLD_TITLE)!=2 or NEW_TITLE in title:
        raise ValueError('alpha25 title/version occurrence count drift')
    new_title=title.replace(OLD_TITLE,NEW_TITLE)
    if (new_title.count(NEW_TITLE)!=2 or
        b'$VER: AMOSPro_AGA '+NEW_TITLE+b'\x00' not in new_title or
        OLD_TITLE in new_title):
        raise ValueError('alpha26 title / $VER identity is not exact')
    named=repack_ap20(candidate,tok,parts,new_title)
    if (len(named)!=len(candidate) or
        unpack_ap20(named)!=(tok,parts,new_title)):
        raise ValueError('alpha26 title-only AP20 round-trip changed')
    if inspect(parse(named))['issues']:
        raise ValueError('alpha26 AP20 official audit rejects named preview')
    if (named==candidate or len(named)!=201184 or
        sha256(named).hexdigest()!=NAMED_CANDIDATE_SHA):
        raise ValueError('STOP: source-only alpha26 preview size/SHA drift')
    return named


def main(vasm:Path):
    canonical=(ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    current_sha=sha256(canonical).hexdigest()
    if current_sha==NAMED_CANDIDATE_SHA:
        from subprocess import check_output
        from verify_g5_g6_alpha26_delivery import BASE_REF
        active=check_output(['git','show',BASE_REF+':dist/AMOSPro_AGA.Lib'],cwd=ROOT)
    else:
        active=canonical
    if sha256(active).hexdigest()!=ALPHA25_SHA:
        raise ValueError('STOP: source alpha.25 historical base changed')
    candidate,report=build_candidate(vasm)
    if sha256(candidate).hexdigest()!=SOURCE_CANDIDATE_SHA:
        raise ValueError('STOP: P2e candidate identity changed')
    tok,parts,title=unpack_ap20(candidate)
    oldtok,oldparts,oldtitle=unpack_ap20(active)
    if tok!=oldtok or title!=oldtitle or len(parts)!=260:
        raise ValueError('Candidate changed public API or title unexpectedly')
    if len(parts[BOB_GROUP])!=65310 or MAX_UNIT_BYTES-len(parts[BOB_GROUP])!=224:
        raise ValueError('BOBS AP20 budget unexpectedly changed')

    source_stubs={}
    for i,(before,after) in enumerate(zip(oldparts,parts)):
        if before==after:continue
        if i==BOB_GROUP:continue
        if (before[:2]==after[:2]==RBSR and before[2:4]==after[2:4]
            and before[6:]==after[6:]):
            source_stubs[i]=(unpack_from('>H',before,4)[0],
                             unpack_from('>H',after,4)[0])
            continue
        if i==202 and before[:-8]==after[:-8]:
            if (before[-8:-6]!=RBSR or after[-8:-6]!=RBSR or
                before[-2:]!=after[-2:] or
                before[-4:-2]==after[-4:-2] or
                unpack_from('>H',before,-6)[0]!=BOB_GROUP or
                unpack_from('>H',after,-6)[0]!=BOB_GROUP):
                raise ValueError('Sprite Bob inner link ABI drift')
            continue
        raise ValueError(('Unqualified AP20 group modified',i))
    if len(source_stubs)!=RELINKED:
        raise ValueError(('P2e public relocated stub count drift',len(source_stubs)))
    other_units=[i for i in range(len(parts)) if i not in
                 ({BOB_GROUP,202}|set(source_stubs))]
    if any(parts[i]!=oldparts[i] for i in other_units):
        raise ValueError('G6/Copper/other AP20 unit changed unexpectedly')
    print('G5_P2F_PUBLIC_PRESERVATION_PASS',
          {'parts':len(parts),'unaltered_units':len(other_units),
           'relinked_bobs_stubs':len(source_stubs),'g6_other_units_unchanged':True,
           'sprite_inner_link_relocated':True,
           'pc16_max':max(map(abs,pc16_displacements(parts).values()))},flush=True)

    source_rows=list(walk_tokens(tok))
    names={}
    public_map={}
    # A token may expose BOTH its instruction and function entry. For
    # example Aga Screen Close has two distinct BOBS RBSR stubs (204,228).
    # Iterate source-declared roles, never infer a unique role from only
    # the signature's first character.
    for row in source_rows:
        if not row['signature']:continue
        for role in ('instruction','function'):
            i=row[role]
            if not isinstance(i,int) or not 2<=i<len(parts):
                continue
            stub=parts[i]
            if stub[:2]!=RBSR:continue
            group,offset=unpack_from('>HH',stub,2)
            if (not 0<=group<len(parts) or
                not parts[group].startswith(DISPATCH_V2) or
                offset&1 or len(DISPATCH_V2)+offset>=len(parts[group])):
                raise ValueError(('Public source AP20 route invalid',
                                  row['name'],role,i))
            names.setdefault(i,row['name'])
            if group==BOB_GROUP:
                public_map[i]=(i,group,offset,row['name'])
    public_checks=list(public_map.values())
    all_bobs=[i for i,stub in enumerate(parts)
              if stub[:2]==RBSR and unpack_from('>H',stub,2)[0]==BOB_GROUP]
    # Alpha25 retains one 8-byte OLD Close stub (index 204) without a
    # current public token reference. G6/P1c Close instead uses index 228.
    # This is not a missing command. Verify this exact legacy stub remains
    # reachable as AP20 code and count current TOKEN routes separately.
    missing=set(all_bobs)-set(public_map)
    legacy_untokenized=204
    if (len(all_bobs)!=BOBS_PUBLIC or len(public_map)!=26 or
        missing!={legacy_untokenized} or
        parts[legacy_untokenized]!=oldparts[legacy_untokenized] or
        unpack_from('>H',parts[legacy_untokenized],4)[0]!=23410):
        raise ValueError(('P2e 26 active + one source-retained BOBS RBSR drift',
                          all_bobs,public_checks,missing))
    legacy_stub=parts[legacy_untokenized]
    legacy_group,legacy_offset=unpack_from('>HH',legacy_stub,2)
    if legacy_group!=BOB_GROUP:
        raise ValueError('Retained Close source RBSR changed group')
    public_checks.append((legacy_untokenized,legacy_group,legacy_offset,
                          'retained legacy Close stub (no public token)'))
    if set(source_stubs)-set(all_bobs):
        raise ValueError('Public moved stub leaves BOBS')
    counts={}
    for i,group,offset,name in public_checks:
        count=dispatch_models(parts,group,offset,i)
        if count!=2:
            raise ValueError(('Runtime/Compiler model route failure',name,i))
        counts[i]=count
    if sum(counts.values())!=2*BOBS_PUBLIC:
        raise ValueError('Public Bob AP20 route coverage short')

    # G6 public routes were byte preserved, but still re-check the code
    # handoff at the current COMPLETE AP20 layout (both memory models).
    g6_routes_by_index={}
    for row in source_rows:
        if not row['signature'] or not row['name'].startswith(G6_PREFIX):
            continue
        for role in ('instruction','function'):
            i=row[role]
            if not isinstance(i,int) or not 2<=i<len(parts):
                continue
            stub=parts[i]
            if stub[:2]!=RBSR:continue
            group,off=unpack_from('>HH',stub,2)
            if group==BOB_GROUP:continue
            g6_routes_by_index[i]=(i,group,off,row['name'])
    g6_routes=list(g6_routes_by_index.values())
    if len(g6_routes)<4:
        raise ValueError(('Missing G6 public native route smoke coverage',g6_routes))
    for i,group,off,name in g6_routes:
        dispatch_models(parts,group,off,i)
    print('G5_P2F_EXACT_AP20_ROUTES_CPU_PASS',
          {'bob_stubs':len(counts),'active_public_bob_routes':len(public_map),
           'retained_untokenized_close_stub':legacy_untokenized,
           'bob_model_checks':sum(counts.values()),
           'g6_routes':len(g6_routes),'g6_model_checks':2*len(g6_routes),
           'unmodified_g6_byte_for_byte':True,
           'model_layouts':['runtime','compiled'],'real_Gates_B_C_D':'NOT RUN'},
          flush=True)

    named=named_preview(candidate)
    nt,np,ntitle=unpack_ap20(named)
    if nt!=tok or np!=parts:
        raise ValueError('alpha.26 preview changed executable native source')
    named_sha=sha256(named).hexdigest()
    if named_sha!=NAMED_CANDIDATE_SHA or named_sha==SOURCE_CANDIDATE_SHA:
        raise ValueError('STOP: alpha26 SHA does not match approved RAM receipt')
    if current_sha==NAMED_CANDIDATE_SHA and named!=canonical:
        raise ValueError('STOP: installed alpha26 differs from exact named source build')
    print('G5_P2F_ALPHA26_IN_RAM_PREVIEW_PASS',{
        'version':NAMED,'bytes':len(named),'sha256':named_sha,
        'parent_p2e_sha256':SOURCE_CANDIDATE_SHA,
        'bob_ap20_bytes':len(parts[BOB_GROUP]),
        'public_signature_count':sum(bool(row['signature']) for row in source_rows),
        'native_and_public_stubs_byte_exact':True,
        'installable':False,'dist_written':False,
        'canonical_binary_unchanged':True,'LAST_GOOD_protected':True},
        flush=True)
    if (ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()!=canonical:
        raise ValueError('Current canonical Lib changed by private CPU preview')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    a=p.parse_args()
    main(a.vasm)
