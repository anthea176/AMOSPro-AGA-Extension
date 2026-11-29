#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S2k-P2a only: append Sprite/Sprite source and one token in memory.

Not the complete alpha.9, not installable. Reconstruct exact alpha.8 first.
All historical unit offsets inside native code are unchanged.
"""
import argparse,json
from hashlib import sha1,sha256
from pathlib import Path
from struct import pack,unpack_from
from audit_ap20 import inspect,parse,token,token_role_issues,walk_tokens
from compiler_relocation import GETP,RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_s2d_in_memory import build_s2d
from build_m19_s2j_in_memory import build_s2j,protected
from verify_m19_s2j_delivery import S2J_SHA,verify_library

NAME='aga sprite col'
SIGNATURE='00,0,0'
OLD_GROUP=235
GROUP=237


def shifted(i):
    return i+2 if i>=OLD_GROUP else i


def build_sprite_collision(vasm):
    before=protected()
    parent,info=build_s2j(vasm)
    from verify_m19_s2k_delivery import pre_s2k_library
    assert parent==pre_s2k_library(before[0],before[1]) and sha256(parent).hexdigest()==S2J_SHA
    verify_library(parent,before[1])
    tok,old,title=unpack_ap20(parent)
    assert len(old)==244 and len(old[OLD_GROUP])==26234
    mid,meta=build_s2d(vasm,hotspots=True,clipping=True,priority=True,
                     ergonomics=True,bank_edit=True,geometry=True,
                     sprite_collision=True)
    _,units,_=unpack_ap20(mid)
    at=meta['sprite_collision_at']
    assert at==len(old[OLD_GROUP])-len(DISPATCH_V2)
    new=units[213]
    assert new[:len(old[OLD_GROUP])]==old[OLD_GROUP]
    assert units[142]==old[142]
    assert len(new)+16384<=MAX_UNIT_BYTES
    def remap(p):
        if not p.startswith(RBSR):
            return p
        g,o=unpack_from('>HH',p,2)
        return RBSR+pack('>HH',shifted(g),o)+p[6:]
    parts=[remap(p) for p in old]
    parts[OLD_GROUP]=new
    parts[OLD_GROUP:OLD_GROUP]=[GETP,RBSR+pack('>HH',GROUP,at)+b'\x4e\x75']
    nt=bytearray(tok)
    prior=list(walk_tokens(tok))
    for r in prior:
        for k,role in enumerate(('instruction','function')):
            nt[r['offset']+2*k:r['offset']+2*k+2]=pack('>H',shifted(r[role]))
    nt=bytes(nt[:-6])+token(NAME,1,OLD_GROUP+1,SIGNATURE)+bytes(nt[-6:])
    # Deliberately not a released alpha.9 identity.
    nz=title.replace(b'0.15.0-alpha.8',b'0.15.0-S2k-P2a')
    assert len(nz)==len(title) and nz!=title
    image=repack_ap20(parent,nt,parts,nz)
    assert unpack_ap20(image)==(nt,parts,nz)
    assert len(parts)==246 and all(len(p)<=MAX_UNIT_BYTES for p in parts)
    for i,p in enumerate(old):
        if i!=OLD_GROUP:
            assert parts[shifted(i)]==remap(p),i
    links=pc16_displacements(parts)
    reserve=list(parts);reserve[GROUP]+=bytes(16384)
    reserved=pc16_displacements(reserve)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=[r for r in walk_tokens(nt) if r['signature']]
    assert len(rows)==118 and len({r['name'] for r in rows})==117
    assert [(r['name'],r['signature']) for r in rows[:-1]]==[
        (r['name'],r['signature']) for r in prior if r['signature']]
    assert (rows[-1]['name'],rows[-1]['signature'],rows[-1]['function'])==(
        NAME,SIGNATURE,OLD_GROUP+1)
    assert protected()==before
    result=dict(info)
    for k in ('new_group','playfield_entry','playfield_group'):
        result[k]=shifted(info[k])
    result['remapped']={k:shifted(v) for k,v in info['remapped'].items()}
    result.update(commands=117,signatures=118,entries=246,
        parent_sha=S2J_SHA,sprite_group=GROUP,sprite_collision_at=at,
        sprite_collision_entry=OLD_GROUP+1,sprite_unit_bytes=len(new),
        sprite_group_free=MAX_UNIT_BYTES-len(new),
        pc16_max=max(map(abs,links.values())),
        reserve_pc16=max(map(abs,reserved.values())),
        bytes=len(image),sha256=sha256(image).hexdigest(),
        git_blob=sha1(f'blob {len(image)}'.encode()+b'\0'+image).hexdigest(),
        installable=False,runtime_tested=False,compiler_tested=False)
    return image,result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    a=p.parse_args()
    x,m=build_sprite_collision(a.vasm)
    y,n=build_sprite_collision(a.vasm)
    assert x==y and m==n
    print('S2K_SPRITE_EXACT_BUILD_PASS '+json.dumps(m,sort_keys=True),flush=True)
