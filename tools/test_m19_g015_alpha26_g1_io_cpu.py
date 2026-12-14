#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact alpha.26 G1 input, text/fonts and palette I/O CPU qualification.

Run current CORE145 through its public AP20 entries. Use independent old
format/OS oracles only where the actual ABI is unchanged. For stateful
calls install the core once per VM: never silently reset font/FIFO state.
AMOS, Exec, Intuition, diskfont, DOS and graphics are modeled, not B/C/D.
"""
from __future__ import annotations

import argparse
from collections import deque
from itertools import product
from struct import pack
from unittest.mock import patch

from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from test_m19_g015_alpha26_g12_cpu import (
    active, install, call, route, BASE, generic, AMOS, STATE, DB, GFX,
    DR, AR, STACK, STOP,
)
from test_m5_generic import EXEC, INTUI, SCREEN, NAME
from test_m13_palette_r28 import PaletteMachine, make_palette_only
from test_m13_palette_save_r29 import SaveMachine, expected_iff
from test_m13_agapal_r30 import BankMachine as PalBank, BANK as PALBANK
from test_m13_agapal_capture_r31 import CaptureMachine
from test_m13_agapal_apply_r32 import ApplyMachine
from test_m13_agapal_fade_r33 import FadeMachine, check_fade
from agapal_r30_layout import init_payload
from test_m11_text_r26 import TextMachine, TEXT_PTR
from test_m14_font_select_r37 import FontMachine, DISK, NAME_PTR, FIRST_FONT
from test_m14_font_bank_r38 import BankMachine as FontBank, BANK as FONTBANK, FIXTURE_BYTES
from amcaf_font_r38_layout import read_abk

CORE=145
WIN,PORT,MSG=0x5b000,0x5b100,0x80000
INPUT=0x25000
LOOKUP_SITES=(0x789e,0xc308,0xc386,0xc416,0xc940)
LOOKUP=bytes.fromhex("fe11f700031d")


class Routes:
    def __init__(self,m,parts,rows,layout,names):
        self.m=m
        self.base=BASE if layout=="runtime" else BASE+0x20000
        assert all(route(parts,rows,name)[1]==CORE for name in names)
        self.pc={name:install(m,parts,rows,name,layout) for name in names}
        # All public stubs installed before the first stateful call.
        assert bytes(m.uc.mem_read(self.base,len(parts[CORE])))==parts[CORE]

    def invoke(self,name,*args):
        # No-argument functions do not consume D3 or A3 inputs. Seed D3
        # with an arbitrary sentinel and require A3 unchanged via call().
        return call(self.m,self.pc[name],args or (0x6123abcd,))

    def signed(self,name,*args):
        result=self.invoke(name,*args)
        return result-(1<<32) if result&0x80000000 else result

    def bank_lookup(self,banks):
        # Only five source-identified Bnk.GetAdr sites. No native bypass:
        # execute all guard/transaction code before and after the AMOS LVO.
        calls=[]
        def lookup(uc,address,size,user):
            number=self.m.d(0)
            ptr=banks.get(number,0)
            calls.append(number)
            uc.reg_write(AR[0],ptr)
            uc.reg_write(AR[1],ptr)
            uc.reg_write(DR[0],int.from_bytes(
                bytes(uc.mem_read(ptr-12,2)),"big") if ptr else 0)
            uc.reg_write(DR[1],ptr-24 if ptr else 0)
            uc.reg_write(UC_M68K_REG_PC,address+6)
        for off in LOOKUP_SITES:
            pc=self.base+off
            assert bytes(self.m.uc.mem_read(pc,6))==LOOKUP
            self.m.uc.hook_add(UC_HOOK_CODE,lookup,begin=pc,end=pc)
        return calls


def palette_files(raw,parts,rows):
    n=dict(save_load=0,bad_load=0,bad_save=0)
    for layout,depth in product(("runtime","direct"),range(1,9)):
        for count in (1,1<<depth):
            m=SaveMachine(raw,depth=depth,colors=count)
            r=Routes(m,parts,rows,layout,("aga palette save",))
            before=tuple(m.palette_rgb)
            assert r.invoke("aga palette save",NAME)==1
            want,cmap=expected_iff(m,depth,count)
            assert m.saved==want and m.first_count==count
            assert m.get_calls==m.write_calls==1 and not m.rgb_writes
            assert tuple(m.palette_rgb)==before and not m.plane_writes
            assert not m.owned and not m.open_files and not m.open_libraries
            incoming=PaletteMachine(raw,data=m.saved,depth=depth)
            p=Routes(incoming,parts,rows,layout,("aga palette load",))
            assert p.invoke("aga palette load",NAME)==1
            assert incoming.rgb_writes==1
            assert bytes(v>>24 for rgb in incoming.palette_rgb[:count] for v in rgb)==cmap
            assert incoming.palette_rgb[count:]==[(0,0,0)]*(256-count)
            assert not incoming.owned and not incoming.open_files and not incoming.open_libraries
            assert not incoming.plane_writes
            n["save_load"]+=2
        if depth!=8:
            continue
        good,_=make_palette_only(8)
        for data in (None,b"",good[:7],good[:-1],good[:8]+b"NOPE"+good[12:],
                     make_palette_only(257)[0]):
            m=PaletteMachine(raw,data=data)
            r=Routes(m,parts,rows,layout,("aga palette load",))
            assert r.invoke("aga palette load",NAME)==0
            assert not m.rgb_writes and not m.plane_writes
            assert not m.owned and not m.open_files and not m.open_libraries
            n["bad_load"]+=1
        for kwargs in (dict(fail_open=True),dict(fail_write=True),
                       dict(short_write=True),dict(fail_close=True),
                       dict(allocation_failure=1),dict(allocation_failure=2)):
            m=SaveMachine(raw,**kwargs)
            r=Routes(m,parts,rows,layout,("aga palette save",))
            assert r.invoke("aga palette save",NAME)==0
            assert m.saved is None and not m.owned and not m.open_files and not m.open_libraries
            assert not m.plane_writes and not m.rgb_writes
            if any(kwargs.get(k) for k in ("fail_write","short_write","fail_close")):
                assert m.deleted==1
            n["bad_save"]+=1
    print("G1_ALPHA26_PALETTE_FILE_PASS",n,sum(n.values()),flush=True)


def bank_palette(raw,parts,rows):
    n=dict(init=0,capture=0,apply=0,fade=0,refusal=0)
    for layout,depth,flags in product(("runtime","direct"),range(1,9),(1,3)):
        for cls,name,args,key in (
                (PalBank,"aga bank palette init",(10,8),"init"),
                (CaptureMachine,"aga bank palette capture",(10,7),"capture"),
                (ApplyMachine,"aga bank palette apply",(10,7),"apply"),
                (FadeMachine,"aga bank palette fade",(10,7,3),"fade")):
            kw=dict(flags=flags)
            if cls is not PalBank: kw["depth"]=depth
            if cls is CaptureMachine: kw["slot"]=7
            if cls in (ApplyMachine,FadeMachine): kw["index"]=7
            m=cls(raw,**kw)
            r=Routes(m,parts,rows,layout,(name,))
            notes=r.bank_lookup({10:PALBANK})
            old=m.get_native()+m.get_payload()
            initial=tuple(getattr(m,"screen_palette",()))
            assert r.invoke(name,*args)==1,(layout,name,depth,flags)
            assert notes==[10] and m.type_calls==2
            assert not m.owned and not m.open_files and not m.open_libraries
            assert not m.plane_writes
            if key=="init":
                assert m.get_payload()==init_payload(8)
                assert m.get_native()[:16]==old[:16] and m.get_native()[16:24]==b"AGAPAL  "
            elif key=="capture":
                want=bytearray(init_payload(8))
                off=16+8*8+768*7
                rgb=m.expected_rgb(1<<depth)
                want[off:off+len(rgb)]=rgb
                want[16+7*8+4:16+7*8+6]=pack(">H",1<<depth)
                assert m.get_payload()==bytes(want) and m.get_native()==old[:24]
            elif key=="apply":
                want=m.expected_colors(7)
                assert tuple(m.screen_palette)==want+initial[len(want):]
                assert m.get_native()+m.get_payload()==old
            else:
                check_fade(m,1,3)
                assert m.get_native()+m.get_payload()==old
            n[key]+=1
        # Fresh fixtures for failure paths; the legacy TypeOfMem mock
        # deliberately allows only one pair of endpoint queries.
        if depth==8:
            for cls,name,args in (
                    (PalBank,"aga bank palette init",(11,8)),
                    (CaptureMachine,"aga bank palette capture",(11,0)),
                    (ApplyMachine,"aga bank palette apply",(11,0)),
                    (FadeMachine,"aga bank palette fade",(11,0,3)),
                    (PalBank,"aga bank palette init",(4,8)),
                    (CaptureMachine,"aga bank palette capture",(65536,0)),
                    (ApplyMachine,"aga bank palette apply",(-1,0)),
                    (FadeMachine,"aga bank palette fade",(10,0,0))):
                m=cls(raw,flags=flags)
                r=Routes(m,parts,rows,layout,(name,))
                notes=r.bank_lookup({10:PALBANK})
                old=m.get_native()+m.get_payload()
                assert r.invoke(name,*args)==0
                assert notes==([11] if args[0]==11 else [])
                assert m.get_native()+m.get_payload()==old and not m.writes
                assert not m.alloc_calls and not m.plane_writes
                n["refusal"]+=1
    print("G1_ALPHA26_BANK_PALETTE_PASS",n,sum(n.values()),
          "AGAPAL by number; AGAPIC overload not claimed",flush=True)


def text_draw(m,r,x=24,y=34,pen=1,value=b"AGA TEXT"):
    m.x,m.y,m.pen,m.string=x,y,pen,value
    m.drawn=False
    m.waits=0
    m.calls=[]
    m.uc.mem_write(TEXT_PTR,pack(">H",len(value))+value)
    rc=r.invoke("aga text",x,y,pen,TEXT_PTR)
    assert m.waits==int(m.drawn)
    return rc


class Fonts(FontBank):
    """Same historical OS witness, explicit current core state addresses."""
    def __init__(self,raw,**kw):
        TextMachine.__init__(self,raw,**kw)
        self.fail_diskfont=False; self.fail_openlibrary=False
        self.fonts={}; self.open_requests=[]; self.closed_fonts=[]
        self.set_font=[]; self.closed_screens=0; self.first_font=FIRST_FONT
        self.selected_text_extents=[]
        bank,desc=read_abk(FIXTURE_BYTES)
        self.payload=bytearray(FIXTURE_BYTES[20:])
        self.type_header=self.type_last=True
        self.alloc_fail=False
        self.allocations={};self.copied=[];self.stripped=[];self.freed=[]
        self.type_calls=[];self.closed_bank_fonts=[]
        for base,offs in ((EXEC,(552,414,534,624)),(DISK,(30,)),
                          (GFX,(78,66,822)),(INTUI,(66,))):
            for off in offs: self.uc.mem_write(base-off,b"\x4e\x75")
        self.uc.mem_write(FONTBANK-24,pack(">IIIHH8s",0,len(self.payload)+16,
                           bank,0,0,b"BankFont"))
        self.uc.mem_write(FONTBANK,bytes(self.payload))


def fonts_text(raw,parts,rows):
    n=dict(text=0,refusal=0,font_cycle=0)
    for layout,depth,front in product(("runtime","direct"),range(1,9),(0,1)):
        for pending,ready in ((0,False),(1,True),(2,False),(3,True),(3,False)):
            m=TextMachine(raw,depth=depth,front=front,pending=pending,safe_ready=ready)
            r=Routes(m,parts,rows,layout,("aga text",))
            ok=int(not(pending&1) or ready)
            assert text_draw(m,r,pen=(1<<depth)-1)==ok and m.drawn==bool(ok)
            assert m.get(DB+20)==(pending&~1 if ok else pending)
            assert m.calls.count(EXEC-372)==int(bool(pending&1))
            n["text" if ok else "refusal"]+=1
        if depth!=8: continue
        for args in ((-1,34,1,b"A"),(24,-1,1,b"A"),
                     (24,34,256,b"A"),(24,34,1,b""),
                     (300,34,1,b"AGA TEXT"),(0,0,1,b"A"),
                     (24,34,1,b"x"*129)):
            m=TextMachine(raw,depth=depth,front=front)
            r=Routes(m,parts,rows,layout,("aga text",))
            assert text_draw(m,r,*args)==0 and not m.drawn
            n["refusal"]+=1
        m=Fonts(raw,depth=depth,front=front)
        r=Routes(m,parts,rows,layout,("aga text","aga font select",
                   "aga font bank select","aga bank font select"))
        m.state_address=r.base+0x5302
        m.bank_state_address=r.base+0x56fa
        assert m.font_state()==m.bank_state()==(0,0)
        notes=r.bank_lookup({10:FONTBANK})
        def select(name,size):
            m.uc.mem_write(NAME_PTR,pack(">H",len(name))+name)
            return r.invoke("aga font select",NAME_PTR,size)
        assert select(b"topaz.font",8)==1
        first=m.font_state()[1]
        assert first in m.fonts and m.font_state()[0]==SCREEN
        assert text_draw(m,r,value=b"DISK FONT")==1 and m.set_font[-1]==first
        m.fail_diskfont=True
        assert select(b"missing.font",9)==0 and m.font_state()==(SCREEN,first)
        m.fail_diskfont=False
        assert r.invoke("aga font bank select",FONTBANK,len(m.payload))==1
        ptr,alloc=m.bank_state()
        assert ptr==alloc+24 and m.font_state()==(SCREEN,ptr)
        assert m.closed_fonts==[first]
        assert bytes(m.uc.mem_read(FONTBANK,len(m.payload)))==bytes(m.payload)
        assert text_draw(m,r,value=b"BANK FONT")==1 and m.set_font[-1]==ptr
        m.alloc_fail=True
        assert r.invoke("aga bank font select",10)==0 and m.bank_state()==(ptr,alloc)
        m.alloc_fail=False
        assert r.invoke("aga bank font select",11)==0
        assert r.invoke("aga bank font select",10)==1 and notes==[10,11,10]
        ptr2,alloc2=m.bank_state()
        assert ptr2!=ptr and alloc2!=alloc and m.stripped==[ptr] and m.freed==[alloc]
        assert text_draw(m,r,value=b"BANK AGAIN")==1 and m.set_font[-1]==ptr2
        assert select(b"",0)==1 and m.font_state()==m.bank_state()==(0,0)
        assert m.stripped==[ptr,ptr2] and m.freed==[alloc,alloc2]
        assert not m.fonts and not m.allocations and not m.open_libraries
        assert select(b"",0)==1
        assert m.freed==[alloc,alloc2]
        n["font_cycle"]+=1
    print("G1_ALPHA26_TEXT_FONT_PASS",n,sum(n.values()),
          "font selection/replace/reset, actual glyph raster is OS model",flush=True)


class Input(generic.Machine):
    def __init__(self,raw):
        super().__init__(raw,None)
        self.events=deque()
        self.replies=[]
        self.delivered=[]
        self.qualifier=0
        self.device_fail=False
        self.null_device=False
        self.device_calls=[]
        self.waits=0
        self.delayed=None
        self.cursor_ptr=0
        self.cursor_fail=False
        self.cursor_calls=[]
        for base,offs in ((EXEC,(372,378,444,450,198,210)),(INPUT,(42,)),
                          (GFX,(270,)),(INTUI,(60,72,270))):
            for off in offs: self.uc.mem_write(base-off,b"\x4e\x75")

    def push(self,kind,code=0,qualifier=0):
        addr=MSG+len(self.delivered)*64+len(self.events)*64
        self.uc.mem_write(addr,bytes(64))
        self.put(addr+20,kind)
        self.uc.mem_write(addr+24,pack(">HH",code,qualifier))
        self.events.append(addr)

    def ret(self,result=0):
        self.uc.reg_write(DR[0],result)
        self.uc.reg_write(DR[1],0xdeadbeef)
        self.uc.reg_write(AR[0],0xbad000)
        self.uc.reg_write(AR[1],0xbad100)
        pc=self.get(self.a(7))
        self.uc.reg_write(AR[7],self.a(7)+4)
        self.uc.reg_write(UC_M68K_REG_PC,pc)

    def os_call(self,uc,address,size,user):
        if address==EXEC-372:
            assert self.a(0)==PORT
            result=self.events.popleft() if self.events else 0
            if result: self.delivered.append(result)
            self.ret(result)
        elif address==EXEC-378:
            assert self.delivered and self.a(1)==self.delivered[-1]
            assert self.a(1) not in self.replies
            self.replies.append(self.a(1));self.ret()
        elif address==EXEC-444:
            assert self.cstring(self.a(0))==b"input.device" and self.d(0)==0
            self.io=self.a(1)
            assert bytes(uc.mem_read(self.io,48))==bytes(48)
            self.device_calls.append("open")
            self.put(self.io+20,0 if self.null_device else INPUT)
            self.ret(5 if self.device_fail else 0)
        elif address==INPUT-42:
            self.device_calls.append("peek");self.ret(0xa5a50000|self.qualifier)
        elif address==EXEC-450:
            assert self.a(1)==self.io
            self.device_calls.append("close");self.ret()
        elif address==GFX-270:
            self.waits+=1
            assert self.waits<4,"unexpected unbounded Wait Key"
            if self.delayed is not None:
                self.push(0x400,self.delayed)
                self.delayed=None
            self.ret()
        elif address==EXEC-198:
            assert self.d(0)==72 and self.d(1)==0x10002
            assert not self.cursor_ptr
            self.cursor_calls.append("alloc")
            if not self.cursor_fail:
                self.cursor_ptr=0x71000
                uc.mem_write(self.cursor_ptr,bytes(72))
            self.ret(self.cursor_ptr)
        elif address==INTUI-270:
            assert self.a(0)==WIN and self.a(1)==self.cursor_ptr!=0
            assert (self.d(0),self.d(1),self.d(2),self.d(3))==(16,16,0,0)
            self.cursor_calls.append("hide");self.ret()
        elif address==INTUI-60:
            assert self.a(0)==WIN
            self.cursor_calls.append("show");self.ret()
        elif address==INTUI-72:
            assert self.a(0)==WIN
            self.cursor_calls.append("close");self.ret()
        elif address==EXEC-210:
            assert self.a(1)==self.cursor_ptr!=0 and self.d(0)==72
            self.cursor_calls.append("free")
            self.cursor_ptr=0;self.ret()
        else:
            super().os_call(uc,address,size,user)


def input_tests(raw,parts,rows):
    n=dict(position=0,buttons=0,edges=0,keys=0,cursor=0)
    names=("aga mouse x","aga mouse y","aga mouse buttons","aga mouse pressed",
           "aga mouse released","aga key","aga wait key","aga mouse cursor")
    for layout in ("runtime","direct"):
        m=Input(raw)
        r=Routes(m,parts,rows,layout,names)
        st=r.base+0x1c2
        fifo=st+12070
        assert fifo==r.base+0x30e8
        assert bytes(m.uc.mem_read(fifo,144))==bytes(144)
        m.put(AMOS+456,st)
        for off,val in ((0,SCREEN),(4,INTUI),(8,GFX),(12,320),(16,256),(20,256),(28,8),(36,WIN)):
            m.put(st+off,val)
        m.put(WIN+46,SCREEN);m.put(WIN+86,PORT);m.put(WIN+24,0x2000)
        def s(name,*args):return r.signed("aga "+name,*args)
        for w,h in ((320,256),(352,288),(640,480),(1280,512)):
            m.put(st+12,w);m.put(st+16,h)
            for x,y,left,top in ((0,0,0,0),(w-1,h-1,0,0),(w,h,0,0),
                                 (-1,-1,0,0),(-12,-7,15,12),(300,230,-3,-5)):
                m.uc.mem_write(WIN+4,pack(">hh",left,top))
                m.uc.mem_write(WIN+12,pack(">hh",y,x))
                assert s("mouse x")== (x+left if 0<=x+left<w else -1)
                assert s("mouse y")== (y+top if 0<=y+top<h else -1)
                n["position"]+=2
        for flags in range(8):
            m.qualifier=((flags&1)<<14)|((flags&2)<<12)|((flags&4)<<10)
            before=len(m.device_calls)
            assert s("mouse buttons")==flags
            assert m.device_calls[before:]==["open","peek","close"]
            n["buttons"]+=1
        for attr,expected in (("device_fail",["open"]),("null_device",["open","close"])):
            setattr(m,attr,True);before=len(m.device_calls)
            assert s("mouse buttons")==-1 and m.device_calls[before:]==expected
            setattr(m,attr,False);n["buttons"]+=1
        assert s("mouse pressed")==s("mouse released")==0
        for code,mask in ((0x68,1),(0x69,2),(0x6a,4)):
            m.push(8,code);m.push(8,code)
            assert s("mouse pressed")==mask and s("mouse pressed")==0
            m.push(8,code|0x80)
            assert s("mouse pressed")==0 and s("mouse released")==mask
            assert s("mouse released")==0
            n["edges"]+=5
        # Pending opposite-direction edges survive a single-direction read.
        m.push(8,0x68);m.push(8,0xe8)
        assert s("mouse pressed")==1 and s("mouse released")==1
        n["edges"]+=2
        m.push(8,0x69)
        assert s("mouse pressed")==2
        m.put(WIN+24,0)
        assert s("mouse pressed")==s("mouse released")==-1
        m.put(WIN+24,0x2000);m.push(0x40000)
        assert s("mouse pressed")==s("mouse released")==0
        n["edges"]+=5
        # Shared input pump queues 16 RAWKEYs before stopping; the next
        # public Key call resumes draining, preserves order, skips releases.
        for code in range(0x10,0x24):m.push(0x400,code)
        m.push(0x400,0x90)
        for code in range(0x10,0x24):
            assert s("key")==code
            n["keys"]+=1
        assert not m.events and m.replies==m.delivered
        m.delayed=0x20
        assert s("wait key")==0x20 and m.waits>=1
        n["keys"]+=1
        assert s("mouse cursor",2)==0
        m.cursor_fail=True
        assert s("mouse cursor",0)==0 and not m.cursor_ptr
        m.cursor_fail=False
        assert s("mouse cursor",0)==1 and s("mouse cursor",0)==1
        assert s("mouse cursor",1)==1 and m.cursor_ptr
        assert m.cursor_calls==["alloc","alloc","hide","hide","show"]
        # Exact CloseWindow cursor helper, called with its documented
        # internal ABI. Full public Close/End integration is separate.
        for i in range(2):
            for j,reg in enumerate(DR+AR[:7]):m.uc.reg_write(reg,0x61300000+j)
            m.uc.reg_write(AR[0],WIN);m.uc.reg_write(AR[6],INTUI)
            m.uc.reg_write(AR[5],AMOS)
            before={reg:m.uc.reg_read(reg) for reg in DR+AR[:7]}
            m.uc.reg_write(UC_M68K_REG_SR,0x2000)
            m.uc.reg_write(AR[7],STACK);m.put(STACK,STOP)
            m.uc.emu_start(r.base+0x660a,STOP,count=100000)
            assert m.uc.reg_read(UC_M68K_REG_PC)==STOP and m.a(7)==STACK+4
            assert all(m.uc.reg_read(reg)==value for reg,value in before.items())
            assert not m.cursor_ptr and bytes(m.uc.mem_read(r.base+0x666c,8))==bytes(8)
        assert m.cursor_calls[-4:]==["show","close","free","close"]
        n["cursor"]+=7
        # Ignore only explicitly source-declared writable private data.
        actual=bytearray(m.uc.mem_read(r.base,len(parts[CORE])))
        for off,length in ((0x1c2,40),(0x30e8,144),(0x666c,8)):
            actual[off:off+length]=parts[CORE][off:off+length]
        assert actual==parts[CORE],"input data scribbled outside private state"
    print("G1_ALPHA26_INPUT_PASS",n,sum(n.values()),
          "IDCMP FIFO/edges, device, pointer helper; actual OS not run",flush=True)



class Detect(Input):
    """External graphics.library availability, with its documented ABI."""
    def __init__(self,raw,available):
        super().__init__(raw)
        self.available=available
        self.detect_trace=[]

    def os_call(self,uc,address,size,user):
        if address==EXEC-552:
            assert self.cstring(self.a(1))==b"graphics.library" and self.d(0)==39
            self.detect_trace.append("open")
            self.ret(GFX if self.available else 0)
        elif address==EXEC-414:
            assert self.a(1)==GFX and self.available
            self.detect_trace.append("close")
            self.ret()
        else:
            super().os_call(uc,address,size,user)


def instruction_no_args(m,pc):
    """Wait Vbl is an instruction: D2/D3 are preserved, not Ret_Int."""
    for i,reg in enumerate(DR+AR[:7]):
        m.uc.reg_write(reg,0x61320000+i)
    m.uc.reg_write(AR[5],AMOS)
    m.uc.reg_write(AR[3],0x58000)
    saved={reg:m.uc.reg_read(reg) for reg in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    m.uc.emu_start(pc,STOP,count=1000000)
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4
    assert all(m.uc.reg_read(reg)==value for reg,value in saved.items())


def detect_wait(raw,parts,rows):
    import gc
    from compiler_bridge_v2_probe import DISPATCH_V2
    for name,entry,at in (("aga detect",8,0x2c2),("aga wait vbl",16,0xa62)):
        assert route(parts,rows,name)==(entry,CORE,at-len(DISPATCH_V2))
    n=dict(detect=0,wait=0)
    for layout in ("runtime","direct"):
        for attn,bits,available in product((0,1,2,3),(0,4,8,12,255),(False,True)):
            m=Detect(raw,available)
            m.uc.mem_write(EXEC+297,bytes([attn]))
            m.uc.mem_write(GFX+236,bytes([bits]))
            r=Routes(m,parts,rows,layout,("aga detect",))
            before=bytes(m.uc.mem_read(STATE,40))
            expected=int(bool(attn&2 and available and bits&12==12))
            assert r.invoke("aga detect")==expected
            trace=(["open","close"] if available else ["open"]) if attn&2 else []
            assert m.detect_trace==trace
            assert bytes(m.uc.mem_read(STATE,40))==before
            assert not m.owned and not m.plane_writes
            n["detect"]+=1
            del m
            gc.collect()
        m=Input(raw)
        r=Routes(m,parts,rows,layout,("aga wait vbl",))
        for opened,waits in ((False,0),(True,1),(True,2),(False,2)):
            m.put(STATE,SCREEN if opened else 0)
            m.put(STATE+8,GFX if opened else 0)
            before=bytes(m.uc.mem_read(STATE,40))
            instruction_no_args(m,r.pc["aga wait vbl"])
            assert m.waits==waits and bytes(m.uc.mem_read(STATE,40))==before
            assert not m.owned and not m.plane_writes
            n["wait"]+=1
        del m
        gc.collect()
    assert n==dict(detect=80,wait=8)
    print("G1_ALPHA26_DETECT_WAIT_PASS",n,sum(n.values()),flush=True)


def pic_info(raw,parts,rows):
    import gc
    from compiler_bridge_v2_probe import DISPATCH_V2
    from test_m5_generic import fixture, replace_chunk, chunk
    assert route(parts,rows,"aga pic info")== (26,CORE,0x15d8-len(DISPATCH_V2))
    counts=dict(fields=0,invalid=0,alloc_fail=0)
    def query(m,r,field):
        # DOS Open restarts the independent file read in the generic model.
        m.cursor=0
        state=bytes(m.uc.mem_read(STATE,40))
        out=r.invoke("aga pic info",NAME,field)
        assert not m.owned and not m.open_files and not m.open_libraries
        assert bytes(m.uc.mem_read(STATE,40))==state
        assert not m.plane_writes and m.palette is None
        return out
    for layout in ("runtime","direct"):
        modes=[(d,mode) for d in range(1,9) for mode in (0,0x21000)]
        modes += [(6,0x80),(6,0x800),(8,0x800),(8,0x80021000)]
        for depth,mode in modes:
            for comp in (0,1):
                data=fixture(width=17,height=2,depth=depth,compression=comp,camg=mode)
                m=generic.Machine(raw,data)
                r=Routes(m,parts,rows,layout,("aga pic info",))
                usable=mode if mode&0xffff0000 else mode&0x8efd
                values=(17,2,depth,1<<depth,comp,mode,usable,1<<depth)
                for field,value in enumerate(values):
                    assert query(m,r,field)==value,(layout,depth,mode,comp,field)
                    counts["fields"]+=1
                del m
                gc.collect()
        good=fixture()
        # Metadata validity only. Do not equate Pic Info with BODY decoding.
        bads=(None,b"",good[:11],good[:-1],good[:8]+b"NOPE"+good[12:],
              replace_chunk(good,b"BMHD",None),
              replace_chunk(good,b"BODY",None),
              replace_chunk(good,b"CMAP",None),
              replace_chunk(good,b"CMAP",b"12"),
              replace_chunk(good,b"CAMG",b"123"),
              replace_chunk(good,b"CAMG",pack(">I",0x400)))
        for data in bads:
            m=generic.Machine(raw,data)
            r=Routes(m,parts,rows,layout,("aga pic info",))
            assert query(m,r,0)==0xffffffff
            counts["invalid"]+=1
            del m
            gc.collect()
        for field in (-1,8,0x7fffffff):
            m=generic.Machine(raw,good)
            r=Routes(m,parts,rows,layout,("aga pic info",))
            assert query(m,r,field)==0xffffffff
            assert m.cursor==0 and m.alloc_calls==0
            counts["invalid"]+=1
            del m
            gc.collect()
        m=generic.Machine(raw,good)
        m.uc.mem_write(NAME,b"\x00\x00")
        r=Routes(m,parts,rows,layout,("aga pic info",))
        assert query(m,r,0)==0xffffffff
        counts["invalid"]+=1
        del m
        gc.collect()
        for failure in (1,2):
            m=generic.Machine(raw,good,allocation_failure=failure)
            r=Routes(m,parts,rows,layout,("aga pic info",))
            assert query(m,r,0)==0xffffffff
            counts["alloc_fail"]+=1
            del m
            gc.collect()
    assert counts==dict(fields=640,invalid=30,alloc_fail=4)
    print("G1_ALPHA26_PIC_INFO_PASS",counts,sum(counts.values()),flush=True)


if __name__=="__main__":
    suites={"file":palette_files,"bank":bank_palette,
            "font":fonts_text,"input":input_tests,
            "detect-wait":detect_wait,"pic-info":pic_info}
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--suite",choices=tuple(suites),required=True)
    a=p.parse_args()
    raw,parts,rows=active()
    with patch.object(generic,"UC_CPU_M68K_M68000",UC_CPU_M68K_M68020):
        suites[a.suite](raw,parts,rows)
    assert active()[0]==raw
    print("G1_ALPHA26_IO_TARGETED_PASS",a.suite,flush=True)
