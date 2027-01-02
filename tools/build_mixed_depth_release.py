#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Reproduce the exact alpha.34 test library in RAM; never write dist."""
from hashlib import sha256
from pathlib import Path
import argparse
from build_primitives_in_memory import active, build_p2, ALPHA30_SHA
from mixed_depth_bob_in_memory import build as mixed
from compiler_relocation import unpack_ap20, repack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements

ROOT=Path(__file__).resolve().parents[1]
SOURCE_SHA='c61b05f3dbc47987aea7fdd6b1c13dfb673a78e095aed9607447e848154fffcf'
ALPHA34_SHA='9b0f23e649cc1d49fe6945137142440d2419dabe41e6e407691ae83996b74007'
ASC_SHA='78b4250cf1f7e2667d35dbc518905b317c3197bd9b1131270dba69e591945d6a'
ASC_NAME='MIXED_DEPTH_ALPHA34.asc'

def name_candidate(source):
    assert sha256(source).hexdigest()==SOURCE_SHA
    tokens,parts,title=unpack_ap20(source)
    assert title.count(b'alpha.30')==2
    new_title=title.replace(b'alpha.30',b'alpha.34')
    result=repack_ap20(source,tokens,parts,new_title)
    assert len(result)==216304 and unpack_ap20(result)==(tokens,parts,new_title)
    assert repack_ap20(result,tokens,parts,title)==source
    audit=inspect(parse(result))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    assert len(parts)==270
    rows=[r for r in walk_tokens(tokens) if r['signature']]
    assert len(rows)==122 and len({r['name'] for r in rows})==121
    assert max(map(abs,pc16_displacements(parts).values()))==11704
    return result

def build(vasm):
    parent=active()
    alpha30,_=build_p2(parent,vasm)
    assert sha256(alpha30).hexdigest()==ALPHA30_SHA
    candidate,receipt=mixed(alpha30)
    assert receipt['sha256']==SOURCE_SHA
    named=name_candidate(candidate)
    assert sha256(named).hexdigest()==ALPHA34_SHA
    assert active()==parent
    return named

def verify_bc_evidence(root=ROOT):
    """Check original author logs, not a new AMOS execution."""
    logs = (
        ('RUNTIME', 1, 169, '3ba456f30835d930e8190d2dcb20121aa79e7a8d620bfe5310c225cff8f9aa01'),
        ('COMPILED', -1, 170, 'feaa969622379a733c6f85fa13aa0a7a39794954849fad060e5a01e5a57bbab7'),
    )
    for mode,state,size,digest in logs:
        raw=(root/'docs/evidence'/f'MIXED_A34_{mode}_2026-12-22.TXT').read_bytes()
        assert len(raw)==size and sha256(raw).hexdigest()==digest
        assert raw.count(b'\r\n')==8
        lines=[' '.join(line.split()) for line in raw.decode('ascii').splitlines()]
        assert lines==[
            'SOURCE_TAG MIXED_DEPTH_ALPHA34_V1', f'RUN_MODE {mode}', f'PRG_STATE {state}',
            'RESULT 1 ERR 0 STAGE 2', 'PIXELS 18', 'OPENED 6 CLOSED 6',
            'PIX 0, 0 GOT 14 WANT 14', 'VERDICT PASS',
        ], mode


