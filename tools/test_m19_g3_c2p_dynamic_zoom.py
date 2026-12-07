#!/usr/bin/env python3
"""G3 dynamic C2P Zoom: execute real MC68020 bytes against independent oracle.

Screen context opened through dynamic G3 Open, destination bank width*height,
scaled nearest-neighbour with clipping in arbitrary resolutions, 1..8 planes.
Native AMOS/Exec SDK services are trapped. Not AMOS Runtime/Compiler Gate B/C.
"""
from __future__ import annotations

from struct import pack
from machine68k import CPUType,Register
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_000
from m19_g3_c2p_dynamic_zoom_emit import emit_g3_zoom,BANK
from test_m19_g3_c2p_dynamic_blit import (
    H as BlitHarness,SRC,SRCBANK,SRC_SIZE,CANARY,
    no_ctx,null_lib,bad_src_flags,bad_src_number,bad_src_len,
    missing_src,bad_type,short_dest,bad_dest_flags,alias,
)
from test_m19_g3_c2p_dynamic_open import (
    SAVED,CODE,STOP,STACK,STATE,DB,BANKPTR,ARGS,C2P_LIB,CONTEXT,
)

ZOOM_CODE=CODE+0xc000
SOURCE=bytes((x*13+y*7+x*y*3)&255 for y in range(64) for x in range(32))

class ZoomHarness(BlitHarness):
    def __init__(self,*,depth=8,cpu=CPUType.M68020,flags=2,
                 width=320,height=256):
        super().__init__(depth=depth,cpu=cpu,flags=flags,
                         width=width,height=height)
        blob,_=emit_g3_zoom()
        assert blob.count(BANK)==2
        patched=blob.replace(BANK,b"\x4e\xb9"+pack(">I",0x2800))
        assert len(patched)==len(blob)
        self.mem.w_block(ZOOM_CODE,patched)
        self.mem.w_block(SRC,SOURCE)

    def zoom(self,*,bank=SRCBANK,pitch=32,sx=0,sy=0,sw=16,sh=16,
             dx=50,dy=40,dw=32,dh=32):
        args=(dw,dy,dx,sh,sw,sy,sx,pitch,bank)
        for i,v in enumerate(args):
            self.mem.w32(ARGS+i*4,v&0xffffffff)
        self.cpu.w_sp(STACK);self.mem.w32(STACK,STOP)
        for reg,val in SAVED.items():
            self.cpu.w_reg(reg,val)
        self.cpu.w_reg(Register.A3,ARGS)
        self.cpu.w_reg(Register.D3,dh&0xffffffff)
        self.cpu.w_reg(Register.D2,0xfee1deaf)
        previous=(self.mem.r_block(STATE,40),self.mem.r_block(DB,48))
        self.calls=[]
        self.cpu.w_pc(ZOOM_CODE)
        result=self.m.execute(30_000_000)
        assert result.result is self.end,("G3 Zoom didn't return",result,self.cpu.r_pc())
        assert self.cpu.r_sp()==STACK+4
        assert self.cpu.r_reg(Register.A3)==ARGS+36
        assert self.cpu.r_reg(Register.D2)==0
        for reg,val in SAVED.items():
            assert self.cpu.r_reg(reg)==val,("ABI clobber",reg)
        assert self.mem.r_block(STATE,40)==previous[0]
        assert self.mem.r_block(DB,48)==previous[1]
        assert self.mem.r_block(BANKPTR+self.dest_bytes,len(CANARY))==CANARY
        assert not any(x in self.calls for x in (
            "destroy","closelib","waitblit","blitbitmap","convert","openlib"))
        return self.cpu.r_reg(Register.D3)

def oracle(dest,source,*,width,height,pitch,sx,sy,sw,sh,dx,dy,dw,dh):
    data=bytearray(dest);changed=0
    for yy in range(max(0,dy),min(height,dy+dh)):
        py=sy+((yy-dy)*sh)//dh
        for xx in range(max(0,dx),min(width,dx+dw)):
            px=sx+((xx-dx)*sw)//dw
            data[yy*width+xx]=source[py*pitch+px]
            changed+=1
    return bytes(data),changed

