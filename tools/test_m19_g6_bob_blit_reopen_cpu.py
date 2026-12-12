#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Reproduce the exact alpha.19 ERR262 lifecycle with native AP20 CPU calls.

A single VM keeps the native End slots, registries and state across actual
public Close/Open/DB. Only the OS bitmap objects and AMOS Erase boundary
are modeled anew; no write to callback/state fields to repair a result.
The captured stripe and full planar output are independent oracles.
"""
import argparse
import gc
import json
from hashlib import sha1, sha256
from pathlib import Path
from struct import pack, unpack_from

from unicorn import UC_HOOK_CODE
from audit_ap20 import walk_tokens
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import RBSR, unpack_ap20
from m19_g6_bob_blit_end_source import ALPHA19_SHA, BOB_GROUP, link, VERSION
from test_m19_g5_bob_geometry_cpu import GeometryBobs, set_pixel, read_agbo
from test_m19_g4_sprite_bob_active_cpu import (
    BobView, painted, CANARY, BM0, BM1, SB0, SB1, DB, SAFE, DISP,
    STATE, STUBS, AMOS, WINDOW, HEAD,
)
from test_m19_s2d_public_display_gate_a import VP
from test_m19_s1p1c_pipeline import SCREEN, COLORMAP
from test_m19_s1p1c_amos_bank_commit import CUR_BANKS
import test_m19_g5_bob_geometry_link as previous

BANK = 24
TRACE = ("public_blit_arm", "program_end_arm_entry", "public_blit_unwind",
         "b8_b7_arm_end_nodraw_entry", "safe_bank_blit_entry",
         "private_bob_blit_entry", "b7_end_entry",
         "b8_b7_end_trampoline_entry")


class ReopenBobs(GeometryBobs):
    def __init__(self, image, info, geometry, placement):
        super().__init__(image, info, placement, 320, 200, 16)
        tokens, groups, _ = unpack_ap20(image)
        row, = [r for r in walk_tokens(tokens)
                if r["name"] == "aga bob blit" and r["signature"]]
        index = row["function"]
        stub = groups[index]
        group, offset = unpack_from(">HH", stub, 2)
        assert stub[:2] == RBSR and group == BOB_GROUP
        if placement == "runtime":
            pc = self.bob_base - sum(map(len, groups[index:group]))
            delta = self.bob_base - pc - 2
            assert index < group and -32768 <= delta <= 32767
            raw = pack(">Hh", 0x6100, delta) + stub[4:]
        else:
            pc = STUBS + 0x1800
            raw = pack(">HIH", 0x4eb9, self.bob_base, offset) + b"\x4e\x75"
        self.uc.mem_write(pc, raw)
        self.uc.ctl_remove_cache(0, 0x400000)
        self.bob_entries["aga bob blit"] = pc
        self.symbols = geometry["symbols"]
        self.trace = []
        for name in TRACE:
            entry = self.bob_base + self.symbols[name]
            self.uc.hook_add(UC_HOOK_CODE, self.observe, user_data=name,
                             begin=entry, end=entry)

    def observe(self, uc, address, size, name):
        self.trace.append(name)

    def callback(self, name):
        address = self.bob_base + self.symbols[name]
        return address, address

    def close_screen(self):
        self.bob_token("aga screen close")
        assert self.get(STATE) == 0 and self.get(STATE+32) == 0
        assert not self.bob_allocations and not self.db_live and not self.pending_blit
        assert sorted(self.closed_buffers) == [SB0, SB1]
        assert sorted(self.closed_ports) == [SAFE, DISP]

    def erase_bank(self):
        # Model only AMOS Erase, equivalent to its list unlink/free;
        # the previous native Close must have released all Chip copies.
        assert not self.bob_allocations
        node = self.bynum(BANK)
        assert node and node in self.allocations
        previous_link = self.get(CUR_BANKS)
        while self.get(previous_link) != node:
            previous_link = self.get(previous_link)
            assert previous_link
        self.put32(previous_link, self.get(node))
        self.allocations.pop(node)
        self.freed.append(node)
        assert self.bynum(BANK) == 0

    def reopen(self, width, height, colors, mode, padding=0):
        assert self.get(STATE) == 0 and not self.db_live
        assert not self.bob_allocations and self.queue == {SAFE: 0, DISP: 0}
        callbacks = self.callbacks()
        # OS fixture only. Never reinitialize private State or Bob roots.
        self.screen_w, self.screen_h = width, height
        self.nplanes = colors.bit_length()-1
        assert 1 << self.nplanes == colors
        self.stride = 2*((width+15)//16) + padding
        self.plane_bytes = self.stride*height
        assert self.plane_bytes + len(CANARY) < 0x20000
        self.pages = [tuple(0x600000 + (page*8+p)*0x20000
                            for p in range(self.nplanes)) for page in range(2)]
        self.put16(VP+24, width)
        self.put16(VP+26, height)
        self.put16(COLORMAP+2, colors)
        for page, bitmap in enumerate((BM0, BM1)):
            self.uc.mem_write(bitmap, pack(">HHBBH", self.stride, height,
                                           0, self.nplanes, 0)+bytes(32))
            for p, pointer in enumerate(self.pages[page]):
                self.put32(bitmap+8+4*p, pointer)
                self.uc.mem_write(pointer, bytes(self.plane_bytes)+CANARY)
        self.buffer_calls = self.port_calls = 0
        self.closed_buffers.clear()
        self.closed_ports.clear()
        assert self.bob_token("aga screen open", mode, (colors,height,width)) == 1
        assert self.get(STATE) == SCREEN and self.get(STATE+36) == WINDOW
        assert tuple(self.get(STATE+off) for off in (12,16,20,28)) == (
            width,height,colors,self.nplanes)
        assert self.bob_token("aga double buffer") == 1
        assert self.get(STATE+32) == DB
        assert self.read(DB,24) == pack(">6I",SB0,SB1,0,SAFE,DISP,0)
        # Reopening must not simulate an AMOS Init. Record the true slots.
        print("G6_REOPEN_CALLBACKS", hex(callbacks[0]),
              hex(self.callbacks()[0]), width,height,colors,self.stride,flush=True)

    def capture(self):
        assert self.bynum(BANK) == 0
        for y in range(16):
            for x in range(16):
                set_pixel(self,self.back(),17+x,17+y,x & 1)
                set_pixel(self,self.back(),208+x,17+y,0)
        assert self.bob_token("aga bob bank",BANK) == 1
        assert len(self.bank_bytes(BANK)) == 32
        assert self.bob_token("get aga bob",32,(32,17,17,1)) == 1
        raw = self.bank_bytes(BANK)
        im = read_agbo(raw)[1][1]
        assert len(raw) == 72+32*self.nplanes
        assert (im.width,im.height,im.depth,im.stride,im.mask) == (
            16,16,self.nplanes,2,None)
        assert im.planes == b"\x55\x55"*16 + bytes(32*(self.nplanes-1))
        return im

    def blit(self, im, want, *, expect_unwind=False):
        before = self.page(0),self.page(1)
        back = self.back()
        bank = self.bank_bytes(BANK)
        callbacks = self.callbacks()
        paints = len(self.paint_blits)
        self.trace.clear()
        actual = self.bob_token("aga bob blit",17,(208,1))
        print("G6_BLIT_TRACE",self.screen,self.nplanes,
              "callback",hex(callbacks[0]),"rc",actual,"trace",self.trace,flush=True)
        assert actual == want, ("one-shot rc",actual,want,self.trace)
        assert self.bank_bytes(BANK) == bank and self.back() == back
        assert self.page(1-back) == before[1-back] and not self.pending_blit
        assert len(self.paint_blits)-paints == want
        if want:
            assert self.page(back) == painted(before[back],(BobView(im,208,17),),
                                               self.stride,self.screen)
            assert "private_bob_blit_entry" in self.trace
            assert "public_blit_unwind" not in self.trace
        else:
            assert self.page(back) == before[back]
            assert self.callbacks() == callbacks
            assert "private_bob_blit_entry" not in self.trace
            if expect_unwind:
                assert "public_blit_arm" in self.trace
                assert "public_blit_unwind" in self.trace
        return actual


def cycle(image,info,geometry,placement,*,fixed,colors=2,padding=0):
    m = ReopenBobs(image,info,geometry,placement)
    im = m.capture()
    m.blit(im,1)
    assert m.set_bob(64,240,17) == 1
    assert (m.bob_token("aga i bob",64),m.bob_token("aga x bob",64),
            m.bob_token("aga y bob",64)) == (1,240,17)
    assert m.callbacks() == m.callback("b7_end_entry")
    assert m.bob_token("aga bob update") == 1
    assert m.callbacks() == m.callback("b8_b7_end_trampoline_entry")
    assert m.bob_token("aga swap") == 1
    assert m.bob_token("aga bob off",64) == 1
    assert m.bob_token("aga i bob",64) == -32769
    m.close_screen()
    assert m.callbacks() == m.callback("b7_end_entry")
    m.erase_bank()
    m.reopen(640 if colors==2 else 320,256 if colors==2 else 200,
             colors,0x29000 if colors==2 else 0x21000,padding)
    im = m.capture()
    assert m.callbacks() == m.callback("b7_end_entry")
    m.blit(im,int(fixed),expect_unwind=not fixed)
    if not fixed:
        assert "program_end_arm_entry" in m.trace
        assert "safe_bank_blit_entry" not in m.trace
        assert not m.bob_allocations
    else:
        assert "b8_b7_arm_end_nodraw_entry" in m.trace
        assert m.callbacks() == m.callback("b7_end_entry")
        # Follow the same public persistent sequence at the new depth.
        assert m.set_bob(64,240,17) == 1
        assert m.bob_token("aga bob update") == 1
        assert m.bob_token("aga swap") == 1
        assert m.bob_token("aga bob off",64) == 1
    m.close_screen()
    m.erase_bank()
    print("G6_ERR262_CYCLE_PASS",placement,colors,"fixed",fixed,
          "reopen same VM",flush=True)
    del m
    gc.collect()


def callback_cases(image,info,geometry,placement,*,fixed):
    # Control: a second one-plane screen with NO prior Bob SET/Update.
    # This separates depth from the callback lifecycle.
    m = ReopenBobs(image,info,geometry,placement)
    m.close_screen()
    m.reopen(640,256,2,0x29000)
    im = m.capture()
    m.blit(im,1)
    assert m.set_bob(64,240,17) == 1
    assert m.callbacks() == m.callback("b7_end_entry")
    m.blit(im,int(fixed),expect_unwind=not fixed)
    assert m.bob_token("aga bob update") == 1
    assert m.callbacks() == m.callback("b8_b7_end_trampoline_entry")
    assert m.bob_token("aga swap") == 1
    # Active B8 hook must survive the one-shot call, not be downgraded.
    m.blit(im,int(fixed),expect_unwind=not fixed)
    assert m.callbacks() == m.callback("b8_b7_end_trampoline_entry")
    if fixed:
        # Explicit foreign/half-patched callback injections. Restore the
        # exact owned slots only for cleanup; never assert success on them.
        owned = m.callbacks()
        foreign = AMOS+0x100
        for pair in ((foreign,foreign),(owned[0],foreign)):
            m.put32(AMOS+0x1cc,pair[0])
            m.put32(AMOS+0x1d0,pair[1])
            m.blit(im,0,expect_unwind=True)
            assert m.callbacks()==pair
        m.put32(AMOS+0x1cc,owned[0])
        m.put32(AMOS+0x1d0,owned[1])
    # End must release all B8 and staged allocations, not just Close.
    callback = m.callbacks()[0]
    m.native_call(callback,preserve_all=True)
    assert m.get(STATE)==0 and not m.bob_allocations and not m.db_live
    print("G6_ERR262_CALLBACK_CASES_PASS",placement,"fixed",fixed,flush=True)
    del m
    gc.collect()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm",required=True,type=Path)
    parser.add_argument("--reference-alpha14",required=True,type=Path)
    parser.add_argument("--candidate",required=True,type=Path)
    args=parser.parse_args()
    image=args.candidate.read_bytes()
    assert sha256(image).hexdigest()==ALPHA19_SHA
    assert sha256(args.reference_alpha14.read_bytes()).hexdigest()==previous.ACTIVE_SHA
    parent,report=previous.build(args.vasm,args.reference_alpha14,return_image=True)
    assert sha256(parent).hexdigest()==report["sha256"]==previous.EXPECTED_SHA
    old_tokens,old_groups,_=unpack_ap20(parent)
    tokens,groups,_=unpack_ap20(image)
    assert tokens==old_tokens and list(map(len,groups))==list(map(len,old_groups))
    assert report["bob_group"]==BOB_GROUP and report["sprite_group"]==202
    assert groups[202]==old_groups[202] and groups[BOB_GROUP][5220:]==old_groups[BOB_GROUP][5220:]
    geometry=dict(report["bob_geometry_source"])
    assert sha256(old_groups[BOB_GROUP]).hexdigest()==geometry["bob_sha256"]
    geometry["bob_sha256"]=sha256(groups[BOB_GROUP]).hexdigest()
    info=previous.model_info(parent,report,args.vasm,args.reference_alpha14)

    # Demand the actual old binary reproduce the refusal before accepting
    # a repair. Two placements; same screen depth and fresh 1-plane control.
    for placement in ("runtime","direct"):
        cycle(image,info,geometry,placement,fixed=False)
        cycle(image,info,geometry,placement,fixed=False,colors=16,padding=2)
        callback_cases(image,info,geometry,placement,fixed=False)
    print("G6_ERR262_BASELINE_REPRODUCED",ALPHA19_SHA,flush=True)

    candidate=link(image,geometry)
    assert link(image,geometry)==candidate
    for placement in ("runtime","direct"):
        cycle(candidate,info,geometry,placement,fixed=True)
        cycle(candidate,info,geometry,placement,fixed=True,colors=16,padding=2)
        callback_cases(candidate,info,geometry,placement,fixed=True)
    print("G6_ERR262_FIXED_REOPEN_PASS",sha256(candidate).hexdigest(),flush=True)
    _,fixed_groups,_=unpack_ap20(candidate)
    geometry["bob_sha256"]=sha256(fixed_groups[BOB_GROUP]).hexdigest()
    fixed_report=dict(report,sha256=sha256(candidate).hexdigest())
    # Reuse the exact existing 967 Bob/Sprite checks on the repaired image.
    cpu=previous.helpers.CPU(candidate,fixed_report)
    counts=dict(helpers=sum(fn(cpu) for fn in (
        previous.helpers.test_display,previous.helpers.test_hidden_y,
        previous.helpers.test_normalize,previous.helpers.test_intersect,
        previous.helpers.test_descriptor)))
    del cpu
    counts["pointer"]=previous.pointer_run(candidate,fixed_report)
    counts["limits"]=previous.limits_run(candidate,info,geometry)
    counts["geometry_cycles"]=previous.geometry_run(candidate,info)
    gc.collect()
    counts["resolver"]=previous.resolver_run(candidate,info)
    counts["active"]=previous.active_run(candidate,info)
    counts["transactions"]=previous.transactions(candidate,info)
    counts["commands"]=previous.commands_run(candidate,info)
    counts["lifecycle"]=previous.lifecycle_run(candidate,info)
    counts["mixed"]=previous.mixed_run(candidate,info)
    assert counts==dict(helpers=322,pointer=68,limits=142,geometry_cycles=2,
                         resolver=380,active=2,transactions=25,commands=6,
                         lifecycle=18,mixed=2)
    receipt=dict(bytes=len(candidate),sha256=sha256(candidate).hexdigest(),
                 version=VERSION,parent=ALPHA19_SHA,
                 git_blob=sha1(b"blob "+str(len(candidate)).encode()+b"\0"+candidate).hexdigest(),
                 regressions=counts,installed=False,gate_b_c_d="NOT RUN")
    print("G6_ERR262_RAM_RECEIPT",json.dumps(receipt,sort_keys=True),flush=True)
    # Exact receipt, not a second deliverable Lib.
    import base64
    for offset in range(0,len(candidate),1536):
        print("G6_ERR262_PAYLOAD",offset//1536,
              base64.b64encode(candidate[offset:offset+1536]).decode("ascii"),flush=True)


if __name__=="__main__":
    main()
