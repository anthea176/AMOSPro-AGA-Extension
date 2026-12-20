#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P3B DBState owner lifecycle in actual MC68020 AP20 CORE code.

Execute public Aga Screen Open, Double Buffer, Screen Close and native End
in two modeled relocated
placements. OS allocators, screen objects, messages and DMA are mocked.
Checks the real pre-publication rollback, retry, final FreeVec owner, and
bounded pending Safe/Disp refusal. Does not claim actual AMOS/WinUAE proof.
"""
import argparse
from pathlib import Path
from struct import pack
from collections import Counter

from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.m68k_const import UC_CPU_M68K_M68020, UC_M68K_REG_PC, UC_M68K_REG_SR

import build_primitives_in_memory as builder
from audit_ap20 import walk_tokens
from compiler_relocation import unpack_ap20
from test_m5_generic import AR, DR, AMOS, EXEC, GFX, INTUI, STACK, STOP
from test_m19_g015_alpha26_g12_cpu import route

SCREEN = 0x56000
WINDOW = 0x5a000
TASK = 0x5b000
COLORMAP = 0x5c000
ARGS = 0x5d000
SB = (0x57000, 0x57100)
INFO = (0x58000, 0x58100)
PORT = (0x59000, 0x59100)
HEAP = 0x800000
CANARY = b"OWNER!!!"
PUBLIC = 0x10001
CHIP = 0x80000003


def capacity(w, h):
    return 2*((min(w, 1024)+15)//16)*min(h, 1024) if w > 0 and h > 0 else 0


class OwnerMachine:
    def __init__(self, parts, rows, layout, w, h):
        self.uc = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
        self.uc.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.uc.mem_map(0, 0x1000000)
        self.base = 0x400000 if layout == "runtime" else 0x420000
        self.state = self.base + 0x1c2
        self.uc.mem_write(self.base, parts[145])
        self.close_base = self.base + 0x20000
        self.uc.mem_write(self.close_base,parts[248])
        for n,name in enumerate(("aga double buffer","aga screen open","aga screen close")):
            entry, group, offset = route(parts,rows,name)
            base = self.base if group==145 else self.close_base
            assert group in (145,248)
            pc = base-0x1000+n*0x20
            stub = (pack(">HhHH",0x6100,base-pc-2,offset,0x4e75)
                    if layout == "runtime"
                    else pack(">HIHH",0x4eb9,base,offset,0x4e75))
            self.uc.mem_write(pc,stub)
            setattr(self,("open_pc","screen_pc","close_pc")[n],pc)
        self.put(4, EXEC)
        self.put(AMOS+456, self.state)
        self.put(AMOS+460, self.base+0x5a)
        self.put(AMOS+464, self.base+0x5a)
        self.uc.mem_write(STOP, b"\x4e\x71")
        self.alloc = {}
        self.reg_alloc = {}
        self.named = 0
        self.forbid = False
        self.alloc_order = []
        self.free_order = []
        self.heap = HEAP
        self.buffers = set()
        self.ports = set()
        self.events = []
        self.fail = None
        self.counts = Counter()
        self.ready = True
        self.pending_dma = False
        for base, offsets in ((EXEC, (-684, -690, -666, -672, -372, -414,
                                          -552,-132,-138,-294,-594,-600,-576,-606,-570,-534)),
                              (INTUI, (-768, -774, -66,-612,-204,-72)),
                              (GFX, (-228, -270,-708,-900))):
            self.uc.mem_write(base+16,pack(">HHH",1100,0,40))
            for off in offsets:
                self.uc.mem_write(base+off, b"\x4e\x75")
        self.uc.hook_add(UC_HOOK_CODE, self.os_call, begin=0x1f000, end=0x26fff)
        self.uc.hook_add(UC_HOOK_MEM_WRITE, self.guard_write, begin=HEAP-8, end=0xdfffff)
        self.uc.mem_write(EXEC+0x128,pack(">H",2))
        self.uc.mem_write(GFX+236,b"\x0c")
        self.screen(w,h)

    def put(self, address, value):
        self.uc.mem_write(address, pack(">I", value & 0xffffffff))

    def get(self, address):
        return int.from_bytes(self.uc.mem_read(address,4), "big")

    def d(self, n):
        return self.uc.reg_read(DR[n])

    def a(self, n):
        return self.uc.reg_read(AR[n])

    def screen(self, w, h):
        """OS screen fixture: no DBState allocation/publication by host."""
        assert not self.get(self.state+32) and not self.alloc and not self.buffers and not self.ports
        self.w, self.h = w, h
        self.counts.clear()
        self.uc.mem_write(SCREEN,bytes(512))
        self.put(SCREEN+48,COLORMAP)
        self.uc.mem_write(SCREEN+44+24,pack(">HH",w,h))
        self.uc.mem_write(COLORMAP,bytes(256))
        self.uc.mem_write(COLORMAP+2,pack(">H",16))
        for sb, dbi in zip(SB, INFO):
            self.put(sb, 0)
            self.put(sb+4, dbi)
            self.uc.mem_write(dbi, bytes(80))
        assert self.call(self.screen_pc,args=(0x21000,16,h,w))==1, ("screen open",w,h)
        assert self.get(self.state)==SCREEN
        self.counts.clear()

    def check_canary(self, ptr, n):
        assert self.uc.mem_read(ptr-8,8) == CANARY
        assert self.uc.mem_read(ptr+n,8) == CANARY

    def guard_write(self, uc, access, addr, size, value, user):
        assert any(p <= addr and addr+size <= p+n for p,(n,_) in (self.alloc | self.reg_alloc).items()), (
            "out-of-owner/UAF", hex(addr), size)

    def os_call(self, uc, address, size, user):
        self.counts[address] += 1
        attempt = self.counts[address]
        self.events.append(address)
        r = 0
        injected = self.fail == (address, attempt)
        if address == EXEC-684 and self.d(0)==0x6b0:
            assert self.d(1)==PUBLIC and not self.named
            n=self.d(0)
            r=self.heap
            self.heap+=(n+63)&~15
            self.reg_alloc[r]=(n,PUBLIC)
            uc.mem_write(r,bytes(n))
        elif address == EXEC-690 and self.a(1) in self.reg_alloc:
            del self.reg_alloc[self.a(1)]
        elif address == EXEC-132:
            assert not self.forbid
            self.forbid=True
        elif address == EXEC-138:
            assert self.forbid
            self.forbid=False
        elif address == EXEC-294:
            assert self.a(1)==0
            r=TASK
        elif address == EXEC-594:
            assert self.forbid
            r=self.named
        elif address == EXEC-600:
            assert self.forbid and not self.named
            self.named=self.a(1)
            uc.mem_write(self.named+8,b"\x0f")
            uc.mem_write(self.named+14,bytes(2))
            self.put(self.named+40,0)
            uc.mem_write(self.named+44,b"\xff\xff")
        elif address == EXEC-576:
            assert self.forbid and self.a(0)==self.named
            self.put(self.named+40,TASK)
            uc.mem_write(self.named+14,b"\x00\x01")
            uc.mem_write(self.named+44,bytes(2))
            r=1
        elif address == EXEC-606:
            assert self.forbid and self.a(1)==self.named
            self.named=0
        elif address == EXEC-570:
            assert self.forbid and self.get(self.a(0)+40)==TASK
            self.put(self.a(0)+40,0)
            uc.mem_write(self.a(0)+14,bytes(2))
            uc.mem_write(self.a(0)+44,b"\xff\xff")
        elif address == EXEC-534:
            r=1
        elif address == EXEC-552:
            name=bytes(uc.mem_read(self.a(1),32)).split(b"\0")[0]
            r={b"graphics.library":GFX,b"intuition.library":INTUI}[name]
        elif address == INTUI-612:
            r=SCREEN
        elif address == INTUI-204:
            uc.mem_write(WINDOW,bytes(128))
            self.put(WINDOW+46,SCREEN)
            r=WINDOW
        elif address == INTUI-72:
            assert self.a(0)==WINDOW
        elif address in (GFX-708,GFX-900):
            pass
        elif address == EXEC-684:
            n, flags = self.d(0), self.d(1)
            assert self.a(6) == EXEC
            assert not self.get(self.state+32), "DBState published before allocation"
            if attempt == 1:
                assert (n, flags) == (52, PUBLIC)
                assert not self.buffers and not self.ports
            else:
                assert attempt == 2 and (n,flags) == (52+capacity(self.w,self.h),CHIP)
                assert self.buffers == set(SB) and self.ports == set(PORT)
                assert len(self.alloc) == 1
            if not injected:
                r = self.heap
                self.heap += (n+63)&~15
                self.alloc_order.append(r)
                self.alloc[r] = (n,flags)
                uc.mem_write(r-8,CANARY+(bytes(n) if flags & 0x10000 else b"\xa7"*n)+CANARY)
        elif address == EXEC-690:
            ptr = self.a(1)
            assert self.a(6) == EXEC and ptr in self.alloc
            n, flags = self.alloc.pop(ptr)
            self.check_canary(ptr,n)
            self.free_order.append(ptr)
            if self.get(self.state+32):
                assert self.get(self.state+32) == ptr and not self.buffers and not self.ports
                assert self.get(ptr+20)==0
                assert not self.pending_dma
            else:
                assert flags == PUBLIC
            uc.mem_write(ptr,b"\xce"*n)
        elif address == EXEC-666:
            assert self.a(6) == EXEC
            if not injected:
                r = PORT[attempt-1]
                self.ports.add(r)
        elif address == EXEC-672:
            assert self.a(6) == EXEC and self.a(0) in self.ports
            self.ports.remove(self.a(0))
        elif address == INTUI-768:
            assert self.a(6) == INTUI and self.a(0) == SCREEN and self.a(1) == 0
            assert self.d(0) == attempt
            if not injected:
                r = SB[attempt-1]
                self.buffers.add(r)
                if self.fail == ("dbi", attempt):
                    self.put(r+4, 0)
        elif address == INTUI-774:
            assert self.a(6) == INTUI and self.a(0) == SCREEN and self.a(1) in self.buffers
            assert not self.pending_dma
            self.buffers.remove(self.a(1))
        elif address == EXEC-372:
            assert self.a(6) == EXEC and self.a(0) in self.ports
            if self.ready:
                r = self.a(0)+0x200
        elif address == GFX-228:
            assert self.a(6) == GFX
            self.pending_dma = False
        elif address == GFX-270:
            assert self.a(6) == GFX
        elif address == INTUI-66:
            assert self.a(6) == INTUI and self.a(0) == SCREEN
            assert not self.alloc and not self.buffers and not self.ports
            r = 1
        elif address == EXEC-414:
            assert self.a(6) == EXEC and self.a(1) in (GFX,INTUI)
        else:
            raise AssertionError(("unexpected OS vector",hex(address)))
        uc.reg_write(DR[0],r)
        for reg in (DR[1],AR[0],AR[1]):
            uc.reg_write(reg,0xdeadbeef)

    def call(self, pc, end=False, args=()):
        for i,reg in enumerate(DR+AR[:7]):
            self.uc.reg_write(reg,0x61230000+i)
        self.uc.reg_write(AR[5],AMOS)
        self.uc.reg_write(AR[3],ARGS)
        if args:
            self.uc.reg_write(DR[3],args[0])
            for i,arg in enumerate(args[1:]): self.put(ARGS+4*i,arg)
        saved = {reg:self.uc.reg_read(reg) for reg in DR+AR[:7]
                 if end or reg not in (DR[2],DR[3],AR[3])}
        self.uc.reg_write(UC_M68K_REG_SR,0x2000)
        self.uc.reg_write(AR[7],STACK)
        self.put(STACK,STOP)
        try:
            self.uc.emu_start(pc,STOP,count=1000000)
        except Exception as e:
            raise AssertionError((str(e),hex(self.uc.reg_read(UC_M68K_REG_PC)),self.events[-20:])) from e
        assert self.uc.reg_read(UC_M68K_REG_PC) == STOP
        assert self.a(7) == STACK+4
        for reg,value in saved.items():
            assert self.uc.reg_read(reg) == value, ("ABI",reg)
        if not end:
            assert self.d(2) == 0 and self.a(3)==ARGS+4*max(0,len(args)-1)
            return self.d(3)

    def open(self, success, want_cap):
        assert self.call(self.open_pc) == int(success)
        owner = self.get(self.state+32)
        if success:
            assert owner in self.alloc and len(self.alloc) == 1
            n, flags = self.alloc[owner]
            assert (n,flags) == ((52+want_cap,CHIP) if want_cap else (52,PUBLIC))
            assert self.get(owner+48) == want_cap
            assert self.uc.mem_read(owner,48) == pack(">6I",SB[0],SB[1],0,PORT[0],PORT[1],0)+bytes(24)
            for dbi in INFO:
                assert self.get(dbi+22) == PORT[0] and self.get(dbi+54) == PORT[1]
            self.check_canary(owner,n)
            if want_cap:
                assert self.uc.mem_read(owner+52,want_cap) == b"\xa7"*want_cap
        else:
            assert not owner and not self.alloc and not self.buffers and not self.ports
        return owner

    def end(self, pending=False, explicit_close=False):
        self.call(self.close_pc if explicit_close else self.get(AMOS+460),end=True)
        if pending:
            assert self.get(self.state) == SCREEN and self.get(self.state+32) in self.alloc
            return
        assert self.get(self.state) == 0 and self.get(self.state+32) == 0
        assert not self.alloc and not self.buffers and not self.ports and not self.pending_dma
        assert sorted(self.free_order) == sorted(self.alloc_order)
        assert not self.reg_alloc and not self.named and not self.forbid

    def repeat(self, owner):
        counts = dict(self.counts)
        assert self.call(self.open_pc) == 1
        assert self.get(self.state+32) == owner
        assert self.counts == counts


def run(image):
    tokens, parts, _ = unpack_ap20(image)
    rows = {r["name"]:r for r in walk_tokens(tokens) if r["signature"]}
    cases = 0
    for layout in ("runtime", "direct"):
        # Native allocation and actual End over varied logical dimensions;
        # capacity limited solely by one legacy BLTSIZE rectangle.
        for index,(w,h) in enumerate(((16,1),(16,5),(17,7),(320,256),(640,512),
                    (1024,1024),(1025,1025),(32767,32767))):
            m = OwnerMachine(parts,rows,layout,w,h)
            cap = capacity(w,h)
            owner = m.open(True,cap)
            m.repeat(owner)
            m.pending_dma = True
            m.end(explicit_close=bool(index&1))
            before = len(m.free_order)
            m.end(explicit_close=True) # idempotent explicit Close
            m.end()               # idempotent native End after Close
            assert len(m.free_order) == before
            cases += 1

        # No successful allocation of scratch can precede usable pages,
        # and a failed optional allocation must not fail the public DB open.
        for fail in ((EXEC-684,1),(EXEC-666,1),(EXEC-666,2),
                     (INTUI-768,1),(INTUI-768,2),("dbi",1),("dbi",2)):
            m = OwnerMachine(parts,rows,layout,320,256)
            m.fail = fail
            m.open(False,0)
            assert m.counts[EXEC-684] == 1
            assert sorted(m.free_order) == sorted(m.alloc_order)
            m.end()
            cases += 1
        m = OwnerMachine(parts,rows,layout,320,256)
        m.fail = (EXEC-684,2)
        owner = m.open(True,0)
        m.repeat(owner)
        m.end(explicit_close=True)
        m.screen(640,512)
        m.fail = None
        owner2 = m.open(True,capacity(640,512))
        assert owner2 != owner
        m.end()
        cases += 2

        # Pending Safe/Disp must retain the entire owner until actual messages
        # are available. No deallocation while the model has pending DMA.
        m = OwnerMachine(parts,rows,layout,320,256)
        owner = m.open(True,capacity(320,256))
        m.put(owner+20,3)
        m.ready = False
        m.pending_dma = True
        before = m.free_order.copy()
        m.end(pending=True,explicit_close=True)
        assert m.free_order == before and m.get(owner+20) == 3
        assert 299 <= m.counts[GFX-270] <= 302
        m.ready = True
        m.end()
        cases += 1
    print("P3B_DBSTATE_OWNER_CPU_PASS",cases,
          "cases; public Open/DB/Close & native End, both modeled AP20 placements,",
          "rollback/reopen, capacity, no repeated alloc, pending Safe/Disp, guards")
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm",type=Path,required=True)
    vasm = parser.parse_args().vasm.resolve()
    parent = builder.active()
    image,_ = builder.build_p3b(parent,vasm)
    run(image)
    assert builder.active() == parent


if __name__ == "__main__":
    main()
