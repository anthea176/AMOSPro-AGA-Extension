#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P3c actual MC68020 CPU, mocked OS, two relocations and fault injection.

Not real Intuition, not Copper execution, not WinUAE visual / DMA proof.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack,unpack
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from test_m19_s3a3_handoff_p3c_trace import validate

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
STACK,STOP=0x1e0000,0x25000
EXEC,GFX,INTUI,DOS=0x38000,0x40000,0x43000,0x46000
SCREEN,VP,WINDOW=0x50000,0x5002c,0x56000
DESC,OSDATA,BLANK,CMAP=0x57000,0x58000,0x59000,0x5a000
CHIP,UC_A,UC_B,UC_C=0x60000,0xa0000,0xa1000,0xa2000
CL_A,CL_B,CL_C=0xb0000,0xb1000,0xb2000
VIEW,LOFA,LOFB,LOFC=0xd0000,0xd1000,0xd2000,0xd3000
FILE_HANDLE=0x1234
HDR=0x60407000
LVOS={
    EXEC-552:"openlib", EXEC-198:"alloc", EXEC-534:"typeof",
    EXEC-132:"forbid", EXEC-138:"permit", EXEC-414:"closelib",
    INTUI-612:"openscreen",INTUI-606:"openwindow",
    INTUI-270:"setpointer",INTUI-60:"clearpointer",INTUI-72:"closewindow",
    INTUI-378:"make",INTUI-390:"rethink",INTUI-66:"closescreen",
    GFX-792:"vp_mode",GFX-708:"video",GFX-192:"palette",
    GFX-390:"bitmap",GFX-1020:"allocsprite",GFX-930:"getsprite",
    GFX-426:"movesprite",GFX-594:"uinit",GFX-378:"cwait",
    GFX-372:"cmove",GFX-366:"cbump",GFX-270:"tof",
    DOS-30:"fileopen",DOS-48:"filewrite",DOS-36:"fileclose"
}

def asciiz(u,ptr,limit=96):
    return bytes(u.mem_read(ptr,limit)).split(b"\0",1)[0].decode("ascii")

