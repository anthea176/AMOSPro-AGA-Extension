#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2f exact AP20 64-Bob ABA/PIXELS MC68020 Gate A (ISOLATED R88 fixture).

Uses the REAL P2d native bytes extracted from the P2e AP20 image on alpha25,
not a new emitter or historical CPU code. Two independent 68020 placements.
AMOS Main/Exec/Gfx/Blitter/notifications are MOCKED; B/C/D NOT RUN.
All 64 persistent Bob slots, masked/unmasked two AGBO source banks, epoch ABA,
preflight no-DMA refusal, full Close/End and resource liveness are exercised.
No changes to dist/, last good, current ASC/ABK or source emitters.
"""
from __future__ import annotations

import argparse,json
from hashlib import sha256
from pathlib import Path

from amos_link_test_support import relocate
from build_m19_p0c_screen_close_in_memory import build as build_p0c
from m19_g5_aba_p2d_full_layout_probe import source_native_probe
from m19_p0a_multi_bob_abk import parse_payload
from m19_g5_agbo_registry_full_source import ROOT,ALPHA25_SHA
from test_m19_g5_aba_p2d_single_pass_cpu import EpochB7
from test_m19_g5_agbo_aba_lifecycle_cpu import BOBS_NAME
from test_m19_p0a_r88_bank_gate_a import HEAD
from test_m19_p0d_safe_bank_blit_native import oracle,SIZE
from test_m19_p0j_pending_close_end_gate_a import DB,SAFE,DISP
from test_m19_p0j_swap_barrier_gate_a import READY,DIRTY
from test_m5_generic import AMOS, EXEC, GFX, INTUI, AR, DR, STACK, STOP
from test_m19_g5_aba_p2e_ap20_candidate_cpu import (
    NATIVE_FILE,RECEIPT_FILE,EXPECTED_IMAGE_SHA,EXPECTED_NATIVE_LEN,
    G6_CORE_FILE,G6_SPRITE_FILE,G6_RGB24_FILE,
)

TOTAL=64
HALF=32
PIXELS=320
IMAGE=1


def fixture(out:Path):
    receipt=json.loads((out/RECEIPT_FILE).read_text('ascii'))
    native=(out/NATIVE_FILE).read_bytes()
    source,labels,service,oldlen=source_native_probe()
    if not (receipt['candidate_sha256']==EXPECTED_IMAGE_SHA and
            receipt['source_labels']==labels and
            receipt['source_sha256']==sha256(source).hexdigest() and
            receipt['native_len']==len(native)==EXPECTED_NATIVE_LEN and
            receipt['native_sha256']==sha256(native).hexdigest()):
        raise ValueError('STOP: exact P2e candidate/native/source fixture differs')
    return native,labels


def machine(native,labels,layout,*,variant_support=False,g6_copper_support=False):
    src,_=build_p0c()
    class Exact64(EpochB7):
        def os_call(self,uc,address,size,user):
            # The P2a GETP arguments live on an AMOS-like mapped stack.
            if address==EXEC-534 and STACK-32768<=self.a(1)<=STACK:
                return self._os_return(1)
            if variant_support:
                if address==EXEC-198 and self.d(1)==0x10001:
                    # B8 snapshots use AllocMem PUBLIC|CLEAR, never DMA.
                    size=self.d(0)
                    assert 0<size<=0x1000000
                    ptr=self.next_scratch
                    self.next_scratch+=(size+15)&~15
                    assert self.next_scratch<0xb00000
                    self.uc.mem_write(ptr,bytes(size))
                    self.scratch_live[ptr]=size
                    self.scratch_allocs+=1
                    return self._os_return(ptr)
                if address==EXEC-198 and self.d(1)==2:
                    if self.fail_variant:
                        return self._os_return(0)
                    ptr=self.next_variant
                    length=self.d(0)
                    self.next_variant+=(length+15)&-16
                    self.variants[ptr]=length
                    self.variant_allocations+=1
                    return self._os_return(ptr)
                if address==EXEC-210 and self.a(1) in self.scratch_live:
                    assert self.scratch_live.pop(self.a(1))==self.d(0)
                    self.scratch_frees+=1
                    if g6_copper_support and self.a(1)==self.g6_list:
                        self.g6_list=0
                        self.g6_os_calls.append('free_ucl')
                    return self._os_return(0)
                if address==EXEC-210 and self.a(1) in self.variants:
                    assert self.variants.pop(self.a(1))==self.d(0)
                    return self._os_return(0)
                if address==EXEC-534 and any(
                        p<=self.a(1)<p+n for p,n in self.variants.items()):
                    return self._os_return(2)
                if address in (GFX-606,GFX-636):
                    self.chip_live.update(self.variants)
                    try:
                        return super().os_call(uc,address,size,user)
                    finally:
                        for p in self.variants:
                            self.chip_live.pop(p,None)
            if g6_copper_support:
                if address==EXEC-534 and GFX<=self.a(1)<GFX+0x200:
                    # TypeOfMem must recognize graphics.library data,
                    # including its private palette/Views fields.
                    return self._os_return(1)
                if address==EXEC-534 and (self.g6_lof<=self.a(1)<
                                          self.g6_lof+0x10000):
                    return self._os_return(3)  # Mock CHIP LOF address span.
                if address==EXEC-198 and self.d(1)==0:
                    # G6 On's CPU-only CopIns/Merged mirror (no DMA).
                    amount=self.d(0)
                    assert 0<amount<=32768
                    ptr=self.next_scratch
                    self.next_scratch+=(amount+15)&~15
                    assert self.next_scratch<0xb00000
                    self.scratch_live[ptr]=amount
                    self.scratch_allocs+=1
                    self.uc.mem_write(ptr,bytes(amount))
                    self.g6_os_calls.append(('mirror_alloc',amount))
                    return self._os_return(ptr)
                if address==INTUI-378:
                    assert self.a(0)==self.screen
                    self.g6_os_calls.append('make_screen')
                    return self._os_return(0)
                if address==INTUI-390:
                    self.g6_os_calls.append('rethink_display')
                    if self.get(self.screen+64):
                        self.model_g6_merge()
                    else:
                        self.model_g6_detach()
                    return self._os_return(0)
                if address==GFX-270:
                    self.g6_os_calls.append('wait_tof')
                    return self._os_return(0)
                if address==GFX-546:
                    assert self.a(0)==self.g6_cop
                    assert not self.get(self.screen+64)
                    self.g6_os_calls.append('release_coplist')
                    return self._os_return(0)
                if address==GFX-594:
                    assert self.g6_list==0 and self.d(0)==1024
                    ptr=self.a(0)
                    assert self.scratch_live.get(ptr)==12
                    self.g6_list=ptr
                    self.put(ptr+4,self.g6_cop)
                    self.put(ptr+8,self.g6_cop)
                    self.put(self.g6_cop+12,self.g6_data)
                    self.put(self.g6_cop+16,self.g6_data)
                    self.uc.mem_write(self.g6_cop+28,bytes.fromhex('00000400'))
                    self.uc.mem_write(self.g6_data-4,
                                      b'HEAD'+bytes(6144)+b'TAIL')
                    self.g6_os_calls.append('init')
                    return self._os_return(self.g6_cop)
                if address in (GFX-378,GFX-372,GFX-366):
                    assert self.g6_list and self.a(1)==self.g6_list
                    from struct import pack
                    n=int.from_bytes(self.uc.mem_read(self.g6_cop+28,2),'big')
                    dest=self.get(self.g6_cop+16)
                    assert 0<=n<1024 and dest==self.g6_data+6*n
                    if address==GFX-366:
                        self.uc.mem_write(self.g6_cop+28,pack('>H',n+1))
                        self.put(self.g6_cop+16,dest+6)
                        self.g6_os_calls.append('bump')
                    elif address==GFX-378:
                        self.uc.mem_write(dest,pack('>HHH',1,
                                                  self.d(0)&0xffff,
                                                  self.d(1)&0xffff))
                        self.g6_os_calls.append('wait')
                    else:
                        assert ((self.d(0)==0xdff106 or
                                 0xdff180<=self.d(0)<=0xdff1be) and
                                 self.d(0)%2==0 and self.d(1)<=4095)
                        self.uc.mem_write(dest,pack('>HHH',0,
                                                  self.d(0)-0xdff000,
                                                  self.d(1)))
                        self.g6_os_calls.append('move')
                    return self._os_return(0)
            return super().os_call(uc,address,size,user)

        def __init__(self,source,placement):
            self.variants={}
            self.next_variant=0x230000
            self.variant_allocations=0
            self.fail_variant=False
            super().__init__(source,placement)
            self.g6_list=0
            self.g6_cop=0xb80000
            self.g6_data=0xb90000
            self.g6_os_calls=[]
            self.g6_view=0xc10000
            self.g6_cpr=0xc20000
            self.g6_lof=0xc30000
            self.g6_base_view=None
            self.g6_merge_active=False
            if variant_support:
                for offset in (198,210):
                    self.uc.mem_write(EXEC-offset,bytes.fromhex('4e75'))
            if g6_copper_support:
                for base,offsets in ((GFX,(594,378,372,366,270,546)),
                                     (INTUI,(378,390))):
                    for offset in offsets:
                        self.uc.mem_write(base-offset,bytes.fromhex('4e75'))
            self.native=native
            self.labels=dict(labels)
            self.uc.mem_write(self.entry,relocate(native,self.entry,{},self.uc))
            self.labels['routed_paint_all_entry']=self.labels['b7_multiframe_draw_entry']

        def init_g6_display(self):
            from struct import pack
            # R88 has no Intuition View. Give it explicit, disjoint
            # modeled structures; no native G5/G6 code is rewritten.
            vp=self.screen+44
            self.put(self.g6_view,vp)
            self.put(self.g6_view+4,self.g6_cpr)
            self.put(self.g6_view+8,0)
            self.put(GFX+34,self.g6_view)
            self.put(GFX+50,self.g6_lof)
            self.put(GFX+54,self.g6_lof)
            self.put(GFX+158,0)
            self.uc.mem_write(self.screen+44+24,pack('>HH',65,512))
            self.uc.mem_write(self.g6_lof,pack('>6I',
               0x2201fffe,0x010c0011,0x008e2c81,0x01060c40,
               0x01fc0003,0xfffffffe))
            self.put(self.g6_cpr+4,self.g6_lof)
            self.uc.mem_write(self.g6_cpr+8,pack('>H',6))
            self.g6_base_view=(self.get(self.g6_view+4),
                               self.get(GFX+50),self.get(GFX+54))
            assert self.get(vp+20)==0

        def model_g6_merge(self):
            from struct import pack,unpack_from
            n=int.from_bytes(self.uc.mem_read(self.g6_cop+28,2),'big')
            assert 2<=n<=1023 and self.g6_list
            assert self.get(self.g6_cop+16)==self.g6_data+6*n
            assert not self.g6_merge_active
            words=[0x2201fffe]
            for bank in range(8):
                for low in (0,512):
                    words.append(0x01060000 | bank<<13 | low | 0xc40)
                    words.extend(reg<<16 for reg in range(384,448,2))
            words.extend([0x010c0011,0x008e2c81,0x01000210,
                          0x0104000c,0x01060c40])
            words.extend(reg<<16 for reg in
                         [144,146,148,258,264,266,*range(224,256,2),484])
            words.append(0x01fc0003 | (self.get(GFX+446)&0xffff))
            assert len(words)==558
            wrapped=False
            for i in range(n-1):
                op,v,h=unpack_from('>3H',
                         self.uc.mem_read(self.g6_data+i*6,6))
                if op==1:
                    physical=v+44
                    if physical>255 and not wrapped:
                        words.append(0xffdffffe)
                        wrapped=True
                    words.append((physical&255)<<24 | 0x1fffe)
                else:
                    assert op==0 and (v==0x106 or 0x180<=v<=0x1be) and h<=0xfff
                    words.append(v<<16|h)
            words.append(0xfffffffe)
            assert len(words)<8192
            self.uc.mem_write(self.g6_lof,pack('>%dI'%len(words),*words))
            self.put(self.g6_cpr+4,self.g6_lof)
            self.uc.mem_write(self.g6_cpr+8,pack('>H',len(words)))
            self.put(self.g6_view+4,self.g6_cpr)
            self.put(GFX+50,self.g6_lof)
            self.g6_merge_active=True
            self.g6_os_calls.append(('merge',len(words)))

        def model_g6_detach(self):
            if self.g6_merge_active:
                self.g6_merge_active=False
                self.put(self.g6_view+4,self.g6_base_view[0])
                self.put(GFX+50,self.g6_base_view[1])
                self.put(GFX+54,self.g6_base_view[2])
                self.g6_os_calls.append('detach')

    m=Exact64(src,layout)
    assert m.run_select(10)==1 and m.run_get(1,4,5,20,8)==1
    assert m.mask(True,1,0)==1
    assert m.run_select(11)==1 and m.run_get(1,7,8,16,15)==1
    m.activate_aga_state()
    m.configure_real_state()
    m.put(DB+12,SAFE)
    m.put(DB+16,DISP)
    m.put(DB+20,0)
    m.safe=True
    # Keep 64 source-captures split by bank, as in the verified P0j harness.
    for ident in range(1,TOTAL+1):
        bank=10 if ident<=HALF else 11
        if ident in (1,HALF+1):
            assert m.run_select(bank)==1
        assert m.public('bob',ident=ident,image=IMAGE,
                        x=(ident*7)%65,y=(ident*11)%45)==1
    assert m.run_select(11)==1
    return m


def images(m):
    return {bank:parse_payload(m.bank_payload(bank)).image(IMAGE)
            for bank in (10,11)}


def picture(base,bank_images):
    expected=base
    for ident in range(1,TOTAL+1):
        image=bank_images[10 if ident<=HALF else 11]
        expected=oracle(expected,image,(ident*7)%65,(ident*11)%45)
    return expected


def paint_events(m):
    return [event[0] for event in m.paint_blits
            if event[0] in ('BltOpaque','BltMask')]


def reincarnate_head_of_two(m):
    """Forced ABA in the second bank, preserving the FIRST bank's list node.

    The historical 1-bank fixture relinks its resurrected node with next=0,
    which correctly tests a SOLE bank but would silently unlink bank 10
    here. This source-only MC68020 mock retains the original Cur_Banks
    sibling and proves that both banks are still lookup-able afterwards.
    No OS allocator behavior is presumed.
    """
    bank=11
    node=m.find(bank)
    sibling=m.find(10)
    assert node!=0 and sibling!=0 and m.get(HEAD)==node
    assert m.get(node)==sibling
    old=m.bank_payload(bank)
    size=m.get(node+4)
    generation=m.get(node+24+24)
    assert size==16+len(old)
    data_at=m.get(node+24+16)
    assert 32<=data_at<len(old)
    mutated=bytearray(old)
    mutated[data_at]^=0x80
    fresh=bytes(mutated)
    assert fresh!=old
    assert parse_payload(fresh).generation==generation
    assert parse_payload(fresh).images!=parse_payload(old).images
    # Modeled Erase: only the head bank is unlinked; bank 10 survives.
    m.put(HEAD,sibling)
    assert m.find(bank)==0 and m.find(10)==sibling
    assert node in m.alive
    m.alive.remove(node)
    # Modeled Reserve/Load: same address, length, generation, NEXT pointer.
    m.uc.mem_write(node,bytes(24+len(old)))
    m.put(node,sibling)
    m.put(node+4,size)
    m.put(node+8,bank)
    m.uc.mem_write(node+12,b"\x00\x01\x00\x00")
    m.uc.mem_write(node+16,BOBS_NAME)
    m.uc.mem_write(node+24,fresh)
    m.alive.add(node)
    m.put(HEAD,node)
    assert m.find(bank)==node and m.find(10)==sibling
    assert m.get(node+24+24)==generation
    assert m.get(node+4)==size and m.get(HEAD)==node
    assert parse_payload(m.bank_payload(bank)).images!=parse_payload(old).images
    return node,old


def test_64_pixels_and_aba(native,labels,layout):
    m=machine(native,labels,layout)
    selected=m.selected_triple()
    original_head=m.find(11)
    assert original_head==m.get(HEAD)
    before=m.read_back()
    front=tuple(bytes(m.uc.mem_read(ptr,SIZE)) for ptr in m.screen_planes)
    original=images(m)
    expected=picture(before,original)
    assert m.frame()==1, (layout,'first 64 Bob frame',m.status())
    assert m.read_back()==expected
    assert paint_events(m).count('BltMask')==HALF
    assert paint_events(m).count('BltOpaque')==HALF
    assert m.selected_triple()==selected and m.status()==READY
    assert tuple(bytes(m.uc.mem_read(ptr,SIZE)) for ptr in m.screen_planes)==front
    assert m.event()!=0 and len(m.chip_live)==2 and len(m.metadata)==2
    assert m.chip_allocs==2
    checks=10
    allocations=m.chip_allocs
    # B7 second frame after an acknowledged Swap keeps BOTH live caches.
    assert m.invoke_guard('swap')==1
    m.put(DB+20,0)
    expected2=picture(m.read_back(),original)
    assert m.frame()==1
    assert m.read_back()==expected2 and m.chip_allocs==allocations
    assert len(m.chip_live)==2 and m.status()==READY
    checks+=5

    assert m.invoke_guard('swap')==1
    m.put(DB+20,0)
    old_payload=m.bank_payload(11)
    node,unused=reincarnate_head_of_two(m)
    assert unused==old_payload and m.find(11)==node
    assert m.selected_triple()==selected
    m.notify()
    mutated=images(m)
    assert mutated[11]!=original[11] and mutated[10]==original[10]
    # Every active source bank will be restaged once, not 64 times.
    before_aba=m.read_back()
    exact=picture(before_aba,mutated)
    paints=len(paint_events(m))
    assert m.frame()==1,(layout,'ABA redraw frame',m.status(),m.root())
    assert m.read_back()==exact and len(paint_events(m))-paints==TOTAL
    assert len(m.chip_live)==2 and m.chip_allocs<=allocations+2
    assert m.status()==READY and m.event()!=0
    assert m.selected_triple()==selected and m.find(11)==node
    checks+=10
    assert m.invoke_guard('swap')==1
    m.put(DB+20,0)
    assert m.invoke_guard('close')==1
    assert not m.chip_live and not m.metadata
    assert m.event()==0
    checks+=4
    print('G5_P2F_64_BOBS_ABA_PIXEL_EXACT_PASS',layout,{
        'checks':checks,'slots':64,'mask_bobs':32,'opaque_bobs':32,
        'staged_banks':2,'cache_allocs_total':m.chip_allocs,
        'pixel_exact_after_same_address_aba':True,'Close_released':True},flush=True)
    return checks


def test_preflight_guards(native,labels,layout):
    m=machine(native,labels,layout)
    selected=m.selected_triple()
    begin=m.read_back()
    fronts=tuple(bytes(m.uc.mem_read(ptr,SIZE)) for ptr in m.screen_planes)
    assert m.public('bob',ident=64,image=4096,x=5,y=5)==1
    assert m.frame()==0
    assert m.status()==DIRTY and m.event()==0
    assert not paint_events(m) and not m.chip_live and not m.metadata
    assert m.read_back()==begin and m.selected_triple()==selected
    assert tuple(bytes(m.uc.mem_read(ptr,SIZE)) for ptr in m.screen_planes)==fronts
    assert m.invoke_guard('swap')==0  # Dirty never permits partial exposure.
    checks=7
    m=machine(native,labels,layout)
    masked_entry=m.find(10)+24+32
    mask_len=m.get(masked_entry+24)
    assert mask_len>1
    m.put(masked_entry+24,mask_len-1)
    begin=m.read_back()
    assert m.frame()==0
    assert m.status()==DIRTY and m.event()==0
    assert not paint_events(m) and not m.chip_live and not m.metadata
    assert m.read_back()==begin
    m.put(masked_entry+24,mask_len)
    # B5/B7 writes DIRTY *before* preflight. Even after repairing the
    # source bank, retrying on the same screen MUST fail closed; unlike
    # the historical pre-B7 P0j harness, this is intentional protection.
    assert m.frame()==0
    assert m.status()==DIRTY and m.invoke_guard('swap')==0
    assert not paint_events(m) and not m.chip_live
    assert m.invoke_guard('close')==1
    assert m.status()==0 and m.event()==0
    assert not m.chip_live and not m.metadata
    # Fresh screen lifetime recovers the complete 64-slot frame.
    fresh=machine(native,labels,layout)
    assert fresh.frame()==1 and fresh.status()==READY
    assert paint_events(fresh).count('BltMask')==HALF
    assert paint_events(fresh).count('BltOpaque')==HALF
    assert fresh.invoke_guard('close')==1
    checks+=13
    print('G5_P2F_64_BOBS_FAIL_CLOSED_PREFLIGHT_PASS',layout,checks,
          'invalid last slot, malformed mask, DIRTY latch blocks retry/swap,',
          'Close+new Screen restores 64 Bobs',flush=True)
    return checks



def test_priority_64_bobs(native, labels, layout):
    """P1c entry on the exact P2e native image: mode, owner and pixels.

    This is native-entry CPU coverage, not an AMOS token-to-entry call.
    The AP20 token/dispatch route is checked separately by the P2f gate.
    Simulate the priority-open owner field without claiming real Screen Open.
    """
    from m19_g5_agbo_registry_full_source import P2D_CONTEXT_DELTA
    from test_m19_p1c_bob_priority_gate_a import invoke

    m = machine(native, labels, layout)
    context = m.real_state + P2D_CONTEXT_DELTA
    entry = m.entry + labels['p1c_priority_entry']
    assert m.get(context) == 0
    m.put(context, AMOS)
    m.put(context+4, 0)
    original = images(m)
    selection = m.selected_triple()
    mode_frames = 0
    for mode in (0, 1, 2, 3):
        assert invoke(m, entry, mode) == 1, (layout, mode, 'P1c rejected')
        assert m.get(context+4) == mode
        before = m.read_back()
        order = sorted(range(1, TOTAL+1),
                       key=(lambda ident: ((ident*11)%45, ident))
                       if mode & 1 else (lambda ident: ident),
                       reverse=bool(mode & 2))
        expect = before
        for ident in order:
            image = original[10 if ident <= HALF else 11]
            expect = oracle(expect, image, (ident*7)%65, (ident*11)%45)
        blits = len(paint_events(m))
        assert m.frame() == 1, (layout, mode, 'P1c frame', m.status())
        assert m.read_back() == expect, (layout, mode, 'P1c pixel order')
        assert len(paint_events(m)) - blits == TOTAL
        assert m.status() == READY and m.selected_triple() == selection
        mode_frames += 1
        if mode != 3:
            assert m.invoke_guard('swap') == 1
            m.put(DB+20, 0)
    assert invoke(m, entry, 4) == 0
    assert invoke(m, entry, -1) == 0
    assert invoke(m, entry, 0, owner=AMOS+0x1000) == 0
    assert m.get(context+4) == 3
    assert m.invoke_guard('close') == 1
    assert m.event() == 0 and not m.chip_live and not m.metadata
    print('G5_P2F_P1C_NATIVE_PRIORITY_64_BOBS_PASS', layout, {
        'four_modes_pixel_exact': mode_frames,
        'invalid_or_foreign_setter_refused': 3,
        'native_entry_in_P2e_exact_image': True,
        'AMOS_screen_open_and_OS': 'MOCKED',
        'real_Gates_B_C_D': 'NOT RUN'}, flush=True)
    return mode_frames + 4


def test_planes_64_bobs(native, labels, layout):
    """P2c planes public native entry, all 64 Bobs, same exact P2e image.

    This invokes the native entry with the verified AMOS GetP register ABI;
    it does not pretend to run the genuine AMOS tokenizer/Compiler.
    """
    from m19_g5_agbo_registry_full_source import P2D_CONTEXT_DELTA
    from test_m19_p2b_bob_flip_gate_a import FlipMachine

    m = machine(native, labels, layout)
    context = m.real_state + P2D_CONTEXT_DELTA
    assert m.get(context) == 0
    m.put(context, AMOS)
    m.put(context+4, 0)
    selection = m.selected_triple()

    def set_planes(ident, mask, *, owner=AMOS):
        return FlipMachine.token(m, 'p2c_public_planes', mask, (ident,),
                                 owner=owner)

    pattern = (0xff, 0x81, 0x24, 0x42, 0x00)
    selected = {}
    for ident in range(1, TOTAL+1):
        mask = pattern[(ident-1) % len(pattern)]
        assert set_planes(ident, mask) == 1, (layout, ident, mask)
        selected[ident] = mask
    for ident, mask in ((0, 1), (65, 1), (1, -1), (1, 256)):
        assert set_planes(ident, mask) == 0, (layout, ident, mask)
    assert set_planes(1, 0, owner=AMOS+0x1000) == 0

    begin = m.read_back()
    front = tuple(bytes(m.uc.mem_read(ptr, SIZE)) for ptr in m.screen_planes)
    bank_images = images(m)
    expected = begin
    for ident in range(1, TOTAL+1):
        image = bank_images[10 if ident <= HALF else 11]
        updated = oracle(expected, image, (ident*7)%65, (ident*11)%45)
        mask = selected[ident]
        expected = [new if mask & (1 << plane) else old
                    for plane, (old, new) in enumerate(zip(expected, updated))]
    assert m.frame() == 1, (layout, 'P2c frame refused', m.status())
    assert m.read_back() == expected, (layout, 'P2c per-plane oracle differs')
    assert tuple(bytes(m.uc.mem_read(ptr, SIZE)) for ptr in m.screen_planes) == front
    assert m.selected_triple() == selection and m.status() == READY
    assert m.invoke_guard('close') == 1
    assert m.event() == 0 and not m.chip_live and not m.metadata
    print('G5_P2F_P2C_NATIVE_PLANES_64_BOBS_PASS', layout, {
        'bob_plane_masks': len(selected),
        'negative_setters': 5,
        'source_native_sha256': sha256(native).hexdigest(),
        'real_Gates_B_C_D': 'NOT RUN'}, flush=True)
    return len(selected) + 5 + 3


def test_p2a_collision_64_bobs(native, labels, layout):
    """P2a real native collision entry against AGBO mask/geometry oracle.

    Invoke the source-labelled GetP ABI on EXACT P2e native bytes, never a
    freshly rebuilt historical P2a candidate. This is a mocked-OS CPU gate;
    no real AMOS token execution, WinUAE Runtime or Compiler claim.
    """
    from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
    from m19_g5_agbo_registry_full_source import P2D_CONTEXT_DELTA
    from m19_p2a_bob_collision_model import Bob,Rect,collision
    from m19_p2a_agbo_bridge import host_image
    from test_m19_p2a_public_gate_a import ARGS

    m=machine(native,labels,layout)
    context=m.real_state+P2D_CONTEXT_DELTA
    m.put(context,AMOS)
    m.put(context+4,0)
    assert m.frame()==1 and m.status()==READY
    original=images(m)
    screen=Rect(0,0,320,256)  # Fixture geometry, NOT a library limit.
    views={}
    for ident in range(1,TOTAL+1):
        bank=10 if ident<=HALF else 11
        image=original[bank]
        views[ident]=Bob(ident,bank,IMAGE,(ident*7)%65,(ident*11)%45,
                         host_image(image),image.hotspot_x,image.hotspot_y)

    def invoke(ident_a,ident_b,mode,owner=AMOS):
        for index,reg in enumerate(DR):
            m.uc.reg_write(reg,0x65430000+index)
        for index,reg in enumerate(AR[:7]):
            m.uc.reg_write(reg,0x40000+0x100*index)
        m.uc.reg_write(AR[3],ARGS)
        m.uc.reg_write(AR[5],owner)
        m.uc.reg_write(DR[3],mode&0xffffffff)
        m.put(ARGS,ident_b)
        m.put(ARGS+4,ident_a)
        saved={reg:m.uc.reg_read(reg) for reg in DR+AR[:7]
               if reg not in (DR[2],DR[3],AR[3])}
        before=(m.bank_payload(10),m.bank_payload(11),
                m.selected_triple(),m.event(),len(m.paint_blits),
                m.chip_allocs)
        m.uc.reg_write(UC_M68K_REG_SR,0x2000)
        m.uc.reg_write(AR[7],STACK)
        m.put(STACK,STOP)
        m.uc.emu_start(m.entry+m.labels['p2a_public_bob_col'],
                       STOP,count=25_000_000)
        assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
        assert m.a(7)==STACK+4 and m.a(3)==ARGS+8 and m.d(2)==0
        assert all(m.uc.reg_read(reg)==value for reg,value in saved.items())
        assert before==(m.bank_payload(10),m.bank_payload(11),
                        m.selected_triple(),m.event(),len(m.paint_blits),
                        m.chip_allocs)
        result=m.d(3)
        return result-0x100000000 if result&0x80000000 else result

    # Stratify hits/misses from both same-bank and cross-bank pairs:
    # these are independent model outcomes, not CPU-derived expectations.
    buckets={(hit,cross):[] for hit in (0,1) for cross in (0,1)}
    for a in range(1,TOTAL+1):
        for b in range(a+1,TOTAL+1):
            cross=int(views[a].bank_id!=views[b].bank_id)
            hit=int(collision(views[a],views[b],screen=screen,mode='rect'))
            if len(buckets[(hit,cross)])<3:
                buckets[(hit,cross)].append((a,b))
    assert all(len(pairs)==3 for pairs in buckets.values())
    trials=[pair for pairs in buckets.values() for pair in pairs]
    for a,b in trials:
        for mode in (0,1):
            reference=int(collision(views[a],views[b],screen=screen,
                                    mode='rect' if mode==0 else 'mask'))
            assert invoke(a,b,mode)==reference,(layout,a,b,mode,reference)
    for a,b,mode,owner in ((1,1,0,AMOS),(0,2,0,AMOS),
                            (1,65,0,AMOS),(1,2,2,AMOS),
                            (1,2,0,AMOS+0x1000)):
        assert invoke(a,b,mode,owner)==-1,(layout,a,b,mode,owner)
    assert m.public('off',ident=2)==1
    assert invoke(1,2,0)==-1
    assert m.invoke_guard('close')==1
    assert m.event()==0 and not m.chip_live and not m.metadata
    checks=len(trials)*2+6+3
    assert checks==33
    print('G5_P2F_P2A_EXACT_NATIVE_64_BOBS_COLLISION_PASS',layout,{
          'checks':checks,'pairs':len(trials),'rect_and_mask':True,
          'same_and_cross_bank':True,'invalid_or_inactive':6,
          'actual_native_sha256':sha256(native).hexdigest(),
          'real_Gates_B_C_D':'NOT RUN'},flush=True)
    return checks


def test_p2b_flip_64_bobs(native,labels,layout):
    """Native P2b Flip, four variants among 64 Bobs, exact P2e pixels.

    Reuses the pre-existing variant OS mock contract and the independent
    P2b planar orientation source oracle. Real AMOS/Exec/Gfx/DMA are absent.
    """
    from m19_g5_agbo_registry_full_source import P2D_CONTEXT_DELTA
    from test_m19_p2b_bob_flip_gate_a import FlipMachine
    from test_m19_p2b_planar_orientation020_gate_a import oracle as flip_oracle
    from m19_p2b_bob_orientation_model import OrientedImage

    m=machine(native,labels,layout,variant_support=True)
    context=m.real_state+P2D_CONTEXT_DELTA
    m.put(context,AMOS)
    m.put(context+4,0)
    flips={1:1,16:2,33:3,64:1}
    def set_flip(ident,mode,*,owner=AMOS):
        return FlipMachine.token(m,'p2b_public_flip',mode,(ident,),
                                 owner=owner)

    for ident,mode in flips.items():
        assert set_flip(ident,mode)==1,(layout,'flip setter',ident,mode)
    for ident,mode,owner in ((0,1,AMOS),(65,1,AMOS),
                             (1,4,AMOS),(1,1,AMOS+0x1000)):
        assert set_flip(ident,mode,owner=owner)==0

    original=images(m)
    fronts=tuple(bytes(m.uc.mem_read(ptr,SIZE)) for ptr in m.screen_planes)
    selection=m.selected_triple()
    def expected(before):
        result=before
        for ident in range(1,TOTAL+1):
            bank=10 if ident<=HALF else 11
            image=original[bank]
            mode=flips.get(ident,0)
            view=OrientedImage(image,bool(mode&1),bool(mode&2))
            bob=view.collision_bob(ident,bank,(ident*7)%65,(ident*11)%45)
            result=oracle(result,flip_oracle(image,mode),
                          bob.origin_x,bob.origin_y)
        return result

    first=expected(m.read_back())
    assert m.frame()==1,(layout,'P2b flip frame',m.status())
    assert m.read_back()==first,(layout,'P2b flipped pixels')
    assert m.status()==READY and m.selected_triple()==selection
    assert tuple(bytes(m.uc.mem_read(ptr,SIZE)) for ptr in m.screen_planes)==fronts
    assert m.variant_allocations==len(flips) and len(m.variants)==len(flips)
    allocations=m.variant_allocations

    assert m.invoke_guard('swap')==1
    m.put(DB+20,0)
    second=expected(m.read_back())
    assert m.frame()==1 and m.read_back()==second
    assert m.variant_allocations==allocations
    assert len(m.variants)==len(flips) and m.status()==READY
    # Invoke the B8 public Close trampoline: the lower B7 private guard
    # is not the P2b ownership cleanup path (historical P2b contract).
    m.labels['guarded_close_entry']=m.labels['b8_b7_close_trampoline_entry']
    assert m.invoke_guard('close')==1
    close_state={
        'variants':list(m.variants.items()),
        'chip_live':list(m.chip_live.items()),
        'metadata':list(m.metadata),
        'owner':m.get(m.entry+m.labels['p2b_owner']),
        'screen':m.get(m.real_state),
        'status':m.status(),'event':m.event(),
    }
    assert not m.variants and not m.chip_live and not m.metadata,close_state
    assert m.event()==0
    checks=4+4+5+3+2
    assert checks==18
    print('G5_P2F_P2B_FLIP_64_BOBS_EXACT_NATIVE_PASS',layout,{
          'checks':checks,'variant_bobs':len(flips),
          'modes':sorted(set(flips.values())),'cache_allocs':allocations,
          'second_frame_reuses_cache':True,'close_frees_variants':True,
          'native_sha256':sha256(native).hexdigest(),
          'real_Gates_B_C_D':'NOT RUN'},flush=True)
    return checks


def test_p2d_auto_update_64_bobs(native,labels,layout):
    """P2d automatic 64-Bob update and failed-Swap retry on exact P2e.

    Exercises the source public numeric mode/swap entries with register ABI
    and mocked Swap/AMOS/graphics. No actual AMOS token or Compiler execution.
    """
    from m19_g5_agbo_registry_full_source import P2D_CONTEXT_DELTA
    from test_m19_p2b_bob_flip_gate_a import FlipMachine

    # B8 auto-update allocates Chip snapshots through Exec AllocVec;
    # reuse the same tested OS allocation fixture as P2b Flip.
    m=machine(native,labels,layout,variant_support=True)
    context=m.real_state+P2D_CONTEXT_DELTA
    m.put(context,AMOS)
    m.put(context+4,0)
    scratch_before=(m.scratch_allocs,m.scratch_frees,set(m.scratch_live))
    selection=m.selected_triple()
    def set_mode(mode,owner=AMOS):
        return FlipMachine.token(m,'p2d_public_auto_update',mode,(),
                                 owner=owner)

    assert set_mode(-1)==0
    assert set_mode(2)==0
    assert set_mode(1,owner=AMOS+0x1000)==0
    assert set_mode(1)==1
    m.labels['guarded_swap_entry']=m.labels['p2d_public_swap']
    page=m.get(DB+8)
    back=m.active_back_planes()
    front=tuple(bytes(m.uc.mem_read(ptr,SIZE)) for ptr in m.screen_planes)
    expected=picture(m.read_back(),images(m))
    old_blits=len(paint_events(m))
    m.swap_accept=False
    assert m.invoke_guard('swap',count=20_000_000)==0,(
        layout,'P2d rejected Swap',m.status())
    blits=len(paint_events(m))-old_blits
    assert blits==TOTAL,(layout,'P2d paint count',blits)
    assert m.read_back()==expected,(layout,'P2d pixel-exact redraw')
    assert m.status()==READY and m.get(DB+8)==page
    assert m.selected_triple()==selection
    assert tuple(bytes(m.uc.mem_read(ptr,SIZE)) for ptr in m.screen_planes)==front
    m.swap_accept=True
    assert m.invoke_guard('swap',count=20_000_000)==1
    assert len(paint_events(m))==old_blits+TOTAL
    assert m.get(DB+8)!=page
    assert [bytes(m.uc.mem_read(ptr,SIZE)) for ptr in back]==expected
    m.put(DB+20,0)
    assert set_mode(0)==1
    m.labels['guarded_close_entry']=m.labels['b8_b7_close_trampoline_entry']
    assert m.invoke_guard('close')==1
    assert m.get(m.real_state)==0 and m.event()==0
    assert not m.chip_live and not m.metadata
    assert m.get(m.entry+m.labels['p2d_mode'])==0
    allocs=m.scratch_allocs-scratch_before[0]
    frees=m.scratch_frees-scratch_before[1]
    assert allocs>=2 and frees==allocs,(layout,'B8 CPU pool leak',allocs,frees)
    assert not (set(m.scratch_live)-scratch_before[2])
    checks=14
    print('G5_P2F_P2D_AUTO_UPDATE_64_BOBS_EXACT_NATIVE_PASS',layout,{
          'checks':checks,'slots':64,'paint_blits':blits,
          'swap_refused_does_not_present':True,
          'retry_has_no_repaint':True,'close_resets_mode':True,
          'cpu_allocmem_freed':allocs,
          'native_sha256':sha256(native).hexdigest(),
          'real_Gates_B_C_D':'NOT RUN'},flush=True)
    return checks


def test_g5_g6_copper_same_vm(native,labels,layout,out):
    """Run exact P2e G6 Copper clear/wait/move/end with 64 exact G5 Bobs.

    The isolated R88 fixture carries an older Lib by design. Only extracted
    source-linked G6 CORE/Sprite groups are handed over from alpha25 P2e
    PREPARE, with their SHA256 receipt. No Lib is copied or installed.
    """
    from struct import pack
    from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR

    receipt=json.loads((out/RECEIPT_FILE).read_text('ascii'))
    assert receipt['candidate_sha256']==EXPECTED_IMAGE_SHA
    core=(out/G6_CORE_FILE).read_bytes()
    sprite_unit=(out/G6_SPRITE_FILE).read_bytes()
    rgb_unit=(out/G6_RGB24_FILE).read_bytes()
    assert len(core)==receipt['g6_core_size']
    assert len(sprite_unit)==receipt['g6_sprite_size']
    assert sha256(core).hexdigest()==receipt['g6_core_sha256']
    assert sha256(sprite_unit).hexdigest()==receipt['g6_sprite_sha256']
    assert len(rgb_unit)==receipt['g6_rgb_size']
    assert sha256(rgb_unit).hexdigest()==receipt['g6_rgb_sha256']
    rgb_group=receipt['g6_rgb_group']
    rgb_offset=receipt['g6_rgb_offset']
    assert rgb_offset==34 and 0<=rgb_offset<len(rgb_unit)
    sprite_group=receipt['g6_sprite_group']
    sprite_offset=receipt['g6_sprite_offset']
    assert 34<=sprite_offset<len(sprite_unit)
    core_group=receipt['g6_copper_group']
    assert len({sprite_group,core_group,rgb_group})==3
    assert set(receipt['g6_copper_routes'])=={
        'clear','wait','move','end','on','off'}
    g6_entries={name:(core_group,offset)
                for name,offset in receipt['g6_copper_routes'].items()}
    g6_entries['rgb']=(rgb_group,rgb_offset)
    assert all(0<=at<len(core) for name,(_,at) in g6_entries.items()
               if name!='rgb')

    m=machine(native,labels,layout,variant_support=True,
              g6_copper_support=True)
    # Disjoint code placements. G5 BOBS remain installed at m.entry,
    # and both G6 units are the exact protected alpha25/AP20 bytes.
    core_base=0xb40000
    sprite_base=0xb60000
    rgb_base=0xca0000
    assert all(len(unit)<0x10000 for unit in (core,sprite_unit,rgb_unit))
    # R88 monitors $600000..$9fffff as screen/DMA and its scratch heap
    # occupies $a20000..$afffff. Neither group may overlap those regions.
    assert (0xb00000<=core_base<sprite_base<m.g6_cop<m.g6_data<
            m.g6_view<m.g6_cpr<m.g6_lof<STACK)
    assert (not core_base<=m.real_state<core_base+len(core) and
            not sprite_base<=m.real_state<sprite_base+len(sprite_unit))
    assert all(not (core_base<=ptr<core_base+len(core) or
                    sprite_base<=ptr<sprite_base+len(sprite_unit))
               for ptr in m.screen_planes)
    m.uc.mem_write(core_base,core)
    m.uc.mem_write(sprite_base,sprite_unit)
    m.uc.mem_write(rgb_base,rgb_unit)
    # Source-authenticated public 'Aga Sprite' RBSR. The R88 fixture
    # does not have AGSP assets / native Gfx Sprite service models;
    # call only the proven invalid-ID refusal, NEVER claim publication.
    if layout=='interpreted':
        sprite_pc=sprite_base-8
        m.uc.mem_write(sprite_pc,pack('>HhHH',0x6100,6,
                                       sprite_offset-34,0x4e75))
    else:
        sprite_pc=sprite_base-16
        m.uc.mem_write(sprite_pc,pack('>HIHH',0x4eb9,sprite_base,
                                       sprite_offset-34,0x4e75))
    # An AP20 V2 unit must be entered via its public RBSR bridge.
    # A direct jump to rgb_base+34 bypasses the index/data return frame.
    if layout=='interpreted':
        rgb_pc=rgb_base-8
        m.uc.mem_write(rgb_pc,pack('>HhHH',0x6100,
                                    rgb_base-rgb_pc-2,0,0x4e75))
    else:
        rgb_pc=rgb_base-16
        m.uc.mem_write(rgb_pc,pack('>HIHH',0x4eb9,rgb_base,0,0x4e75))
    g6_signature=(bytes(m.uc.mem_read(core_base,len(core))),
                  bytes(m.uc.mem_read(sprite_base,len(sprite_unit))),
                  bytes(m.uc.mem_read(rgb_base,len(rgb_unit))))
    m.uc.mem_write(m.screen+70,pack('>H',512))  # Mock screen DHeight.
    m.put(m.screen+64,0)
    m.put(m.screen+342,0)
    m.put(m.real_state+8,GFX)
    m.put(m.real_state+4,INTUI)
    m.init_g6_display()
    selected=m.selected_triple()
    args=0x58000

    def copper(key,*arguments):
        for i,reg in enumerate(DR):
            m.uc.reg_write(reg,0x63430000+i)
        for i,reg in enumerate(AR[:7]):
            m.uc.reg_write(reg,0x43000+i*256)
        m.uc.reg_write(AR[5],AMOS)
        m.uc.reg_write(AR[3],args)
        m.uc.reg_write(DR[3],arguments[-1] if arguments else 0x1234)
        if len(arguments)==2:
            m.put(args,arguments[0])
        saved={reg:m.uc.reg_read(reg) for reg in DR+AR[:7]
               if reg not in (DR[2],DR[3],AR[3])}
        m.uc.reg_write(UC_M68K_REG_SR,0x2000)
        m.uc.reg_write(AR[7],STACK)
        m.put(STACK,STOP)
        group,entry=g6_entries[key]
        assert group in (core_group,rgb_group)
        pc=(core_base+entry if group==core_group else rgb_pc)
        m.uc.emu_start(pc,STOP,count=15_000_000)
        assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
        assert m.a(7)==STACK+4 and m.d(2)==0
        assert m.a(3)==args+(4 if len(arguments)==2 else 0)
        assert all(m.uc.reg_read(reg)==old for reg,old in saved.items())
        return m.d(3)

    clear_rc=copper('clear')
    assert clear_rc==1,(
        layout,'G6 Copper Clear refused in merged CPU fixture',
        clear_rc,m.g6_os_calls,
        {'amos_state':hex(m.get(AMOS+456)),
         'real_state':hex(m.real_state),
         'state_screen':hex(m.get(m.real_state)),
         'screen':hex(m.screen),
         'screen_userdata':hex(m.get(m.screen+342)),
         'screen_ucopins':hex(m.get(m.screen+64)),
         'state_gfx':hex(m.get(m.real_state+8)),
         'g6_list':hex(m.g6_list)})
    assert copper('wait',10,0)==1
    rgb_rc=copper('rgb',0,0xe72539)
    assert rgb_rc==1,(layout,'RGB24 native append refused',
                      rgb_rc,m.g6_os_calls,
                      {'count':int.from_bytes(
                         m.uc.mem_read(m.g6_cop+28,2),'big'),
                       'LOF':hex(m.get(GFX+50)),
                       'view':hex(m.get(m.g6_view+4))})
    assert copper('end')==1
    g6_count=int.from_bytes(m.uc.mem_read(m.g6_cop+28,2),'big')
    # Clear inserts CEND (1); Wait appends one; RGB24 appends five
    # BPLCON3/COLOR writes, preserving CEND, End only seals.
    assert g6_count==7,(layout,'RGB24 Copper list count',g6_count,m.g6_os_calls)
    assert m.g6_list in m.scratch_live,(layout,'G6 UCopList allocation')
    copper_before=bytes(m.uc.mem_read(m.g6_data-4,6144+8))
    # G6 may legitimately update private runtime data in its own group.
    # Only G5 Bob painting / Swap must leave those bytes unmodified.
    g6_after_commands=(bytes(m.uc.mem_read(core_base,len(core))),
                       bytes(m.uc.mem_read(sprite_base,len(sprite_unit))),
                       bytes(m.uc.mem_read(rgb_base,len(rgb_unit))))
    assert m.selected_triple()==selected

    expected=picture(m.read_back(),images(m))
    assert m.frame()==1 and m.read_back()==expected
    assert m.status()==READY
    assert bytes(m.uc.mem_read(m.g6_data-4,6144+8))==copper_before
    assert (bytes(m.uc.mem_read(core_base,len(core))),
            bytes(m.uc.mem_read(sprite_base,len(sprite_unit))),
            bytes(m.uc.mem_read(rgb_base,len(rgb_unit))))==g6_after_commands
    assert m.invoke_guard('swap')==1
    m.put(DB+20,0)
    assert bytes(m.uc.mem_read(m.g6_data-4,6144+8))==copper_before
    assert m.selected_triple()==selected
    # The real G6 On/Off native bodies are called with modeled Intuition
    # list fusion. RGB24 validation and native Sprite remain separate.
    on_rc=copper('on')
    assert on_rc==1,(layout,'On refused',on_rc,m.g6_os_calls,
                      hex(m.get(core_base+64042)),
                      hex(m.get(m.screen+342)))
    assert m.g6_merge_active and m.get(core_base+64042)==m.screen+44,(
        layout,'G6 On returned 1 without usable PIN',
        {'merge':m.g6_merge_active,'pin':hex(m.get(core_base+64042)),
         'vp':hex(m.screen+44),'g6_calls':m.g6_os_calls,
         'vp_ucop':hex(m.get(m.screen+64)),
         'userdata':hex(m.get(m.screen+342)),
         'view':hex(m.get(m.g6_view)),
         'view_cpr':hex(m.get(m.g6_view+4)),
         'core_pin_bytes':bytes(m.uc.mem_read(core_base+64042,56)).hex(),
         'on_entry':g6_entries['on'][1],
         'on_opcode':core[g6_entries['on'][1]:
                           g6_entries['on'][1]+12].hex(),
         'expected_on_opcode':core[64042+44:64042+56].hex(),
         'off_entry':g6_entries['off'][1],
         'state_ptr':hex(m.get(AMOS+456)),
         'gfx_base':hex(m.get(m.real_state+8))})
    # Execute the TRUE native Sprite public entry, not just its RBSR
    # route. The chosen logical ID 0 is invalid by the source API;
    # a successful visible Sprite is deliberately NOT simulated.
    sprite_before=(m.get(core_base+64042),
                   bytes(m.uc.mem_read(m.g6_data-4,6144+8)),
                   tuple(sorted(m.scratch_live.items())),
                   m.selected_triple(),m.read_back(),
                   m.g6_merge_active)
    for i,reg in enumerate(DR):
        m.uc.reg_write(reg,0x55004000+i)
    for i,reg in enumerate(AR[:7]):
        m.uc.reg_write(reg,0x44000+256*i)
    m.uc.reg_write(AR[5],AMOS)
    m.uc.reg_write(AR[3],args)
    for i,val in enumerate((20,20,0)):
        m.put(args+4*i,val)
    m.uc.reg_write(DR[3],1)  # Image 1, but Sprite ID=0 invalid.
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    m.uc.emu_start(sprite_pc,STOP,count=15_000_000)
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    sprite_result=m.d(3)
    assert sprite_result!=1,(layout,'invalid native Sprite accepted',
                              sprite_result)
    sprite_after=(m.get(core_base+64042),
                  bytes(m.uc.mem_read(m.g6_data-4,6144+8)),
                  tuple(sorted(m.scratch_live.items())),
                  m.selected_triple(),m.read_back(),
                  m.g6_merge_active)
    assert sprite_after==sprite_before,(
        layout,'invalid Sprite modified owned Copper/Bob state',
        sprite_result)
    assert copper('off')==1,(layout,'Off refused',m.g6_os_calls)
    assert not m.g6_merge_active and not m.get(core_base+64042)
    assert m.get(m.screen+64)==m.get(m.screen+342)==0
    assert not m.g6_list and not m.scratch_live
    # RGB24 On/Off must leave the G5 plane data and all Bob allocations
    # available to the native Close without a stale Copper capability.
    assert m.invoke_guard('close')==1
    assert not m.chip_live and not m.metadata
    assert m.event()==0
    checks=25
    print('G5_P2G_G6_COPPER_G5_BOBS_SAME_VM_NATIVE_PASS',layout,{
          'checks':checks,'g6_core_group':g6_entries['clear'][0],
          'g6_sprite_group':sprite_group,'g6_copper_calls':m.g6_os_calls,
          'bob_slots':64,'g6_on_off':'NATIVE WITH MOCKED INTUITION',
          'g6_rgb24':'NATIVE APPEND; MERGE MOCKED',
          'sprite_native_invalid_id_refused':sprite_result,
          'sprite_positive_publication':'NOT TESTED',
          'AMOS_OS_DMA':'MOCKED','real_Gates_B_C_D':'NOT RUN'},flush=True)
    return checks

def run(out:Path):
    native,labels=fixture(out)
    checks=0
    for layout in ('interpreted','compiled'):
        checks+=test_64_pixels_and_aba(native,labels,layout)
        checks+=test_preflight_guards(native,labels,layout)
    if checks!=98:
        raise AssertionError(('P2f exact public frame Gate A coverage drift',checks))
    priority_checks=sum(test_priority_64_bobs(native,labels,layout)
                        for layout in ('interpreted','compiled'))
    if priority_checks!=16:
        raise AssertionError(('P2f P1c 64 Bob priority coverage drift',
                              priority_checks))
    plane_checks=sum(test_planes_64_bobs(native,labels,layout)
                     for layout in ('interpreted','compiled'))
    if plane_checks!=144:
        raise AssertionError(('P2f P2c 64 Bob planes coverage drift',
                              plane_checks))
    collision_checks=sum(test_p2a_collision_64_bobs(native,labels,layout)
                         for layout in ('interpreted','compiled'))
    if collision_checks!=66:
        raise AssertionError(('P2f P2a 64 Bob collision coverage drift',
                              collision_checks))
    flip_checks=sum(test_p2b_flip_64_bobs(native,labels,layout)
                    for layout in ('interpreted','compiled'))
    if flip_checks!=36:
        raise AssertionError(('P2f P2b 64 Bob Flip coverage drift',flip_checks))
    auto_checks=sum(test_p2d_auto_update_64_bobs(native,labels,layout)
                    for layout in ('interpreted','compiled'))
    if auto_checks!=28:
        raise AssertionError(('P2f P2d 64 Bob auto-update coverage drift',
                              auto_checks))
    g6_checks=sum(test_g5_g6_copper_same_vm(native,labels,layout,out)
                  for layout in ('interpreted','compiled'))
    if g6_checks!=50:
        raise AssertionError(('P2g G5 Bobs/G6 Copper coexistence drift',
                              g6_checks))
    print('G5_P2F_EXACT_AP20_64_BOBS_MC68020_CPU_GATE_A_PASS',{
        'checks':checks,'p1c_priority_checks':priority_checks,
        'p2c_planes_checks':plane_checks,
        'p2a_collision_checks':collision_checks,'p2b_flip_checks':flip_checks,
        'p2d_auto_update_checks':auto_checks,'g6_same_vm_checks':g6_checks,
        'layouts':2,'bob_slots':64,
        'candidate_sha256':EXPECTED_IMAGE_SHA,
        'native_sha256':sha256(native).hexdigest(),
        'AMOS_Exec_Gfx_Blit':'MOCKED','real_Gates_B_C_D':'NOT RUN'},flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fixture-dir',type=Path,required=True)
    args=p.parse_args()
    run(args.fixture_dir)
