#!/usr/bin/env python3
"""G3 C2P Blit dynamic screen W/H with MC68020 CPU reference oracle.

Derived from R78 read-only source test; runs actual MC68020 bytes against
trapped AMOS/C2P SDK with geometry independent of 320x256. No WinUAE Gate B.
"""
from __future__ import annotations
from struct import pack
from machine68k import CPUType,Register
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_000
from m19_g3_c2p_dynamic_blit_emit import emit_g3_blit,BANK
from test_m19_g3_c2p_dynamic_open import (
    Harness as OpenHarness,SAVED,CODE,STOP,STACK,STATE,DB,
    BANKPTR,EXEC,AMOS,ARGS,C2P_LIB,CONTEXT,
)

SRC=0x250000
SRCBANK=13
SRC_SIZE=2048
BLIT_CODE=CODE+0x8000
CANARY=b"G3_DST_CANARY"

class H(OpenHarness):
    def __init__(self,*,depth=8,cpu=CPUType.M68020,flags=2,
                 width=320,height=256):
        super().__init__(depth=depth,cpu=cpu,flags=flags,
                         width=width,height=height)
        self.dest_bytes=width*height
        self.src_ptr=SRC
        self.source_len=SRC_SIZE
        self.missing_src=False
        self.bad_mem_src=False
        self.mem.w_block(SRC,bytes([0])*SRC_SIZE)
        self.mem.w_block(SRC-24,pack(">IIIHH8s",0,SRC_SIZE+16,SRCBANK,1,0,b"SPRITE  "))
        self.mem.w_block(BANKPTR+self.dest_bytes,CANARY)
        blob,_=emit_g3_blit()
        self.mem.w_block(BLIT_CODE,blob.replace(BANK,bytes.fromhex("4eb9")+pack(">I",0x2800)))
        assert blob.count(BANK)==2

    def bank_lookup(self,op,pc):
        self.calls.append("getadr")
        number=self.cpu.r_reg(Register.D0)
        ptr=0
        if number==self.bank:ptr=BANKPTR
        elif number==SRCBANK and not self.missing_src:ptr=self.src_ptr
        self.ret(0,a0=ptr)

    def type_of_mem(self,op,pc):
        self.calls.append("type")
        address=self.cpu.r_reg(Register.A1)
        bank_ok=(BANKPTR-24<=address<BANKPTR+self.banklength)
        source_ok=(self.src_ptr-24<=address<self.src_ptr+self.source_len)
        valid=(bank_ok or source_ok or 0x121000<=address<0x121040)
        if self.bad_mem_src and source_ok:valid=False
        self.ret(1 if valid else 0)

    def blit(self,*,bank=SRCBANK,pitch=32,sx=0,sy=0,w=16,h=16,dx=50,dy=50):
        args=(dx,h,w,sy,sx,pitch,bank)
        for i,val in enumerate(args):
            self.mem.w32(ARGS+i*4,val&0xffffffff)
        self.cpu.w_sp(STACK)
        self.mem.w32(STACK,STOP)
        for reg,value in SAVED.items():self.cpu.w_reg(reg,value)
        self.cpu.w_reg(Register.A3,ARGS)
        self.cpu.w_reg(Register.D3,dy&0xffffffff)
        self.cpu.w_reg(Register.D2,0xfee1deaf)
        prior=(self.mem.r_block(STATE,40),self.mem.r_block(DB,48))
        self.calls=[]
        self.cpu.w_pc(BLIT_CODE)
        r=self.m.execute(5_000_000)
        assert r.result is self.end,("R78 did not return",r,self.cpu.r_pc(),self.calls)
        assert self.cpu.r_sp()==STACK+4
        assert self.cpu.r_reg(Register.A3)==ARGS+28,"seven arguments not consumed"
        assert self.cpu.r_reg(Register.D2)==0
        for reg,val in SAVED.items():
            assert self.cpu.r_reg(reg)==val,("AP20 register clobbered",reg)
        assert self.mem.r_block(STATE,40)==prior[0],"blit modified screen state"
        assert self.mem.r_block(DB,48)==prior[1],"blit modified DB/front/back/cookie"
        assert self.mem.r_block(BANKPTR+self.dest_bytes,len(CANARY))==CANARY
        assert self.mem.r_block(DB+48,9)==b"DB_CANARY"
        assert not any(x in self.calls for x in ("destroy","closelib","waitblit",
            "blitbitmap","convert","openlib")),("blit called SDK/Blitter",self.calls)
        return self.cpu.r_reg(Register.D3)

def ref_blit(image,source,*,pitch,sx,sy,w,h,dx,dy,width=320,height=256):
    dest=bytearray(image)
    painted=0
    for j in range(h):
        y=dy+j
        if y<0 or y>=height:continue
        for i in range(w):
            x=dx+i
            if 0<=x<width:
                dest[y*width+x]=source[(sy+j)*pitch+sx+i]
                painted+=1
    return bytes(dest),painted

def run_valid(depth=8,*,pitch=32,sx=0,sy=0,w=16,h=16,dx=50,dy=50,
              width=320,height=256):
    harn=H(depth=depth,width=width,height=height)
    try:
        source=bytes((x*17+y*13)%256 for y in range(64) for x in range(32))
        harn.mem.w_block(SRC,source)
        dest=bytes((i*3+19)&255 for i in range(harn.dest_bytes))
        harn.mem.w_block(BANKPTR,dest)
        assert harn.run()==1,"Open needed before Blit"
        params=dict(pitch=pitch,sx=sx,sy=sy,w=w,h=h,dx=dx,dy=dy)
        expected,npix=ref_blit(dest,source,width=width,height=height,**params)
        assert npix>0
        assert harn.blit(**params)==1
        actual=harn.mem.r_block(BANKPTR,harn.dest_bytes)
        assert actual==expected,("incorrect clipping or pixels",depth,params,
                                 next((i for i,(a,b) in enumerate(zip(actual,expected))
                                       if a!=b),None))
        assert harn.mem.r_block(SRC,len(source))==source,"source bank modified"
        assert harn.calls.count("getadr")==2,"must re-fetch both banks"
        return 1
    finally:harn.cleanup()

