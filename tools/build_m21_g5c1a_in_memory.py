#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5C1a: rebuild exact alpha.60; append metadata-only source to group203.
No dist, test/current or archive write. Historical entry offsets are
source-correlated branch receipts checked against the reproduced parent.
"""
from pathlib import Path
from hashlib import sha256
from struct import unpack_from,pack
from tempfile import TemporaryDirectory
import argparse,re
from compiler_relocation import unpack_ap20,repack_ap20
from ap20_v2_island_dispatch import DISPATCH_V2,pc16_displacements,MAX_UNIT_BYTES
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from build_quad_compiler_alpha35 import compiler_source_index
from build_m21_alpha36_public_in_memory import asm,ROOT,SRC
from build_m21_g5b4_in_memory import build as parent_build
from m19_s2i_bank_edit_source import guarded_commit,once

PARENT_SHA="01e59d6344dbdf820ec3297feda0ef1664d0d65b66110b93e034f724b157eaef"
GROUP_SHA="5deb40c0f6dd945b9d7881aeff037ef1d8d987ba2977d0619b1bc17b59d6b5bd"
GROUP=203
ROUTES=(0,0x18e8,0x1900,0x7038,0x703c,0x7040)
OLD_GATE=34598
# Exact source-correlated call sites from S1P1i, S2i, S2h and S2j.
# All locations include the 34-byte dispatcher. Parent is reproduced
# from source before extracting these; no historical binary is substituted.
RECEIPTS={
    'AGSP_I_SPAN':(0x764c,0x1090),
    'AGSP_I_OWNER':(0x7264,0x10dc),
    'AGSP_I_LIVE':(0x72a0,0x10f0),
    'AGSP_I_EXPECT':(0x76c8,0x11b2),
    'AGSP_P1C_VALIDATE':(0x76b6,0x0d40),
    'p2i_zero':(0x70c8,0x2eb6),
    's2d_pub_expect':(0x7338,0x2086),
    's2d_pub_bank':(0x37da,0x1f90),
    's2b_p2h_enter':(0x30ba,0x513c),
    's2b_p2h_leave':(0x760e,0x5226),
    's2b_p2h_exec_task':(0x5152,0x52f6),
    's2b_p2h_find':(0x5162,0x5320),
    's2b_p2h_validate':(0x51ca,0x532a),
    'AGSP_S2B_SCAN':(0x310a,0x49ee),
}

def equates(group):
    assert len(group)==34668 and sha256(group).hexdigest()==GROUP_SHA
    assert group[:18]==DISPATCH_V2[:18] and group[18:20]==b'\x60\xff'
    assert 20+unpack_from('>i',group,20)[0]==OLD_GATE
    assert group[0x7254:0x7256]==b'\x49\xfa'
    selection=0x7256+unpack_from('>h',group,0x7256)[0]
    assert selection==0x18f6 and group[selection:selection+12]==bytes(12)
    out={'G5C_OLD_GATE':OLD_GATE,'G5C_SELECTION':selection,'G5C_ADDON':len(group)}
    for label,(site,target) in RECEIPTS.items():
        assert group[site:site+2] in (b'\x61\x00',b'\x60\x00')
        assert site+2+unpack_from('>h',group,site+2)[0]==target,label
        out[label]=target
    # S2i's source frame is unchanged by the overlays before I_FRAME.
    # G4 extends I_FRAME to 588; the real edit entry encodes -672.
    assert group[0x706a:0x706e]==bytes.fromhex('4feffd60')
    out.update(I_FRAME=588,H_X=472,H_Y=476,H_ENTRY=484)
    header=(ROOT/'src/native/m19_s2/M19_S2D_PUBLIC_MC68020.s').read_text()
    for name,value in re.findall(r'^(I_[A-Z_]+) equ ([0-9]+)$',header,re.M):
        if name!='I_FRAME':out[name]=int(value)
    return ''.join(f'{name} equ {at}\n' for name,at in out.items())

def namespaced(text, prefix):
    names=re.findall(r'^([A-Za-z_][A-Za-z0-9_]*)(?::|[ \t]+equ\b)',text,re.M)
    assert len(names)==len(set(names))
    return re.sub(r'\b(?:'+'|'.join(map(re.escape,names))+r')\b',
                  lambda m:prefix+m[0],text)

def external_long(text):
    for name in RECEIPTS:
        text=re.sub(r'\b(bsr|bra)\.w '+name+r'\b',r'\1.l '+name,text)
    return text

def edit_source():
    text=(ROOT/'src/native/m19_s2/M19_S2I_AGSP_EDIT_MC68020.s').read_text()
    # Only the DPF context and registry witness differ; plan, emit,
    # generation and transaction logic are the historical S2i source.
    a=text.index('s2i_context_stable:\n')
    b=text.index('s2i_guard:\n',a)
    text=text[:a]+'s2i_context_stable:\n    bra.w g5c_stable\n\n'+text[b:]
    text=namespaced(text,'c1_')
    text=text.replace('bsr.w p2i_context','bsr.w g5c_context')
    text=text.replace('bsr.w s2h_no_registry','bsr.w g5c_registry')
    text=text.replace('lea agsp_s1_selection_state(pc),a4','bsr.w g5c_selection_a4')
    text=text.replace('S2I_C_AGSP_P1C_BANK_COMMIT','G5C_C_AGSP_P1C_BANK_COMMIT')
    assert 's2h_no_registry' not in text and 'p2i_context' not in text
    text=once(text,'    bra.w s2d_pub_expect\n\nc1_s2i_read_palette:',
              '    bsr.w g5c_stable\n    tst.l d0\n    beq.w c1_s2i_no\n    bra.w s2d_pub_expect\n\nc1_s2i_read_palette:')
    return external_long(text)

def commit_source():
    text=(ROOT/'src/native/m19_s1/M19_S1P1I_AGSP_BANK_COMMIT_MC68020.s').read_text()
    text=guarded_commit(text)
    text=once(text,'bsr.w s2i_guard','bsr.w g5c_commit_guard')
    text=text.replace('S2I_C_','G5C_C_')
    return external_long(text)

def build(vasm, *, capture_delta=None, qualification=False):
    parent=parent_build(vasm)
    assert sha256(parent).hexdigest()==PARENT_SHA
    t,p,n=unpack_ap20(parent)
    old=p[GROUP]
    # Check source-derived core cell; no new state offset or allocation.
    assert p[146][63334:63350]==bytes.fromhex('00000000414753490001001000000000')
    assert 63334-(len(DISPATCH_V2)+0x1a0)==62884
    with TemporaryDirectory() as work:
        tmp=Path(work)
        # VASM needs real section labels for PC-relative BSR.L/BRA.L.
        # Partition the exact reproduced parent at authenticated symbols;
        # concatenate the same bytes and name only the original positions.
        generated=equates(old).splitlines()
        labels={}
        constants=[]
        for line in generated:
            name,_,value=line.split()
            if name in RECEIPTS or name=='G5C_OLD_GATE':
                labels.setdefault(int(value),[]).append(name)
            else:
                constants.append(line)
        source='\n'.join(constants)+'\n'
        pos=0
        for i,at in enumerate(sorted(labels)+[len(old)]):
            assert pos<at
            name=f'parent_{i}.bin'
            (tmp/name).write_bytes(old[pos:at])
            source+=f'    incbin "{name}"\n'
            for label in labels.get(at,()):
                source+=label+':\n'
            pos=at
        assert pos==len(old)
        (tmp/'g5c_edit.inc').write_text(edit_source())
        (tmp/'g5c_commit.inc').write_text(commit_source())
        path=tmp/'g5c.s'
        path.write_text(source+'    include "M21_G5C1A_AGSP_MC68020.s"\n'
            '    include "g5c_edit.inc"\n    include "g5c_commit.inc"\n')
        if capture_delta is not None:
            extra=guarded_commit((ROOT/'src/native/m19_s1/M19_S1P1I_AGSP_BANK_COMMIT_MC68020.s').read_text())
            extra=once(extra,'bsr.w s2i_guard','bsr.w c1b_guard').replace('S2I_C_','C1B_C_')
            # Native kernels assembled from the authoritative unchanged source.
            extra=external_long(extra)
            (tmp/'c1b_commit.inc').write_text(extra)
            with path.open('a') as f:
                f.write(f'\nC1B_FACADE_DELTA equ {capture_delta}\n'
                    '    include "M21_G5C1B_AGSP_CAPTURE_MC68020.s"\n'
                    '    include "c1b_commit.inc"\n'
                    f'    include "{ROOT}/src/native/m19_s2/M19_S2D_AGSP_CAPTURE_MC68020.s"\n'
                    f'    include "{ROOT}/src/native/m19_s2/M19_S2D_AGSP_REPACK_MC68020.s"\n')
        if qualification:
            assert capture_delta is not None
            with path.open('a') as f:
                f.write('    include "M21_G5C2A_SPRITE_CONTEXT_MC68020.s"\n')
        native=asm(vasm,path,tmp/'g5c.bin',(tmp,SRC),())
    assert native[:len(old)]==old and len(old)<len(native)<=MAX_UNIT_BYTES
    # Dispatcher BRA.L displacement only. Every old body byte identical.
    q=bytearray(native)
    q[20:24]=pack('>i',(38326 if capture_delta is not None else len(old))-20)
    assert q[:20]==old[:20] and q[24:len(old)]==old[24:]
    parts=p.copy();parts[GROUP]=bytes(q)
    assert len(parts)==283 and parts[-2:]==[b'',b'']
    assert parts[280]==p[280]
    shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and
        part[18:20]==b'\x60\xff' else part for part in parts]
    pc16_displacements(shape)
    rows=[r for r in walk_tokens(t) if r['signature']]
    assert len(rows)==127 and len({r['name'] for r in rows})==126
    for row in rows:
        for field in ('instruction','function'):
            for errors in (True,False):
                assert compiler_source_index(row[field],len(parts),errors)==row[field]
    title=n.replace(b'alpha.60G5B4',b'alpha.61G5C1A')
    assert title!=n
    image=repack_ap20(parent,t,parts,title)
    assert unpack_ap20(image)==(t,parts,title)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    print('M21_G5C1A_BUILD',len(image),sha256(image).hexdigest(),
          'group203',len(native),'delta',len(native)-len(old),'group280 unchanged',flush=True)
    return image

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--vasm',required=True,type=Path)
    a=p.parse_args()
    image=build(a.vasm.resolve())
    assert image==build(a.vasm.resolve())
    print('M21_G5C1A_BUILD_PASS',len(image),sha256(image).hexdigest(),flush=True)
