#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-only continuation of G3A1. No candidate file installed or published."""
from hashlib import sha256
from pathlib import Path
from struct import pack,unpack_from
import argparse
from build_m21_g3a_banks_in_memory import build as build_parent, CANDIDATE_SHA
from build_hwarf_dpf1_in_memory import build as build_dpf
from compiler_relocation import unpack_ap20,repack_ap20,RBSR
from audit_ap20 import walk_tokens,inspect,parse,token_role_issues
from ap20_v2_island_dispatch import DISPATCH_V2,pc16_displacements,MAX_UNIT_BYTES
from build_quad_compiler_alpha35 import compiler_source_index
from mixed_depth_in_memory import source, load_emitter, emit
from m19_g5_agapic_geometry_source import variant

G3A2_SHA='81d6900ace34ac66261d143269897d03ee03a6f015ff88036caff41a1c175612'
ROUTES={'aga image draw':(101,145,0),'aga image capture':(103,146,0x6fe8),'aga bank image capture':(255,251,0x448)}

def build(vasm):
    parent=build_parent(vasm); assert sha256(parent).hexdigest()==CANDIDATE_SHA
    t,p,n=unpack_ap20(parent)
    # Authenticate the exact three historical public bodies before adapting.
    core_name='m16_capture_r47_core_emit'
    core=load_emitter(core_name,variant(core_name,source(core_name)))['emit_scanline_rle']
    for name,fn,g,off in (('m16_capture_emit','emit_capture',146,0x6fe8),
                         ('m16_agapic_capture_v2_emit','emit_capture_versioned',251,0x448)):
        raw=load_emitter(name,variant(name,source(name)),emit_scanline_rle=core)[fn]()[0]
        at=len(DISPATCH_V2)+off
        assert p[g][at:at+len(raw)]==raw,name
    raw=emit('m16_agapic_v2_draw_emit','emit_image_draw_v2',mixed=True)[0]
    assert p[145][len(DISPATCH_V2):len(DISPATCH_V2)+len(raw)]==raw
    native=unpack_ap20(build_dpf(vasm,dpf2a=True,dpf2a_r3=True,dpf2a_r4=True,dpf2b=True,dpf2e=True,dpf2f=True,dpf2g=True,scroll=True,palette_g2=True,palette_g2b=True,g3a2=True))[1][-3]
    assert len(p[280])==30554 and len(p[280])<len(native)<=MAX_UNIT_BYTES
    rows={r['name']:r for r in walk_tokens(t) if r['signature']}
    permitted=set()
    for name,(index,g,o) in ROUTES.items():
        assert rows[name]['function']==index and p[index].startswith(RBSR)
        assert unpack_from('>HH',p[index],2)==(g,o)
        key=pack('>HH',g,o)
        matches=[i for i in range(1398,1398+123*8,8) if p[280][i:i+4]==key]
        assert len(matches)==1
        at=matches[0]+4
        assert 30554<=1398+unpack_from('>i',native,at)[0]<len(native)
        permitted.update(range(at,at+4))
    assert all(i in permitted for i,(a,b) in enumerate(zip(p[280],native)) if a!=b)
    q=p.copy();q[280]=native
    assert len(q)==283 and q[-2:]==[b'',b'']
    shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and part[18:20]==b'\x60\xff' else part for part in q]
    pc16_displacements(shape)
    for r in rows.values():
        for field in ('instruction','function'):
            for errors in (True,False):assert compiler_source_index(r[field],len(q),errors)==r[field]
    title=n.replace(b'alpha.41G3A1',b'alpha.42G3A2');assert title!=n
    image=repack_ap20(parent,t,q,title);assert unpack_ap20(image)==(t,q,title)
    a=inspect(parse(image));assert not a['issues'] and not token_role_issues(a['tokens'])
    assert sha256(image).hexdigest()==G3A2_SHA
    return image

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args()
    image=build(a.vasm.resolve());assert image==build(a.vasm.resolve())
    print('M21_G3A2_BUILD_PASS',len(image),sha256(image).hexdigest())
