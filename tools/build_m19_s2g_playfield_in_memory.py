#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S2g-P2 alpha.5: standalone native AP20 unit, exact alpha.4 parent.
No install. Existing entries and native units preserved byte for byte.
"""
import argparse,json,tempfile
from pathlib import Path
from subprocess import run
from hashlib import sha1,sha256
from struct import pack
from build_m19_s2g_public_in_memory import build_s2g_public,protected
from verify_m19_s2g_delivery import S2G_SHA,verify_library
from compiler_relocation import unpack_ap20,repack_ap20,GETP,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import inspect,parse,walk_tokens,token,token_role_issues

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'src/native/m19_s2/M19_S2G_PLAYFIELD_MC68020.s'
ENTRY,GROUP=222,223
def build_playfield(vasm):
    before=protected()
    vasm=Path(vasm).resolve()
    parent,info=build_s2g_public(vasm)
    assert sha256(parent).hexdigest()==S2G_SHA
    verify_library(parent,before[1])
    ot,old,oz=unpack_ap20(parent)
    assert len(old)==221 and info['root']>=0x1c2
    with tempfile.TemporaryDirectory(prefix='s2g_playfield_') as temp:
        src=Path(temp)/'playfield.s';out=Path(temp)/'playfield.bin'
        src.write_text('PF_CELL_DELTA equ '+str(info['root']-0x1c2)+'\n'+SRC.read_text(encoding='ascii'),encoding='ascii')
        run([str(vasm),'-Fbin','-m68020','-no-opt','-quiet','-o',str(out),str(src)],check=True)
        native=out.read_bytes()
    assert native and len(native)%2==0
    parts=list(old)+[GETP,RBSR+pack('>HH',GROUP,0)+b'\x4e\x75',DISPATCH_V2+native]
    assert len(parts)==224 and parts[:221]==old
    nt=ot[:-6]+token('aga sprite playfield',1,ENTRY,'00')+ot[-6:]
    nz=oz.replace(b'0.15.0-alpha.4',b'0.15.0-alpha.5')
    assert nz!=oz and len(nz)==len(oz)
    links=pc16_displacements(parts)
    assert all(links[i]==v for i,v in pc16_displacements(old).items())
    assert all(len(p)<=MAX_UNIT_BYTES for p in parts)
    reserve=list(parts);reserve[info['sprite_group']]+=bytes(16384)
    assert all(len(p)<=MAX_UNIT_BYTES for p in reserve)
    reserved=pc16_displacements(reserve)
    image=repack_ap20(parent,nt,parts,nz)
    assert unpack_ap20(image)==(nt,parts,nz)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=[x for x in walk_tokens(nt) if x['signature']]
    assert len(rows)==107 and len({x['name'] for x in rows})==106
    assert rows[-1]['name']=='aga sprite playfield' and rows[-1]['function']==ENTRY
    assert protected()==before
    return image,dict(info,sha256=sha256(image).hexdigest(),bytes=len(image),
        git_blob=sha1(f'blob {len(image)}'.encode()+b'\0'+image).hexdigest(),
        commands=106,signatures=107,entries=len(parts),playfield_entry=ENTRY,
        playfield_group=GROUP,playfield_bytes=len(parts[GROUP]),parent_sha=S2G_SHA,
        pc16_max=max(map(abs,links.values())),reserve_pc16=max(map(abs,reserved.values())),
        installable=False,runtime_tested=False,compiler_tested=False)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',type=Path,required=True)
    a=p.parse_args()
    b,m=build_playfield(a.vasm)
    c,n=build_playfield(a.vasm)
    assert b==c and m==n
    print('S2GPF_EXACT_BUILD_PASS '+json.dumps(m,sort_keys=True),flush=True)
