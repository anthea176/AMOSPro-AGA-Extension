#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-exact guarded public DB bridge. No new AP20 token or CORE size.

The original 10-byte prologues (including the BOBS Swap signature)
remain intact; assembled PC32 calls follow them in CORE. Both complete original
functions, including the original Safe/Disp GetMsg helper, must match
the authenticated CORE byte for byte before their sources are assembled
into LIFE. The rest of the original CORE blocks stays untouched for
existing callers of the legacy drain. No disassembly-derived code.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from struct import pack,unpack_from
from compiler_relocation import unpack_ap20,repack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from m19_s2k_gate_identity import identity
from build_m19_s2r_in_memory import assemble_bin
from m19_s3a3_public_mode_source import tail,RESERVE

CORE_LABELS=('s2b_p2h_enter','s2b_p2h_leave')
SOURCE='M19_S3A3_PUBLIC_DB_SWAP_MC68020.s'
LEGACY=(('aga swap',0xba2,12,'M19_UNIT142_BLOCK_00BA2_MC68020.s',248),
        ('aga double buffer',0xa80,13,'M19_UNIT142_BLOCK_00A80_MC68020.s',286))
PROLOGUE=10
LIFE_LABELS=('i3c16_s3f_type','i3c16_s3f_lock','i3c16_s3f_unlock',
             's3x_up_audit','s3x_le_guard','s3x_ow_context_call')

def assembled(vasm,folder,source):
    p=folder/'db_block.s'
    p.write_text(source,encoding='ascii')
    raw=assemble_bin(Path(vasm).resolve(),folder,p,'db_block.bin')
    assert raw==assemble_bin(Path(vasm).resolve(),folder,p,'db_block_second.bin')
    return raw

