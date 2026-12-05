#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-linked public mode/Open entry and lower command adapter.

This deliberately produces an in-memory integration candidate, not an
installable library. The unchanged historical Sprite token paths still
require their exclusive dispatcher (upper and lower). No protected file
is written. Rebuild and authenticate the complete Close parent first.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from struct import pack, pack_into, unpack_from
from compiler_relocation import GETP, RBSR, unpack_ap20, repack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import inspect, parse, token, walk_tokens, token_role_issues
from m19_s2k_gate_identity import identity
from build_m19_s2r_in_memory import assemble_bin
from m19_s3a3_close_source import link_close

PARENT_SHA = 'c4cea2180bf1ae84f8cb47e8f5d394417d4520bc59d5269c80f0be724227ad67'
CORE, LIFE, GEO = 142, 143, 144
RESERVE = 16384
MODE = 'M19_S3A3_PUBLIC_MODE_MC68020.s'
LOW = 'M19_S3A3_PUBLIC_LOW_MC68020.s'
TOKEN = 'aga sprite exclusive'


def tail(vasm, path, equates, names):
    # VASM -no-opt requires a relocatable label on BSR. Construct
    # a temporary zero-only coordinate scaffold with real labels at
    # the exact source-witnessed addresses. The scaffold is NEVER
    # included in the candidate; only its independently assembled
    # tail is used. No guessed instruction bytes or disassembly.
    assert equates and all(v<0 and not v&1 for v in equates.values())
    origin=-min(equates.values())
    lines=['; AGA_NATIVE_MIN_CPU: MC68020']
    pos=0
    for name,value in sorted(equates.items(),key=lambda x:x[1]):
        target=origin+value
        if target>pos:lines.append(f'    dcb.b {target-pos},0')
        lines.append(name+':')
        pos=target
    if origin>pos:lines.append(f'    dcb.b {origin-pos},0')
    lines.append('s3xp_origin:')
    src='\n'.join(lines)+'\n'+path.read_text(encoding='ascii')+'\n'
    trailer = '    dc.l ' + ','.join(n+'-s3xp_origin' for n in names) + '\n'
    with TemporaryDirectory(prefix='m19_public_tail_') as tmp:
        folder=Path(tmp); master=folder/'tail.s'
        master.write_text(src+trailer,encoding='ascii')
        raw=assemble_bin(Path(vasm).resolve(),folder,master,'tail-labels.bin')
        count=4*len(names)
        off=dict(zip(names,unpack_from('>'+str(len(names))+'I',raw,len(raw)-count)))
        master.write_text(src,encoding='ascii')
        full=assemble_bin(Path(vasm).resolve(),folder,master,'tail.bin')
        assert full==raw[:-count]
        assert full==assemble_bin(Path(vasm).resolve(),folder,master,'tail-again.bin')
        assert full[:origin]==bytes(origin)
        code=full[origin:]
        assert all(0<=v<len(code) and not v&1 for v in off.values())
        return code,off


def remap_meta(info,mp):
    m=dict(info)
    for k in ('new_group','playfield_entry','playfield_group','private_entry',
              'sprite_collision_entry','sprite_select_entry','sprite_capture_entry',
              'sprite_mixed_entry','sprite_group','bob_group','geometry_group'):
        if k in m:m[k]=mp[m[k]]
    for k in ('remapped','ergonomics_entries','bank_edit_entries','geometry_entries'):
        if k in m:m[k]={name:mp[i] for name,i in m[k].items()}
    return m


def internal_sites(parts,info):
    # Enumerate only known source-generated AP20 internal markers.
    known={CORE:[],LIFE:list(info['geometry_sites']),
           info['sprite_group']:[info['mixed_site']]}
    for key in ('lifecycle_sites','cursor_sites','slot0_sites'):
        known[CORE].extend(info[key])
    for key in ('session_site','backend_site','owner_site','lease_site','frame_site','checked_site'):
        known[CORE].append(info[key])
    for i,p in enumerate(parts):
        if p.startswith(DISPATCH_V2):
            refs=[j for j in range(0,len(p)-1,2) if p[j:j+2]==RBSR]
            assert refs==sorted(known.get(i,[])),(i,refs,known.get(i,[]))
    return known


