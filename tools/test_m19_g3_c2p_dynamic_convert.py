#!/usr/bin/env python3
"""G3 C2P Convert dynamic Bitmap W/H/Depth, MC68020 CPU-only Gate A.

Real source emitter bytes under Musashi with trap-backed AMOS/C2P/Graphics.
Checks real-sized BitMap allocations, CPU registers, SafePort, source
reallocation, bank size, no implicit Swap and full back-plane isolation.
This is NOT WinUAE Runtime B, actual Compiler C or physical DMA D.
"""
from __future__ import annotations

from struct import pack
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_000
from machine68k import CPUType,Register
from m19_g3_c2p_dynamic_convert_emit import emit_g3_convert,BANK
from test_m19_g3_c2p_dynamic_open import (
    Harness as OpenHarness,SAVED,BANKPTR,BANK_SERVICE,CODE,STOP,
    EXEC,GFX,C2P_LIB,AMOS,STATE,DB,SB0,SB1,BMP,CONTEXT,ARGS,STACK,
)

CONVERT_CODE=CODE+0x5000
BM0,BM1=0x124000,0x124100
SRC=0x230000
DEST0=0x290000
DEST1=0x300000
BANKPTR2=0x360000

class ConvertHarness(OpenHarness):
    def __init__(self,*,depth=8,width=320,height=256,
                 cpu=CPUType.M68020,flags=2,**options):
        self.bank_address=BANKPTR
        self.ready_safe=False
        self.fail_convert=False
        self.fail_set_convert=False
        self.partial_blit=False
        super().__init__(depth=depth,width=width,height=height,
                         cpu=cpu,flags=flags,**options)
        self.bpr=2*((width+15)//16)
        self.planebytes=self.bpr*height
        self.totalplanes=self.planebytes*depth
        blob,_=emit_g3_convert()
        assert blob.count(BANK)==1
        self.mem.w_block(CONVERT_CODE,blob.replace(
            BANK,b"\x4e\xb9"+pack(">I",BANK_SERVICE)))
        self.trap(C2P_LIB-90,self.sdk_convert)
        self.trap(GFX-30,self.blit_bitmap)
        self.trap(EXEC-372,self.get_message)
        for bmp,base in ((BM0,DEST0),(BM1,DEST1)):
            self.mem.w_block(bmp,pack(">HHBBH",self.bpr,height,0,depth,0))
            for i in range(depth):
                self.mem.w32(bmp+8+i*4,base+i*self.planebytes)
            self.mem.w_block(base,bytes([0xa5])*self.totalplanes)
        self.mem.w_block(SRC,bytes([0])*self.totalplanes)
        for i in range(depth):
            self.mem.w32(BMP+8+i*4,SRC+i*self.planebytes)
        self.mem.w32(SB0,BM0)
        self.mem.w32(SB1,BM1)
        self.mem.w32(SB0+4,0x33333330)
        self.mem.w32(SB1+4,0x33333334)
        self.mem.w32(DB+12,0x34800)
        self.mem.w32(DB+16,0x34900)
        self.mem.w32(DB+20,0)

    def bank_lookup(self,_op,_pc):
        self.calls.append("getadr")
        assert self.cpu.r_reg(Register.A5)==AMOS
        ptr=self.bank_address if self.cpu.r_reg(Register.D0)==self.bank else 0
        self.ret(0,a0=ptr)

    def type_of_mem(self,_op,_pc):
        self.calls.append("type")
        ptr=self.cpu.r_reg(Register.A1)
        is_bank=(BANKPTR-24<=ptr<BANKPTR+self.banklength or
                 BANKPTR2-24<=ptr<BANKPTR2+self.banklength)
        is_header=(BMP<=ptr<BMP+40 or BM0<=ptr<BM0+40 or BM1<=ptr<BM1+40)
        is_sb=(SB0<=ptr<SB0+8 or SB1<=ptr<SB1+8)
        is_chip=(SRC<=ptr<SRC+self.totalplanes or
                 DEST0<=ptr<DEST0+self.totalplanes or
                 DEST1<=ptr<DEST1+self.totalplanes)
        if self.fail=="bad_src_chip" and ptr==SRC+self.totalplanes-1:
            is_chip=False
        self.ret(2 if is_chip else 1 if is_bank or is_header or is_sb else 0)

    def set_param(self,_op,_pc):
        self.calls.append("set")
        if self.fail_set_convert:
            self.ret(37)
            return
        assert self.cpu.r_reg(Register.A0)==CONTEXT
        self.params[self.cpu.r_reg(Register.D0)]=self.cpu.r_reg(Register.D1)
        self.ret(0)

    def sdk_convert(self,_op,_pc):
        self.calls.append("convert")
        assert self.cpu.r_reg(Register.A0)==CONTEXT
        assert self.cpu.r_reg(Register.A6)==C2P_LIB
        if not self.fail_convert:
            for i in range(self.depth):
                self.mem.w_block(SRC+i*self.planebytes,
                                 bytes([i*17+3])*self.planebytes)
        self.ret(33 if self.fail_convert else 0)

    def get_message(self,_op,_pc):
        self.calls.append("getmsg")
        assert self.cpu.r_reg(Register.A0)==self.mem.r32(DB+12)
        self.ret(0x44400 if self.ready_safe else 0)

    def blit_bitmap(self,_op,_pc):
        self.calls.append("blit")
        assert self.cpu.r_reg(Register.A6)==GFX
        assert self.cpu.r_reg(Register.A0)==BMP
        front=self.mem.r32(DB+8)
        expected_back=BM1 if front==0 else BM0
        assert self.cpu.r_reg(Register.A1)==expected_back
        assert self.cpu.r_reg(Register.A2)==0
        args=[self.cpu.r_reg(getattr(Register,f"D{i}")) for i in range(6)]
        assert args==[0,0,0,0,self.width,self.height],("BltBitmap geometry",args)
        assert self.cpu.r_reg(Register.D6)==0xc0
        assert self.cpu.r_reg(Register.D7)==0xff
        for i in range(self.depth):
            src=self.mem.r32(BMP+8+4*i)
            dst=self.mem.r32(expected_back+8+4*i)
            self.mem.w_block(dst,self.mem.r_block(src,self.bpr))
        self.ret(self.depth-1 if self.partial_blit else self.depth)

    def run_convert(self):
        self.calls=[]
        self.cpu.w_sp(STACK);self.mem.w32(STACK,STOP)
        for reg,value in SAVED.items():
            self.cpu.w_reg(reg,value)
        self.cpu.w_reg(Register.A3,ARGS)
        self.cpu.w_reg(Register.D3,0xabababab)
        self.cpu.w_pc(CONVERT_CODE)
        result=self.m.execute(8_000_000)
        assert result.result is self.end,("Convert did not return",
                                          result,self.cpu.r_pc(),self.calls)
        assert self.cpu.r_sp()==STACK+4
        assert self.cpu.r_reg(Register.A3)==ARGS
        assert self.cpu.r_reg(Register.D2)==0
        for reg,value in SAVED.items():
            assert self.cpu.r_reg(reg)==value,("ABI clobber",reg)
        assert self.mem.r_block(DB+48,9)==b"DB_CANARY"
        assert self.mem.r_block(BMP+40,10)==b"BMP_CANARY"
        return self.cpu.r_reg(Register.D3)

def valid_case(*,width,height,depth):
    h=ConvertHarness(width=width,height=height,depth=depth)
    try:
        assert h.run()==1,"G3 dynamic Open rejected a valid mode"
        assert h.run_convert()==1,("G3 Convert failed",width,height,depth,h.calls)
        assert h.calls.count("set")==h.calls.count("convert")==h.calls.count("blit")==1
        assert h.calls.count("waitblit")==2
        assert h.mem.r_block(DEST1,h.bpr)==bytes([3])*h.bpr
        assert h.mem.r_block(DEST0,h.bpr)==bytes([0xa5])*h.bpr,"front modified"
        assert h.mem.r32(DB+8)==0,"implicit Swap"
        return 1
    finally:
        h.cleanup()

def main():
    code,labels=emit_g3_convert()
    assert len(code)%2==0 and code.count(BANK)==1
    decoded=list(Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_000)
                 .disasm(code.replace(BANK,b"\x4e\xb9"+
                                      pack(">I",BANK_SERVICE)),0))
    assert sum(i.size for i in decoded)==len(code),"invalid MC68020 opcodes"
    assert {"plane_srcbm","plane_backbm","safe","reject"} <= set(labels)
    tested=0
    for width,height in ((64,32),(160,128),(320,200),(320,256),
                         (512,384),(640,256),(640,512)):
        for depth in range(1,9):
            tested+=valid_case(width=width,height=height,depth=depth)
    h=ConvertHarness()
    try:
        assert h.run()==1
        h.mem.w32(DB+20,3)
        assert h.run_convert()==0 and "convert" not in h.calls
        h.ready_safe=True
        assert h.run_convert()==1 and h.mem.r32(DB+20)==2
        h.mem.w32(DB+8,1)
        assert h.run_convert()==1 and h.mem.r_block(DEST0,h.bpr)==bytes([3])*h.bpr
        tested+=3
    finally:
        h.cleanup()
    for failure in ("fail_convert","fail_set_convert","partial_blit",
                    "removed_bank","short_bank","bad_src_chip","bad_back_plane",
                    "closed","bad_depth","no_context","bad_cpu",
                    "bad_front_index","bad_back_bpr","front_alias"):
        h=ConvertHarness()
        try:
            assert h.run()==1
            if failure=="fail_convert":h.fail_convert=True
            if failure=="fail_set_convert":h.fail_set_convert=True
            if failure=="partial_blit":h.partial_blit=True
            if failure=="removed_bank":h.bank_address=0
            if failure=="short_bank":h.mem.w32(BANKPTR-20,h.banklength+15)
            if failure=="bad_src_chip":h.fail="bad_src_chip"
            if failure=="bad_back_plane":h.mem.w32(BM1+8,0)
            if failure=="closed":h.run(close=True)
            if failure=="bad_depth":h.mem.w32(STATE+28,0)
            if failure=="no_context":h.mem.w32(DB+28,0)
            if failure=="bad_cpu":h.mem.w16(EXEC+0x128,0)
            if failure=="bad_front_index":h.mem.w32(DB+8,2)
            if failure=="bad_back_bpr":h.mem.w16(BM1,h.bpr-2)
            if failure=="front_alias":h.mem.w32(SB0,BM1)
            result=h.run_convert()
            assert result==0,(failure,result,h.calls)
            if failure!="partial_blit":
                assert "blit" not in h.calls,(failure,h.calls)
            tested+=1
        finally:
            h.cleanup()
    h=ConvertHarness()
    try:
        assert h.run()==1
        h.mem.w_block(BANKPTR2-24,pack(">IIIHH8s",
             0,h.banklength+16,h.bank,1,0,b"C2PRAW  "))
        h.mem.w_block(BANKPTR2,b"Q"*h.banklength)
        h.bank_address=BANKPTR2
        assert h.run_convert()==1 and h.params[4]==BANKPTR2
        tested+=1
    finally:
        h.cleanup()
    print("G3 C2P CONVERT 1..8 PLANES DYNAMIC MC68020 CPU GATE A PASS",
          tested,"screen/SDK/BitMap/SAFE/ABI/rollback cases")
    print("OS mocks only: no real WinUAE, AMOS Compiler or DMA")

if __name__=="__main__":
    main()
