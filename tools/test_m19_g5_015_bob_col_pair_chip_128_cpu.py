#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 Col P0f checked pair -> actual source P0j Chip descriptor 128.

Two Unicorn MC68020 placements, original P5d/P5k/B7/P0j image resolver,
real bank pixels/masks and P0f generation. Exec/AMOS/graphics are MOCKED,
not real Runtime B, Compiler C, hardware DMA or public Bob Col token.
"""
from __future__ import annotations

from struct import unpack
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_bob_col_pair_128_emit import emit as pair_emit,ENTRY as PAIR
from m19_g5_015_bob_col_pair_chip_128_emit import emit,ENTRY,OUTPUT_BYTES
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_p0j_swap_barrier_gate_a import READY
from test_m5_generic import AMOS,DR,AR,STACK,STOP

OUT=0x5D000
GUARD=b"Q"*16
CANARY=b"\xA5"*OUTPUT_BYTES

def prepare(layout):
    m,_=loaded(layout)
    cb=m.labels["p5i_b7_callback_entry"]
    explicit=m.labels["explicit_image_resolve_entry"]
    delta=cb-explicit
    assert 8<=delta<65535 and delta%2==0
    raw,labels,_=p5li_emit(
        m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],
        cb-m.labels["registry_close_entry"])
    pair,pi,_=pair_emit(raw,labels,source_prefix=raw,with_dispatcher=False)
    native,li,meta=emit(
        pair,labels,source_prefix=raw,pair_entry=pi[PAIR],
        resolver_delta=delta,with_dispatcher=False)
    assert native.startswith(pair) and meta["capacity"]==128
    m.uc.mem_write(m.frame_base,relocate(native,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(native))
    m.frame_labels.update(li)
    return m,meta

def invoke(m,a,b,*,owner=AMOS,out=OUT,count=35000000):
    m.uc.mem_write(OUT-16,GUARD)
    m.uc.mem_write(OUT,CANARY)
    m.uc.mem_write(OUT+OUTPUT_BYTES,GUARD)
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(DR[0],a&0xffffffff)
    m.uc.reg_write(DR[1],b&0xffffffff)
    m.uc.reg_write(AR[1],out)
    before={r:m.uc.reg_read(r) for r in DR+AR[:7]
            if r not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[ENTRY],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 Col real P0j 128",a,b,str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),
            m.calls[-14:],m.status())) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    for reg,val in before.items():
        assert m.uc.reg_read(reg)==val,("AMOS ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    assert bytes(m.uc.mem_read(OUT-16,16))==GUARD
    assert bytes(m.uc.mem_read(OUT+OUTPUT_BYTES,16))==GUARD
    return m.d(3),bytes(m.uc.mem_read(OUT,OUTPUT_BYTES))

def record(m,ident):
    root=m.frame_base+m.frame_labels["object_root"]
    table=m.get(root+4)
    return bytes(m.uc.mem_read(table+(ident-1)*24,24))

def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,receipt=prepare(layout)
        assert receipt["public"].startswith("PENDING")
        assert m.public_compat("p5k_boot_entry")==1
        assert m.run_select(10)==1
        assert m.public_compat("p5k_bob_set_entry",
             ident=65,image=1,x=27,y=41)==1
        assert m.run_select(11)==1
        assert m.public_compat("p5k_bob_set_entry",
             ident=128,image=1,x=33,y=43)==1
        checks+=5

        # No implicit Chip allocation: P0j must refuse until genuine B7
        # draw/staging has provided existing original per-bank Chip nodes.
        assert invoke(m,65,128)==(0,CANARY)
        assert not m.chip_live
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert m.status()==READY and m.chip_live
        before=(dict(m.chip_live),dict(m.metadata),m.status(),
                bytes(m.bank_payload(10)),bytes(m.bank_payload(11)))
        checks+=5

        result,data=invoke(m,65,128)
        assert result==1,(layout,result,m.calls[-12:])
        for index,(ident,bank) in enumerate(((65,10),(128,11))):
            obj=data[index*60:index*60+24]
            img=data[index*60+24:index*60+60]
            assert obj==record(m,ident)
            bank_id,image_id,x,y,active,reserved=unpack(">6I",obj)
            assert (bank_id,image_id,active,reserved)==(bank,1,1,0)
            plane,mask,w,h,stride,depth,plane_bytes,chip,alloc=unpack(">9I",img)
            source=parse_payload(m.bank_payload(bank)).image(1)
            assert (w,h,stride,depth,plane_bytes)==(
                source.width,source.height,source.stride,source.depth,
                source.stride*source.height)
            assert bool(mask)==bool(source.mask)
            assert chip in m.chip_live and m.chip_live[chip]==alloc
            assert chip<=plane<chip+alloc
            assert bytes(m.uc.mem_read(plane,len(source.planes)))==source.planes
            if mask:
                assert chip<=mask<chip+alloc
                assert bytes(m.uc.mem_read(mask,len(source.mask)))==source.mask
            checks+=8
        assert invoke(m,128,65)==(1,data[60:]+data[:60])
        assert (dict(m.chip_live),dict(m.metadata),m.status(),
                bytes(m.bank_payload(10)),bytes(m.bank_payload(11)))==before
        checks+=3

        for a,b in ((0,128),(65,129),(65,65),(66,128)):
            assert invoke(m,a,b)==(0,CANARY)
            checks+=1
        assert invoke(m,65,128,owner=AMOS+0x2000)==(0,CANARY)
        checks+=1
        stamp=m.frame_base+m.frame_labels["identity_stamp_table"]+64*16+4
        orig=m.get(stamp);m.put(stamp,orig+1)
        assert invoke(m,65,128)==(0,CANARY)
        m.put(stamp,orig)
        assert invoke(m,65,128)[0]==1
        checks+=3

        assert m.invoke_guard("swap")==1 and m.status()==0
        assert invoke(m,65,128)[0]==1
        assert m.public_compat("p5k_bob_off_entry",ident=128)==1
        assert invoke(m,65,128)==(0,CANARY)
        checks+=4
    print("G5_015_COL_P0F_PAIR_SOURCE_P0J_B7_CHIP_128_MC68020_CPU_PASS",checks,
          dict(layouts=2,capacity=128,Bob_IDs=(65,128),
               original_bank_isolation=True,source_P0f_twice=True,
               original_P0j_chip_mask=True,atomic_120_bytes=True,
               no_new_chip_allocation=True,selected_bank_unchanged=True,
               geometry_limit_flip_kernel="PENDING",
               installed_lib_untouched=True,BCD_DMA="NOT EXECUTED"),flush=True)
    return checks
if __name__=="__main__":
    check()