class Machine:
    def __init__(self,code,base,fail=None):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x200000)
        self.u.mem_write(base,code)
        self.u.mem_write(4,pack(">I",EXEC))
        self.u.mem_write(GFX+16,pack(">H",1032))
        self.u.mem_write(GFX+20,pack(">H",40))
        self.u.mem_write(INTUI+20,pack(">H",40))
        self.u.mem_write(STACK,pack(">I",STOP))
        for addr in LVOS:
            self.u.mem_write(addr,b"\x4e\x75")
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=addr,end=addr)
        self.base,self.code,self.fail=base,code,fail
        self.state=base+len(code)-658-320
        assert bytes(self.u.mem_read(self.state,320))==bytes(320)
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
        self.window_screen_ref=None
        self.bitmap=None
        self.sprite_owner=False
        self.pointer_clear=False
        self.window_closed=False
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)

    def write(self,u,access,address,size,value,user):
        in_range=lambda lo,length:lo<=address and address+size<=lo+length
        allow=(in_range(self.state,320) or in_range(STACK-1024,1024)
               or in_range(VP+20,4) or in_range(VP+4,4) or in_range(CHIP,24576)
               or in_range(UC_A,12) or in_range(UC_B,12) or in_range(UC_C,12)
               or in_range(CL_A,40) or in_range(CL_B,40) or in_range(CL_C,40)
               or in_range(OSDATA,72) or in_range(DESC,16)
               or in_range(GFX+34,4) or in_range(GFX+50,4)
               or in_range(GFX+166,1) or in_range(GFX+444,2)
               or (self.bitmap is not None and in_range(self.bitmap,40)))
        if not allow and self.base<=address and address+size<=self.state:
            # One file-local pointer is filled with the caller's own Screen.
            if size==4 and value==SCREEN and self.window_screen_ref is None:
                self.window_screen_ref=address
                allow=True
            elif size==4 and address==self.window_screen_ref and value==SCREEN:
                allow=True
        assert allow,("unapproved native write",hex(address),size,hex(value))
        if in_range(VP+20,4) and ((self.make_count==1 and value==UC_B) or
                                    (self.make_count==2 and value==UC_C)):
            assert self.lock,("new UCL installed without short Forbid",hex(address))

    def call(self,u,address,size,user):
        op=LVOS[address]
        self.calls.append(op)
        if self.lock:
            assert op=="permit",("blocking API under Forbid",op)
        d0,d1,d2,d3=(u.reg_read(r) for r in D[:4])
        a0,a1,a2=(u.reg_read(r) for r in A[:3])
        lib=u.reg_read(A[6])
        result=0
        if op=="openlib":
            assert lib==EXEC
            name=asciiz(u,a1)
            assert name in ("graphics.library","intuition.library","dos.library"),name
            result={"graphics.library":GFX,"intuition.library":INTUI,"dos.library":DOS}[name]
        elif op=="openscreen":
            assert lib==INTUI and a0==0
            if self.fail=="openscreen":
                result=0
            else:
                u.mem_write(VP+4,pack(">I",CMAP))
                u.mem_write(VP+20,pack(">I",0))
                u.mem_write(VP+24,pack(">HH",320,256))
                result=SCREEN
        elif op=="vp_mode":
            assert lib==GFX and a0==VP
            result=0 if self.fail=="mode" else 0x21000
        elif op=="openwindow":
            assert lib==INTUI and a0==0 and self.window_screen_ref is not None
            assert bytes(u.mem_read(self.window_screen_ref,4))==pack(">I",SCREEN)
            result=0 if self.fail=="openwindow" else WINDOW
        elif op=="alloc":
            assert lib==EXEC
            expected=((72,0x10002,BLANK),
                      (24576,0x10002,CHIP),
                      (12,0x10001,UC_A),
                      (12,0x10001,UC_B),
                      (12,0x10001,UC_C))
            assert self.alloc<len(expected)
            n,flags,ptr=expected[self.alloc]
            assert d0==n and d1==flags,(self.alloc,d0,d1)
            result=0 if ((self.fail=="chip_alloc" and self.alloc==1) or
                         (self.fail=="uclc_alloc" and self.alloc==4)) else ptr
            self.alloc+=1
        elif op=="typeof":
            assert lib==EXEC
            assert (BLANK<=a1<BLANK+72 or CHIP<=a1<CHIP+24576
                    or OSDATA<=a1<OSDATA+72)
            result=0 if self.fail=="chip_type" and CHIP<=a1<CHIP+24576 else 2
        elif op=="setpointer":
            assert lib==INTUI and a0==WINDOW and a1==BLANK
            assert d0==16 and d1==16
        elif op=="clearpointer":
            assert lib==INTUI and a0==WINDOW
            self.pointer_clear=True
        elif op=="closewindow":
            assert lib==INTUI and a0==WINDOW and self.pointer_clear
            self.window_closed=True
        elif op=="video":
            assert lib==GFX and a0==CMAP
            result=13 if self.fail=="video" else 0
        elif op=="palette":
            assert lib==GFX and a0==VP and d0==32
            words=unpack(">32H",bytes(u.mem_read(a1,64)))
            assert words[17]==0xf44 and words[18]==0xff0
        elif op=="bitmap":
            assert lib==GFX and d0==2 and d1==16 and d2==16
            self.bitmap=a0
            # 2 BytesPerRow, 16 rows, 0 Flags, 2 Depth.
            u.mem_write(a0,pack(">HHBB",2,16,0,2)+bytes(34))
        elif op=="allocsprite":
            assert lib==GFX and a2==self.bitmap
            assert unpack(">4I",bytes(u.mem_read(a1,16)))==(0x81000000,16,0,0)
            if self.fail=="allocsprite": result=0
            else:
                u.mem_write(DESC,pack(">IHHHHHH",OSDATA,16,16,0,0,1,0))
                result=DESC
        elif op=="getsprite":
            assert lib==GFX and a2==DESC
            assert unpack(">4I",bytes(u.mem_read(a1,16)))==(0x82000020,1,0,0)
            if self.fail=="getsprite":
                result=0
            else:
                self.sprite_owner=True
                u.mem_write(DESC+10,pack(">H",1))
                u.mem_write(GFX+166,b"\x02")
                u.mem_write(GFX+444,pack(">H",1))
                result=1
        elif op=="movesprite":
            assert lib==GFX and self.sprite_owner
            assert a0==VP and a1==DESC and d0==48 and d1==96
            u.mem_write(OSDATA,pack(">I",HDR))
        elif op=="uinit":
            assert lib==GFX and a0 in (UC_A,UC_B,UC_C) and d0==12
            cl={UC_A:CL_A,UC_B:CL_B,UC_C:CL_C}[a0]
            u.mem_write(a0,pack(">III",0,cl,cl))
            u.mem_write(cl,bytes(40))
            self.instructions[a0]=[]
            result=cl
        elif op in ("cwait","cmove"):
            assert lib==GFX and a1 in self.instructions and self.pending is None
            self.pending=(a1,op,d0,d1)
        elif op=="cbump":
            assert lib==GFX and self.pending is not None
            uc,prev,v0,v1=self.pending
            assert a1==uc
            seq=self.instructions[uc]
            seq.append((prev,v0,v1))
            self.pending=None
            cl={UC_A:CL_A,UC_B:CL_B,UC_C:CL_C}[uc]
            u.mem_write(cl+28,pack(">H",len(seq)))
        elif op=="make":
            assert lib==INTUI and a0==SCREEN
            self.make_count+=1
            if self.make_count==1:
                assert bytes(u.mem_read(VP+20,4))==pack(">I",UC_A)
            if self.make_count==2:
                assert bytes(u.mem_read(VP+20,4))==pack(">I",UC_B)
            if self.make_count==3:
                assert bytes(u.mem_read(VP+20,4))==pack(">I",UC_C)
            if ((self.fail=="make_b" and self.make_count==2) or
                (self.fail=="make_c" and self.make_count==3)):
                result=13
        elif op=="rethink":
            assert lib==INTUI
            self.rethink_count+=1
            assert self.rethink_count<=3
            if ((self.fail=="rethink_b" and self.rethink_count==2) or
                (self.fail=="rethink_c" and self.rethink_count==3)):
                result=13
            else:
                u.mem_write(GFX+34,pack(">I",VIEW))
                u.mem_write(GFX+50,pack(">I",{1:LOFA,2:LOFB,3:LOFC}[self.rethink_count]))
        elif op=="tof":
            assert lib==GFX
            self.frames+=1
        elif op=="forbid":
            assert lib==EXEC and not self.lock and self.make_count in (1,2)
            self.lock=True
            if (self.fail=="race" and self.make_count==1) or (self.fail=="race_c" and self.make_count==2):
                u.mem_write(VP+20,pack(">I",0x6fff0))
        elif op=="permit":
            assert lib==EXEC and self.lock
            self.lock=False
        elif op=="fileopen":
            assert lib==DOS and asciiz(u,d1)=="RAM:M19_P3C_RETIRE.BIN"
            result=0 if self.fail=="fileopen" else FILE_HANDLE
        elif op=="filewrite":
            assert lib==DOS and d1==FILE_HANDLE and d3==320
            self.trace=bytes(u.mem_read(d2,d3))
            result=d3
        elif op=="fileclose":
            assert lib==DOS and d1==FILE_HANDLE
            result=1
        elif op=="closescreen":
            assert lib==INTUI and a0==SCREEN and not self.lock
            self.close_success+=1
            result=0 if self.fail=="close" else 1
        elif op=="closelib":
            assert lib==EXEC and a1 in (GFX,INTUI,DOS)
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
        assert bytes(u.mem_read(OSDATA+4,64))==bytes(64)
        assert bytes(u.mem_read(CHIP,4096))==bytes(4096),"old0 guard mutated"
        assert bytes(u.mem_read(CHIP+8192,4096))==bytes(4096),"first guard mutated"
        assert bytes(u.mem_read(CHIP+16384,4096))==bytes(4096),"second guard mutated"
        assert bytes(u.mem_read(CHIP+20480,4096))==bytes(4096),"neutral stream mutated"
        if self.instructions and self.fail not in ("chip_alloc","chip_type","openwindow",
                                                   "mode","openscreen","video",
                                                   "allocsprite","getsprite","uclc_alloc"):
            for uc,ptr,col in ((UC_A,CHIP+4096,0x00f),
                               (UC_B,CHIP+12288,0xf0f),
                               (UC_C,CHIP+20480,0x0f0)):
                assert self.instructions[uc]==[
                    ("cwait",32,64),
                    ("cmove",0xdff124,ptr>>16),
                    ("cmove",0xdff126,ptr&65535),
                    ("cmove",0xdff148,0x2100),
                    ("cmove",0xdff14a,0x2100),
                    ("cwait",100,64),
                    ("cmove",0xdff180,col),
                    ("cwait",10000,255)
                ],(uc,self.instructions[uc])
            a=pack(">I",HDR)+(pack(">HH",0xffff,0)*16)+bytes(4)
            b=pack(">I",HDR)+(pack(">HH",0,0xffff)*16)+bytes(4)
            assert bytes(u.mem_read(CHIP+4096,72))==a
            assert bytes(u.mem_read(CHIP+12288,72))==b
            assert bytes(u.mem_read(CHIP+4096+72,4096-72))==bytes(4096-72)
            assert bytes(u.mem_read(CHIP+12288+72,4096-72))==bytes(4096-72)
        rc=u.reg_read(D[0])
        if self.fail in (None,"fileopen","close"):
            assert self.frames==2500,self.frames
            assert self.sprite_owner and self.make_count==3
            assert self.rethink_count==3
            assert self.window_closed and self.pointer_clear
            if self.fail=="fileopen":
                assert rc==65 and self.trace is None,rc
            elif self.fail=="close":
                assert rc==214 and self.trace is not None,rc
                assert validate(self.trace)["cpu_os_handoffs_accepted"]==2
            else:
                assert rc==64,rc
                receipt=validate(self.trace)
                assert receipt["owned_sprite_channel"]==1
                assert not receipt["safe_to_free_any_stream"]
        elif self.fail in ("make_b","rethink_b","race"):
            assert rc==213 and self.trace is None,rc
            assert self.sprite_owner and self.window_closed
        elif self.fail in ("make_c","rethink_c","race_c"):
            assert rc==215 and self.trace is None,rc
            assert self.sprite_owner and self.window_closed
        elif self.fail=="openscreen":
            assert rc==12 and self.trace is None
        else:
            assert rc in (12,13,14), (self.fail,rc)
            assert self.trace is None
        return rc

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary",required=True,type=Path)
    opt=p.parse_args()
    code=opt.binary.read_bytes()
    assert len(code)>658+320
    assert sha256(code[-658:]).hexdigest()=="4e44371359314ab94bda1033963374761c6c052da9665d7c94384ba58c45c4d9"
    n=0
    for base in (0x10000,0x18000):
        for fault in (None,"make_b","rethink_b","race",
                      "make_c","rethink_c","race_c",
                      "fileopen","close","openscreen","openwindow","mode",
                      "video","chip_alloc","chip_type","allocsprite",
                      "getsprite","uclc_alloc"):
            try:
                ret=Machine(code,base,fault).run()
                print("M19_P3C_CPU_MOCK_CASE",hex(base),fault or "ok",ret,flush=True)
            except Exception:
                print("M19_P3C_CPU_MOCK_FAIL",hex(base),fault or "ok",flush=True)
                raise
            n+=1
    print("M19_P3C_CPU_MOCK_PASS",n,len(code),sha256(code).hexdigest(),flush=True)
