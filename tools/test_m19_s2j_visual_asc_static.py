#!/usr/bin/env python3
"""Static S2j campaign check, no AMOS execution or raster claim."""
from pathlib import Path
from hashlib import sha256
from amos_preflight import analyze_source
from test_current_ram_log import verify
from verify_m19_s2e_delivery import verify_abk
from m19_s1_agsp_bank import parse_abk

ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/'tests/proto/sprite_s2j_geometry'


def check():
    asc=DIR/'SPRITE_PUBLIC.asc'
    findings=analyze_source(asc,strict_target=True)
    assert not findings,findings
    source=asc.read_bytes().decode('ascii')
    verify(source)
    assert 'SOURCE_TAG M19_S2J_GEOMETRY_V1' in source
    for mode in ('INTERPRETED','RUNTIME','COMPILED'):
        name=f'M19_S2J_{mode}.TXT'
        assert len(name)<=30 and f'RAM:{name}' in source
    for phrase in (
        'Aga Limit Sprite(0,0,0,320,256)',
        'Aga Ins Sprite(4096,16,1,2)', 'Aga Del Sprite(4096,4096)',
        'Aga Sprite Flip(17,_M)', 'Aga Sprite Flip(42,_M)',
        'Aga Limit Sprite(0,61,68,200,25)',
        'Aga Limit Sprite(17,81,73,31,10)',
        'Aga Sprite(17,96,80,18,1)', 'Aga Sprite(17,_X,_Y,17,1)',
        'Aga Sprite Flip(17,1)', 'Aga Sprite Bank Free(29)',
        '_SHOW_OK=3','_FLIP_OK=11','_LIMIT_OK=7','_MOVE_OK=9',
        '_REFUSE_OK=6','_GET_OK=17','_BYTE_OK=6812','_EDIT_OK=2',
        '_OFF_OK=2','_FREE_OK=1'):
        assert phrase in source,phrase
    raw=(DIR/'AGSP_HOTSPOT_TEST.ABK').read_bytes()
    assert raw==(ROOT/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes()
    verify_abk(raw)
    number,flags,bank=parse_abk(raw)
    assert (number,flags,len(bank.raw),len(bank.images))==(29,1,6816,24)
    for ident,depth,hx,hy in ((17,2,32,8),(18,2,-3,-4),(23,4,32,8)):
        im=bank.image(ident)
        assert (im.width,im.height,im.depth,im.hotspot_x,im.hotspot_y)==(64,16,depth,hx,hy)
        # Both reflections must visibly change the same source motif.
        rows=[[im.index(x,y) for x in range(64)] for y in range(16)]
        assert rows!=[r[::-1] for r in rows] and rows!=rows[::-1]
    print('S2J STATIC VISUAL FIXTURE PASS',sha256(asc.read_bytes()).hexdigest(),flush=True)


if __name__=='__main__':check()
