#!/usr/bin/env python3
"""Verify the exact author-approved G3A2 test activation and protected ancestry."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from struct import pack
from m16_agapic import ABK_HEADER, HEADER, unpack_image
from m16_agapic_v2 import parse_payload_any
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from verify_m21_g2b_delivery import G2B_BLOB, verify_pair as verify_g2b
from build_m21_g3a2_in_memory import G3A2_SHA, ROUTES

ROOT=Path(__file__).resolve().parents[1]
ASC_PATH='tests/current/M21_G3A_AGAPIC.asc'
ASC_SHA='1dd8ca7ddc20e84f0177e6b458499f98dc19329143b80ca7345ba0ad0da85536'

def verify_pair(image, good, root=ROOT, *, archived=False):
    root=Path(root)
    parent=check_output(['git','cat-file','blob',G2B_BLOB],cwd=root)
    verify_g2b(parent,good,root,archived=True)
    assert len(image)==251192 and sha256(image).hexdigest()==G3A2_SHA
    t,p,n=unpack_ap20(image); pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b'',b'']
    assert [i for i,(a,b) in enumerate(zip(p,pp)) if a!=b]==[146,251,280]
    assert [len(p[i]) for i in (146,251,280)]==[65504,3716,33300]
    assert n==pn.replace(b'alpha.40G2B',b'alpha.42G3A2')
    permitted=set()
    for _,g,o in ROUTES.values():
        key=pack('>HH',g,o)
        matches=[i for i in range(1398,1398+123*8,8) if pp[280][i:i+4]==key]
        assert len(matches)==1
        at=matches[0]+4
        assert p[280][at:at+4]!=pp[280][at:at+4]
        permitted.update(range(at,at+4))
    assert all(i in permitted for i,(a,b) in enumerate(zip(pp[280],p[280])) if a!=b)
    audit=inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    rows=[r for r in walk_tokens(t) if r['signature']]
    assert len(rows)==127 and len({r['name'] for r in rows})==126
    if archived:
        raw=check_output(['git','cat-file','blob','ad63e29656accf4de96ee823b7b47d82f48eed0f'],cwd=root)
    else:
        assert [p.name for p in (root/'tests/current').glob('*.asc')]==[Path(ASC_PATH).name]
        raw=(root/ASC_PATH).read_bytes()
    assert sha256(raw).hexdigest()==ASC_SHA
    verify_bc_evidence(root)
    return parent

def verify_bc_evidence(root=ROOT):
    """Check exact author files; no claim of a new AMOS execution."""
    evidence=Path(root)/'docs/evidence'
    for mode,state,size,digest,fast in (
        ('RUNTIME',1,208,'03f5d9dccfa8546324e91a6f2c0773985890aac6d1dc41fb58d27c65205ab8f3',-1320),
        ('COMPILED',-1,206,'5b164f359f760904f25c6f46cd12e72564388e0193dc518d2f3ac0b81d0d14ad',0),
    ):
        raw=(evidence/f'M21_G3_{mode}_2026-12-29.TXT').read_bytes()
        assert len(raw)==size and sha256(raw).hexdigest()==digest
        assert [' '.join(line.split()) for line in raw.decode('ascii').splitlines()]==[
            'SOURCE_TAG M21_G3A2_V1','VERSION 0.15.0-alpha.42G3A2',
            f'RUN_MODE {mode} PRG_STATE {state}','CPU_ATTNFLAGS 32823',
            'RESULT 1 ERR 0 STAGE 60','CASES 4 CLOSE_RETURNED 2','VERDICT PASS',
            f'CHIP_DELTA 0 FAST_DELTA {fast}',
        ]
    expected=bytes(0 if 16<=x<32 and 8<=y<24 else 1
                   for y in range(32) for x in range(64))
    streams=[]
    for version,bank,size,digest in (
        (1,20,504,'43613a121c61e99d4b93903710bee7b1518bf64f682db517f24504473f4b8901'),
        (2,21,548,'5f7c92e24b2d51299554f229aaef7247709d1eefe69cd033d294690ac57df4c3'),
    ):
        raw=(evidence/f'M21_G3_V{version}_2026-12-29.ABK').read_bytes()
        assert len(raw)==size and sha256(raw).hexdigest()==digest
        # Native AMOS Save sets bit 31 of the length in these exact files.
        # Authenticate it here without broadening the historical host codec.
        assert ABK_HEADER.unpack_from(raw)==(b'AmBk',bank,1,0x80000000|(size-12),b'AGAPIC  ')
        v=parse_payload_any(raw[ABK_HEADER.size:])
        assert (v.version,v.image.width,v.image.height,v.depth,v.masked)==(version,64,32,2,False)
        assert unpack_image(v.image)==(expected,None)
        assert (v.mode_id,v.palette)==((None,None) if version==1 else
            (0x440,bytes.fromhex('aaaaaa112bc7ffffff6688bb')))
        h=HEADER.unpack_from(v.original)
        streams.append(v.original[h[9]:h[10]])
    assert streams[0]==streams[1] and len(streams[0])==320
