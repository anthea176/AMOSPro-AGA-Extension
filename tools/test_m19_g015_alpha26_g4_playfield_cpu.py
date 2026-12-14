#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact alpha.26 standalone Playfield AP20, cooperative OS mock.

Use the fixed root from build_m19_s3a1_close_split_in_memory, the
source-owned CORE State anchor and actual public Playfield token. Verify
the guard, independent GET/SET/LOF observations, rollback and -211.
No actual Intuition rebuild, Sprite DMA, Runtime or Compiler claim.
"""
from itertools import product
from struct import pack
from unittest.mock import patch
from test_m19_g015_alpha26_g12_cpu import (
    active,install,call,route,generic,AMOS,GFX,DR,AR,UC_CPU_M68K_M68020,
)
from test_m5_generic import EXEC,INTUI,SCREEN
from build_m19_s3a1_close_split_in_memory import ROOT_AT

CORE=0x440000
ST=CORE+0x1c2
CELL=CORE+ROOT_AT
VP,CM,WIN=SCREEN+44,0x57000,0x5b000
VIEW,CPR,LOF,DSP,HIDDEN=0x60000,0x60100,0x60200,0x60300,0x60400


class Playfield(generic.Machine):
    def __init__(self,raw,parts,rows,layout,version):
        super().__init__(raw,None)
        assert ROOT_AT==63334
        root=bytes.fromhex("00000000414753490001001000000000")
        assert parts[145][ROOT_AT:ROOT_AT+16]==root
        assert parts[145][0x1c2:0x1ea]==bytes(40)
        self.uc.mem_write(CORE,parts[145])
        entry,group,offset=route(parts,rows,"aga sprite playfield")
        assert (entry,group,offset)==(255,256,0)
        self.pc=install(self,parts,rows,"aga sprite playfield",layout)
        self.put(AMOS+456,ST)
        for off,val in ((0,SCREEN),(4,INTUI),(8,GFX),(12,320),
                        (16,256),(20,256),(28,8),(36,WIN)):
            self.put(ST+off,val)
        self.put(WIN+46,SCREEN);self.put(SCREEN+48,CM)
        self.put(VP,HIDDEN);self.put(HIDDEN,0)
        self.word(HIDDEN+32,0xe000)
        self.word(VP+24,320);self.word(VP+26,256);self.word(VP+32,0x5000)
        self.put(VP+8,DSP);self.put(DSP+20,LOF)
        self.put(VIEW,VP);self.put(VIEW+4,CPR)
        self.put(CPR+4,LOF);self.word(CPR+8,4)
        self.put(GFX+34,VIEW);self.put(GFX+50,LOF)
        self.put(LOF,0x01040224);self.put(LOF+4,0xfffffffe)
        self.uc.mem_write(VP+34,b"\x24")
        self.uc.mem_write(CM+1,b"\x02");self.word(CM+2,256)
        self.uc.mem_write(CM+18,b"\x01")
        self.word(EXEC+16,702);self.word(EXEC+20,40)
        self.word(INTUI+16,800);self.word(INTUI+20,version)
        self.word(GFX+16,1100);self.word(GFX+18,512);self.word(GFX+20,version)
        self.uc.mem_write(GFX+166,b"\x01")
        self.threshold=4
        self.events=[];self.waits=0
        self.registry=0;self.forbid=0
        self.fail_get=False;self.capable=True
        self.fail_set=self.fail_make=self.fail_rethink=0
        self.copper_stuck=False
        for base,offs in ((EXEC,(534,132,138,594)),
                          (GFX,(792,756,708,270)),(INTUI,(378,390))):
            for off in offs:self.uc.mem_write(base-off,b"\x4e\x75")

    def word(self,a,value):
        self.uc.mem_write(a,pack(">H",value))

    def ret(self,result=0):
        self.uc.reg_write(DR[0],result)
        self.uc.reg_write(DR[1],0xdeadbeef)
        self.uc.reg_write(AR[0],0xbad000)
        self.uc.reg_write(AR[1],0xbad100)
        pc=self.get(self.a(7))
        self.uc.reg_write(AR[7],self.a(7)+4)
        self.uc.reg_write(DR[0],result)
        from unicorn.m68k_const import UC_M68K_REG_PC
        self.uc.reg_write(UC_M68K_REG_PC,pc)

    def os_call(self,uc,address,size,user):
        rc=0
        if address==EXEC-534:
            p=self.a(1)
            rc=3 if LOF<=p<LOF+16 else int(4096<=p<0x1000000)
        elif address==EXEC-132:
            assert self.forbid==0;self.forbid=1
        elif address==EXEC-138:
            assert self.forbid==1;self.forbid=0
        elif address==EXEC-594:
            assert self.forbid==1
            assert self.cstring(self.a(1))==b"AMOSPro.AGA.AGSP.S1.root.v1"
            rc=self.registry
        elif address==GFX-792:
            assert self.a(0)==VP and not self.forbid
            rc=0x21000
        elif address==GFX-756:
            assert self.a(0)==0 and self.d(0)==64 and self.d(1)==0x80000000
            assert self.d(2)==0x21000
            self.put(self.a(1),0x80000000)
            self.put(self.a(1)+18,0x80000 if self.capable else 0)
            rc=48
        elif address==GFX-708:
            assert self.a(0)==CM and not self.forbid
            p=self.a(1)
            if self.get(p)==0x80000034:
                assert self.get(p+8)==0x80000036 and not self.get(p+16)
                self.put(p+4,4);self.put(p+12,self.threshold)
                rc=int(self.fail_get)
            else:
                assert self.get(p)==0x80000035
                assert self.get(p+8)==0x80000037 and not self.get(p+16)
                self.threshold=self.get(p+4)
                assert 1<=self.threshold<=4
                self.events.append(("set",self.threshold))
                self.uc.mem_write(VP+34,bytes([4+8*self.threshold]))
                self.put(self.get(p+12),1)
                if self.fail_set:self.fail_set-=1;rc=1
        elif address==INTUI-378:
            assert self.a(0)==SCREEN and not self.forbid
            self.events.append(("make",))
            if self.fail_make:self.fail_make-=1;rc=1
        elif address==INTUI-390:
            assert not self.forbid
            self.events.append(("rethink",))
            if self.fail_rethink:self.fail_rethink-=1;rc=1
            elif not self.copper_stuck:self.put(LOF,0x01040204+8*self.threshold)
        elif address==GFX-270:
            assert not self.forbid;self.waits+=1
        else:return super().os_call(uc,address,size,user)
        self.ret(rc)

    def pf(self,mode):
        before=bytes(self.uc.mem_read(CORE,65376))
        rc=call(self,self.pc,(mode,))
        assert not self.forbid and not self.owned and not self.plane_writes
        assert bytes(self.uc.mem_read(CORE,65376))==before
        return rc-(1<<32) if rc&0x80000000 else rc


def run(raw,parts,rows):
    n=dict(modes=0,guards=0,rollback=0)
    for layout,version in product(("runtime","direct"),(39,40)):
        def new():return Playfield(raw,parts,rows,layout,version)
        m=new()
        for mode in (0,1,2,3,3,0,2):
            old=m.threshold;mark=len(m.events);wait=m.waits
            assert m.pf(mode)==1 and m.threshold==mode+1
            assert m.get(LOF)==0x01040204+8*(mode+1)
            assert m.events[mark:]==([] if old==mode+1 else
                                     [("set",mode+1),("make",),("rethink",)])
            assert m.waits-wait==(0 if old==mode+1 else 2)
            n["modes"]+=1
        for mode in (-2147483648,-1,4,2147483647):
            m=new();assert m.pf(mode)==0 and not m.events;n["guards"]+=1
        for addr,val in ((ST,0),(ST+32,0x62000),(ST+12,352),(ST+16,288),
                         (ST+28,4),(VP+20,0x65000),(CPR+4,0),
                         (DSP+20,LOF+4),(LOF,0x01040214),(CELL,0x62000)):
            m=new();m.put(addr,val)
            assert m.pf(0)==0 and not m.events,(hex(addr),m.events)
            n["guards"]+=1
        m=new();m.word(HIDDEN+32,0)
        assert m.pf(0)==0 and not m.events;n["guards"]+=1
        m=new();m.registry=0x62000
        assert m.pf(0)==0 and not m.events;n["guards"]+=1
        m=new();m.uc.mem_write(GFX+166,b"\x05")
        assert m.pf(0)==0 and not m.events;n["guards"]+=1
        m=new();m.capable=False
        assert m.pf(0)==0 and not m.events;n["guards"]+=1
        m=new();m.fail_get=True
        assert m.pf(0)==0 and not m.events;n["guards"]+=1
        for attr in ("fail_set","fail_make","fail_rethink"):
            m=new();setattr(m,attr,1)
            assert m.pf(0)==0 and m.threshold==4 and m.get(LOF)==0x01040224
            n["rollback"]+=1
        m=new();m.fail_rethink=2
        assert m.pf(0)==-211;n["rollback"]+=1
        m=new();m.copper_stuck=True
        assert m.pf(0)==0 and m.threshold==4;n["rollback"]+=1
    print("G4_ALPHA26_PLAYFIELD_PASS",n,sum(n.values()),
          "strict PAL 320x256x8 pre-DB; registry/foreign ownership;"
          " GET/SET/Copper rollback; modeled OS",flush=True)


if __name__=="__main__":
    raw,parts,rows=active()
    with patch.object(generic,"UC_CPU_M68K_M68000",UC_CPU_M68K_M68020):
        run(raw,parts,rows)
    assert active()[0]==raw
