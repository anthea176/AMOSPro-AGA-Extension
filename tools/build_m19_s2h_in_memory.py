#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S2h alpha.6 source candidate, exact alpha.5 parent, no installation."""
import argparse,json
from hashlib import sha1,sha256
from pathlib import Path
from struct import pack,unpack_from
from audit_ap20 import inspect,parse,token,token_role_issues,walk_tokens
from compiler_relocation import GETP,RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_s2d_in_memory import build_s2d
from build_m19_s2g_playfield_in_memory import build_playfield,protected,ROOT
from verify_m19_s2g_playfield_delivery import S2GPF_SHA,verify_library

APIS=(('aga x sprite','00'),('aga y sprite','00'),('aga i sprite','00'),
      ('aga sprite layer','00'),('aga sprite hotspot','00,0,0'))
SHIFT=2*len(APIS)
OLD_GROUP=215
GROUP=OLD_GROUP+SHIFT
def shifted(i):
    return i+SHIFT if i>=OLD_GROUP else i

def build_s2h(vasm):
    before=protected()
    parent,old_info=build_playfield(vasm)
    from verify_m19_s2h_delivery import pre_s2h_library
    assert parent==pre_s2h_library(before[0],before[1]) and sha256(parent).hexdigest()==S2GPF_SHA
    verify_library(parent,before[1])
    tok,old,title=unpack_ap20(parent)
    assert len(old)==224 and old_info['sprite_group']==OLD_GROUP
    mid,info=build_s2d(vasm,hotspots=True,clipping=True,priority=True,ergonomics=True)
    _,native,_=unpack_ap20(mid)
    assert len(native)==219 and info['record_bytes']==196
    assert info['root']==old_info['root'] and info['sprite_at']==old_info['sprite_at']
    assert len(native[142])==len(old[142])
    at=info['sprite_at']
    assert native[213][:len(DISPATCH_V2)+at]==old[OLD_GROUP][:len(DISPATCH_V2)+at]
    assert all(native[213][len(DISPATCH_V2)+at+i:len(DISPATCH_V2)+at+i+2]==b'\x60\x00' for i in range(0,36,4))
    parts=list(old)
    parts[142]=native[142];parts[OLD_GROUP]=native[213]
    assert [i for i,(x,y) in enumerate(zip(old,parts)) if x!=y]==[142,OLD_GROUP]
    for i,part in enumerate(parts):
        if part.startswith(RBSR):
            group,off=unpack_from('>HH',part,2)
            parts[i]=RBSR+pack('>HH',shifted(group),off)+part[6:]
    nt=bytearray(tok)
    prior=list(walk_tokens(tok))
    for row in prior:
        for k,role in enumerate(('instruction','function')):
            pos=row['offset']+k*2
            nt[pos:pos+2]=pack('>H',shifted(row[role]))
    stubs=[]
    additions=b''
    entries={}
    for i,(name,sig) in enumerate(APIS):
        entry=OLD_GROUP+2*i+1
        off=at+16+4*i
        stubs.extend((GETP,RBSR+pack('>HH',GROUP,off)+b'\x4e\x75'))
        additions+=token(name,1,entry,sig)
        entries[name]=entry
    parts[OLD_GROUP:OLD_GROUP]=stubs
    nt=bytes(nt[:-6])+additions+bytes(nt[-6:])
    nz=title.replace(b'0.15.0-alpha.5',b'0.15.0-alpha.6')
    assert nz!=title and len(nz)==len(title)
    assert len(parts)==234
    assert all(len(p)<=MAX_UNIT_BYTES for p in parts)
    links=pc16_displacements(parts)
    trial=list(parts);trial[GROUP]+=bytes(16384)
    assert len(trial[GROUP])<=MAX_UNIT_BYTES
    reserved=pc16_displacements(trial)
    image=repack_ap20(parent,nt,parts,nz)
    assert unpack_ap20(image)==(nt,parts,nz)
    # Preserve every inherited unit except the two source-built v9 units.
    for i,p in enumerate(old):
        q=parts[shifted(i)]
        if i in (142,OLD_GROUP):
            continue
        if p.startswith(RBSR):
            group,off=unpack_from('>HH',p,2)
            assert q==RBSR+pack('>HH',shifted(group),off)+p[6:]
        else:
            assert q==p
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=[r for r in walk_tokens(nt) if r['signature']]
    assert len(rows)==112 and len({r['name'] for r in rows})==111
    assert [(r['name'],r['signature']) for r in rows[:-5]]==[(r['name'],r['signature']) for r in prior if r['signature']]
    assert [(r['name'],r['signature']) for r in rows[-5:]]==list(APIS)
    for r,oldrow in zip(rows[:-5],(r for r in prior if r['signature'])):
        assert (r['instruction'],r['function'])==(shifted(oldrow['instruction']),shifted(oldrow['function']))
    for r in rows[-5:]:
        assert r['instruction']==1 and r['function']==entries[r['name']]
    assert protected()==before
    return image,dict(old_info,sha256=sha256(image).hexdigest(),bytes=len(image),
        git_blob=sha1(f'blob {len(image)}'.encode()+b'\0'+image).hexdigest(),
        commands=111,signatures=112,entries=234,parent_sha=S2GPF_SHA,
        sprite_group=GROUP,new_group=shifted(old_info['new_group']),
        playfield_entry=shifted(old_info['playfield_entry']),
        playfield_group=shifted(old_info['playfield_group']),
        record_bytes=196,registry_bytes=696,registry_version=9,
        sprite_unit_bytes=len(parts[GROUP]),unit142=len(parts[142]),
        sprite_group_free=MAX_UNIT_BYTES-len(parts[GROUP]),
        unit142_free=MAX_UNIT_BYTES-len(parts[142]),
        remapped={k:shifted(v) for k,v in old_info['remapped'].items()},
        pc16_max=max(map(abs,links.values())),reserve_pc16=max(map(abs,reserved.values())),
        ergonomics_entries=entries,installable=False,runtime_tested=False,compiler_tested=False)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    a=p.parse_args();image,info=build_s2h(a.vasm)
    other,meta=build_s2h(a.vasm)
    assert image==other and info==meta
    print('S2H_EXACT_SOURCE_BUILD_PASS '+json.dumps(info,sort_keys=True),flush=True)
