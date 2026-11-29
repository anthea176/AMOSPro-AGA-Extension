#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private AP20 cross-island link probe, not a mixed public implementation.

Use exact S2k-P2a source build. Move its COMPLETE Sprite island immediately
before BOBS, preserving every GetP/stub association and native prefix. Audit
a synthetic tail Rbsr with the real V2 dispatcher and a trivial Bob witness.
The CPU linker model follows AMOS365 +B.s GRouB and +APComp.s LRouB/LRou4:
four-byte relative BSR, optionally a six-byte absolute JMP relay at the
end of the copied routines. Never expand an interior marker to JSR.L.

This is a bounded model for the two islands in both load orders, not the
AMOS Compiler or a complete loader. No native source is derived from a Lib.
No candidate is written, no public token is added, no Bob resolver is called.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, pack_into, unpack_from

from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn.m68k_const import (
    UC_CPU_M68K_M68020, UC_M68K_REG_PC, UC_M68K_REG_SR,
    UC_M68K_REG_D0, UC_M68K_REG_D1, UC_M68K_REG_D2,
    UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A5, UC_M68K_REG_A7,
)
from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from compiler_relocation import GETP, RBSR, repack_ap20, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from build_m19_s2k_sprite_in_memory import build_sprite_collision, protected

RESERVE=16384
# Synthetic fixture only, MOVEQ #1,D0 / RTS. Not Bob resolver code.
BOB_WITNESS=bytes.fromhex('70014e75')
RTS=bytes.fromhex('4e75')
STACK=0x1f0000
STOP=0x1e0000

def island(parts,g):
    lo=g
    while lo>2:
        prev=parts[lo-1]
        if prev==GETP or (prev.startswith(RBSR) and
                          unpack_from('>H',prev,2)[0]==g):
            lo-=1
        else:
            break
    assert lo<g and parts[g].startswith(DISPATCH_V2)
    assert all(lo<=i<g for i,p in enumerate(parts)
               if p.startswith(RBSR) and unpack_from('>H',p,2)[0]==g)
    return list(range(lo,g+1))

def arrange(image,meta,reserve):
    tok,parts,title=unpack_ap20(image)
    rows=list(walk_tokens(tok))
    bob_entry,= [r['function'] for r in rows if r['name']=='aga bob col']
    bob,=unpack_from('>H',parts[bob_entry],2)
    spr=meta['sprite_group']
    assert bob==202 and spr==237 and len(parts)==246
    assert len(parts[bob])==61008 and len(parts[spr])==27950
    for p in parts:
        if p.startswith(DISPATCH_V2):
            # Existing native units have no Rbsr markers to remap.
            # Conservative: even accidental FE31 words cause refusal.
            assert not any(p[i:i+2]==RBSR for i in range(0,len(p)-1,2))
    a,b=island(parts,spr),island(parts,bob)
    assert max(b)<min(a) and min(b)>1
    order=list(range(len(parts)))
    order=[i for i in order if i not in a]
    i=order.index(min(b))
    order[i:i]=a
    assert sorted(order)==list(range(len(parts))) and order[:2]==[0,1]
    mp={old:new for new,old in enumerate(order)}
    new=[]
    for old in order:
        p=parts[old]
        if p.startswith(RBSR):
            g,o=unpack_from('>HH',p,2)
            p=RBSR+pack('>HH',mp[g],o)+p[6:]
        new.append(p)
    nt=bytearray(tok)
    for r in rows:
        pack_into('>HH',nt,r['offset'],mp[r['instruction']],mp[r['function']])
    reordered=repack_ap20(image,bytes(nt),new,title)
    assert unpack_ap20(reordered)==(bytes(nt),new,title)
    audit=inspect(parse(reordered))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    got=list(walk_tokens(nt))
    assert [(r['name'],r['signature']) for r in got]==[
        (r['name'],r['signature']) for r in rows]
    assert [(r['instruction'],r['function']) for r in got]==[
        (mp[r['instruction']],mp[r['function']]) for r in rows]
    for i,p in enumerate(parts):
        if not p.startswith(RBSR):
            assert new[mp[i]]==p
    # Append, never move an existing native offset. This is a private probe
    # of the proposed call boundary, not an API or usable candidate.
    s,g=mp[spr],mp[bob]
    assert s+1==min(mp[i] for i in b)
    off=len(new[g])-len(DISPATCH_V2)
    assert off>32767 and off<=65535
    new[g]+=BOB_WITNESS
    at=len(new[s])
    new[s]+=RBSR+pack('>HH',g,off)+RTS+bytes(reserve)
    assert all(len(p)<=MAX_UNIT_BYTES for p in new)
    links=pc16_displacements(new)
    starts=[sum(map(len,new[:i])) for i in range(len(new))]
    delta=starts[g]-(starts[s]+at+2)
    assert -32766<delta<32766 and delta%2==0
    assert max(map(abs,links.values()))<32766
    return new[s],new[g],at,off,delta,s,g,max(map(abs,links.values()))

