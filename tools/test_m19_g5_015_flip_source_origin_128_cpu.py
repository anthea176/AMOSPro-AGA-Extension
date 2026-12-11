#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 real per-Bob P0f/P0j source AGBO mirror origin on MC68020.

No caller-provided geometry or second Bob required. This is a private
source proof for a FUTURE P0d/B7 Flip handoff, not public rendering.
Exec/AMOS and CPU placement are modeled, not Runtime B/Compiler C/DMA D.
"""
from __future__ import annotations

from struct import pack,unpack
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from m19_p0a_multi_bob_abk import parse_payload,set_hotspot
from m19_g5_015_bob_flip_128_emit import SET as FLIP_SET,TABLE as FLIP_TABLE
from m19_g5_015_flip_source_origin_128_emit import (
    ENTRY,RECHECK,OUTPUT_BYTES)
from test_m19_g5_015_flip_p0j_chip_128_cpu import prepare
from test_m19_g5_015_bob_col_pair_chip_128_cpu import (
    invoke as pair,OUT as PAIR_OUT)
from test_m19_g5_015_bob_flip_128_cpu import invoke as flip_set
from test_m19_p0j_swap_barrier_gate_a import READY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

OUT=0x74000
GUARD=bytes([0x4c])*16
CANARY=bytes([0xa5])*OUTPUT_BYTES
MASK32=0xffffffff


def origin(m,ident,*,owner=AMOS,out=OUT,count=26000000):
    m.uc.mem_write(OUT-16,GUARD)
    m.uc.mem_write(OUT,CANARY)
    m.uc.mem_write(OUT+OUTPUT_BYTES,GUARD)
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[0],out)
    m.uc.reg_write(DR[3],ident&MASK32)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]
            if r not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 source AGBO Flip origin native",ident,
            str(exc),hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:])) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP and m.a(7)==STACK+4
    for reg,val in before.items():
        assert m.uc.reg_read(reg)==val,("G5 AGBO Flip origin ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    assert bytes(m.uc.mem_read(OUT-16,16))==GUARD
    assert bytes(m.uc.mem_read(OUT+OUTPUT_BYTES,16))==GUARD
    return m.d(3),bytes(m.uc.mem_read(OUT,OUTPUT_BYTES))


def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,_=prepare(layout)
        # CHANGE REAL ORIGINAL AGBO BEFORE B7 stages Chip and P0f
        # records. Signed negative hotspot is essential for P2b formula.
        bobs=((65,10,27,41,-3,-2),(128,11,33,43,3,0))
        for ident,bank,x,y,hx,hy in bobs:
            original=m.bank_payload(bank)
            updated=set_hotspot(original,1,hx,hy)
            assert len(updated)==len(original)
            m.uc.mem_write(m.find(bank)+24,updated)
            assert m.bank_payload(bank)==updated
        assert m.public_compat("p5k_boot_entry")==1
        assert m.page("bind")==1
        for ident,bank,x,y,hx,hy in bobs:
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=x,y=y)==1
        assert origin(m,65)==(0,CANARY) # authentic P0j not staged
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert m.status()==READY and m.chip_live
        assert m.invoke_guard("swap")==1
        assert m.status()==0 # Flip SET is deliberately IDLE-only
        assert pair(m,65,128)[0]==1
        original_cache=dict(m.chip_live)
        bank_bytes={bank:bytes(m.bank_payload(bank)) for bank in (10,11)}
        checks+=10
        for ident,bank,x,y,hx,hy in bobs:
            src=parse_payload(m.bank_payload(bank)).image(1)
            assert (src.hotspot_x,src.hotspot_y)==(hx,hy)
            for mode in (0,1,2,3):
                assert flip_set(m,FLIP_SET,ident,mode)==1
                accepted,payload=origin(m,ident)
                assert accepted==1,(layout,ident,mode,m.calls[-12:])
                record,desc=payload[:24],payload[24:60]
                source_pair=pair(m,65,128)[1]
                index=0 if ident==65 else 1
                assert record==source_pair[index*60:index*60+24]
                assert desc==source_pair[index*60+24:index*60+60]
                xm=(src.width-1-hx) if mode&1 else hx
                ym=(src.height-1-hy) if mode&2 else hy
                ox,oy,mhx,mhy,actual_mode=unpack(">4iI",payload[60:80])
                assert (ox,oy,mhx,mhy,actual_mode)==(
                    x-xm,y-ym,xm,ym,mode)
                assert m.chip_live==original_cache
                assert m.status()==0
                checks+=8
            assert flip_set(m,FLIP_SET,ident,0)==1

        # No second Bob is needed for this read after staging:
        # only ID65 remains live, unlike the Col pair adapter.
        assert m.public_compat("p5k_bob_off_entry",ident=128)==1
        assert flip_set(m,FLIP_SET,65,3)==1
        assert origin(m,65)[0]==1
        assert origin(m,128)==(0,CANARY)
        checks+=5

        for invalid in (0,66,129,0xffffffff):
            assert origin(m,invalid)==(0,CANARY)
            checks+=1
        assert origin(m,65,owner=AMOS+0x2000)==(0,CANARY)
        checks+=1
        stamp=m.frame_base+m.frame_labels["identity_stamp_table"]+64*16+4
        orig_stamp=m.get(stamp)
        m.put(stamp,orig_stamp+1)
        assert origin(m,65)==(0,CANARY)
        m.put(stamp,orig_stamp)
        checks+=2

        # Even with P0f stamp intact, a damaged directory may NOT
        # leak hotspot or original Chip into an output descriptor.
        ptr=m.find(10)+24
        for offset,wrong in ((10,pack(">H",38)),(12,pack(">I",34))):
            old=bytes(m.uc.mem_read(ptr+offset,len(wrong)))
            m.uc.mem_write(ptr+offset,wrong)
            assert origin(m,65)==(0,CANARY)
            m.uc.mem_write(ptr+offset,old)
            checks+=1

        # Flip mode changes between snapshots => refuse without any
        # partial 80B publication. Source P5d remains one owner.
        assert flip_set(m,FLIP_SET,65,3)==1
        table=m.frame_base+m.frame_labels[FLIP_TABLE]+64*4
        assert m.get(table)==3
        point=m.frame_base+m.frame_labels[RECHECK]
        touched=[]
        def race(uc,address,size,user):
            touched.append(address)
            m.put(table,2)
        hook=m.uc.hook_add(UC_HOOK_CODE,race,begin=point,end=point)
        try:
            assert origin(m,65)==(0,CANARY)
        finally:
            m.uc.hook_del(hook)
            m.put(table,3)
        assert touched==[point]
        checks+=3

        # Actual source record X changed after first read is detected,
        # without requiring two Bob IDs or trusting any caller geometry.
        root=m.frame_base+m.frame_labels["object_root"]
        rec=m.get(root+4)+64*24+8
        original_x=m.get(rec)
        touched=[]
        def change_anchor(uc,address,size,user):
            touched.append(address)
            m.put(rec,original_x+1)
        hook=m.uc.hook_add(UC_HOOK_CODE,change_anchor,
                           begin=point,end=point)
        try:
            assert origin(m,65)==(0,CANARY)
        finally:
            m.uc.hook_del(hook)
            m.put(rec,original_x)
        assert touched==[point]
        assert origin(m,65)[0]==1
        assert m.chip_live==original_cache
        assert all(bytes(m.bank_payload(b))==raw
                   for b,raw in bank_bytes.items())
        checks+=5
    print("G5_015_FLIP_P0F_P0J_SINGLE_BOB_SOURCE_AGBO_HOTSPOT_MC68020_CPU_PASS",
          checks,dict(layouts=2,capacity=128,mode=(0,1,2,3),
            no_second_bob=True,
            hotspot="signed original AGBO directory, mirrored per current P5lb/B8 mode",
            source="exact P0f identity and original P0j B7 Chip twice",
            refusals="invalid ID/owner, stamp, AGBO directory, mid-read Flip/P5d",
            original_b7_chip="UNCHANGED",public="PENDING",
            Gates_B_C_D_DMA="NOT EXECUTED"),flush=True)
    return checks


if __name__=="__main__":
    check()
