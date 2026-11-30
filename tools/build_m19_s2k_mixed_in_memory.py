#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S2k-P2c, exact alpha.9 source-only integration. Never installs.

Rebuild exact P2a first; append to the two native source islands. Reorder
complete islands, remap every token and public stub, and resolve the one
new tail marker. No native code derived from disassembly.
"""
import argparse,json,shutil,tempfile
from hashlib import sha1,sha256
from pathlib import Path
from struct import pack,pack_into,unpack_from
from audit_ap20 import inspect,parse,token,token_role_issues,walk_tokens
from compiler_relocation import GETP,RBSR,repack_ap20,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_s2d_in_memory import build_s2d,S2,assemble_bin
from build_m19_s2k_sprite_in_memory import build_sprite_collision,protected
from build_m19_p2d_in_memory import build_p2d
from build_m19_p1e_bank_edit_in_memory import build_p1e
from build_m19_p2d_l2_first_bind_in_memory import source_branch,GROUP_SIZE
from m19_p2d_bob_auto_update_emit import emit_bob_auto_update
from m19_p2a_public_bob_col_emit import IDENTITY_DELTA

P2A_SHA='cd6f6281fa7bceef202b1bc892447317e51a472750e30945cf354974e7234de8'
NAME='aga sprite bob col'
SIGNATURE='00,0,0'
RESERVE=16384
SLOT=bytes.fromhex('a55a53a2cafe4e75')
CALLBACKS={'CONTEXT':'p1c_context','IMAGE':'explicit_image_resolve_entry',
           'HOT':'p2a_pair_hotspot_entry','LOOKUP':'explicit_bank_lookup_entry',
           'MODE':'p2b_mode'}


def island(parts,g):
    lo=g
    while lo>2 and (parts[lo-1]==GETP or
           (parts[lo-1].startswith(RBSR) and unpack_from('>H',parts[lo-1],2)[0]==g)):
        lo-=1
    assert lo<g and parts[g].startswith(DISPATCH_V2)
    assert all(lo<=i<g for i,p in enumerate(parts)
               if p.startswith(RBSR) and unpack_from('>H',p,2)[0]==g)
    return list(range(lo,g+1))


def bob_tail(vasm,parts,bob):
    frozen,meta=build_p2d()
    _,historical,_=unpack_ap20(frozen)
    _,p1e=build_p1e()
    native,labels,_=emit_bob_auto_update(p1e['context_delta'])
    prior=historical[meta['group']]
    old=parts[bob]
    assert meta['group']==202 and len(prior)==GROUP_SIZE==60928
    assert bob==202 and len(old)==61008
    prefix=len(prior)-len(native)
    assert prior[prefix:]==native and prefix>=len(DISPATCH_V2)
    branch=source_branch(prior)
    # The exact reconstructed alpha.8 contains only the established L2
    # BNE patch and appended support within this BOBS ancestor.
    assert old[:branch]==prior[:branch]
    assert old[branch+4:len(prior)]==prior[branch+4:]
    assert old[branch:branch+2]==prior[branch:branch+2]
    assert IDENTITY_DELTA==0xe9a4 and p1e['context_delta']==0xef08
    identity=0x1c2+IDENTITY_DELTA
    assert parts[142][identity:identity+16]==historical[142][identity:identity+16]
    callbacks={key:prefix+labels[label] for key,label in CALLBACKS.items()}
    assert all(prefix<=off<len(prior) for off in callbacks.values())
    with tempfile.TemporaryDirectory(prefix='s2k_bob_tail_') as tmp:
        work=Path(tmp)
        names=('M19_S2K_BOB_BRIDGE_MC68020.s','M19_S2K_COLLISION_MC68020.s',
               'M19_S2K_BOB_RESOLVE_MC68020.s')
        for name in names:shutil.copyfile(S2/name,work/name)
        master=work/'master.s'
        master.write_text(''.join('S2K_BC_'+key+' equ '+str(off-len(old))+'\n'
            for key,off in callbacks.items())+
            'S2K_BC_IDENTITY equ '+str(IDENTITY_DELTA)+'\n'+
            ''.join('    include "'+name+'"\n' for name in names),encoding='ascii')
        tail=assemble_bin(vasm,work,master,'bob_tail.bin')
    assert tail and len(tail)%2==0 and len(old)+len(tail)<=MAX_UNIT_BYTES
    return tail,callbacks,prefix,p1e['context_delta']


def build_mixed_collision(vasm, *, close_source_observer=None, sprite_source_observer=None):
    before=protected()
    vasm=Path(vasm).resolve()
    parent,info=build_sprite_collision(vasm)
    assert sha256(parent).hexdigest()==P2A_SHA
    tok,parts,title=unpack_ap20(parent)
    rows=list(walk_tokens(tok))
    bob_entry,=[r['function'] for r in rows if r['name']=='aga bob col']
    bob,=unpack_from('>H',parts[bob_entry],2)
    spr=info['sprite_group']
    assert bob==202 and spr==237 and len(parts)==246
    assert len(parts[bob])==61008 and len(parts[spr])==27950
    for p in parts:
        if p.startswith(DISPATCH_V2):
            assert not any(p[i:i+2]==RBSR for i in range(0,len(p)-1,2))
    mid,meta=build_s2d(vasm,hotspots=True,clipping=True,priority=True,
                       ergonomics=True,bank_edit=True,geometry=True,
                       sprite_collision=True,sprite_mixed=True,
                       close_source_observer=close_source_observer,
                       sprite_source_observer=sprite_source_observer)
    _,units,_=unpack_ap20(mid)
    new_sprite=units[213]
    assert new_sprite[:len(parts[spr])]==parts[spr] and units[142]==parts[142]
    assert new_sprite.endswith(SLOT)
    assert new_sprite.count(SLOT)==1
    at=meta['sprite_mixed_at']
    assert at==len(parts[spr])-len(DISPATCH_V2)
    site=len(new_sprite)-len(SLOT)
    tail,callbacks,prefix,context_delta=bob_tail(vasm,parts,bob)
    bob_at=len(parts[bob])-len(DISPATCH_V2)
    assert bob_at>32767
    new_bob=parts[bob]+tail
    a,b=island(parts,spr),island(parts,bob)
    order=[i for i in range(len(parts)) if i not in a]
    start=order.index(min(b))
    order[start:start]=a
    order[order.index(spr):order.index(spr)]=[-1,-2]
    assert sorted(order)==[-2,-1]+list(range(len(parts))) and order[:2]==[0,1]
    mp={i:n for n,i in enumerate(order)}
    sg,bg=mp[spr],mp[bob]
    assert sg+1==min(mp[i] for i in b)
    mixed_entry=mp[-2]
    new=[]
    for i in order:
        if i==-1:p=GETP
        elif i==-2:p=RBSR+pack('>HH',sg,at)+b'\x4e\x75'
        elif i==spr:p=new_sprite[:site]+RBSR+pack('>HH',bg,bob_at)+b'\x4e\x75'
        elif i==bob:p=new_bob
        else:
            p=parts[i]
            if p.startswith(RBSR):
                g,o=unpack_from('>HH',p,2)
                p=RBSR+pack('>HH',mp[g],o)+p[6:]
        new.append(p)
    assert len(new)==248 and new[sg][:len(parts[spr])]==parts[spr]
    assert new[bg][:len(parts[bob])]==parts[bob] and new[142]==parts[142]
    assert all(len(p)<=MAX_UNIT_BYTES for p in new)
    for i,p in enumerate(parts):
        if i not in (spr,bob) and not p.startswith(RBSR):assert new[mp[i]]==p
    nt=bytearray(tok)
    for r in rows:
        pack_into('>HH',nt,r['offset'],mp[r['instruction']],mp[r['function']])
    nt=bytes(nt[:-6])+token(NAME,1,mixed_entry,SIGNATURE)+bytes(nt[-6:])
    nz=title.replace(b'0.15.0-S2k-P2a',b'0.15.0-alpha.9')
    assert nz!=title and len(nz)==len(title)
    image=repack_ap20(parent,nt,new,nz)
    assert unpack_ap20(image)==(nt,new,nz)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    got=list(walk_tokens(nt))
    assert [(r['name'],r['signature']) for r in got[:-1]]==[
        (r['name'],r['signature']) for r in rows]
    for r,p in zip(got,rows):
        assert (r['instruction'],r['function'])==(mp[p['instruction']],mp[p['function']])
    public=[r for r in got if r['signature']]
    assert len(public)==119 and len({r['name'] for r in public})==118
    assert (public[-1]['name'],public[-1]['signature'],public[-1]['function'])==(
        NAME,SIGNATURE,mixed_entry)
    assert all(new[i-1]==GETP for i in (mixed_entry,mp[info['sprite_collision_entry']]))
    links=pc16_displacements(new)
    reserved=list(new);reserved[sg]+=bytes(RESERVE)
    assert len(reserved[sg])<=MAX_UNIT_BYTES
    reserve_links=pc16_displacements(reserved)
    # Internal marker is not a public AP20 stub: validate separately.
    def internal(p):
        delta=sum(map(len,p[sg:bg]))-site-2
        assert -32766<delta<32766 and delta%2==0
        return delta
    direct=internal(new);spare=internal(reserved)
    result=dict(info)
    for k in ('new_group','playfield_entry','playfield_group','private_entry','sprite_collision_entry'):
        result[k]=mp[info[k]]
    for k in ('remapped','ergonomics_entries','bank_edit_entries','geometry_entries'):
        result[k]={name:mp[i] for name,i in info[k].items()}
    result.update(commands=118,signatures=119,entries=248,
        sprite_group=sg,bob_group=bg,sprite_select_entry=mp[204],sprite_capture_entry=mp[206],
        sprite_mixed_entry=mixed_entry,sprite_mixed_at=at,mixed_site=site,
        bob_at=bob_at,bob_tail_start=len(parts[bob]),bob_prefix=prefix,
        bob_callbacks=callbacks,bob_context_delta=context_delta,identity_delta=IDENTITY_DELTA,
        bob_unit_bytes=len(new[bg]),sprite_unit_bytes=len(new[sg]),
        sprite_group_free=MAX_UNIT_BYTES-len(new[sg]),bob_group_free=MAX_UNIT_BYTES-len(new[bg]),
        pc16_max=max(map(abs,links.values())),reserve_pc16=max(map(abs,reserve_links.values())),
        internal_pc16=direct,reserve_internal_pc16=spare,parent_sha=P2A_SHA,
        bytes=len(image),sha256=sha256(image).hexdigest(),
        git_blob=sha1(f'blob {len(image)}'.encode()+b'\0'+image).hexdigest(),
        installable=False,runtime_tested=False,compiler_tested=False)
    assert protected()==before
    from verify_m19_s2k_delivery import S2K_SHA,verify_library
    if sha256(before[0]).hexdigest()==S2K_SHA:
        assert image==before[0]
        verify_library(image,before[1])
    return image,result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    a=p.parse_args();image,meta=build_mixed_collision(a.vasm)
    again,other=build_mixed_collision(a.vasm)
    assert image==again and meta==other
    print('S2K_MIXED_EXACT_BUILD_PASS '+json.dumps(meta,sort_keys=True),flush=True)