def run_reject(label,*,alter=None,width=320,height=256,**kwargs):
    harn=H(width=width,height=height)
    try:
        assert harn.run()==1
        harn.mem.w_block(BANKPTR,bytes([91])*harn.dest_bytes)
        before=harn.mem.r_block(BANKPTR,harn.dest_bytes)
        if alter:alter(harn)
        before=harn.mem.r_block(BANKPTR,harn.dest_bytes)
        try:
            status=harn.blit(**kwargs)
        except Exception as exc:
            raise AssertionError(("G3 rejected geometry did not return",
                                  label,kwargs)) from exc
        assert status==0,(label,harn.calls)
        assert harn.mem.r_block(BANKPTR,harn.dest_bytes)==before,("wrote on rejected call",label)
        return 1
    finally:harn.cleanup()

def no_ctx(h):h.mem.w32(DB+40,0)
def null_lib(h):h.mem.w32(DB+24,0)
def bad_src_flags(h):h.mem.w16(SRC-12,2)
def bad_src_number(h):h.mem.w32(SRC-16,14)
def bad_src_len(h):h.mem.w32(SRC-20,16+32)
def missing_src(h):h.missing_src=True
def bad_type(h):h.bad_mem_src=True
def short_dest(h):h.mem.w32(BANKPTR-20,16+h.dest_bytes-1)
def bad_dest_flags(h):h.mem.w16(BANKPTR-12,2)
def alias(h):
    # A second, separately numbered DATA bank placed INSIDE bank 12;
    # both headers are independently valid, but the allocations overlap.
    h.src_ptr=BANKPTR+4096
    h.mem.w_block(h.src_ptr-24,
       pack(">IIIHH8s",0,2048+16,SRCBANK,1,0,b"ALIAS   "))

def cpu_000():
    h=H(cpu=CPUType.M68000,flags=0)
    try:
        # Artificially supply an active C2P context to prove CPU guard.
        for off,value in ((24,C2P_LIB),(28,CONTEXT),(32,12),(36,8),
                          (40,0x43325031)):
            h.mem.w32(DB+off,value)
        before=h.mem.r_block(BANKPTR,h.dest_bytes)
        assert h.blit()==0 and h.mem.r_block(BANKPTR,h.dest_bytes)==before
        assert not h.calls,("68000 accessed bank before CPU guard",h.calls)
        return 1
    finally:h.cleanup()

def main():
    core,labels=emit_g3_blit()
    assert core.count(BANK)==2 and len(core)%2==0
    code=core.replace(BANK,b"\x4e\xb9"+pack(">I",0x2800))
    instr=list(Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_000).disasm(code,0))
    assert sum(i.size for i in instr)==len(code),"invalid MC68020 encoding"
    assert {"clip_right","clip_top","clip_bottom","clip_done",
            "copy_pixel","copy_row","mul32"} <= set(labels)
    passed=0
    for width,height in ((64,32),(160,128),(320,200),(320,256),
                         (512,384),(640,256),(640,512)):
        for depth in (1,2,4,8):
            passed+=run_valid(depth=depth,width=width,height=height,
                              dx=5,dy=7)
            for x,y in ((-3,1),(width-8,20),(4,-4),
                        (8,height-5),(width-16,height-16)):
                passed+=run_valid(depth=depth,width=width,height=height,
                                  dx=x,dy=y)
    for desc,args in (
        ("no C2P context",dict(alter=no_ctx)),
        ("no c2p library",dict(alter=null_lib)),
        ("source flags",dict(alter=bad_src_flags)),
        ("source bank header",dict(alter=bad_src_number)),
        ("source bank too short",dict(alter=bad_src_len,sy=4)),
        ("missing source",dict(alter=missing_src)),
        ("source invalid memory",dict(alter=bad_type)),
        ("destination too short",dict(alter=short_dest)),
        ("destination flags",dict(alter=bad_dest_flags)),
        ("source/destination overlap",dict(alter=alias)),
        ("same source/dest bank",dict(bank=12)),
        ("source bank missing",dict(bank=14)),
        ("bad pitch",dict(pitch=0)),
        ("negative pitch",dict(pitch=-2)),
        ("negative sx",dict(sx=-1)),
        ("negative sy",dict(sy=-1)),
        ("width zero",dict(w=0)),
        ("height zero",dict(h=0)),
        ("row beyond pitch",dict(sx=20,pitch=32,w=20)),
        ("out of source",dict(sy=63,h=2)),
        ("overflow source y",dict(sy=0x7fffffff,h=3)),
        ("beyond right",dict(dx=320)),
        ("beyond bottom",dict(dy=256)),
        ("fully left",dict(dx=-320)),
        ("fully top",dict(dy=-256)),
    ):
        passed+=run_reject(desc,**args)
    passed+=cpu_000()
    print("G3 C2P BLIT DYNAMIC MC68020 CPU GATE A PASS",passed,
          "source-only exact pixels/clipping/refusal/ABI")
    print("C2P SDK integration and AMOS Runtime/Compiler B/C NOT RUN")


if __name__=="__main__":main()