def valid_case(*,width=320,height=256,depth=8,**geometry):
    h=ZoomHarness(width=width,height=height,depth=depth)
    try:
        assert h.run()==1,"G3 Open failed"
        args=dict(pitch=32,sx=0,sy=0,sw=16,sh=16,dx=50,dy=40,dw=32,dh=32)
        args.update(geometry)
        dest=bytes((i*5+91)&255 for i in range(h.dest_bytes))
        h.mem.w_block(BANKPTR,dest)
        before=h.mem.r_block(SRC,len(SOURCE))
        expected,n=oracle(dest,SOURCE,width=width,height=height,**args)
        assert n>0,("off-screen fixture",args,width,height)
        assert h.zoom(**args)==1
        got=h.mem.r_block(BANKPTR,h.dest_bytes)
        assert got==expected,("wrong zoom pixels",width,height,depth,args,
                              next((i for i,(a,b) in enumerate(zip(got,expected))
                                   if a!=b),None))
        assert h.mem.r_block(SRC,len(SOURCE))==before
        assert h.calls.count("getadr")==2
        return 1
    finally:
        h.cleanup()

def reject_case(*,width=320,height=256,mutation=None,**arguments):
    h=ZoomHarness(width=width,height=height)
    try:
        assert h.run()==1
        h.mem.w_block(BANKPTR,bytes([91])*h.dest_bytes)
        if mutation:mutation(h)
        before=h.mem.r_block(BANKPTR,h.dest_bytes)
        assert h.zoom(**arguments)==0,("invalid accepted",arguments)
        assert h.mem.r_block(BANKPTR,h.dest_bytes)==before
        return 1
    finally:
        h.cleanup()

def main():
    raw,labels=emit_g3_zoom()
    assert len(raw)%2==0 and raw.count(BANK)==2
    patched=raw.replace(BANK,b"\x4e\xb9"+pack(">I",0x2800))
    decode=list(Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_000)
                .disasm(patched,0))
    assert sum(i.size for i in decode)==len(raw),"invalid native opcodes"
    assert {"x_end_ready","y_end_ready","pixel","row","mul32"} <= set(labels)
    passed=0
    for width,height in ((160,128),(320,200),(320,256),(640,256),(640,512)):
        for depth in (1,2,4,8):
            passed+=valid_case(width=width,height=height,depth=depth)
            for args in (
                dict(sw=16,sh=16,dw=16,dh=16),
                dict(sw=32,sh=32,dw=16,dh=16),
                dict(sw=8,sh=8,dw=32,dh=32),
                dict(sw=13,sh=11,dw=29,dh=7),
                dict(sx=3,sy=5,sw=1,sh=1,dw=63,dh=29),
                dict(sw=32,sh=32,dx=-8,dy=30,dw=64,dh=64),
                dict(sw=32,sh=32,dx=30,dy=-9,dw=64,dh=64),
                dict(sw=32,sh=32,dx=width-9,dy=50,dw=48,dh=40),
                dict(sw=32,sh=32,dx=40,dy=height-9,dw=48,dh=40),
                dict(sw=29,sh=29,dx=-17,dy=-11,dw=32,dh=32),
                dict(sw=29,sh=29,dx=width-5,dy=height-5,dw=32,dh=32),
                dict(sx=3,sy=7,sw=11,sh=13,dx=15,dy=12,dw=29,dh=33),
            ):
                passed+=valid_case(width=width,height=height,depth=depth,**args)
    for args in (
        dict(mutation=no_ctx),dict(mutation=null_lib),
        dict(mutation=bad_src_flags),dict(mutation=bad_src_number),
        dict(mutation=bad_src_len,sy=4),dict(mutation=missing_src),
        dict(mutation=bad_type),dict(mutation=short_dest),
        dict(mutation=bad_dest_flags),dict(mutation=alias),
        dict(bank=12),dict(bank=14),dict(bank=4),dict(bank=65536),
        dict(pitch=0),dict(pitch=-1),dict(sx=-1),dict(sy=-1),
        dict(sw=0),dict(sh=0),dict(dw=0),dict(dh=0),
        dict(sw=32768),dict(dw=32768),
        dict(pitch=0x7fffffff,sy=3),dict(sx=20,sw=20),
        dict(dx=320),dict(dy=256),dict(dx=-320,dw=100),
        dict(dy=-256,dh=100)
    ):
        passed+=reject_case(**args)
    print("G3 C2P ZOOM DYNAMIC MC68020 CPU GATE A PASS",passed,
          "source-only geometry/zoom/clipping/ABI tests")

if __name__=="__main__":
    main()
