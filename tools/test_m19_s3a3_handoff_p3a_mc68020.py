#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""MC68020 actual instructions, mocked Exec/graphics/Intuition/DOS LVOs.

Not WinUAE, not a graphics.library ROM, not a Copper execution witness.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack,unpack
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from test_m19_s3a3_handoff_p3a_trace import validate

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
STACK,STOP=0xf0000,0x25000
EXEC,GFX,INTUI,DOS=0x38000,0x40000,0x43000,0x46000
SCREEN,VP=0x50000,0x5002c
CHIP,UC_A,UC_B=0x60000,0x62000,0x63000
CL_A,CL_B=0x64000,0x65000
VIEW,LOFA,LOFB=0x70000,0x71000,0x72000
FILE_HANDLE=0x1234

LVOS={
    EXEC-552:"openlib", EXEC-198:"alloc", EXEC-534:"typeof",
    EXEC-132:"forbid", EXEC-138:"permit", EXEC-414:"closelib",
    INTUI-612:"openscreen",INTUI-378:"make",INTUI-390:"rethink",
    INTUI-66:"closescreen",
    GFX-792:"vp_mode",GFX-594:"uinit",GFX-378:"cwait",
    GFX-372:"cmove",GFX-366:"cbump",GFX-270:"tof",
    DOS-30:"fileopen",DOS-48:"filewrite",DOS-36:"fileclose"
}

def cstr(u,address,limit=96):
    return bytes(u.mem_read(address,limit)).split(b"\0",1)[0].decode("ascii")