def execute(s,b,at,sa,ba,*,compiled,relay):
    """Execute exact dispatch/branch/return ABI on the MC68020 model."""
    u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
    u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
    u.mem_map(0,0x200000)
    site=sa+at
    target=ba
    d=target-(site+2)
    limit=32760 if compiled else 32766
    indirect=not -limit<d<limit
    if indirect:
        assert compiled and relay is not None
        # +APComp.s LRou5: BSR.W to nearby relay, JMP abs.l to Bob dispatcher.
        d=relay-(site+2)
        assert -32760<d<32760
        u.mem_write(relay,bytes.fromhex('4ef9')+pack('>I',target))
    assert d%2==0
    native=bytearray(s)
    native[at:at+4]=pack('>Hh',0x6100,d)
    assert native[:at]==s[:at] and native[at+4:]==s[at+4:]
    u.mem_write(sa,bytes(native))
    u.mem_write(ba,b)
    u.reg_write(UC_M68K_REG_SR,0x2000)
    keep={UC_M68K_REG_D1:0x13572468,UC_M68K_REG_D2:0x24681357,
          UC_M68K_REG_A0:0x1000,UC_M68K_REG_A1:0x1100,
          UC_M68K_REG_A5:0x1200}
    for r,v in keep.items():u.reg_write(r,v)
    u.reg_write(UC_M68K_REG_D0,0x12345678)
    u.reg_write(UC_M68K_REG_A7,STACK)
    u.mem_write(STACK,pack('>I',STOP))
    u.emu_start(site,STOP,count=1000)
    assert u.reg_read(UC_M68K_REG_PC)==STOP
    assert u.reg_read(UC_M68K_REG_A7)==STACK+4
    assert u.reg_read(UC_M68K_REG_D0)==1
    assert all(u.reg_read(r)==v for r,v in keep.items())
    assert bytes(u.mem_read(sa,len(native)))==bytes(native)
    assert bytes(u.mem_read(ba,len(b)))==b
    return int(indirect)

def main(vasm):
    before=protected()
    image,meta=build_sprite_collision(vasm)
    assert sha256(image).hexdigest()==(
        'cd6f6281fa7bceef202b1bc892447317e51a472750e30945cf354974e7234de8')
    n=relays=0
    for reserve in (0,RESERVE):
        s,b,at,off,delta,si,bi,maximum=arrange(image,meta,reserve)
        for base in (0x10000,0x80000):
            # Interpreter exact relative layout, including intervening stubs.
            ba=base+at+2+delta
            assert ba>=base+len(s)
            assert execute(s,b,at,base,ba,compiled=False,relay=None)==0
            n+=1
            # Compiler Sprite first, Bob then loaded directly after Sprite.
            assert execute(s,b,at,base,base+len(s),compiled=True,relay=None)==0
            n+=1
            # Compiler Bob already loaded. Sprite copied later; near relay
            # appended after Sprite, even with a gap from other routines.
            for gap in (0,8192):
                sa=base+len(b)+gap
                assert execute(s,b,at,sa,base,compiled=True,relay=sa+len(s))==1
                n+=1;relays+=1
        print('S2K_MIXED_LINK_LAYOUT',reserve,'SPR',si,'BOB',bi,
              'BOB_OFFSET',off,'INTERNAL_PC16',delta,'STUB_PC16_MAX',maximum,
              'SPR_BYTES',len(s),'BOB_BYTES',len(b),flush=True)
    assert protected()==before
    print('S2K_MIXED_LINK_PROBE_PASS',n,'RELAYS',relays,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    a=p.parse_args()
    main(a.vasm)
