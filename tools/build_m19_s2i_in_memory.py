#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-only alpha.7: append bank editor to byte-exact alpha.6."""
import argparse
import json
from hashlib import sha1,sha256
from pathlib import Path
from struct import pack,unpack_from
from audit_ap20 import inspect,parse,token,token_role_issues,walk_tokens
from compiler_relocation import GETP,RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_s2d_in_memory import build_s2d
from build_m19_s2h_in_memory import build_s2h,protected,ROOT
from verify_m19_s2h_delivery import S2H_SHA,verify_library

APIS=(('aga del sprite','00,0'),('aga ins sprite','00,0,0,0'),
      ('aga sprite palette','00,0'))
OLD_GROUP=225
SHIFT=2*len(APIS)
GROUP=OLD_GROUP+SHIFT


def shifted(i):
    return i+SHIFT if i>=OLD_GROUP else i


def build_s2i(vasm):
    before=protected()
    parent,info=build_s2h(vasm)
    from verify_m19_s2i_delivery import pre_s2i_library
    assert parent==pre_s2i_library(before[0],before[1]) and sha256(parent).hexdigest()==S2H_SHA
    verify_library(parent,before[1])
    tok,old,title=unpack_ap20(parent)
    assert len(old)==234 and info['sprite_group']==OLD_GROUP
    mid,extra=build_s2d(vasm,hotspots=True,clipping=True,priority=True,
                       ergonomics=True,bank_edit=True)
    _,native,_=unpack_ap20(mid)
    assert len(native)==219
    assert native[142]==old[142] and extra['root']==info['root']
    assert extra['record_bytes']==196 and extra['sprite_at']==info['sprite_at']
    at=extra['bank_edit_at']
    extended=native[213]
    assert len(old[OLD_GROUP])==len(DISPATCH_V2)+at
    assert extended[:len(old[OLD_GROUP])]==old[OLD_GROUP]
    assert len(extended)>len(old[OLD_GROUP])
    assert all(extended[len(DISPATCH_V2)+at+i:len(DISPATCH_V2)+at+i+2]==b'\x60\x00'
               for i in (0,4,8))
    parts=list(old)
    parts[OLD_GROUP]=extended
    for i,part in enumerate(parts):
        if part.startswith(RBSR):
            g,off=unpack_from('>HH',part,2)
            parts[i]=RBSR+pack('>HH',shifted(g),off)+part[6:]
    nt=bytearray(tok)
    prior=list(walk_tokens(tok))
    for r in prior:
        for k,role in enumerate(('instruction','function')):
            pos=r['offset']+2*k
            nt[pos:pos+2]=pack('>H',shifted(r[role]))
    stubs=[]
    additions=b''
    entries={}
    for i,(name,sig) in enumerate(APIS):
        entry=OLD_GROUP+2*i+1
        off=at+4*i
        stubs.extend((GETP,RBSR+pack('>HH',GROUP,off)+b'\x4e\x75'))
        additions+=token(name,1,entry,sig)
        entries[name]=entry
    parts[OLD_GROUP:OLD_GROUP]=stubs
    nt=bytes(nt[:-6])+additions+bytes(nt[-6:])
    nz=title.replace(b'0.15.0-alpha.6',b'0.15.0-alpha.7')
    assert nz!=title and len(nz)==len(title)
    assert len(parts)==len(old)+SHIFT and all(len(p)<=MAX_UNIT_BYTES for p in parts)
    # Recheck all old units, including the practically full Close/End island.
    for i,p in enumerate(old):
        q=parts[shifted(i)]
        if i==OLD_GROUP:
            assert q[:len(p)]==p
        elif p.startswith(RBSR):
            g,off=unpack_from('>HH',p,2)
            assert q==RBSR+pack('>HH',shifted(g),off)+p[6:]
        else:
            assert q==p
    links=pc16_displacements(parts)
    reserve=list(parts)
    reserve[GROUP]+=bytes(16384)
    assert len(reserve[GROUP])<=MAX_UNIT_BYTES
    reserved=pc16_displacements(reserve)
    image=repack_ap20(parent,nt,parts,nz)
    assert unpack_ap20(image)==(nt,parts,nz)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=[r for r in walk_tokens(nt) if r['signature']]
    before_rows=[r for r in prior if r['signature']]
    assert len(rows)==len(before_rows)+len(APIS)
    assert [(r['name'],r['signature']) for r in rows[:-len(APIS)]]==[
            (r['name'],r['signature']) for r in before_rows]
    assert [(r['name'],r['signature']) for r in rows[-len(APIS):]]==list(APIS)
    for r,p in zip(rows,before_rows):
        assert (r['instruction'],r['function'])==(shifted(p['instruction']),shifted(p['function']))
    for r in rows[-len(APIS):]:
        assert r['instruction']==1 and r['function']==entries[r['name']]
    assert protected()==before
    return image,dict(info,parent_sha=S2H_SHA,sha256=sha256(image).hexdigest(),
        bytes=len(image),git_blob=sha1(f'blob {len(image)}'.encode()+b'\0'+image).hexdigest(),
        commands=len({r['name'] for r in rows}),signatures=len(rows),entries=len(parts),
        sprite_group=GROUP,new_group=shifted(info['new_group']),
        playfield_entry=shifted(info['playfield_entry']),
        playfield_group=shifted(info['playfield_group']),
        remapped={k:shifted(v) for k,v in info['remapped'].items()},
        sprite_unit_bytes=len(parts[GROUP]),sprite_group_free=MAX_UNIT_BYTES-len(parts[GROUP]),
        unit142=len(parts[142]),unit142_free=MAX_UNIT_BYTES-len(parts[142]),
        pc16_max=max(map(abs,links.values())),reserve_pc16=max(map(abs,reserved.values())),
        bank_edit_at=at,bank_edit_entries=entries,
        installable=False,runtime_tested=False,compiler_tested=False)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    a=p.parse_args()
    image,meta=build_s2i(a.vasm)
    other,check=build_s2i(a.vasm)
    assert image==other and meta==check
    print('S2I_EXACT_SOURCE_BUILD_PASS '+json.dumps(meta,sort_keys=True),flush=True)
