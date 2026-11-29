#!/usr/bin/env python3
"""Static checks of the one future S2h visual qualification fixture."""
from pathlib import Path
from m19_s1_agsp_bank import parse_abk
from verify_m19_s2e_delivery import verify_abk
from amos_preflight import analyze_source
from test_current_ram_log import verify

ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/'tests/proto/sprite_s2h_ergonomics'
def check():
    asc=DIR/'SPRITE_PUBLIC.asc'
    findings=analyze_source(asc,strict_target=True)
    assert not findings,findings
    source=asc.read_bytes().decode('ascii')
    verify(source)
    assert 'SOURCE_TAG M19_S2H_ERGONOMICS_V1' in source
    assert '_GET_OK=48' in source and '_OFF_GET=12' in source
    assert 'Aga Sprite Hotspot' in source
    bank=(DIR/'AGSP_HOTSPOT_TEST.ABK').read_bytes()
    assert bank==(ROOT/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes()
    verify_abk(bank)
    _,_,payload=parse_abk(bank)
    a,b=payload.image(17),payload.image(18)
    assert (a.width,a.height,a.depth,a.palette)==(b.width,b.height,b.depth,b.palette)
    assert all(i.image_id!=4096 for i in payload.images)
    print('S2H STATIC VISUAL FIXTURE PASS',flush=True)

if __name__=='__main__':check()