class Machine:
    def __init__(self,code,base,fail=None):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x100000)
        self.u.mem_write(base,code)
        self.u.mem_write(4,pack(">I",EXEC))
        self.u.mem_write(INTUI+20,pack(">H",40))
        self.u.mem_write(STACK,pack(">I",STOP))
        for at in LVOS:
            self.u.mem_write(at,b"\x4e\x75")
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=at,end=at)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)
        self.code,self.base,self.fail=code,base,fail
        self.state=base+len(code)-658-128
        assert bytes(self.u.mem_read(self.state,128))==bytes(128)
        self.calls=[]
        self.alloc=0
        self.lock=False
        self.make_count=0
        self.rethink_count=0
        self.frames=0
        self.pending=None
        self.instructions={}
        self.trace=None
        self.close_success=0
    def write(self,u,access,address,size,value,user):
        allow=(
            self.state<=address and address+size<=self.state+128 or
            STACK-512<=address and address+size<=STACK or
            VP+20<=address and address+size<=VP+24
        )
        assert allow,("unapproved native write",hex(address),size,hex(value))
        if VP+20<=address and address+size<=VP+24 and self.make_count==1:
            assert self.lock,("UCL B swap without Forbid",hex(address))
    def call(self,u,address,size,user):
        op=LVOS[address]
        self.calls.append(op)
        if self.lock:
            assert op=="permit",("OS operation under task Forbid",op)
        d0,d1,d2,d3=(u.reg_read(r) for r in D[:4])
        a0,a1=(u.reg_read(r) for r in A[:2])
        result=0
        if op=="openlib":
            name=cstr(u,a1)
            assert name in ("graphics.library","intuition.library","dos.library"),name
            result={"graphics.library":GFX,"intuition.library":INTUI,"dos.library":DOS}[name]
            assert u.reg_read(A[6])==EXEC
        elif op=="openscreen":
            assert u.reg_read(A[6])==INTUI and a0==0
            if self.fail=="openscreen": result=0
            else:
                u.mem_write(VP+20,pack(">I",0))
                u.mem_write(VP+24,pack(">HH",320,256))
                result=SCREEN
        elif op=="vp_mode":
            assert a0==VP and u.reg_read(A[6])==GFX
            result=0 if self.fail=="mode" else 0x21000
        elif op=="alloc":
            assert u.reg_read(A[6])==EXEC
            assert d1==0x10002 and d0==288 or d1==0x10001 and d0==12
            result=(CHIP,UC_A,UC_B)[self.alloc]
            self.alloc+=1
        elif op=="typeof":
            assert u.reg_read(A[6])==EXEC and CHIP<=a1<CHIP+288
            result=2 if self.fail!="chip" else 0
        elif op=="uinit":
            assert d0==6 and a0 in (UC_A,UC_B) and u.reg_read(A[6])==GFX
            cl=CL_A if a0==UC_A else CL_B
            u.mem_write(a0,pack(">III",0,cl,cl))
            u.mem_write(cl,bytes(40))
            self.instructions[a0]=[]
            result=cl
        elif op in ("cwait","cmove"):
            assert u.reg_read(A[6])==GFX and a1 in self.instructions
            assert self.pending is None
            self.pending=(a1,op,d0,d1)
        elif op=="cbump":
            assert self.pending is not None
            uc,prev,v0,v1=self.pending
            assert a1==uc and u.reg_read(A[6])==GFX
            seq=self.instructions[uc]
            seq.append((prev,v0,v1))
            self.pending=None
            cl=CL_A if uc==UC_A else CL_B
            u.mem_write(cl+28,pack(">H",len(seq)))
        elif op=="make":
            assert u.reg_read(A[6])==INTUI and a0==SCREEN
            self.make_count+=1
            if self.make_count==1:
                assert bytes(u.mem_read(VP+20,4))==pack(">I",UC_A)
            if self.make_count==2:
                assert bytes(u.mem_read(VP+20,4))==pack(">I",UC_B)
            if self.fail=="make_b" and self.make_count==2: result=13
        elif op=="rethink":
            assert u.reg_read(A[6])==INTUI
            self.rethink_count+=1
            assert self.rethink_count<=2
            if self.fail=="rethink_b" and self.rethink_count==2:
                result=13
            else:
                u.mem_write(GFX+34,pack(">I",VIEW))
                u.mem_write(GFX+50,pack(">I",LOFA if self.rethink_count==1 else LOFB))
        elif op=="tof":
            assert u.reg_read(A[6])==GFX
            self.frames+=1
        elif op=="forbid":
            assert u.reg_read(A[6])==EXEC and not self.lock and self.make_count==1
            self.lock=True
            if self.fail=="race":
                u.mem_write(VP+20,pack(">I",0x6fff0))
        elif op=="permit":
            assert u.reg_read(A[6])==EXEC and self.lock
            self.lock=False
        elif op=="fileopen":
            assert u.reg_read(A[6])==DOS and cstr(u,d1)=="RAM:M19_P3A_HANDOFF.BIN"
            result=0 if self.fail=="fileopen" else FILE_HANDLE
        elif op=="filewrite":
            assert u.reg_read(A[6])==DOS and d1==FILE_HANDLE and d3==128
            self.trace=bytes(u.mem_read(d2,d3))
            result=d3
        elif op=="fileclose":
            assert u.reg_read(A[6])==DOS and d1==FILE_HANDLE
            result=1
        elif op=="closescreen":
            assert u.reg_read(A[6])==INTUI and a0==SCREEN and not self.lock
            self.close_success+=1
            result=1
        elif op=="closelib":
            assert u.reg_read(A[6])==EXEC and a1 in (GFX,INTUI,DOS)
        else:
            raise AssertionError(("unknown LVO operation",op))
        u.reg_write(D[0],result)
    def run(self):
        u=self.u
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,STACK)
        u.emu_start(self.base,STOP,count=800000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert not self.lock and self.pending is None
        assert self.close_success==1 or self.fail=="openscreen"
        assert bytes(u.mem_read(CHIP,288))==bytes(288),"CHIP dummy bytes modified"
        assert self.alloc==3 or self.fail in ("openscreen","mode","chip")
        if self.alloc==3:
            assert self.instructions[UC_A]==[
                ("cwait",100,64),("cmove",0xdff180,15),("cwait",10000,255)]
            assert self.instructions[UC_B]==[
                ("cwait",100,64),("cmove",0xdff180,0xf0f),("cwait",10000,255)]
        rc=u.reg_read(D[0])
        if self.fail is None:
            assert rc==60,rc
            assert self.frames==750,self.frames   # PAL 150 + 600 TOF
            assert self.make_count==2 and self.rethink_count==2
            result=validate(self.trace)
            assert result["dos_rc"]==60
            assert result["lof_address_changed"]
            assert not result["sprite_dma_fence_proven"]
        elif self.fail in ("make_b","rethink_b","race"):
            assert rc==211,rc
            assert self.trace is None
        elif self.fail=="fileopen":
            assert rc==61,rc
            assert self.trace is None
        elif self.fail=="openscreen":
            assert rc==12 and self.trace is None
        elif self.fail in ("mode","chip"):
            assert rc in (12,13) and self.trace is None
        assert bytes(u.mem_read(self.base,self.state-self.base))==self.code[:self.state-self.base]
        return rc

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary",required=True,type=Path)
    opt=parser.parse_args()
    code=opt.binary.read_bytes()
    # The unmodified linked P2 implementation must remain the same
    # source-assembled 658-byte private native helper, no AP20.
    assert len(code)>658+128
    assert sha256(code[-658:]).hexdigest()=="4e44371359314ab94bda1033963374761c6c052da9665d7c94384ba58c45c4d9"
    n=0
    for base in (0x10000,0x18000):
        for fail in (None,"make_b","rethink_b","race","fileopen","openscreen","mode","chip"):
            rc=Machine(code,base,fail).run()
            print("M19_P3A_CPU_OS_MOCK_CASE",hex(base),fail or "ok",rc,flush=True)
            n+=1
    print("M19_P3A_CPU_OS_MOCK_PASS",n,len(code),sha256(code).hexdigest(),flush=True)

if __name__=="__main__":
    main()
