#!/usr/bin/env python3
"""Verify exact approved G3B2 test activation and immutable G3A2 ancestry."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from struct import pack,unpack_from
from compiler_relocation import unpack_ap20
from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from build_m21_g3b2_in_memory import G3B2_SHA, ROUTES as B2, NEW_TARGETS as B2_TARGETS
from build_m21_g3b1_in_memory import ROUTES as B1, NEW_TARGETS as B1_TARGETS
from verify_m21_g3a2_delivery import verify_pair as verify_g3a2

ROOT=Path(__file__).resolve().parents[1]
ASC_PATH='tests/current/M21_G3B_RECT_IFF.asc'
ASC_SHA='4c6a7e7b997fe7485175c1d34528a5cbc04791c5861b294855b58fb9dd5266ee'
G3A2_BLOB='eb9b41529f0bc4fdbc66c43c28853a5a425a16c0'
G3B2_BLOB='88fe0469bf7ebcf767c0d4487557c153f8be42c9'
FIXTURES={
 'G3B_4C.IFF':(20548,'e51e7e68acd615c1787caeca90b604d89238ec7741d00e788aec399268a8be84'),
 'G3B_16C.IFF':(4200,'38cf1eb651395995df8ae953507ba36da4cfd1537889c9e3e66d10e8ddeeee02'),
 'G3B_BAD.IFF':(4199,'ee880a49c352d4838599f55ceea121c35700deb2e40dfbf70d69868d6c5cea0a'),
}

HISTORICAL_CAMPAIGN={
    Path(ASC_PATH).name:'dfb9d27aa7d25d6040f0f52160a0e14c4a458373',
    'G3B_16C.IFF':'1a8d41287fc4cfec61d729def8bcbea494caed4f',
    'G3B_4C.IFF':'c03c26829bd596ee8f43957a627bb7312896eea9',
    'G3B_BAD.IFF':'afa3e5745f1eca6817f9f0e55242068456fc533e',
}

def verify_campaign(root=ROOT, archived=False):
    root=Path(root); current=root/'tests/current'
    if not archived:
        assert sorted(p.name for p in current.glob('*.asc'))==[Path(ASC_PATH).name]
    def read(name):
        return check_output(['git','cat-file','blob',HISTORICAL_CAMPAIGN[name]],cwd=root) if archived else (current/name).read_bytes()
    assert sha256(read(Path(ASC_PATH).name)).hexdigest()==ASC_SHA
    for name,(size,digest) in FIXTURES.items():
        data=read(name); assert len(data)==size and sha256(data).hexdigest()==digest
    assert read('G3B_BAD.IFF')==read('G3B_16C.IFF')[:-1]
    # Parse the exact fixture and independently check every expected planar row.
    for colors in (4,16):
        d=colors.bit_length()-1; raw=read(f'G3B_{colors}C.IFF')
        assert raw[:4]==b'FORM' and raw[8:12]==b'ILBM' and unpack_from('>I',raw,4)[0]==len(raw)-8
        i=12; chunks={}
        while i<len(raw):
            tag,n=unpack_from('>4sI',raw,i); assert tag not in chunks
            chunks[tag]=raw[i+8:i+8+n]; i+=8+n+(n&1)
        assert i==len(raw) and set(chunks)=={b'BMHD',b'CMAP',b'BODY'}
        assert unpack_from('>HHhhBBBBHBBhh',chunks[b'BMHD'])==(320,256,0,0,d,0,int(d==4),0,0,10,11,320,256)
        assert chunks[b'CMAP']==bytes(v for k in range(colors) for v in (k*13+3,255-k*11,20+k*7))
        b=chunks[b'BODY']; off=0
        for y in range(256):
            a,c=(0,colors-2) if y<128 else (1,colors-1)
            for k in range(d):
                if d==2: row=b[off:off+40];off+=40
                else:
                    assert b[off]==b[off+2]==237
                    row=bytes([b[off+1]])*20+bytes([b[off+3]])*20;off+=4
                assert row==bytes([255*((a>>k)&1)])*20+bytes([255*((c>>k)&1)])*20
        assert off==len(b)

def verify_bc_evidence(root=ROOT):
    """Authenticate the two submitted AMOS logs (not a new execution)."""
    evidence=Path(root)/'docs/evidence'
    for mode,state,size,digest in (
        ('RUNTIME',1,300,'121270115c2d9354dc14c6a84c75ba95692fd76a81f3ebca478b977cda63f2a3'),
        ('COMPILED',-1,301,'4f0a6e16390d3cc6e33799de711cc35a7f565a185f70803a0d482f1b9991b1b1'),
    ):
        raw=(evidence/f'M21_G3B_{mode}_2026-12-29.TXT').read_bytes()
        assert len(raw)==size and sha256(raw).hexdigest()==digest
        assert [' '.join(l.split()) for l in raw.decode('ascii').splitlines()]==[
            'SOURCE_TAG M21_G3B2_V1','VERSION 0.15.0-alpha.44G3B2',
            f'RUN_MODE {mode} PRG_STATE {state}','CPU_ATTNFLAGS 32823',
            'RESULT 1 ERR 0 STAGE 60 PASS 3 PF 0',
            'PIXELS 80 PALETTE 86 REFUSALS 16 SWAPS 4',
            'LAST PIXEL 319, 0 GOT 2 WANT 2',
            'CASES 4 CLOSE_RETURNED 2','VERDICT PASS','CHIP_DELTA 0 FAST_DELTA 0',
        ]

def verify_pair(image, good, root=ROOT, archived=False):
    root=Path(root)
    parent=check_output(['git','cat-file','blob',G3A2_BLOB],cwd=root)
    verify_g3a2(parent,good,root,archived=True)
    assert len(image)==254148 and sha256(image).hexdigest()==G3B2_SHA
    t,p,n=unpack_ap20(image); pt,pp,pn=unpack_ap20(parent)
    assert t==pt and len(p)==len(pp)==283 and p[-2:]==pp[-2:]==[b'',b'']
    assert p[:280]==pp[:280] and len(p[280])==36254 and len(pp[280])==33300
    assert n==pn.replace(b'alpha.42G3A2',b'alpha.44G3B2')
    permitted=set(); targets={**B1_TARGETS,**B2_TARGETS}
    for name,(_,g,o) in {**B1,**B2}.items():
        key=pack('>HH',g,o); hits=[i for i in range(1398,1398+123*8,8) if pp[280][i:i+4]==key]
        assert len(hits)==1; at=hits[0]+4
        assert 1398+unpack_from('>i',p[280],at)[0]==targets[name] and p[280][at:at+4]!=pp[280][at:at+4]
        permitted.update(range(at,at+4))
    assert all(i in permitted for i,(a,b) in enumerate(zip(pp[280],p[280])) if a!=b)
    a=inspect(parse(image)); assert not a['issues'] and not token_role_issues(a['tokens'])
    rows=[r for r in walk_tokens(t) if r['signature']]; assert len(rows)==127 and len({r['name'] for r in rows})==126
    verify_campaign(root,archived=archived)
    verify_bc_evidence(root)
    return parent

if __name__=='__main__':
    verify_pair((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes(),(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes())
    print('M21_G3B2_DELIVERY_PASS',G3B2_SHA,ASC_SHA)
