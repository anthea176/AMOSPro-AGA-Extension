#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 P0f checked original P0j Chip -> real P2b Flip Chip source CPU.

Two actual MC68020 placements; original B7 cache owns source, P2b
owns private output allocated with MEMF_CHIP. No public Bob Flip/B7/Col
handoff, no true Amiga Runtime B, Compiler C or physical DMA D.
"""
from __future__ import annotations

from struct import unpack
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from m19_g5_p5li_p1e_retire_then_edit_128_emit import emit as p5li_emit
from m19_g5_015_bob_col_pair_128_emit import emit as pair_emit,ENTRY as PAIR
from m19_g5_015_bob_col_pair_chip_128_emit import (
    emit as chip_pair_emit,ENTRY as PAIR_CHIP)
from m19_g5_015_bob_flip_128_emit import (
    emit as flip_emit,SET as FLIP_SET,READ as FLIP_READ,TABLE as FLIP_TABLE)
from m19_g5_015_flip_pixels_128_emit import emit as pixels_emit
from m19_g5_015_flip_p0j_chip_128_emit import (
    emit as flip_chip_emit,ENTRY as FLIP_CHIP,POST_ALLOC)
from m19_g5_015_flip_chip_retire_128_emit import (
    emit as retire_emit,ENTRY as RETIRE_CHIP,PRE_WAIT,POST_WAIT)
from m19_g5_015_flip_source_origin_128_emit import (
    emit as origin_emit,ENTRY as ORIGIN_ENTRY,RECHECK as ORIGIN_RECHECK)
from m19_g5_015_flip_source_to_chip_128_emit import (
    emit as chain_emit,ENTRY as CHAIN_ENTRY)
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m19_p0c_checked_bank_stage_native import BankChipMachine
from test_m19_g5_015_bob_col_pair_chip_128_cpu import (
    invoke as pair,OUT as PAIR_OUT)
from test_m19_g5_015_bob_flip_128_cpu import invoke as flip_set
from test_m19_g5_015_flip_pixels_128_cpu import mirror
from test_m5_generic import AMOS,DR,AR,STACK,STOP,EXEC
from test_m19_p0j_swap_barrier_gate_a import READY

OUT=0x6F000  # private fixture output; 0x5E000 is P0c BankChip CONTEXT
GUARD=bytes([0x4c])*16
CANARY=bytes([0xa5])*36
MASK32=0xffffffff

# The original B7 regression fixture mocks AllocVec(-684)/FreeVec(-690).
# P2b deliberately uses the distinct, valid Exec AllocMem(-198)/
# FreeMem(-210) ABI. Model both WITHOUT changing native source or B7
# per-bank cache behavior; TypeOfMem still checks the same Chip blocks.
_original_chip_os_call=BankChipMachine.os_call

def _p2b_chip_allocmem_os(self,uc,address,size,user):
    if address==EXEC-198:
        assert self.d(1)==2 # P2b MEMF_CHIP
        extent=self.d(0)
        assert 0<extent<=16*1024*1024 and extent%2==0
        self.chip_allocs+=1
        if self.chip_fail:
            return self._os_return(0)
        ptr=self.next_chip
        self.next_chip+=(extent+15)&~15
        assert self.next_chip<0xf00000
        self.chip_live[ptr]=extent
        if getattr(self,"flip_corrupt_new_chip_type",False):
            # Reject the new Chip pointer only AFTER original source
            # TypeOfMem has been validated. Tests P2b FreeMem rollback.
            self.bad_type="first"
        self.uc.mem_write(ptr,bytes([0xcc])*extent)
        self.uc.mem_write(ptr+extent,bytes.fromhex("a55aabcd"))
        return self._os_return(ptr)
    if address==EXEC-210 and self.a(1) in self.chip_live:
        ptr=self.a(1)
        assert self.chip_live[ptr]==self.d(0)
        assert not self.pending_dma
        del self.chip_live[ptr]
        self.chip_frees+=1
        return self._os_return(0)
    return _original_chip_os_call(self,uc,address,size,user)

BankChipMachine.os_call=_p2b_chip_allocmem_os


def prepare(layout):
    m,_=loaded(layout)
    # Exec LVO entry stubs required for CPU hooks on the P2b path.
    m.uc.mem_write(EXEC-198,bytes.fromhex("4e75"))
    m.uc.mem_write(EXEC-210,bytes.fromhex("4e75"))
    cb=m.labels["p5i_b7_callback_entry"]
    explicit=m.labels["explicit_image_resolve_entry"]
    delta=cb-explicit
    assert 8<=delta<65535 and delta%2==0
    raw,labels,_=p5li_emit(
        m.bank_delta,m.guard_delta,
        cb-m.labels["registry_state"],
        cb-m.labels["registry_close_entry"])
    pair_code,pl,_=pair_emit(
        raw,labels,source_prefix=raw,with_dispatcher=False)
    chips,cl,cm=chip_pair_emit(
        pair_code,labels,source_prefix=raw,
        pair_entry=pl[PAIR],resolver_delta=delta,
        with_dispatcher=False)
    flipped,fl,fm=flip_emit(
        chips,labels,source_prefix=raw,with_dispatcher=False)
    pixels,px,pm=pixels_emit(
        flipped,labels,source_prefix=raw,with_dispatcher=False)
    code,vl,meta=flip_chip_emit(
        pixels,labels,source_prefix=raw,
        flip_read_entry=fm["entries"][FLIP_READ],
        chip_entry=pm["chip_entry"],with_dispatcher=False)
    assert code.startswith(pixels) and meta["capacity"]==128
    combined,rl,rm=retire_emit(
        code,labels,source_prefix=raw,with_dispatcher=False)
    assert combined.startswith(code) and rm["capacity"]==128
    native,ol,om=origin_emit(
        combined,labels,source_prefix=raw,
        flip_read_entry=fm["entries"][FLIP_READ],
        resolver_delta=delta,with_dispatcher=False)
    assert native.startswith(combined) and om["capacity"]==128
    origin_native=native
    native,bl,bm=chain_emit(
        origin_native,labels,source_prefix=raw,
        origin_entry=ol[ORIGIN_ENTRY],chip_entry=vl[FLIP_CHIP],
        with_dispatcher=False)
    assert native.startswith(origin_native) and bm["capacity"]==128
    assert bm["output_bytes"]==116 and bm["installable"] is False
    m.uc.mem_write(m.frame_base,relocate(native,m.frame_base,{},m.uc))
    m.frame_labels.update(bl)
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(native))
    m.frame_labels.update(ol)
    m.frame_labels.update(rl)
    m.frame_labels.update(cl)
    m.frame_labels.update(fl)
    m.frame_labels.update(px)
    m.frame_labels.update(vl)
    return m,meta


def stage(m,ident,descriptor,*,owner=AMOS,count=35000000):
    m.uc.mem_write(OUT-16,GUARD)
    m.uc.mem_write(OUT,CANARY)
    m.uc.mem_write(OUT+36,GUARD)
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x151000+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x42000+256*i)
    m.uc.reg_write(AR[5],owner)
    m.uc.reg_write(AR[0],descriptor)
    m.uc.reg_write(AR[1],OUT)
    m.uc.reg_write(DR[3],ident&MASK32)
    saved={r:m.uc.reg_read(r) for r in DR+AR[:7]
           if r not in (DR[2],DR[3])}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    try:
        m.uc.emu_start(m.frame_base+m.frame_labels[FLIP_CHIP],STOP,count=count)
    except Exception as exc:
        raise AssertionError(("G5 source P0j Chip mirror",ident,str(exc),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:])) from exc
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP and m.a(7)==STACK+4
    for reg,val in saved.items():
        assert m.uc.reg_read(reg)==val,("G5 P0j Flip ABI",reg)
    assert m.d(2)==0 and m.d(3) in (0,1)
    assert bytes(m.uc.mem_read(OUT-16,16))==GUARD
    assert bytes(m.uc.mem_read(OUT+36,16))==GUARD
    return m.d(3),bytes(m.uc.mem_read(OUT,36))


def release(m,ptr,size):
    # No B7 paint uses this private Chip output yet; FreeMem is safe.
    assert ptr in m.chip_live and m.chip_live[ptr]==size
    m.uc.reg_write(DR[0],size)
    m.uc.reg_write(AR[1],ptr)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    m.uc.emu_start(EXEC-210,STOP,count=100)
    assert m.a(7)==STACK+4 and ptr not in m.chip_live


def check():
    checks=0
    for layout in ("interpreted","compiled"):
        m,meta=prepare(layout)
        assert meta["original_source"].startswith("P0f/P0j")
        assert meta["no_original_chip_mutation"]
        assert m.public_compat("p5k_boot_entry")==1
        assert m.page("bind")==1  # P5lb/B8 owner+epoch required by live Flip
        for ident,bank,x,y in ((65,10,27,41),(128,11,33,43)):
            assert m.run_select(bank)==1
            assert m.public_compat("p5k_bob_set_entry",
                 ident=ident,image=1,x=x,y=y)==1
        assert pair(m,65,128)[0]==0
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert m.status()==READY and m.chip_live
        assert m.invoke_guard("swap")==1 and m.status()==0
        originals=dict(m.chip_live)
        bank_bytes={bank:bytes(m.bank_payload(bank)) for bank in (10,11)}
        checks+=8
        for ident,bank,offset in ((65,10,24),(128,11,84)):
            source=parse_payload(m.bank_payload(bank)).image(1)
            raw=source.planes+(source.mask or b"")
            for mode in (1,2,3):
                assert flip_set(m,FLIP_SET,ident,mode)==1
                assert pair(m,65,128)[0]==1
                descriptor=PAIR_OUT+offset
                original=bytes(m.uc.mem_read(descriptor,36))
                status,result=stage(m,ident,descriptor)
                assert status==1,(layout,ident,mode,m.calls[-12:])
                plane,mask,w,h,stride,depth,plane_bytes,chip,size=unpack(">9I",result)
                assert (w,h,stride,depth,plane_bytes)==(
                    source.width,source.height,source.stride,source.depth,
                    source.stride*source.height)
                assert chip==plane and chip in m.chip_live and m.chip_live[chip]==size
                assert size==len(raw)
                assert mask==(chip+len(source.planes) if source.mask else 0)
                assert bytes(m.uc.mem_read(chip,size))==mirror(
                    raw,w,h,stride,depth+int(source.mask is not None),mode)
                assert bytes(m.uc.mem_read(descriptor,36))==original
                release(m,chip,size)
                assert m.chip_live==originals
                assert all(bytes(m.bank_payload(b))==rawb for b,rawb in bank_bytes.items())
                checks+=10
            assert flip_set(m,FLIP_SET,ident,0)==1
            assert stage(m,ident,PAIR_OUT+offset)==(0,CANARY)
            assert m.chip_live==originals
            checks+=3
        assert flip_set(m,FLIP_SET,65,3)==1
        assert pair(m,65,128)[0]==1
        mask_address=PAIR_OUT+24+4
        oldmask=m.get(mask_address)
        m.put(mask_address,oldmask+2 if oldmask else m.get(PAIR_OUT+24)+2)
        assert stage(m,65,PAIR_OUT+24)==(0,CANARY)
        assert m.chip_live==originals
        m.put(mask_address,oldmask)
        checks+=3

        # No successful allocation may escape when the OS rejects
        # AllocMem(MEMF_CHIP). This is the real P2b refusal path.
        before_allocs=m.chip_allocs
        m.chip_fail=True
        try:
            assert stage(m,65,PAIR_OUT+24)==(0,CANARY)
        finally:
            m.chip_fail=False
        assert m.chip_allocs==before_allocs+1
        assert m.chip_live==originals
        checks+=3

        # Source endpoints validated first. Fail TypeOfMem on the NEW
        # P2b allocation, which must be FreeMem'd before any publication.
        frees=m.chip_frees
        m.flip_corrupt_new_chip_type=True
        try:
            assert stage(m,65,PAIR_OUT+24)==(0,CANARY)
        finally:
            m.flip_corrupt_new_chip_type=False
            m.bad_type=None
        assert m.chip_frees==frees+1 and m.chip_live==originals
        checks+=3

        # The source-owned Flip mode may change after the new Chip
        # allocation but before the P0j descriptor is published.
        # Inject precisely at the native post-AllocMem recheck entry.
        table=m.frame_base+m.frame_labels[FLIP_TABLE]+64*4
        assert m.get(table)==3
        post=m.frame_base+m.frame_labels[POST_ALLOC]
        switched=[]
        def race(uc,address,size,user):
            switched.append(address)
            m.put(table,2)
        hook=m.uc.hook_add(UC_HOOK_CODE,race,begin=post,end=post)
        frees=m.chip_frees
        try:
            assert stage(m,65,PAIR_OUT+24)==(0,CANARY)
        finally:
            m.uc.hook_del(hook)
            m.put(table,3)
        assert switched==[post] and m.chip_frees==frees+1
        assert m.chip_live==originals
        assert all(bytes(m.bank_payload(b))==rawb
                   for b,rawb in bank_bytes.items())
        checks+=5

    print("G5_015_FLIP_P0F_P0J_REAL_CHIP_P2B_SOURCE_MIRROR_MC68020_CPU_PASS",checks,
          dict(layouts=2,capacity=128,modes=(1,2,3),
               original_P0f_P0j_chip=True,mask_and_color_exact=True,
               original_chip_untouched=True,allocation_retired_by_caller=True,
               failures="AllocMem; TypeOfMem new block; post-AllocMem Flip ABA",
               no_leaks_or_descriptor_mutation=True,
               private_stage_only=True,B7_Col_dispatch="PENDING",
               Gates_B_C_D_DMA="NOT EXECUTED"),flush=True)
    return checks


if __name__=="__main__":
    check()