def link_db(vasm,source_root,candidate,*,retired_db=False,focus=False):
    image,meta,view,info=candidate
    source=Path(source_root)/'src/native'
    assert sha256(image).hexdigest()==meta['sha256']
    d=len(DISPATCH_V2)
    _,parts,_=unpack_ap20(view)
    size=len(parts[143]);site=info['public_low_site']
    labels=info['session_labels'];state=labels['L_UNIT142_001C2']
    eq={k:d+labels[k]-size for k in LIFE_LABELS}
    eq['DB_OLD_LOW']=d+info['public_low_offset']-size
    constants={
        'DB_STAMP_DELTA':info['query_stamp_offset']-state,
        'DB_CELL_DELTA':labels['p2f_root']-state,
        'DB_CACHE_DELTA':labels['L_UNIT142_0666C']-state,
        'DB_ENTER_DELTA':labels['s2b_p2h_enter']-state,
        'DB_LEAVE_DELTA':labels['s2b_p2h_leave']-state,
    }
    prefix=''.join(f'{k} equ {v}\n' for k,v in constants.items())
    if retired_db:
        assert info['retired_db_page']
        eq['s3x_ru_entry']=d+info['retired_db_entry']-size
        prefix+='I3C_RETIRED_DB equ 1\n'
    focus_labels=('s3x_backend_dispatch','s3x_le_banks','s3x_le_startup',
                  's3x_le_other_ptrs','AGSP_S3A3_CHECKED')
    if focus:
        assert retired_db
        eq.update({k:d+labels[k]-size for k in focus_labels})
        prefix+='I3C_FOCUS equ 1\n'
    legacy=[];hooks=[]
    with TemporaryDirectory(prefix='m19_public_db_') as tmp:
        folder=Path(tmp)
        for name,start,op,filename,n in LEGACY:
            old=(source/'m19_p2d'/filename).read_text(encoding='ascii')
            raw=assembled(vasm,folder,old)
            assert len(raw)==n and parts[142][start:start+n]==raw,(name,len(raw),n)
            legacy.append(old)
            hook=assembled(vasm,folder,
                '; AGA_NATIVE_MIN_CPU: MC68020\n'
                'db_hook:\n'
                f'    moveq #{op},d0\n'
                '    bsr.l db_relay\n'
                '    movem.l (sp)+,d0-d2/d4-d7/a0-a6\n'
                '    moveq #0,d2\n'
                '    rts\n'
                'db_hook_end:\n'
                '    dcb.b '+str(site-start-PROLOGUE)+'-(db_hook_end-db_hook),0\n'
                'db_relay:\n    rts\n')
            assert len(hook)==site-start-PROLOGUE+2 and hook[16:-2]==bytes(site-start-PROLOGUE-16)
            assert hook[-2:]==b'\x4e\x75'
            hooks.append((name,start,raw,hook[:16]))
        p=folder/SOURCE
        body=(source/'m19_s3'/SOURCE).read_text(encoding='ascii')
        names=('s3x_db_entry',)
        if focus:
            body+='\n'+(source/'m19_s3/M19_S3A3_FOCUS_RETURN_MC68020.s').read_text(encoding='ascii')
            names+=('s3x_focus_checked',)
        p.write_text(prefix+body+'\n'+'\n'.join(legacy),encoding='ascii')
        code,offset=tail(vasm,p,eq,names)
    assert offset['s3x_db_entry']==0
    target=size-d
    def repack(parent,m):
        tok,old,title=unpack_ap20(parent)
        c=m.get('core_group',142);l=m.get('lifecycle_group',143)
        assert len(old[l])==size and m['public_low_site']==site
        core=bytearray(old[c])
        for name,start,raw,hook in hooks:
            rows=[row for row in walk_tokens(tok) if row['name']==name]
            assert len(rows)==1
            stub=old[rows[0]['function']]
            assert stub[:2]==RBSR and stub[6:8]==b'\x4e\x75',(name,stub.hex())
            target_group,target_offset=unpack_from('>HH',stub,2)
            if name=='aga swap':
                # The historical BOBS barrier calls State + $9e0 after
                # checking the unchanged 10-byte signature. Keep that
                # complete island and public token/stub unchanged.
                assert target_group==m['bob_group'] and 0<=target_offset<len(old[target_group])-d
                assert start-m['session_labels']['L_UNIT142_001C2']==0x9e0
            else:
                assert stub[:6]==RBSR+pack('>HH',c,start-d),(name,stub.hex())
            assert core[start:start+len(raw)]==raw
            assert raw[:PROLOGUE]==bytes.fromhex('48e7effe7600246d01c8')
            core[start+PROLOGUE:start+PROLOGUE+16]=hook
            assert core[start:start+PROLOGUE]==raw[:PROLOGUE]
        marker=RBSR+pack('>HH',l,m['public_low_offset'])+b'\x4e\x75'
        assert core[site:site+8]==marker
        core[site:site+8]=RBSR+pack('>HH',l,target)+b'\x4e\x75'
        if focus:
            checked=m['checked_site']
            assert core[checked:checked+8]==RBSR+pack('>HH',l,m['checked_offset'])+b'\x4e\x75'
            core[checked:checked+8]=RBSR+pack('>HH',l,target+offset['s3x_focus_checked'])+b'\x4e\x75'
        out=list(old);out[c]=bytes(core);out[l]=old[l]+code
        assert len(out[c])==len(old[c])
        assert all(len(p)<=MAX_UNIT_BYTES for p in out)
        links=pc16_displacements(out)
        g=m['sprite_group']
        reserve=min(RESERVE,MAX_UNIT_BYTES-len(out[l]),MAX_UNIT_BYTES-len(out[g]))&~1
        assert reserve>=8192  # actual remaining reserve, stressed below; no fixed 12K floor
        trial=list(out)
        for k in (l,m['geometry_group'],g):
            trial[k]+=bytes(reserve)
            assert len(trial[k])<=MAX_UNIT_BYTES
        pc16_displacements(trial)
        for ps in (out,trial):
            assert all(0<len(ps[l])-s-2<32766 for s in m['geometry_sites'])
            delta=sum(map(len,ps[g:m['bob_group']]))-m['mixed_site']-2
            assert -32766<delta<32766 and not delta&1
        result=repack_ap20(parent,tok,out,title)
        audit=inspect(parse(result))
        assert not audit['issues'] and not token_role_issues(audit['tokens'])
        n=dict(m)
        n.update(identity(result),public_low_offset=target,public_db=True,
                 lifecycle_bytes=len(out[l]),lifecycle_free=MAX_UNIT_BYTES-len(out[l]),
                 geometry_pc16=[len(out[l])-s-2 for s in m['geometry_sites']],
                 pc16_max=max(map(abs,links.values())),rearm_reserve=reserve,
                 installable=False)
        if focus:
            n.update(checked_offset=target+offset['s3x_focus_checked'],focus_return=True)
        return result,n
    newimage,newmeta=repack(image,meta)
    newview,newinfo=repack(view,info)
    print('M19_PUBLIC_DB_LINK',newmeta['sha256'],len(code),newmeta['rearm_reserve'],flush=True)
    return newimage,newmeta,newview,newinfo
