#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5i REAL original B7 Chip/Safe Blitter with P5h 128-Bob frame data.

Runs exact source-emitted P5i (P5d-a/b, P5h, new frame dispatcher) in a
separate memory placement and original source-pinned B7 P0c/P0d/B5
painter callback. CPU MC68020; Exec/AMOS/graphics and hardware Blitter
are modeled, with pixel-exact planar oracle and no implicit Swap.
NOT public AP20, B8 two physical pages, WinUAE Runtime B, actual
AMOS Compiler C, or real physical AGA D.
"""
from __future__ import annotations

from struct import pack
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_020
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

from amos_link_test_support import relocate
from build_m19_p0c_screen_close_in_memory import build as build_p0c
from m19_g5_frame_paint_128_emit import emit as emit_p5i
from m19_g5_agbo_full_128_emit import emit as emit_p5h
from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
from m19_b7m2_close_reset_emit import emit_close_reset
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_p0j_swap_barrier_gate_a import BarrierMachine,DB,SAFE,DISP
from test_m19_p0d_safe_bank_blit_native import oracle,SIZE
from test_m5_generic import DR,AR,AMOS,EXEC,STACK,STOP
from test_m19_g5_frame_preflight_128_cpu import (
    CANARY,ISLAND,ISLAND_BYTES,GUARD,OUTPUT,
)

FRAME_B=0x340000
FRAME_C=0x440000

class Paint128Machine(BarrierMachine):
    def __init__(self,source,layout):
        super().__init__(source,layout)
        b7,labels,report=emit_b7()
        self.native=b7
        self.labels=labels
        self.b7_report=report
        self.uc.mem_write(self.entry,relocate(b7,self.entry,{},self.uc))
        p5i,flabels,freport=emit_p5i()
        self.frame_base=FRAME_B if layout=="interpreted" else FRAME_C
        self.frame_labels=flabels
        self.frame_report=freport
        self.uc.mem_write(self.frame_base,
                          relocate(p5i,self.frame_base,{},self.uc))
        # Exact source B7 private callback carries the P5I! magic.
        self.bridge_ptr=self.entry+labels["p5i_b7_callback_entry"]
        assert self.get(self.bridge_ptr-4)==0x50354921
        self.uc.mem_write(EXEC-198,b"\x4e\x75")
        self.uc.mem_write(EXEC-210,b"\x4e\x75")
        self.uc.mem_write(ISLAND-24,GUARD)
        self.uc.mem_write(ISLAND+ISLAND_BYTES,GUARD)
        self.island_live=False
        self.island_allocs=0
        self.island_frees=0
        self.refuse_type_at=None
        self.guard_visits=[]
        self.b7_paints=0
        self.callback_hook=self.uc.hook_add(UC_HOOK_CODE,self._bridge_hook,
            begin=self.bridge_ptr,end=self.bridge_ptr)

    def _bridge_hook(self,uc,address,size,user):
        mode=self.d(5)
        self.guard_visits.append(mode)
        if mode==1:
            self.b7_paints+=1

    def os_call(self,uc,address,size,user):
        if address==EXEC-198 and self.d(0)==ISLAND_BYTES and self.d(1)==0x10001:
            assert not self.island_live
            self.island_live=True
            self.island_allocs+=1
            self.uc.mem_write(ISLAND,bytes(ISLAND_BYTES))
            return self._os_return(ISLAND)
        if address==EXEC-210 and self.a(1)==ISLAND and self.d(0)==ISLAND_BYTES:
            assert self.island_live
            self.island_live=False
            self.island_frees+=1
            return self._os_return(0)
        if address==EXEC-534 and self.a(1)==self.refuse_type_at:
            return self._os_return(0)
        return super().os_call(uc,address,size,user)

    def private(self,kind,*,ident=1,bank=10,image=1,x=5,y=7,
                owner=AMOS,count=12000000):
        assert kind in ("object_open_entry","object_close_entry",
                        "object_reset_entry","object_put_entry",
                        "identity_bind_entry","identity_clear_entry",
                        "identity_check_entry")
        for i,reg in enumerate(DR):
            self.uc.reg_write(reg,0x126700+i)
        for i,reg in enumerate(AR[:7]):
            self.uc.reg_write(reg,0x43000+i*256)
        self.uc.reg_write(AR[5],owner)
        self.uc.reg_write(AR[1],OUTPUT)
        for reg,value in ((DR[0],ident&0xffffffff),
                          (DR[1],bank),(DR[4],image&0xffffffff),
                          (DR[5],x&0xffffffff),(DR[6],y&0xffffffff)):
            self.uc.reg_write(reg,value)
        prev={reg:self.uc.reg_read(reg) for reg in DR+AR[:7]}
        self.uc.reg_write(UC_M68K_REG_SR,0x2000)
        self.uc.reg_write(AR[7],STACK)
        self.put(STACK,STOP)
        try:
            self.uc.emu_start(self.frame_base+self.frame_labels[kind],
                STOP,count=count)
        except Exception as error:
            raise AssertionError(("P5i private MC68020 fault",kind,str(error),
                hex(self.uc.reg_read(UC_M68K_REG_PC)),self.calls[-12:])) from error
        assert self.uc.reg_read(UC_M68K_REG_PC)==STOP
        assert self.a(7)==STACK+4
        for reg,value in prev.items():
            if reg not in (DR[2],DR[3]):
                assert self.uc.reg_read(reg)==value,("AMOS ABI",kind,reg)
        assert self.d(2)==0 and self.d(3) in (0,1)
        return self.d(3)

    def draw128(self,*,owner=AMOS,callback=None,count=40000000):
        callback=self.bridge_ptr if callback is None else callback
        for i,reg in enumerate(DR):
            self.uc.reg_write(reg,0x135700+i)
        for i,reg in enumerate(AR[:7]):
            self.uc.reg_write(reg,0x44000+i*256)
        self.uc.reg_write(AR[5],owner)
        self.uc.reg_write(AR[0],callback)
        prev={reg:self.uc.reg_read(reg) for reg in DR+AR[:7]}
        self.uc.reg_write(UC_M68K_REG_SR,0x2000)
        self.uc.reg_write(AR[7],STACK)
        self.put(STACK,STOP)
        visits_before=len(self.guard_visits)
        try:
            self.uc.emu_start(
                self.frame_base+self.frame_labels["frame_paint_128_entry"],
                STOP,count=count)
        except Exception as error:
            raise AssertionError(("P5i 128 Safe paint MC68020 fault",
                hex(self.uc.reg_read(UC_M68K_REG_PC)),str(error),
                self.calls[-12:],self.guard_visits[-10:],
                self.paint_blits[-10:])) from error
        assert self.uc.reg_read(UC_M68K_REG_PC)==STOP
        assert self.a(7)==STACK+4
        for reg,value in prev.items():
            if reg not in (DR[2],DR[3]):
                assert self.uc.reg_read(reg)==value,("P5i frame ABI",reg)
        assert self.d(2)==0 and self.d(3) in (0,1)
        return self.d(3),self.guard_visits[visits_before:]

    def records(self):
        return bytes(self.uc.mem_read(ISLAND,ISLAND_BYTES))
    def stamps(self):
        return bytes(self.uc.mem_read(
            self.frame_base+self.frame_labels["identity_stamp_table"],128*16))


def prepare(layout,items):
    source,_=build_p0c()
    m=Paint128Machine(source,layout)
    assert m.run_select(10)==1
    assert m.run_get(1,4,5,20,8)==1
    assert m.mask(True,1,0)==1
    assert m.run_select(11)==1
    assert m.run_get(1,7,8,16,15)==1
    m.activate_aga_state()
    m.configure_real_state()
    m.put(DB+12,SAFE)
    m.put(DB+16,DISP)
    m.put(DB+20,0)
    m.safe=True
    assert m.private("object_open_entry")==1
    for ident,bank,x,y in items:
        assert m.private("identity_bind_entry",
                         ident=ident,bank=bank,image=1,x=x,y=y)==1, (
                         ident,bank,x,y,m.calls[-8:])
    assert m.run_select(11)==1
    return m

def main():
    old_b7,_=emit_close_reset()
    b7,b7_labels,b7_meta=emit_b7()
    assert b7.startswith(old_b7)
    assert b7_labels["p5i_b7_callback_entry"]==len(old_b7)+4
    old_p5h,_labels,_meta=emit_p5h()
    native,labels,meta=emit_p5i()
    assert native.startswith(old_p5h)
    for code,base in ((b7[len(old_b7):],0x10000),
                      (native[len(old_p5h):],0x20000)):
        dis=list(Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_020)
                .disasm(code,base))
        assert dis and sum(item.size for item in dis)==len(code)
        assert all(not insn.mnemonic.startswith("dc.") for insn in dis)
    checks=0
    for layout in ("interpreted","compiled"):
        items=((1,10,5,7),(64,11,9,11),(65,10,17,13),
               (127,11,26,19),(128,10,-3,29))
        m=prepare(layout,items)
        selected=m.selected_triple()
        front=tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)
        start=m.read_back()
        expected=start
        for ident,bank,x,y in items:
            image=parse_payload(m.bank_payload(bank)).image(1)
            expected=oracle(expected,image,x,y)
        assert m.status()==0 and m.b7_paints==0
        result,visits=m.draw128()
        assert result==1,(layout,visits,m.calls[-10:],m.paint_blits[-8:])
        assert visits==[0,1,1,1,1,1,2],visits
        assert m.read_back()==expected,"B7 pixel-exact 128 source identity/clip"
        assert m.status()==2 and m.b7_paints==len(items)
        assert m.selected_triple()==selected
        assert tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)==front
        assert m.swap_count==0 and m.native_swap_visits==0
        assert sum(event[0] in ("BltMask","BltOpaque")
                   for event in m.paint_blits)==len(items)
        assert len(m.chip_live)==2 and m.chip_allocs==2
        checks+=10

        # Exact same B7 guarded Swap may present only fully checked READY.
        assert m.invoke_guard("swap")==1
        assert m.swap_count==1 and m.status()==0
        checks+=2

        # Failure in unused image padding MUST abort before callback/Chip.
        m=prepare(layout,items)
        node=m.find(10)
        before=m.read_back()
        mutated=node+24+32+12
        offset=m.get(mutated)
        width=17;height=4;stride=4
        last_word=node+24+offset+stride-2
        original=bytes(m.uc.mem_read(last_word,2))
        m.uc.mem_write(last_word,
            pack(">H",int.from_bytes(original,"big")|1))
        assert m.draw128()[0]==0
        assert not m.guard_visits and m.b7_paints==0
        assert m.status()==0 and not m.chip_live
        assert m.read_back()==before and m.swap_count==0
        m.uc.mem_write(last_word,original)
        assert m.draw128()[0]==1
        checks+=6

        # 128th object missing image: refuse every stage before any pixel.
        m=prepare(layout,items)
        assert m.private("object_put_entry",
                         ident=128,bank=10,image=4096,x=-3,y=29)==1
        before=m.read_back()
        before_blits=list(m.paint_blits) # capture/mask setup already WaitBlits
        assert m.draw128()[0]==0
        assert not m.guard_visits and m.paint_blits==before_blits, (layout,
            "unexpected B7 callbacks/new blits on missing image",
            m.guard_visits,m.paint_blits[-15:],m.b7_paints,m.status())
        assert m.read_back()==before and m.status()==0
        checks+=4

        # Incorrect bridge pointer or owner must fail prior to B7 callback.
        m=prepare(layout,items)
        result,visits=m.draw128(callback=m.bridge_ptr+2)
        assert result==0 and not visits
        assert m.status()==0
        assert m.draw128(owner=AMOS+0x1000)[0]==0
        assert m.b7_paints==0
        checks+=5

        # Mid-frame P0d SafePort failure: keep partial BACK hidden,
        # B5 DIRTY blocks Swap. No implicit presentation.
        m=prepare(layout,items)
        first=parse_payload(m.bank_payload(10)).image(1)
        expected_one=oracle(m.read_back(),first,5,7)
        first_before=m.read_back()
        front=tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)
        calls=[]
        def break_second(uc,address,size,user):
            calls.append(address)
            if len(calls)==2:
                m.safe=False
                m.put(DB+20,3)
        dest=m.entry+m.labels["explicit_safe_blit_entry"]
        hook=m.uc.hook_add(UC_HOOK_CODE,break_second,
                           begin=dest,end=dest)
        try:
            result,visits=m.draw128()
        finally:
            m.uc.hook_del(hook)
        assert result==0,(layout,result,visits,m.paint_blits[-10:])
        assert m.read_back()==expected_one
        assert m.status()==1 and visits==[0,1,1]
        assert m.invoke_guard("swap")==0
        assert m.swap_count==0 and m.native_swap_visits==0
        assert tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)==front
        checks+=6

        # Capacity regression: 128 simultaneously ACTIVE Bobs, including
        # 65..128, MUST actually reach original B7 Safe Blitter. This is
        # stronger than checking only the high object IDs with five active.
        items128=tuple(
            (ident,10 if ident%2 else 11,
             (ident*7)%82-8,(ident*11)%58-6)
            for ident in range(1,129))
        m=prepare(layout,items128)
        selected=m.selected_triple()
        front=tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)
        expected=m.read_back()
        bank_images={
            bank:parse_payload(m.bank_payload(bank)).image(1)
            for bank in (10,11)}
        for ident,bank,x,y in items128:
            expected=oracle(expected,bank_images[bank],x,y)
        result,visits=m.draw128(count=90000000)
        assert result==1,(layout,"128 active",result,visits[-8:],
                         m.paint_blits[-12:])
        assert len(visits)==130 and visits[0]==0 and visits[-1]==2
        assert visits.count(1)==128
        assert m.b7_paints==128
        assert m.read_back()==expected,"128 simultaneous Bobs pixel-exact"
        assert m.status()==2 and m.selected_triple()==selected
        assert tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)==front
        assert m.chip_allocs==2 and len(m.chip_live)==2
        # All 128 object callbacks run; fully offscreen objects are
        # correctly clipped BEFORE the original Blitter, so count only
        # intersections with the actual 65x45 model screen.
        expected_blits=sum(
            x<65 and x+bank_images[bank].width>0
            and y<45 and y+bank_images[bank].height>0
            for ident,bank,x,y in items128)
        observed_blits=sum(event[0] in ("BltMask","BltOpaque")
                           for event in m.paint_blits)
        assert observed_blits==expected_blits,(layout,observed_blits,
                                              expected_blits)
        assert m.swap_count==0 and m.native_swap_visits==0
        checks+=10

        # Private P5d allocation should release exactly once.
        m=prepare(layout,items)
        assert m.private("object_close_entry")==1
        assert not m.island_live and m.island_frees==1
        assert m.draw128()[0]==0
        checks+=3

    assert checks>=65
    print("G5_P5I_128_REAL_B7_SAFE_PIXEL_CPU_PASS",checks,dict(
        p5i_native_bytes=len(native),p5i_sha256=meta["native_sha256"],
        b7_native_bytes=len(b7),b7_sha256=b7_meta["native_sha256"],
        two_layouts=True,slots=128,source_ids=[1,64,65,127,128],
        original_b7_p0c_p0d_chip_blit="EXECUTED UNDER MODEL OS",
        colour_oracle="PIXEL EXACT AND CLIP",guard="B5 DIRTY READY SAFE",
        public="AP20/B8/128-Close-End NOT LINKED",
        system="NO ACTUAL AMOS RUNTIME/COMPILER/PHYSICAL"),flush=True)

if __name__=="__main__":
    main()