def link_public(vasm, parent, info, source_root, *, expected_parent_sha=PARENT_SHA):
    # The default still authenticates the exact historical Close parent.
    # A source-overlay caller must authenticate its own parent first.
    assert sha256(parent).hexdigest()==expected_parent_sha==info['sha256']
    tok,old,title=unpack_ap20(parent)
    assert len(old)==250 and info['geometry_group']==GEO
    rows=list(walk_tokens(tok))
    assert not any(r['name']==TOKEN for r in rows)
    row=next(r for r in rows if r['name']=='aga screen open')
    old_open=old[row['function']]
    assert old_open[:2]==RBSR and unpack_from('>H',old_open,2)[0]==CORE
    assert old[row['function']-1]==GETP
    d=len(DISPATCH_V2)
    labels=info['session_labels']
    source=Path(source_root)/'src/native/m19_s3'
    core,life=old[CORE],old[LIFE]
    ceq={
        'S3XP_OLD_SELECT':labels['s3x_select']-len(core),
        'S3XP_OLD_CURSOR':labels['s3x_cursor_mode']-len(core),
        'S3XP_OLD_OPEN':d+unpack_from('>H',old_open,4)[0]-len(core),
        'S3XP_OLD_CELL':labels['p2f_root']-len(core),
    }
    coretail,cl=tail(vasm,source/MODE,ceq,('s3xp_select','s3xp_open'))
    leq={'S3XP_CHECKED':d+labels['AGSP_S3A3_CHECKED']-len(life),
         'S3XP_OWNER':d+labels['AGSP_S3A3_OWNER']-len(life)}
    lifetail,ll=tail(vasm,source/LOW,leq,('s3xp_low',))
    expanded=list(old)
    expanded[CORE]=core+coretail
    expanded[LIFE]=life+lifetail
    assert len(expanded[CORE])<=MAX_UNIT_BYTES
    assert len(expanded[LIFE])+RESERVE<=MAX_UNIT_BYTES
    low_offset=len(life)+ll['s3xp_low']-d
    select_offset=len(core)+cl['s3xp_select']-d
    open_offset=len(core)+cl['s3xp_open']-d
    known=internal_sites(old,info)
    # Test view keeps the exact historical group IDs. The only modified
    # bytes in prior native units are NONE: the two source tails append.
    # The real AP20 candidate below additionally remaps marker groups.
    testmeta=dict(info)
    testmeta['unit142']=len(expanded[CORE])
    testmeta['unit142_free']=MAX_UNIT_BYTES-len(expanded[CORE])
    testmeta['lifecycle_bytes']=len(expanded[LIFE])
    testmeta['lifecycle_free']=MAX_UNIT_BYTES-len(expanded[LIFE])
    for k in ('lifecycle','cursor','slot0'):
        testmeta[k+'_pc16']=[len(expanded[CORE])-site-2 for site in info[k+'_sites']]
    for k in ('session','backend','owner','lease','frame','checked'):
        testmeta[k+'_pc16']=len(expanded[CORE])-info[k+'_site']-2
    testmeta['geometry_pc16']=[len(expanded[LIFE])-site-2 for site in info['geometry_sites']]
    testmeta.update(public_low_offset=low_offset,public_select_offset=select_offset,
                    public_open_offset=open_offset)
    native_view=repack_ap20(parent,tok,expanded,title)
    # Insert exactly one GetP / function pair before CORE. The
    # original Open stub now points at the source-authored wrapper.
    order=list(range(CORE))+[-1,-2]+list(range(CORE,len(old)))
    mp={i:j for j,i in enumerate(order)}
    out=[]
    for i in order:
        if i==-1:out.append(GETP);continue
        if i==-2:
            out.append(RBSR+pack('>HH',mp[CORE],select_offset)+b'\x4e\x75')
            continue
        p=expanded[i]
        if p.startswith(RBSR):
            g,off=unpack_from('>HH',p,2)
            if i==row['function']:
                assert g==CORE
                off=open_offset
            p=RBSR+pack('>HH',mp[g],off)+p[6:]
        elif i in known:
            v=bytearray(p)
            for site in known[i]:
                assert p[site:site+2]==RBSR
                g,off=unpack_from('>HH',p,site+2)
                pack_into('>HH',v,site+2,mp[g],off)
            p=bytes(v)
        out.append(p)
    nt=bytearray(tok)
    for r in rows:pack_into('>HH',nt,r['offset'],mp[r['instruction']],mp[r['function']])
    nt=bytes(nt[:-6])+token(TOKEN,1,mp[-2],'00')+bytes(nt[-6:])
    public=list(walk_tokens(nt))
    assert len(public)==len(rows)+1
    for r,s in zip(rows,public):
        assert (r['name'],r['signature'])==(s['name'],s['signature'])
        assert (s['instruction'],s['function'])==(mp[r['instruction']],mp[r['function']])
    assert (public[-1]['name'],public[-1]['signature'],public[-1]['function'])==(TOKEN,'00',mp[-2])
    assert len(out)==252 and all(len(p)<=MAX_UNIT_BYTES for p in out)
    # Prove every historical byte, excluding only documented AP20
    # group operands and the intentionally redirected public Open.
    for i,p in enumerate(old):
        if p.startswith(RBSR):
            g,off=unpack_from('>HH',p,2)
            if i==row['function']:off=open_offset
            assert out[mp[i]]==RBSR+pack('>HH',mp[g],off)+p[6:]
        elif i in known:
            n=bytearray(out[mp[i]][:len(p)])
            for site in known[i]:
                g,off=unpack_from('>HH',p,site+2)
                assert n[site:site+6]==RBSR+pack('>HH',mp[g],off)
                n[site+2:site+6]=p[site+2:site+6]
            assert bytes(n)==p
        else:assert out[mp[i]]==p
    def audit_links(units):
        pc16_displacements(units)
        starts=[0]
        for p in units:starts.append(starts[-1]+len(p))
        for i,sites in known.items():
            for site in sites:
                g,off=unpack_from('>HH',units[mp[i]],site+2)
                assert off<len(units[g])-d
                delta=starts[g]-starts[mp[i]]-site-2
                assert not delta&1 and -32760<delta<32760,(i,site,delta)
    audit_links(out)
    # Keep the qualified reserve on the non-CORE groups. Simulate
    # growth BEFORE each internal relay, preserving its tail distance.
    # Public AP20 stubs must still reach every expanded unit.
    trial=list(out)
    for i in (LIFE,GEO,info['sprite_group']):
        trial[mp[i]]+=bytes(RESERVE)
        assert len(trial[mp[i]])<=MAX_UNIT_BYTES
    pc16_displacements(trial)
    newtitle=title.replace(b'I3cltest',b'I3pubtst')
    assert newtitle!=title
    image=repack_ap20(parent,nt,out,newtitle)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    assert unpack_ap20(image)==(nt,out,newtitle)
    meta=remap_meta(testmeta,mp)
    meta.update(identity(image),entries=252,commands=119,signatures=120,
                core_group=mp[CORE],lifecycle_group=mp[LIFE],
                exclusive_entry=mp[-2],exclusive_open_entry=mp[row['function']],
                stage='I3-public-mode-low-adapter',installable=False,
                public_exclusive_token=True,public_sprite_dispatch=False,
                public_exclusive=False,runtime_tested=False,compiler_tested=False)
    print('M19_PUBLIC_MODE_LOW_LINK',len(coretail),len(lifetail),
          meta['unit142_free'],meta['lifecycle_free'],meta['sha256'],flush=True)
    return image,meta,native_view,testmeta


def build(vasm,alpha10,exact,source_root,cache):
    parent,info=link_close(vasm,alpha10,exact,source_root,cache)
    a=link_public(vasm,parent,info,source_root)
    assert a==link_public(vasm,parent,info,source_root)
    return parent,info,a