def verify_pair(image,good,root=ROOT):
    assert sha256(good).hexdigest()=='393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9'
    assert len(image)==216304 and sha256(image).hexdigest()==ALPHA34_SHA
    tokens,parts,title=unpack_ap20(image)
    assert title.count(b'alpha.34')==2
    assert sha256(repack_ap20(image,tokens,parts,title.replace(b'alpha.34',b'alpha.30'))).hexdigest()==SOURCE_SHA
    # Historical alpha.34 proof: preserve exact archived ASC after G2 activation.
    path=root/'tests/passed'/ASC_NAME
    if not path.is_file():
        paths=list((root/'tests/current').glob('*.asc'))
        assert [p.name for p in paths]==[ASC_NAME]
        path=paths[0]
    assert sha256(path.read_bytes()).hexdigest()==ASC_SHA
    verify_bc_evidence(root)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm',required=True,type=Path)
    args=parser.parse_args()
    image=build(args.vasm)
    assert build(args.vasm)==image
    verify_pair(image,active())
    installed=(ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()
    from build_quad_compiler_alpha35 import ALPHA35_SHA, verify_pair35, alpha35_reference
    from build_m21_alpha36_public_in_memory import ALPHA36_R3_SHA, verify_r3_pair
    from verify_hwarf_dpf2g_delivery import DPF2G_SHA, verify_pair as verify_dpf2g
    from verify_hwarf_scroll50_delivery import SCROLL50R2_SHA, verify_pair as verify_scroll50
    from verify_m21_g2b_delivery import G2B_SHA, verify_pair as verify_g2b
    from verify_m21_g3a2_delivery import G3A2_SHA, verify_pair as verify_g3a2
    from verify_m21_g3b2_delivery import G3B2_SHA, verify_pair as verify_g3b2
    from verify_m21_g3c1_delivery import G3C1_SHA, verify_pair as verify_g3c1
    from verify_m21_g3c2_delivery import G3C2_SHA, verify_pair as verify_g3c2
    from verify_m21_g3d_delivery import G3D_SHA, verify_pair as verify_g3d
    from verify_m21_g4a_delivery import G4A_SHA, verify_pair as verify_g4a
    from verify_m21_g4b1_delivery import G4B1_SHA, verify_pair as verify_g4b1
    from verify_m21_g4b2_delivery import G4B2_SHA, verify_pair as verify_g4b2
    from verify_m21_g5a1_delivery import G5A1_SHA, verify_pair as verify_g5a1
    from verify_m21_g5a2_delivery import G5A2_SHA, verify_pair as verify_g5a2
    from verify_m21_g5b1_delivery import G5B1_SHA, verify_pair as verify_g5b1
    from verify_m21_g5b2_delivery import G5B2_SHA, verify_pair as verify_g5b2
    from verify_m21_g5b3a_delivery import G5B3A_SHA, verify_pair as verify_g5b3a
    from verify_m21_g5b3b1_delivery import G5B3B1_SHA, verify_pair as verify_g5b3b1
    from verify_m21_g5b3b2_delivery import G5B3B2_SHA, verify_pair as verify_g5b3b2
    from verify_m21_g5c1a_delivery import G5C1A_SHA, verify_pair as verify_g5c1a
    from verify_m21_g5c1b_delivery import G5C1B_SHA, verify_pair as verify_g5c1b
    from verify_m21_g5c2p_delivery import IMAGE_SHA as G5C2PR2_SHA, PARENT_BLOB, verify as verify_g5c2p
    if sha256(installed).hexdigest()==G5C2PR2_SHA:
        from subprocess import check_output
        predecessor=check_output(["git","cat-file","blob",PARENT_BLOB],cwd=ROOT)
        bench=(ROOT/"tests/proto/m21_g5c2p/M21_G5C2P_OWNER.asc").read_bytes()
        verify_g5c2p(installed,predecessor,active(),bench)
        installed=predecessor
    is_g5c1b=sha256(installed).hexdigest()==G5C1B_SHA
    if is_g5c1b:
        installed=verify_g5c1b(installed,active())
    is_g5c1a=sha256(installed).hexdigest()==G5C1A_SHA
    if is_g5c1a:
        installed=verify_g5c1a(installed,active(),archived=is_g5c1b)
    from verify_m21_g5b4_delivery import G5B4_SHA, verify_pair as verify_g5b4
    is_g5b4=sha256(installed).hexdigest()==G5B4_SHA
    if is_g5b4:
        installed=verify_g5b4(installed,active(),archived=is_g5c1a)
    from verify_m21_g5b3c2_delivery import G5B3C2_SHA, verify_pair as verify_g5b3c2
    is_g5b3c2=sha256(installed).hexdigest()==G5B3C2_SHA
    if is_g5b3c2:
        installed=verify_g5b3c2(installed,active(),archived=is_g5b4)
    from verify_m21_g5b3c1_delivery import G5B3C1_SHA, verify_pair as verify_g5b3c1
    is_g5b3c1=sha256(installed).hexdigest()==G5B3C1_SHA
    if is_g5b3c1:
        installed=verify_g5b3c1(installed,active(),archived=is_g5b3c2)
    is_g5b3b2=sha256(installed).hexdigest()==G5B3B2_SHA
    if is_g5b3b2:
        installed=verify_g5b3b2(installed,active(),archived=is_g5b3c1)
    is_g5b3b1=sha256(installed).hexdigest()==G5B3B1_SHA
    if is_g5b3b1:
        installed=verify_g5b3b1(installed,active(),archived=is_g5b3b2)
    is_g5b3a=sha256(installed).hexdigest()==G5B3A_SHA
    if is_g5b3a:
        installed=verify_g5b3a(installed,active(),archived=is_g5b3b1)
    is_g5b2=sha256(installed).hexdigest()==G5B2_SHA
    if is_g5b2:
        installed=verify_g5b2(installed,active(),archived=is_g5b3a)
    is_g5b1=sha256(installed).hexdigest()==G5B1_SHA
    if is_g5b1:
        installed=verify_g5b1(installed,active(),archived=is_g5b2)
    is_g5a2=sha256(installed).hexdigest()==G5A2_SHA
    if is_g5a2:
        installed=verify_g5a2(installed,active(),archived=is_g5b1)
    is_g5a1=sha256(installed).hexdigest()==G5A1_SHA
    if is_g5a1:
        installed=verify_g5a1(installed,active(),archived=is_g5a2)
    is_g4b2=sha256(installed).hexdigest()==G4B2_SHA
    if is_g4b2:
        installed=verify_g4b2(installed,active(),archived=is_g5a1)
    is_g4b1=sha256(installed).hexdigest()==G4B1_SHA
    if is_g4b1:
        installed=verify_g4b1(installed,active(),archived=is_g4b2)
    is_g4a=sha256(installed).hexdigest()==G4A_SHA
    if is_g4a:
        installed=verify_g4a(installed,active(),archived=is_g4b1)
    is_g3d=sha256(installed).hexdigest()==G3D_SHA
    if is_g3d:
        installed=verify_g3d(installed,active(),archived=is_g4a)
    is_g3c2=sha256(installed).hexdigest()==G3C2_SHA
    if is_g3c2:
        installed=verify_g3c2(installed,active(),archived=is_g3d)
    is_g3c1=sha256(installed).hexdigest()==G3C1_SHA
    if is_g3c1:
        installed=verify_g3c1(installed,active(),archived=is_g3c2)
    if sha256(installed).hexdigest()==G3B2_SHA:
        installed=verify_g3b2(installed,active(),archived=is_g3c1)
        installed=verify_g3a2(installed,active(),archived=True)
        installed=verify_g2b(installed,active(),archived=True)
    elif sha256(installed).hexdigest()==G3A2_SHA:
        installed=verify_g3a2(installed,active())
        installed=verify_g2b(installed,active(),archived=True)
    elif sha256(installed).hexdigest()==G2B_SHA:
        installed=verify_g2b(installed,active())
    if sha256(installed).hexdigest()==SCROLL50R2_SHA:
        dpf2g=verify_scroll50(installed,active())
        r3=verify_dpf2g(dpf2g,active())
        assert verify_pair35(verify_r3_pair(r3,active()),active())==image
    elif sha256(installed).hexdigest()==DPF2G_SHA:
        r3=verify_dpf2g(installed,active())
        assert verify_pair35(verify_r3_pair(r3,active()),active())==image
    elif sha256(installed).hexdigest()==ALPHA35_SHA:
        assert verify_pair35(installed,active())==image
    elif sha256(installed).hexdigest()==ALPHA36_R3_SHA:
        assert verify_pair35(verify_r3_pair(installed,active()),active())==image
    else:
        assert installed==image
    print('ALPHA34 EXACT SOURCE LINK PASS',len(image),ALPHA34_SHA,ASC_SHA)

if __name__=='__main__':main()
