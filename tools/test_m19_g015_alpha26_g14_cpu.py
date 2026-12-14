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


def main(suites=None):
    # Other exact-alpha26 suites may reuse the same authenticated source
    # fixture without duplicating or weakening the provenance checks.
    if suites is None:
        suites = {"screen": screen_tests, "sprite": sprite_tests}
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("vasm","alpha14","alpha20","alpha22","alpha23","alpha24",
                 "receipt","bobs_unit","sprite_unit","active"):
        p.add_argument("--"+name.replace("_","-"),type=Path,required=True)
    p.add_argument("--suite",choices=tuple(suites),required=True)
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
    # P2h's source receipt is pinned to P2e's title; all native units above
    # were proved equal to alpha.26 before running the exact active image.
    def close_receipt(image,metadata):
        assert image == raw
        positive_entry_receipt(p2e,metadata,receipt)
    with patch.object(shared,"PIN",PIN), \
         patch.object(active_bobs,"entry_receipt",close_receipt):
        suites[a.suite](raw,info)
    assert a.active.read_bytes() == raw
    print("G14_ALPHA26_TARGETED_CPU_PASS",a.suite,flush=True)


if __name__ == "__main__":
    main()
