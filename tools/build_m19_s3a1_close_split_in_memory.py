#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S3a.1 P1b: relocate the exact compact retirement slice.
Source-assemble both sides of the boundary from the authoritative S2k
builder observer. Preserve all behavior, legacy offsets and v10 state.
No installed writes or disassembly-derived production code.
"""
import argparse,json,shutil,tempfile
from pathlib import Path
from struct import pack,pack_into,unpack_from
from hashlib import sha256
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from compiler_relocation import unpack_ap20,repack_ap20,RBSR
from build_m19_s2k_mixed_in_memory import build_mixed_collision,protected
from build_m19_s2r_in_memory import assemble,assemble_bin,START,END
from emit_m19_s2d_ext_close_slice import emit,section
from m19_s2k_gate_identity import candidate_identity,protected_identity,identity,ROOT

CORE,LIFE=142,143
ROOT_AT=63334
TAIL=ROOT_AT+16
RESERVE=16384
MARKERS=(bytes.fromhex('a55a53b100014e75'),bytes.fromhex('a55a53b100024e75'))
BRIDGE=ROOT/'src/native/m19_s3/M19_S3A1_CLOSE_BRIDGE_MC68020.s'

def branch_dest(raw,at,op):
    assert raw[at:at+2]==op,(at,raw[at:at+2].hex())
    return at+2+unpack_from('>h',raw,at+2)[0]

def split_source(vasm,folder,master,original,root):
    assert root==ROOT_AT and len(original)==65062
    assert original[root:TAIL]==bytes.fromhex('00000000414753490001001000000000')
    fragment=emit(compact=True)
    label='AGSP_S2D_EXT_RETIRE:\n'
    assert fragment.count(label)==1
    body=fragment[fragment.index(label):]
    assert (folder/'s2d_close_slice.s').read_text(encoding='ascii')==body
    assert master.read_text(encoding='ascii').endswith('    include "s2d_close_slice.s"\n')
    with tempfile.TemporaryDirectory(prefix='s3a1_close_split_') as tmp:
        work=Path(tmp)/'source'
        shutil.copytree(folder,work)
        lm=work/'M19_S3A1_LIFECYCLE_LINK.s'
        lm.write_text('; AGA_NATIVE_MIN_CPU: MC68020\n'
                      '    bra.w AGSP_S2D_EXT_RETIRE\n'
                      '    bra.w AGSP_S2D_EXT_RECLAIM\n'+body,encoding='ascii')
        native=assemble_bin(vasm,work,lm,'s3a1_life.bin')
        assert native[8:]==original[TAIL:]
        targets=[TAIL+branch_dest(native,i,b'\x60\x00')-8 for i in (0,4)]
        assert targets[0]==TAIL and TAIL<targets[1]<len(original)
        # The registry's S2f cache receipt validator also calls the span
        # helper. Keep an exact source-derived local copy in UNIT142.
        # It is position-independent, calls only Exec TypeOfMem and has
        # no reference back into the retirement body.
        span=section(body,'s2d_c_span:\n')
        span_master=work/'M19_S3A1_SPAN_LINK.s'
        span_master.write_text('; AGA_NATIVE_MIN_CPU: MC68020\n'+span,encoding='ascii')
        local_span=assemble_bin(vasm,work,span_master,'s3a1_span.bin')
        assert local_span and not len(local_span)&1
        assert original.endswith(local_span) and native.endswith(local_span)
        targets.append(len(original)-len(local_span))
        assert targets[1]<targets[2]
        (work/'s2d_close_slice.s').write_text(
            BRIDGE.read_text(encoding='ascii')+'\n'+span,encoding='ascii')
        _,units,_=unpack_ap20(assemble(vasm,work))
        core=units[CORE]
    assert core[TAIL:]==b''.join(MARKERS)+local_span
    assert len(core)==63366+len(local_span)
    assert core[:START]==original[:START] and core[END:TAIL]==original[END:TAIL]
    normalized=bytearray(core[:TAIL])
    calls=[]
    # Audit only: all changed bytes in the original address space must
    # be BSR.W operands targeting the two entries or the shared span.
    for at in range(START,END-3,2):
        if original[at:at+2]!=b'\x61\x00':
            continue
        dest=branch_dest(original,at,b'\x61\x00')
        if dest not in targets:
            continue
        n=targets.index(dest)
        assert branch_dest(core,at,b'\x61\x00')==TAIL+8*n
        normalized[at:at+4]=original[at:at+4]
        calls.append((at,n))
    assert {n for _,n in calls}=={0,1,2}
    assert bytes(normalized)==original[:TAIL]
    lifecycle=DISPATCH_V2+native
    assert len(lifecycle)==1754 and len(original)-len(core)==1696-len(local_span)
    assert len(core)<len(original)
    assert all(lifecycle[i:i+2]!=RBSR for i in range(0,len(lifecycle)-1,2))
    return dict(original=original,core=core,lifecycle=lifecycle,calls=calls,
                span_bytes=len(local_span))

def build_split(vasm, *, close_source_observer=None, sprite_source_observer=None):
    before=protected()
    witnesses=protected_identity()
    vasm=Path(vasm).resolve()
    seen={}
    def observer(folder,master,original,root):
        assert not seen
        seen.update(split_source(vasm,folder,master,original,root))
        if close_source_observer is not None:
            close_source_observer(folder,master,original,root)
    parent,meta=build_mixed_collision(vasm,close_source_observer=observer,
                                      sprite_source_observer=sprite_source_observer)
    candidate_identity(parent,meta)
    assert parent==before[0]
    tok,old,title=unpack_ap20(parent)
    assert old[CORE]==seen['original'] and meta['root']==ROOT_AT
    assert len(old)==248 and meta['sprite_group']==193 and meta['bob_group']==239
    mp={i:i+int(i>CORE) for i in range(len(old))}
    sg,bg=meta['sprite_group'],meta['bob_group']
    core=seen['core']
    for i,marker in enumerate(MARKERS):
        assert core.count(marker)==1 and core[TAIL+8*i:TAIL+8*i+8]==marker
        core=core.replace(marker,RBSR+pack('>HH',LIFE,4*i)+b'\x4e\x75')
    new=[]
    for i,part in enumerate(old):
        if i==CORE:
            new.extend((core,seen['lifecycle']))
            continue
        if part.startswith(RBSR):
            g,off=unpack_from('>HH',part,2)
            part=RBSR+pack('>HH',mp[g],off)+part[6:]
        elif part.startswith(DISPATCH_V2):
            sites=[at for at in range(0,len(part)-1,2) if part[at:at+2]==RBSR]
            if i==sg:
                at=meta['mixed_site']
                assert sites==[at] and part[at:]==RBSR+pack('>HH',bg,meta['bob_at'])+b'\x4e\x75'
                part=part[:at]+RBSR+pack('>HH',mp[bg],meta['bob_at'])+b'\x4e\x75'
            else:
                assert not sites,(i,sites)
        new.append(part)
    assert len(new)==249 and all(len(part)<=MAX_UNIT_BYTES for part in new)
    for i,part in enumerate(old):
        if i not in (CORE,sg) and not part.startswith(RBSR):
            assert new[mp[i]]==part
    assert new[CORE][ROOT_AT:TAIL]==old[CORE][ROOT_AT:TAIL]
    assert new[mp[sg]][:meta['mixed_site']]==old[sg][:meta['mixed_site']]
    rows=list(walk_tokens(tok))
    nt=bytearray(tok)
    for row in rows:
        pack_into('>HH',nt,row['offset'],mp[row['instruction']],mp[row['function']])
    nt=bytes(nt)
    got=list(walk_tokens(nt))
    assert len(got)==len(rows)
    for a,b in zip(rows,got):
        assert (b['name'],b['signature'],b['instruction'],b['function'])==(
            a['name'],a['signature'],mp[a['instruction']],mp[a['function']])
        assert LIFE not in (b['instruction'],b['function'])
    assert len([r for r in got if r['signature']])==119
    assert len({r['name'] for r in got if r['signature']})==118
    nz=title.replace(b'0.15.0-alpha.9',b'0.15.0-S3a-P1b')
    assert nz!=title and len(nz)==len(title)
    image=repack_ap20(parent,nt,new,nz)
    assert unpack_ap20(image)==(nt,new,nz)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    links=pc16_displacements(new)
    trial=list(new)
    for i in (LIFE,mp[sg]):
        trial[i]+=bytes(RESERVE)
        assert len(trial[i])<=MAX_UNIT_BYTES
    reserve_links=pc16_displacements(trial)
    def internal(parts,src,site,dst):
        assert dst>src
        disp=sum(map(len,parts[src:dst]))-site-2
        assert disp%2==0 and -32766<disp<32766
        return disp
    core_pc=[internal(new,CORE,TAIL+8*i,LIFE) for i in range(2)]
    assert core_pc==[14+seen['span_bytes'],6+seen['span_bytes']]
    assert [internal(trial,CORE,TAIL+8*i,LIFE) for i in range(2)]==core_pc
    assert internal(new,mp[sg],meta['mixed_site'],mp[bg])==310
    assert internal(trial,mp[sg],meta['mixed_site'],mp[bg])==16694
    info=dict(meta)
    for key in ('new_group','playfield_entry','playfield_group','private_entry',
                'sprite_collision_entry','sprite_select_entry','sprite_capture_entry',
                'sprite_mixed_entry','sprite_group','bob_group'):
        info[key]=mp[meta[key]]
    for key in ('remapped','ergonomics_entries','bank_edit_entries','geometry_entries'):
        info[key]={name:mp[i] for name,i in meta[key].items()}
    info.update(**identity(image),entries=249,unit142=len(core),
        unit142_free=MAX_UNIT_BYTES-len(core),unit142_saved=len(old[CORE])-len(core),
        lifecycle_group=LIFE,lifecycle_bytes=len(new[LIFE]),
        lifecycle_free=MAX_UNIT_BYTES-len(new[LIFE]),
        lifecycle_sites=(TAIL,TAIL+8),lifecycle_offsets=(0,4),
        lifecycle_pc16=core_pc,source_calls=seen['calls'],
        local_span_bytes=seen['span_bytes'],
        pc16_max=max(map(abs,links.values())),
        reserve_pc16=max(map(abs,reserve_links.values())),
        parent_sha=sha256(parent).hexdigest(),
        registry_bytes=800,registry_version=10,record_bytes=228,
        installable=False,runtime_tested=False,compiler_tested=False)
    assert protected()==before and protected_identity()==witnesses
    return image,info

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    a=p.parse_args()
    image,info=build_split(a.vasm)
    again,other=build_split(a.vasm)
    assert image==again and info==other
    print('S3A1_CLOSE_SPLIT_EXACT_PASS '+json.dumps(info,sort_keys=True),flush=True)
