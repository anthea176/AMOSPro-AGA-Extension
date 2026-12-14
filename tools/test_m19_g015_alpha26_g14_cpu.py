#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact alpha.26 G1 screen lifecycle + G4 public Sprite CPU qualification.

Run in the existing isolated, source-authenticated rich AGSP/G6 fixture.
The candidate comes from two independent source-rebuild receipts. The
canonical alpha.26 is read only and every AP20 unit must match P2e exactly.
AMOS/Exec/Intuition/Gfx/Blitter/DMA are modeled. No actual B/C/D claim.
"""
from __future__ import annotations

import argparse
import gc
import json
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from
from tempfile import TemporaryDirectory
from unittest.mock import patch

from compiler_relocation import unpack_ap20, repack_ap20
from build_m19_s2k_mixed_in_memory import CALLBACKS
from test_m19_g5_g6_p2h_positive_sprite_cpu import (
    candidate, positive_entry_receipt, P2E_SHA, P2D_BASE,
    P2D_CONTEXT_DELTA, BOB_GROUP, G6_SPRITE, build_alpha25,
)
from test_m19_g4_sprite_bob_active_cpu import (
    CANARY, BM0, BM1, SB0, SB1, DB, SAFE, DISP, STATE, AMOS,
    WINDOW, SCREEN, EXEC, INTUI, GFX,
)
from test_m19_s2d_public_display_gate_a import VP
from test_m19_s1p1c_pipeline import COLORMAP
from test_m19_g6_rgb4_relative_cpu import PIN
from test_alpha23 import RGB
import test_m19_g4_sprite_bob_active_cpu as active_bobs
import test_m19_g6_rgb4_shared_cpu as shared

ALPHA26 = "3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be"
MODES = ((320, 200, 0x21000), (320, 256, 0x21000),
         (352, 288, 0x21000))


class Lifecycle(RGB):
    """Add OS failure injection and a same-VM geometry reconfiguration.

    All screen/buffer/sprite native code and callback roots stay intact.
    Only the external OS objects returned to a new Open are rebuilt.
    """
    def __init__(self, *args, **kwargs):
        self.fail_db = None
        self.fail_hits = 0
        self.db_calls = {}
        self.close_trace = []
        super().__init__(*args, **kwargs)

    def on_code(self, uc, address, size, user):
        if getattr(self, "active_model_ready", False):
            if address in (INTUI-72, INTUI-66):
                self.close_trace.append(address)
            if self.fail_db is not None and address in (
                    EXEC-684, EXEC-666, INTUI-768):
                self.db_calls[address] = self.db_calls.get(address, 0)+1
                if self.fail_db == (address, self.db_calls[address]):
                    self.fail_hits += 1
                    self.volatile(uc, 0)
                    return
        return super().on_code(uc, address, size, user)

    def assert_closed(self, *, double_buffer=True):
        assert self.get(STATE) == self.get(STATE+32) == 0
        assert not self.db_live and not self.bob_allocations and not self.pending_blit
        assert self.queue == {SAFE: 0, DISP: 0}
        assert not self.get(PIN) and not self.copper_blocks and not self.ext
        if double_buffer:
            assert sorted(self.closed_buffers) == [SB0, SB1]
            assert sorted(self.closed_ports) == [SAFE, DISP]
        self.empty_wide()

    def close_once(self, *, double_buffer=True, end=False):
        mark = len(self.close_trace)
        if end:
            self.native_call(self.callbacks()[0], preserve_all=True)
        else:
            self.bob_token("aga screen close")
        self.assert_closed(double_buffer=double_buffer)
        assert self.close_trace[mark:] == [INTUI-72, INTUI-66]
        freed = (tuple(self.closed_buffers), tuple(self.closed_ports),
                 len(self.bob_frees), len(self.ext_events), len(self.close_trace))
        self.bob_token("aga screen close")
        assert freed == (tuple(self.closed_buffers), tuple(self.closed_ports),
                         len(self.bob_frees), len(self.ext_events), len(self.close_trace))

    def reopen_screen(self, width, height, colors, mode, *, padding=0,
                      cm_count=None):
        assert self.get(STATE) == 0 and not self.db_live
        assert not self.bob_allocations and self.queue == {SAFE: 0, DISP: 0}
        assert not self.get(PIN) and not self.copper_blocks
        self.screen_w, self.screen_h = width, height
        self.nplanes = colors.bit_length()-1
        assert 1 << self.nplanes == colors
        self.stride = 2*((width+15)//16) + padding
        self.plane_bytes = self.stride*height
        assert self.plane_bytes+len(CANARY) < 0x20000
        self.pages = [tuple(0x600000+(page*8+p)*0x20000
                            for p in range(self.nplanes)) for page in range(2)]
        self.put16(VP+24, width)
        self.put16(VP+26, height)
        self.put16(COLORMAP+2, colors if cm_count is None else cm_count)
        for page, bitmap in enumerate((BM0, BM1)):
            self.uc.mem_write(bitmap, pack(">HHBBH", self.stride, height,
                                           0, self.nplanes, 0)+bytes(32))
            for p, pointer in enumerate(self.pages[page]):
                self.put32(bitmap+8+4*p, pointer)
                self.uc.mem_write(pointer, bytes(self.plane_bytes)+CANARY)
        self.configure_display()
        self.reset_display()
        self.buffer_calls = self.port_calls = 0
        self.closed_buffers.clear()
        self.closed_ports.clear()
        callbacks = self.callbacks()
        assert self.bob_token("aga screen open", mode, (colors,height,width)) == 1
        assert self.get(STATE) == SCREEN and self.get(STATE+36) == WINDOW
        assert tuple(self.get(STATE+o) for o in (12,16,20,28)) == (
            width,height,colors,self.nplanes)
        assert self.open_calls[-1][1][0x80000032] == mode
        assert self.get(STATE+32) == 0
        # The real native Open may legitimately retain or replace its
        # callbacks; no host reset of AMOS End/Break or Bob registry.
        print("G14_REOPEN", width,height,colors,self.stride,
              hex(callbacks[0]),hex(self.callbacks()[0]),flush=True)

    def open_db(self):
        assert self.bob_token("aga double buffer") == 1
        assert self.get(STATE+32) == DB
        assert self.read(DB,24) == pack(">6I",SB0,SB1,0,SAFE,DISP,0)
        counts = self.buffer_calls,self.port_calls,len(self.bob_os)
        assert self.bob_token("aga double buffer") == 1
        assert counts == (self.buffer_calls,self.port_calls,len(self.bob_os))

    def swap_matrix(self):
        before = self.page(0),self.page(1)
        self.swap_accept = False
        assert self.bob_token("aga swap") == 0
        assert self.get(DB+8) == self.get(DB+20) == 0
        assert self.queue == {SAFE:0, DISP:0}
        self.swap_accept = True
        assert self.bob_token("aga swap") == 1
        assert self.get(DB+8) == 1 and self.get(DB+20) == 3
        assert self.queue == {SAFE:1, DISP:1}
        self.allow_safe = False
        assert self.bob_token("aga swap") == 0
        assert self.get(DB+8) == 1 and self.get(DB+20) == 1
        assert self.queue == {SAFE:1, DISP:0}
        self.allow_safe = True
        assert self.bob_token("aga swap") == 1
        assert self.get(DB+8) == 0 and self.get(DB+20) == 3
        assert self.queue == {SAFE:1, DISP:1}
        assert (self.page(0),self.page(1)) == before

    def reject_open(self):
        assert self.get(STATE) == 0
        count = len(self.open_calls)
        for colors,h,w,mode in ((1,200,320,0x21000),
                                  (3,200,320,0x21000),
                                  (512,200,320,0x21000),
                                  (2,200,0,0x21000),
                                  (2,0,320,0x21000),
                                  (2,200,32768,0x21000),
                                  (2,32768,320,0x21000)):
            assert self.bob_token("aga screen open",mode,(colors,h,w)) == 0
            assert self.get(STATE) == 0 and self.get(STATE+32) == 0
        assert len(self.open_calls) == count
        return 7


def screen_tests(image,info):
    count = dict(cycles=0,invalid_open=0,db_rollback=0,single_buffer=0)
    for placement in ("runtime","direct"):
        m = Lifecycle(image,info,placement)
        original_bank = m.bank(29)
        m.close_once()
        count["invalid_open"] += m.reject_open()
        for depth in range(1,9):
            w,h,mode = MODES[(depth-1)%len(MODES)]
            m.reopen_screen(w,h,1<<depth,mode,padding=2 if depth%2 else 0)
            m.open_db()
            m.swap_matrix()
            m.close_once()
            assert m.bank(29) == original_bank
            count["cycles"] += 1
        # Inject each OS allocation failure after a real Screen Open,
        # then retry real DoubleBuffer without a new Init or screen.
        for fail,buffers,ports in (
                ((EXEC-684,1),[],[]),
                ((EXEC-666,1),[],[]),
                ((EXEC-666,2),[],[SAFE]),
                ((INTUI-768,1),[],[SAFE,DISP]),
                ((INTUI-768,2),[SB0],[SAFE,DISP])):
            m.reopen_screen(320,200,16,0x21000)
            m.db_calls.clear()
            m.fail_hits = 0
            m.fail_db = fail
            assert m.bob_token("aga double buffer") == 0
            m.fail_db = None
            assert m.fail_hits == 1 and m.get(STATE+32) == 0
            assert m.get(STATE) == SCREEN and not m.db_live
            assert sorted(m.closed_buffers) == sorted(buffers)
            assert sorted(m.closed_ports) == sorted(ports)
            # New external OS allocation attempts, not native-state repair.
            m.buffer_calls = m.port_calls = 0
            m.closed_buffers.clear()
            m.closed_ports.clear()
            m.open_db()
            m.swap_matrix()
            m.close_once()
            count["db_rollback"] += 1
        m.reopen_screen(320,256,2,0x21000)
        assert m.bob_token("aga swap") == 0
        m.close_once(double_buffer=False)
        count["single_buffer"] += 1
        assert m.bank(29) == original_bank
        del m
        gc.collect()
    assert count == dict(cycles=16,invalid_open=14,db_rollback=10,single_buffer=2)
    print("G14_ALPHA26_SCREEN_LIFECYCLE_EXACT_CPU_PASS",count,
          "Open/DB/Swap/Close and repeated reopen; modeled OS",flush=True)


def sprite_tests(image,info):
    count = dict(cycles=0,refusals=0,positions=0,collision_pairs=0,
                 allocation_failures=0)
    for placement in ("runtime","direct"):
        for depth,geometry in ((4,(352,288)),(8,(320,256)),(8,(352,288))):
            m = Lifecycle(image,info,placement,geometry=geometry)
            if depth != 8:
                m.close_once()
                m.reopen_screen(*geometry,1<<depth,0x21000,cm_count=256)
                m.open_db()
                assert m.select(29) == 1
            w,h = geometry
            pointer = m.os_pointer()
            original_bank = m.bank(29)
            base = m.page(0),m.page(1)
            assert m.sprite(n=17,image=1,x=48,y=48) == 1
            m.check_sprite(17,1,48,48)
            # A second object uses an attached, four-plane AGSP image.
            assert m.sprite(n=42,image=7,x=48,y=48) == 1
            m.check_sprite(42,7,48,48)
            m.collisions(17,42)
            count["collision_pairs"] += 1
            other = m.peer(m.channel(42))
            for x,y in ((0,0),(w-1,0),(0,h-1),(w-1,h-1),
                        (-32,32),(w+32,32),(48,48)):
                assert m.sprite(n=17,image=1,x=x,y=y) == 1
                m.check_sprite(17,1,x,y)
                assert m.peer(m.channel(42)) == other
                m.collisions(17,42)
                count["positions"] += 1
                count["collision_pairs"] += 1
            clip = (45,45,57,57)
            assert m.limits(17,45,45,12,12) == 1
            for flip in (1,2,3,0):
                assert m.flip(17,flip) == 1
                m.check_sprite(17,1,48,48,flip,clip)
                m.collisions(17,42)
                count["positions"] += 1
                count["collision_pairs"] += 1
            assert m.limits(17,0,0,0,0) == 1
            for refusal in (
                    lambda: m.sprite(n=0,image=1,x=48,y=48),
                    lambda: m.sprite(n=65,image=1,x=48,y=48),
                    lambda: m.sprite(n=17,image=4097,x=48,y=48),
                    lambda: m.flip(17,4),
                    lambda: m.limits(17,0,0,0,1),
                    lambda: m.col(17,42,2)):
                m.refuse(refusal)
                count["refusals"] += 1
            assert m.os_pointer() == pointer
            assert (m.page(0),m.page(1)) == base
            # Close/End must reclaim live simple+attached sprites without
            # touching the system pointer or the selected AMOS bank.
            m.life_visits.clear()
            m.close_once(end=placement=="direct")
            assert m.life_visits == [0,4,0,4]
            assert m.os_pointer() == pointer and m.bank(29) == original_bank
            count["cycles"] += 1
            del m
            gc.collect()
        # Real publication failure on each ExtSprite allocation, with
        # no native rollback bypass, using the original pinned OS mock.
        for failure in (1,2,3,4):
            m = Lifecycle(image,info,placement)
            pointer = m.os_pointer()
            m.fail_ext_at = m.ext_allocs+failure
            assert m.sprite(n=17,image=7,x=48,y=48) < 0
            assert not m.ext
            m.empty_wide()
            assert m.os_pointer() == pointer
            m.close_once()
            count["allocation_failures"] += 1
            del m
            gc.collect()
    assert count == dict(cycles=6,refusals=36,positions=66,
                         collision_pairs=72,allocation_failures=8)
    print("G14_ALPHA26_SPRITE_EXACT_CPU_PASS",count,
          "public Sprite/Flip/Limit/Col, simple+attached, clipping,"
          " Close/End, OS pointer protected; OS/DMA MOCK",flush=True)



class ResourceLifecycle(Lifecycle):
    """Use actual public font/cursor entries, then actual Close or End.
    
    The mock owns only OS resources; never repairs private native state.
    """
    DISK = 0x1001000
    FONT = 0x1002000
    CURSOR = 0x1003000
    COPY = 0x1004000
    NAME = 0x1006000

    def __init__(self,image,info,placement,geometry=(320,256)):
        self.resource_ready = False
        super().__init__(image,info,placement,geometry=geometry)
        self.uc.mem_map(0x1000000,0x10000)
        self.font_live = self.disk_live = self.cursor_live = False
        self.hidden = self.copy_live = self.stripped = False
        self.resource_trace = []
        from amcaf_font_r38_layout import synthetic_abk, read_abk
        abk = synthetic_abk()
        number, _ = read_abk(abk)
        self.font_payload = abk[20:]
        assert self.bynum(number) == 0
        self.font_bank = self.make_bank(number,b"BankFont",self.font_payload,flags=0)
        self.put32(WINDOW+46,SCREEN)  # OS-owned Window.WScreen
        for address in (EXEC-198,EXEC-210,EXEC-552,EXEC-414,EXEC-534,
                        EXEC-684,EXEC-690,EXEC-624,self.DISK-30,
                        GFX-78,GFX-822,INTUI-270,INTUI-60):
            self.uc.mem_write(address,b"\x4e\x75")
        from audit_ap20 import walk_tokens
        from compiler_relocation import RBSR
        from compiler_bridge_v2_probe import DISPATCH_V2
        from test_m19_s1p2i_gate_a import GROUP
        from test_m19_g4_sprite_bob_active_cpu import STUBS
        tok,parts,_ = unpack_ap20(image)
        rows = list(walk_tokens(tok))
        self.resource_entries = {}
        self.core = GROUP
        group = info["core_group"]
        assert group == 145
        for n,(name,entry,at) in enumerate((
                ("aga font select",87,0x5150),
                ("aga font bank select",89,0x530e),
                ("aga mouse cursor",99,0x652c))):
            row, = [r for r in rows if r["name"]==name]
            assert row["function"]==entry
            stub=parts[entry]
            assert stub[:2]==RBSR and stub[6:]==b"\x4e\x75"
            g,offset=unpack_from(">HH",stub,2)
            assert (g,offset+len(DISPATCH_V2))==(group,at)
            if placement=="runtime":
                pc=GROUP-sum(map(len,parts[entry:group]))
                raw=pack(">Hh",0x6100,GROUP-pc-2)+stub[4:]
            else:
                pc=STUBS+0x900+n*0x20
                raw=pack(">HIH",0x4eb9,GROUP,offset)+b"\x4e\x75"
            self.uc.mem_write(pc,raw)
            self.resource_entries[name]=pc
        self.uc.ctl_remove_cache(0,0x400000)
        self.resource_ready=True

    def select_font(self,kind):
        if kind=="disk":
            name=b"topaz.font"
            self.uc.mem_write(self.NAME,pack(">H",len(name))+name)
            assert self.native_call(self.resource_entries["aga font select"],
                                    8,(self.NAME,))==1
            pointer=self.FONT
            assert self.font_live and not self.disk_live
        else:
            assert self.native_call(self.resource_entries["aga font bank select"],
                                    len(self.font_payload),(self.font_bank+24,))==1
            pointer=self.COPY+24
            assert self.copy_live and self.read(self.core+0x56fa,8)==pack(">II",pointer,self.COPY)
        assert self.read(self.core+0x5302,8)==pack(">II",SCREEN,pointer)

    def cursor(self,value):
        assert self.native_call(self.resource_entries["aga mouse cursor"],value)==1
        assert self.hidden==(value==0)

    def on_code(self,uc,address,size,user):
        if not self.resource_ready:
            return super().on_code(uc,address,size,user)
        result=0
        event=None
        if address==EXEC-552 and self.read(self.a(1),17)==b"diskfont.library\0":
            assert self.d(0)==0 and not self.disk_live
            self.disk_live=True;result=self.DISK;event="disk_open"
        elif address==self.DISK-30:
            assert self.disk_live and not self.font_live
            attr=self.a(0)
            assert self.read(self.get(attr),11)==b"topaz.font\0"
            assert self.read(attr+4,4)==pack(">HBB",8,0,0)
            self.font_live=True;result=self.FONT;event="font_open"
        elif address==EXEC-414 and self.a(1)==self.DISK:
            assert self.disk_live
            self.disk_live=False;event="disk_close"
        elif address==GFX-78:
            assert self.font_live and self.a(1)==self.FONT
            self.font_live=False;event="font_close"
        elif address==EXEC-534 and self.a(1) in (
                self.font_bank,self.font_bank+23+len(self.font_payload)):
            result=4;event="font_type"
        elif address==EXEC-684 and self.d(1)==0x10003:
            assert not self.copy_live and self.d(0)==len(self.font_payload)
            self.copy_live=True;self.stripped=False
            uc.mem_write(self.COPY,bytes(len(self.font_payload)))
            result=self.COPY;event="font_alloc"
        elif address==EXEC-624 and self.a(1)==self.COPY:
            assert self.copy_live and self.a(0)==self.font_bank+24
            assert self.d(0)==len(self.font_payload)
            uc.mem_write(self.COPY,self.read(self.a(0),self.d(0)))
            event="font_copy"
        elif address==GFX-822:
            assert self.copy_live and not self.stripped and self.a(0)==self.COPY+24
            self.stripped=True;self.put32(self.a(0)+14,0);event="font_strip"
        elif address==EXEC-690 and self.a(1)==self.COPY:
            assert self.copy_live and self.stripped
            self.copy_live=False;event="font_free"
        elif address==EXEC-198 and self.d(1)==0x10002:
            assert self.d(0)==72 and not self.cursor_live
            self.cursor_live=True;uc.mem_write(self.CURSOR,bytes(72))
            result=self.CURSOR;event="cursor_alloc"
        elif address==INTUI-270:
            assert self.cursor_live and self.a(0)==WINDOW and self.a(1)==self.CURSOR
            assert tuple(self.d(i) for i in range(4))==(16,16,0,0)
            self.hidden=True;event="cursor_hide"
        elif address==INTUI-60:
            assert self.a(0)==WINDOW
            self.hidden=False;event="cursor_show"
        elif address==EXEC-210 and self.a(1)==self.CURSOR:
            assert self.cursor_live and not self.hidden and self.d(0)==72
            assert "window_close" in self.resource_trace
            self.cursor_live=False;event="cursor_free"
        else:
            if address==INTUI-72:
                assert not self.hidden
                self.resource_trace.append("window_close")
            elif address==INTUI-66:
                assert not any((self.font_live,self.disk_live,self.copy_live,self.cursor_live)), (\
                    "live font/cursor at CloseScreen",self.font_live,self.disk_live,\
                    self.copy_live,self.cursor_live,self.resource_trace)
                self.resource_trace.append("screen_close")
            return super().on_code(uc,address,size,user)
        self.resource_trace.append(event)
        self.volatile(uc,result)


def resource_tests(image,info,placement):
    count=0
    for kind in ("disk","bank"):
        for end in (False,True):
            for show in (False,True):
                m=ResourceLifecycle(image,info,placement)
                m.select_font(kind)
                m.cursor(0)
                if show:
                    m.cursor(1)
                before=m.read(m.font_bank,24+len(m.font_payload))
                m.close_once(end=end)
                assert not any((m.font_live,m.disk_live,m.copy_live,m.cursor_live,m.hidden))
                for off in (0x5302,0x56fa,0x666c):
                    assert m.read(m.core+off,8)==bytes(8)
                assert m.read(m.font_bank,24+len(m.font_payload))==before
                trace=m.resource_trace
                for event in ("cursor_alloc","cursor_hide","cursor_free","window_close","screen_close"):
                    assert trace.count(event)==1,(event,trace)
                assert trace.index("cursor_free")>trace.index("window_close")
                expected=("font_close",) if kind=="disk" else ("font_strip","font_free")
                for event in expected:
                    assert trace.count(event)==1 and trace.index(event)<trace.index("screen_close")
                if kind=="bank":
                    assert trace.index("font_strip")<trace.index("font_free")
                    assert "font_close" not in trace
                else:
                    assert "font_free" not in trace
                count+=1
                print("G14_RESOURCE_CASE_PASS",placement,kind,end,show,trace,flush=True)
                del m
                gc.collect()
    assert count==8
    print("G14_ALPHA26_RESOURCE_LIFECYCLE_PASS",placement,count,
          "actual public Close/End; OS font/cursor resources mocked",flush=True)



def coexist_tests(image,info,placement):
    """Regression: 64 real Bob entries, Sprite, RGB24 and font/cursor
    remain owned until the real public Close or AMOS End callback."""
    from test_m19_g4_sprite_bob_active_cpu import BobView, painted, BOB_BANK
    for kind,end,geometry in (("disk",False,(320,256)),("bank",True,(352,288))):
        m=ResourceLifecycle(image,info,placement,geometry)
        m.select_font(kind)
        m.cursor(0)
        font_before=m.read(m.font_bank,24+len(m.font_payload))
        pointer=m.os_pointer()
        sprite_bank=m.bank(29)
        assert m.bynum(BOB_BANK)==0
        assert m.bob_token("aga bob bank",BOB_BANK)==1
        assert m.bob_token("get aga bob",17,(20,9,4,1))==1
        assert m.bob_token("make aga bob mask",0,(1,))==1
        im=m.bank_image(BOB_BANK)
        views=[]
        before=m.page(0),m.page(1)
        for n in range(1,65):
            x,y=9+(n*17)%260,12+(n*11)%225
            assert m.set_bob(n,x,y)==1
            views.append(BobView(im,x,y))
        assert m.set_bob(65,150,128)==0
        bob_bank=m.bank(BOB_BANK)
        m.bands=list(m.bands)+[(230,0,0x9835d2)]
        if geometry[1]>256:
            m.bands.append((256,0,0x16cade))
        m.prepare_rgb()
        assert m.copper_call("on")==["make","rethink"]
        m.mirror_verified()
        m.check_merge()
        assert m.sprite(n=17,image=1,x=96,y=80)==1
        m.published(2,1,96,80)
        m.copper_call("off",want=0)
        for page in (1,0):
            assert m.bob_token("aga bob update")==1
            assert m.page(page)==painted(before[page],views,m.stride,m.screen)
            assert m.bob_token("aga swap")==1
            m.mirror_verified()
        m.check_merge()
        # Do not manually release any of these resources first.
        m.close_once(end=end)
        assert not any((m.font_live,m.disk_live,m.copy_live,m.cursor_live,m.hidden))
        assert all(m.read(m.core+off,8)==bytes(8) for off in (0x5302,0x56fa,0x666c))
        assert m.os_pointer()==pointer and m.bank(29)==sprite_bank and m.bank(BOB_BANK)==bob_bank
        assert m.read(m.font_bank,24+len(m.font_payload))==font_before
        print("G14_FONT_END_COEXIST_PASS",placement,kind,end,geometry,
              "64 Bobs, two pixel-exact pages, live Sprite/RGB24/font/cursor, cleanup",flush=True)
        del m
        gc.collect()


def mixed_regression(image,info):
    import test_m19_g015_alpha26_g4_mixed_cpu as mixed
    mixed.run(image,info)


def copper_regression(image,info):
    import test_m19_g015_alpha26_g6_capacity_cpu as copper
    copper.run(image,info)


def main(suites=None):
    # Other exact-alpha26 suites may reuse the same authenticated source
    # fixture without duplicating or weakening the provenance checks.
    if suites is None:
        suites = {"screen": screen_tests, "sprite": sprite_tests,
                  "cleanup-runtime": lambda image,info: resource_tests(image,info,"runtime"),
                  "cleanup-direct": lambda image,info: resource_tests(image,info,"direct"),
                  "coexist-runtime": lambda image,info: coexist_tests(image,info,"runtime"),
                  "coexist-direct": lambda image,info: coexist_tests(image,info,"direct"),
                  "mixed": mixed_regression, "copper": copper_regression}
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("vasm","alpha14","alpha20","alpha22","alpha23","alpha24",
                 "receipt","bobs_unit","sprite_unit","active"):
        p.add_argument("--"+name.replace("_","-"),type=Path,required=True)
    p.add_argument("--suite",choices=tuple(suites),required=True)
    p.add_argument("--font-end-candidate",action="store_true")
    a = p.parse_args()
    receipt = json.loads(a.receipt.read_text("ascii"))
    with TemporaryDirectory(prefix="g14_alpha26_") as folder:
        base,info,_ = build_alpha25(
            a.vasm.resolve(),a.alpha14.resolve(),a.alpha20.read_bytes(),
            a.alpha22.read_bytes(),a.alpha23.read_bytes(),a.alpha24.read_bytes(),
            Path(folder))
    bobs,sprite = a.bobs_unit.read_bytes(),a.sprite_unit.read_bytes()
    p2e = candidate(base,receipt,bobs,sprite)
    raw = a.active.read_bytes()
    assert len(raw) == 201184 and sha256(raw).hexdigest() == ALPHA26
    tok,parts,title = unpack_ap20(raw)
    oldtok,oldparts,oldtitle = unpack_ap20(p2e)
    assert (tok,parts) == (oldtok,oldparts)
    assert title == oldtitle.replace(b"alpha.25",b"alpha.26")
    assert repack_ap20(raw,tok,parts,oldtitle) == p2e
    assert sha256(p2e).hexdigest() == P2E_SHA
    info = dict(info)
    labels = receipt["source_labels"]
    assert info["bob_context_delta"] == P2D_CONTEXT_DELTA == 61192
    assert info["bob_prefix"] == P2D_BASE == 7038
    info["bob_callbacks"] = {k:P2D_BASE+labels[v] for k,v in CALLBACKS.items()}
    info["bob_at"] = unpack_from(">H",sprite,len(sprite)-4)[0]
    assert info["bob_at"]+34 == 62976
    info["bob_tail_start"] = 62976
    info["bob_unit_bytes"] = len(bobs)
    assert len(info["bob_callbacks"]) == 5 and len(parts) == 260
    print("G14_ALPHA26_SOURCE_EXACT_AP20_PASS",ALPHA26,
          "all 260 units and token bytes; only title changed from P2e",flush=True)
    target = raw
    if a.font_end_candidate:
        from m19_g015_alpha27_font_end_source import link
        target = link(raw,p2e,a.alpha14.read_bytes(),a.vasm)
        assert target == link(raw,p2e,a.alpha14.read_bytes(),a.vasm)
    # P2h's source receipt is pinned to P2e; the candidate overlay proves
    # all BOBS/Sprite code, stubs and callback metadata remain unchanged.
    def close_receipt(image,metadata):
        assert image == target
        positive_entry_receipt(p2e,metadata,receipt)
    with patch.object(shared,"PIN",PIN), \
         patch.object(active_bobs,"entry_receipt",close_receipt):
        suites[a.suite](target,info)
    assert a.active.read_bytes() == raw
    print("G14_ALPHA27_TARGETED_CPU_PASS" if a.font_end_candidate
          else "G14_ALPHA26_TARGETED_CPU_PASS",a.suite,
          sha256(target).hexdigest(),flush=True)


if __name__ == "__main__":
    main()
