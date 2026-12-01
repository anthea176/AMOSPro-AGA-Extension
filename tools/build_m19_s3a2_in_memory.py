#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S3a.2 v12 alpha.14 source-only AP20 link candidate.
Authenticate/rebuild exact alpha.10 first, then assemble v12 from the
same source observers. No activation or native Runtime/Compiler claim.
"""
import argparse,json,shutil,tempfile,re
from pathlib import Path
from hashlib import sha256
from struct import pack,unpack_from
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from compiler_relocation import unpack_ap20,repack_ap20,RBSR
from build_m19_s3a1_close_split_in_memory import (
    build_split,CORE,LIFE,TAIL,MARKERS,BRIDGE,RESERVE,protected)
from build_m19_s2r_in_memory import (
    assemble,assemble_bin,START,END,PATCHES,RECLAIM_PATCHES,branch_target)
from build_m19_s2b_close_in_memory import compact_root,relax_local
from emit_m19_s2d_ext_close_slice import emit,section
from m19_s2f_clip_source import once
from m19_s2k_gate_identity import identity,protected_identity
from m19_s3a2_registry_source import transform,REG,ROOT as PERSIST
from m19_s3a1_lifecycle_source import BLANK,S2,S3
from m19_s3a2_lifecycle_source import retire_source,blank_source,GUARD,without_graphics_ceiling
from m19_s3a2_display_source import show,frame,sprite_retire,public,priority,geometry_public,PLAN
from build_m19_s3a1_in_memory import build_s3a1
S3A1_SHA='53307d958554be08d8cb399291d02aeade542d45873bf028234701b9a9253ecf'

PARENT='2f888968ae7393c648fc425f63134bf14bf9bed9ed1db1c29943b08069cb9652'
CHECK='M19_S3A2_REGISTRY_CHECK_MC68020.s'
SLOT=bytes.fromhex('a55a53a2cafe4e75')
KEYS=('bank_edit_at','geometry_at','sprite_collision_at','sprite_mixed_at')

def write(p,s):p.write_text(s,encoding='ascii')
def read(p):return p.read_text(encoding='ascii')
def registry(name):return transform(name,read(S2/name))

def close_source(vasm,folder,master,original,root):
    assert root==TAIL-16
    with tempfile.TemporaryDirectory(prefix='s3a2_v12_close_') as tmp:
        work=Path(tmp)/'source'
        shutil.copytree(folder,work)
        # Keep the fixed legacy root and island boundary. The new range
        # validator lives after the relocation stubs in the tail.
        reg=once(registry(REG),'    include "'+CHECK+'"\n','')
        write(work/'M19_S2B_REGISTRY_MC68020.s',relax_local(reg))
        persist=compact_root(once(registry(PERSIST),
                    '    bra.w s2b_p2h_enter\n    bra.w s2b_p2h_leave\n',''))
        write(work/'M19_S2B_PERSIST_ROOT_MC68020.s',relax_local(persist))
        shutil.copyfile(S3/CHECK,work/CHECK)
        span=section(emit(compact=True),'s2d_c_span:\n')
        write(work/'s2d_close_slice.s',read(BRIDGE)+'\n'+span+
              '\n    include "'+CHECK+'"\n')
        _,parts,_=unpack_ap20(assemble(vasm,work))
        core=parts[CORE]
        assert core[TAIL:TAIL+16]==b''.join(MARKERS)
        assert core[root:TAIL]==original[root:TAIL]
        norm=bytearray(core[:TAIL])
        norm[START:END]=original[START:END]
        for off,old in PATCHES+RECLAIM_PATCHES:
            assert START<=branch_target(core,off)<END
            norm[off:off+len(old)]=original[off:off+len(old)]
        assert bytes(norm)==original[:TAIL]
        lm=work/'s3a1_life.s'
        write(lm,'; AGA_NATIVE_MIN_CPU: MC68020\n'
                 '    bra.w AGSP_S2D_EXT_RETIRE\n'
                 '    bra.w AGSP_S2D_EXT_RECLAIM\n'+
                 section(retire_source(),'AGSP_S2D_EXT_RETIRE:\n'))
        child=DISPATCH_V2+assemble_bin(vasm,work,lm,'s3a1_life.bin')
        assert len(child)<=MAX_UNIT_BYTES and len(core)<=MAX_UNIT_BYTES
        return core,child

def audit_no_graphics_ceiling(master):
    """Check the actual source include closure, not archived source copies."""
    seen=set()
    ceiling=re.compile(r'(?im)^\s*cmpi?\.w\s+#(?:40|\$28),\s*20\(a[0-6]\)[^\n]*\n'
                       r'\s*(?:bhi|bcc|bhs)\.[swl]\s+\S+')
    includes=re.compile(r'(?im)^\s*include\s+"([^"]+)"')
    def visit(path):
        path=path.resolve()
        if path in seen:return
        seen.add(path)
        source=read(path)
        hit=ceiling.search(source)
        assert hit is None,(str(path),hit.group(0) if hit else '')
        for name in includes.findall(source):
            visit(path.parent/name)
    visit(master)
    print('S3A2_GRAPHICS_CEILING_SOURCE_AUDIT_PASS',len(seen),flush=True)


def sprite_source(vasm,folder,master,native,meta):
    with tempfile.TemporaryDirectory(prefix='s3a2_v12_sprite_') as tmp:
        work=Path(tmp)/'source'
        shutil.copytree(folder,work)
        write(work/REG,registry(REG));write(work/PERSIST,registry(PERSIST))
        for name in (CHECK,PLAN,GUARD):shutil.copyfile(S3/name,work/name)
        for name,fn in (
            ('M19_S2D_PUBLIC_MC68020.s',public),
            (BLANK,blank_source),
            ('M19_S2F_PREPARE_PLANES_MC68020.s',without_graphics_ceiling),
            ('M19_S2D_EXT_HIDDEN_SHOW_MC68020.s',show),
            ('M19_S2D_EXT_FRAME_MC68020.s',frame),
            ('M19_S2D_EXT_RETIRE_MC68020.s',sprite_retire),
            ('M19_S2G_PRIORITY_MC68020.s',priority),
            ('M19_S2J_PUBLIC_MC68020.s',geometry_public),
        ):
            p=work/name;write(p,fn(read(p)))
        m=work/master.name;s=read(m)
        # Source label witnesses, not byte-pattern guesses for new offsets.
        anchors=('    include "M19_S2I_AGSP_EDIT_MC68020.s"\n',
                 '    bra.w s2j_flip\n    bra.w s2j_limit\n',
                 '    bra.w s2k_public_sprite\n','    bra.w s2k_public_mixed\n')
        s=once(s,'    include "M19_S2D_PUBLIC_MC68020.s"\n',
               's3a_pub_entry:\n    include "M19_S2D_PUBLIC_MC68020.s"\n')
        for n,a in enumerate(anchors):s=once(s,a,'s3a_offset_'+str(n)+':\n'+a)
        s+='\n    dc.l '+','.join('s3a_offset_'+str(n)+'-s3a_pub_entry' for n in range(4))+'\n'
        write(m,s)
        audit_no_graphics_ceiling(m)
        raw=assemble_bin(vasm,work,m,'s3a1_sprite.bin')
        offsets=dict(zip(KEYS,(meta['at']+x for x in unpack_from('>4I',raw,len(raw)-16))))
        raw=raw[:-16]
        assert raw[:meta['at']]==native[:meta['at']]
        assert raw.endswith(SLOT) and raw.count(SLOT)==1
        for key in KEYS:assert raw[offsets[key]:offsets[key]+2]==b'\x60\x00'
        return DISPATCH_V2+raw,offsets

def playfield_source(vasm, original, meta):
    """Reassemble the exact standalone source before dropping its ceiling."""
    source=read(S2/'M19_S2G_PLAYFIELD_MC68020.s')
    prefix='PF_CELL_DELTA equ '+str(meta['root']-0x1c2)+'\n'
    with tempfile.TemporaryDirectory(prefix='s3a2_pf_version_') as tmp:
        work=Path(tmp);master=work/'playfield.s'
        write(master,prefix+source)
        base=DISPATCH_V2+assemble_bin(vasm,work,master,'prior.bin')
        assert base==original, 'playfield source ancestry mismatch'
        write(master,prefix+without_graphics_ceiling(source))
        revised=DISPATCH_V2+assemble_bin(vasm,work,master,'revised.bin')
        assert revised==DISPATCH_V2+assemble_bin(vasm,work,master,'revised-second.bin')
        return revised


def build_s3a2(vasm, active_alpha10):
    vasm=Path(vasm).resolve()
    before=protected();witnesses=protected_identity();new={}
    alpha10, prior_info = build_s3a1(vasm)
    assert sha256(alpha10).hexdigest()==S3A1_SHA
    assert witnesses['active_lib']['sha256']=='4fb6f6d5180df60c31fc9532b5515ff6df99af4b59279505e5b9275400d2935b'
    assert alpha10==Path(active_alpha10).read_bytes()
    def close(folder,master,original,root):
        new['core'],new['life']=close_source(vasm,folder,master,original,root)
    def sprite(folder,master,native,meta):
        new['sprite'],new['offsets']=sprite_source(vasm,folder,master,native,meta)
    parent,meta=build_split(vasm,close_source_observer=close,sprite_source_observer=sprite)
    assert sha256(parent).hexdigest()==PARENT
    tok,old,title=unpack_ap20(parent)
    sg,bg,pf=meta['sprite_group'],meta['bob_group'],meta['playfield_group']
    core=new['core'];child=new['life'];sprite=new['sprite']
    for i,marker in enumerate(MARKERS):
        assert core.count(marker)==1 and core[TAIL+8*i:TAIL+8*i+8]==marker
        core=core.replace(marker,RBSR+pack('>HH',LIFE,4*i)+b'\x4e\x75')
    site=len(sprite)-len(SLOT)
    sprite=sprite[:-len(SLOT)]+old[sg][meta['mixed_site']:]
    assert sprite[site:]==RBSR+pack('>HH',bg,meta['bob_at'])+b'\x4e\x75'
    mp={}
    for key,count in zip(KEYS,(3,2,1,1)):
        for i in range(count):
            mp[meta[key]+4*i]=new['offsets'][key]+4*i
    parts=list(old);parts[CORE]=core;parts[LIFE]=child;parts[sg]=sprite
    parts[pf]=playfield_source(vasm,old[pf],meta)
    changed=set()
    for i,p in enumerate(old):
        if not p.startswith(RBSR):continue
        g,off=unpack_from('>HH',p,2)
        if g!=sg:continue
        if off in mp:
            parts[i]=RBSR+pack('>HH',g,mp[off])+p[6:];changed.add(off)
        else:
            assert off<meta['sprite_at']+36,(i,off)
    assert changed==set(mp),(changed,mp)
    assert len(parts)==249 and all(len(p)<=MAX_UNIT_BYTES for p in parts)
    assert all(a==b for i,(a,b) in enumerate(zip(old,parts))
               if i not in (CORE,LIFE,sg,pf) and not a.startswith(RBSR))
    assert core[TAIL-16:TAIL]==old[CORE][TAIL-16:TAIL]
    nz=title.replace(b'0.15.0-S3a-P1b',b'0.15.0-alpha.14 ')
    assert nz!=title and not len(nz)&1
    image=repack_ap20(parent,tok,parts,nz)
    assert unpack_ap20(image)==(tok,parts,nz)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=list(walk_tokens(tok));assert len([r for r in rows if r['signature']])==119
    assert len({r['name'] for r in rows if r['signature']})==118
    links=pc16_displacements(parts)
    trial=list(parts)
    for i in (LIFE,sg):
        trial[i]+=bytes(RESERVE);assert len(trial[i])<=MAX_UNIT_BYTES
    reserve_links=pc16_displacements(trial)
    def internal(p,src,offset,dst):
        d=sum(map(len,p[src:dst]))-offset-2
        assert d%2==0 and -32766<d<32766
        return d
    core_pc=[internal(parts,CORE,TAIL+8*i,LIFE) for i in range(2)]
    assert [internal(trial,CORE,TAIL+8*i,LIFE) for i in range(2)]==core_pc
    internal(parts,sg,site,bg);internal(trial,sg,site,bg)
    info=dict(meta)
    info.update(new['offsets'])
    info['playfield_bytes']=len(parts[pf])
    oldtok, prior, oldtitle=unpack_ap20(alpha10)
    assert tok==oldtok and len(parts)==len(prior)
    assert all(a==b for i,(a,b) in enumerate(zip(parts,prior))
               if i not in (CORE,LIFE,sg,pf) and not a.startswith(RBSR))
    assert nz==oldtitle.replace(b'alpha.10',b'alpha.14')
    assert parts[bg]==prior[bg]
    info.update(**identity(image),parent_sha=S3A1_SHA,registry_bytes=1712,
        registry_version=12,record_bytes=228,unit142=len(core),
        unit142_free=MAX_UNIT_BYTES-len(core),lifecycle_bytes=len(child),
        lifecycle_free=MAX_UNIT_BYTES-len(child),lifecycle_pc16=core_pc,
        sprite_unit_bytes=len(sprite),sprite_group_free=MAX_UNIT_BYTES-len(sprite),
        mixed_site=site,pc16_max=max(map(abs,links.values())),
        reserve_pc16=max(map(abs,reserve_links.values())),
        installable=False,runtime_tested=False,compiler_tested=False)
    assert protected()==before and protected_identity()==witnesses
    return image,info

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--active-alpha10',required=True,type=Path)
    a=p.parse_args()
    image,info=build_s3a2(a.vasm,a.active_alpha10)
    assert (image,info)==build_s3a2(a.vasm,a.active_alpha10)
    print('S3A2_V12_LINK_PASS '+json.dumps(info,sort_keys=True),flush=True)
