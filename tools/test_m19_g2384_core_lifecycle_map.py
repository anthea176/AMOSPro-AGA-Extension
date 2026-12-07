#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-proven G2384 CORE/LIFE AP20 mapping audit. No binary write.

Checks the two *embedded* CORE lifecycle RBSRs, which a public-token
RBSR/PC16 audit alone does not necessarily inspect. Test on canonical
alpha.14 and grouped G2384, not on obsolete AP20 indices.
"""
from pathlib import Path
from struct import unpack_from
from hashlib import sha256
from compiler_relocation import RBSR,unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from build_m19_g2384_bob_dynamic_candidate import build
from build_m19_g4_sprite_public_link import ACTIVE_SHA, ROOT

ROOT_AT=63334
TAIL=ROOT_AT+16
SIGNATURE=bytes.fromhex('00000000414753490001001000000000')

def core(parts):
    matches=[i for i,p in enumerate(parts)
             if len(p)>=TAIL+16 and p[ROOT_AT:TAIL]==SIGNATURE]
    assert len(matches)==1,('CORE signature',matches)
    g=matches[0]
    unit=parts[g]
    links=[]
    for site in (TAIL,TAIL+8):
        stub=unit[site:site+8]
        assert stub[:2]==RBSR and stub[6:]==bytes.fromhex('4e75'),(
            'CORE lifecycle marker',g,site,stub.hex())
        dest,offset=unpack_from('>HH',stub,2)
        assert dest<len(parts),('out of range group',g,dest)
        links.append((dest,offset,len(parts[dest]),
                      parts[dest][:len(DISPATCH_V2)]==DISPATCH_V2))
    print('G2384_CORE_LIFE_MAP','core',g,'core_bytes',len(unit),
          'life_sites',links,flush=True)
    return g,links

def main():
    active=(ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    assert sha256(active).hexdigest()==ACTIVE_SHA
    _,old_parts,_=unpack_ap20(active)
    g0,l0=core(old_parts)
    assert g0==142 and [(x[0],x[1]) for x in l0]==[(143,0),(143,4)]
    assert all(x[2]>8 and x[3] for x in l0)
    newer,_=build(parent=active)
    _,parts,_=unpack_ap20(newer)
    g1,l1=core(parts)
    assert all(x[0]==l1[0][0] and x[2]>8 and x[3] for x in l1),(
        'G2384 embedded lifecycle RBSR points to missing unit',g1,l1)
    assert [x[1] for x in l1]==[0,4],(
        'G2384 lifecycle entry offsets have drifted',l1)
    assert parts[l1[0][0]]==old_parts[143],(
        'G2384 LIFE payload unexpectedly changed',g1,l1[0])
    print('G2384_CORE_LIFECYCLE_RELOCATION_PASS',g1,l1,flush=True)

if __name__=='__main__':main()
