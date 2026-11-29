#!/usr/bin/env python3
"""Preflight the single future S2i AMOS campaign and its exact fixture."""
from pathlib import Path
from hashlib import sha256
from m19_s1_agsp_bank import parse_abk,put_capture,set_hotspot
from m19_s2i_agsp_edit import insert_blank,delete_range,palette_rgb
from verify_m19_s2e_delivery import verify_abk
from amos_preflight import analyze_source
from test_current_ram_log import verify

ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/'tests/proto/sprite_s2i_agsp_edit'
def check():
    asc=DIR/'SPRITE_PUBLIC.asc'
    findings=analyze_source(asc,strict_target=True)
    assert not findings,findings
    source=asc.read_bytes().decode('ascii')
    verify(source)
    assert 'SOURCE_TAG M19_S2I_AGSP_EDIT_V1' in source
    for phrase in ('Aga Ins Sprite(4094,16,1,4)',
                   'Aga Del Sprite(4094,4095)',
                   'Get Aga Sprite 4096,128,40,191,55,0',
                   'Trap Save _SAVE$,29',
                   'Trap Load _SAVE$,_CHECK_BANK',
                   'Trap Load _SAVE$,29',
                   'Aga Sprite(17,48,96,4096,1)',
                   'Aga Sprite(17,160,144,17,1)',
                   'Aga Del Sprite(1,4096)',
                   '_INS_OK=3','_DEL_OK=4','_REFUSE_OK=7',
                   '_PAL_OK=38','_BYTE_OK=14336','_MOVE_OK=41'):
        assert phrase in source,phrase
    assert len('M19_S2I_COMPILED.TXT')<=30
    bank=(DIR/'AGSP_HOTSPOT_TEST.ABK').read_bytes()
    assert bank==(ROOT/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes()
    verify_abk(bank)
    number,flags,fixture=parse_abk(bank)
    assert (number,flags,len(fixture.raw),len(fixture.images))==(29,1,6816,24)
    raw=fixture.raw
    for pen,rgb in enumerate((0,0xff2020,0xff9020,0xffff00)):
        assert palette_rgb(raw,17,pen)==rgb
    original=raw
    raw=insert_blank(raw,4094,16,1,4,registry_present=False)
    assert len(raw)==6920
    raw=insert_blank(raw,4096,64,16,2,registry_present=False)
    assert len(raw)==7272
    raw=delete_range(raw,4094,4095,registry_present=False)
    assert len(raw)==7168 and len(raw)*2==14336
    cmap=bytearray(768)
    cmap[63:72]=bytes.fromhex('ff2020ff9020ffff00')
    pixels=(bytes([21])*16+bytes([22])*16+bytes([23])*16+bytes(16))*16
    raw=put_capture(raw,4096,pixels,64,16,0,0,64,16,bytes(cmap),0,mode='s2')
    assert len(raw)==7168
    for pen,rgb in enumerate((0,0xff2020,0xff9020,0xffff00)):
        assert palette_rgb(raw,4096,pen)==rgb
    raw=set_hotspot(raw,4096,8,8)
    raw=delete_range(raw,4096,4096,registry_present=False)
    assert len(raw)==6816
    assert raw[:24]+original[24:28]+raw[28:]==original
    raw=delete_range(raw,1,4096,registry_present=False)
    assert len(raw)==32
    raw=insert_blank(raw,4096,16,1,4,registry_present=False)
    assert len(raw)==136
    raw=delete_range(raw,4096,4096,registry_present=False)
    assert len(raw)==32
    print('S2I STATIC VISUAL FIXTURE PASS',sha256(asc.read_bytes()).hexdigest(),flush=True)

if __name__=='__main__':check()
