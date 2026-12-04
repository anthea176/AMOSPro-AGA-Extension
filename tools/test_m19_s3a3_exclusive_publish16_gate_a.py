#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I2e.2 real MC68020 instructions, mocked TOF/beam/IRQ.
Checks bounded writes and sticky loss; never measures bus timing or DMA.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
import test_m19_s3a3_exclusive_fusion_gate_a as f
import test_m19_s3a3_exclusive_witness_gate_a as w
from test_m19_s3a3_exclusive_attach16_witness_gate_a import Machine as Attached

REQ,B0,B1=0x4d000,0x4d100,0x4d200
DISABLE,ENABLE,BEAM=f.EX-120,f.EX-126,f.GFX-384


class Machine(Attached):
    def __init__(self,code,base):
        self.disabled=False;self.events=[];self.injection=None;self.beams=[]
        self.live_writes=[]
        w.Machine.__init__(self,code[4:],code[8:],base)
        self.pbase=0x24000 if base==0x10000 else 0x26000
        self.pcode=code
        self.u.mem_write(self.pbase,code)
        for address in (DISABLE,ENABLE,BEAM):
            self.u.mem_write(address,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=address,end=address)

    def check(self,*args,**kw):
        return w.Machine.check(self,*args,**kw)

    def write(self,u,access,address,size,value,user):
        if any(lo<=address and address+size<=lo+68 for lo in (f.S0,f.S1)):
            assert self.disabled
            self.live_writes.append((address,size,value))
            return
        assert any(lo<=address and address+size<=hi for lo,hi in (
            (f.STACK-1024,f.STACK),(f.R,f.R+4),(f.R+44,f.R+56),
            (f.VP+20,f.VP+24),(w.W,w.W+64))),('write',hex(address),size)

    def call(self,u,address,size,user):
        if address==DISABLE:
            assert not self.locked and not self.disabled
            assert u.reg_read(f.A[6])==f.EX
            self.disabled=True;self.events.append('disable')
            if self.injection=='focus_irq':self.l(w.WIN+24,0)
            if self.injection=='ucl_irq':self.l(f.VP+20,0)
            if self.injection=='lof_irq':self.l(f.GFX+50,f.LOF+4)
            if self.injection=='db_irq':self.l(w.DB+20,3)
            if self.injection=='table_irq':self.l(f.GFX+208,f.TABLE+2)
            if self.injection=='cursor_irq':self.l(w.WIN+74,w.BLANK+2)
            result=0
        elif address==ENABLE:
            assert self.disabled and not self.locked
            assert u.reg_read(f.A[6])==f.EX
            self.disabled=False;self.events.append('enable')
            if self.injection=='lost_after':self.l(w.WIN+24,0)
            if self.injection=='db_after':self.l(w.DB+20,3)
            result=0
        elif address==BEAM:
            assert self.disabled and not self.locked
            assert u.reg_read(f.A[6])==f.GFX
            self.events.append('beam')
            result=self.beams.pop(0)
        else:
            assert not self.disabled,('OS call under Disable',hex(address))
            super().call(u,address,size,user)
            if address==f.GFX-270:
                self.events.append('tof')
                if self.injection=='focus_tof':self.l(w.WIN+24,0)
                if self.injection=='db_tof':self.l(w.DB+20,3)
            return
        u.reg_write(f.D[0],result&0xffffffff)
        u.reg_write(f.D[1],0xdecade01)
        u.reg_write(f.A[0],0xdecade02);u.reg_write(f.A[1],0xdecade04)

    def setup(self,top=44,db=False,version=40):
        self.injection=None
        n=self.start(top,version,db,True,0xfc)
        n+=self.check(0,1)
        return n

    def publish(self,*,frame=True,beams=(0,1),injection=None,expected=1,
                state=4,written=True,events=None,request=None,proof=1):
        u=self.u;self.disabled=False;self.locked=False
        self.injection=injection;self.beams=list(beams);self.events=[]
        self.calls=[];self.live_writes=[]
        h=w.hdr(self.top+110,75)
        odd=h|128
        data0=bytes((17*i+5)&255 for i in range(64))
        data1=bytes((13*i+9)&255 for i in range(64))
        q=request if request is not None else (int(frame),h,odd,B0 if frame else 0,B1 if frame else 0,64 if frame else 0)
        req=pack('>6I',*(v&0xffffffff for v in q))
        u.mem_write(REQ-8,b'\xa7'*8+req+b'\xa7'*8)
        u.mem_write(B0-8,b'\xa7'*8+data0+b'\xa7'*8)
        u.mem_write(B1-8,b'\xa7'*8+data1+b'\xa7'*8)
        before=[bytes(u.mem_read(a,4096)) for a in (f.S0,f.S1)]
        snap=bytes(u.mem_read(w.W,64))
        u.mem_write(f.STACK-1040,b'\x91'*16);u.mem_write(f.STACK+4,b'\x91'*16)
        u.mem_write(f.STACK,pack('>I',f.STOP))
        for i,reg in enumerate(f.D+f.A):u.reg_write(reg,0x12340000+4*i)
        u.reg_write(f.D[0],proof&0xffffffff)
        for reg,ptr in zip(f.A,(f.R,w.W,w.STATE,w.CACHE,REQ)):u.reg_write(reg,ptr)
        keep={reg:u.reg_read(reg) for reg in f.D[1:]+f.A}
        u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,f.STACK)
        u.emu_start(self.pbase,f.STOP,count=400000)
        assert u.reg_read(UC_M68K_REG_PC)==f.STOP
        assert u.reg_read(UC_M68K_REG_A7)==f.STACK+4
        assert all(u.reg_read(reg)==val for reg,val in keep.items())
        assert u.reg_read(f.D[0])==expected&0xffffffff,(injection,expected,hex(u.reg_read(f.D[0])))
        assert self.rl(f.R)==state
        assert not self.disabled and not self.locked
        if events is not None:assert self.events==events,(injection,self.events)
        if written:
            assert len(self.live_writes)==(34 if frame else 2),self.live_writes
            for i,(a,head,body) in enumerate(((f.S0,h,data0),(f.S1,odd,data1))):
                want=pack('>I',head)+(body if frame else before[i][4:68])+before[i][68:]
                assert bytes(u.mem_read(a,4096))==want
        else:
            assert not self.live_writes
            assert [bytes(u.mem_read(a,4096)) for a in (f.S0,f.S1)]==before
        assert bytes(u.mem_read(w.W,64))==snap
        assert bytes(u.mem_read(REQ-8,40))==b'\xa7'*8+req+b'\xa7'*8
        assert bytes(u.mem_read(B0-8,80))==b'\xa7'*8+data0+b'\xa7'*8
        assert bytes(u.mem_read(B1-8,80))==b'\xa7'*8+data1+b'\xa7'*8
        assert bytes(u.mem_read(f.STACK-1040,16))==bytes(u.mem_read(f.STACK+4,16))==b'\x91'*16
        assert bytes(u.mem_read(self.pbase,len(self.pcode)))==self.pcode
        return 1


def qualify(code,base):
    m=Machine(code,base);n=0
    full=['tof','disable','beam','beam','enable']
    early=['tof','disable','beam','enable']
    irq=['tof','disable','enable']
    for version in (39,40,47):
        for top in (0,32,44,60,64):
            for db in (False,True):
                n+=m.setup(top,db,version)
                n+=m.publish(frame=False,beams=(top+16,top+31),events=full)
                n+=m.publish(frame=True,beams=(0,top+31),events=full)
                n+=m.publish(beams=(top+17,),expected=0,written=False,events=early)
                n+=m.publish(beams=(top+16,top+16),events=full)
    for beams in ((60,76),(60,59),(60,0xffffffff)):
        n+=m.setup()
        n+=m.publish(beams=beams,expected=-211,state=3,events=full)
        n+=m.publish(expected=-211,state=3,written=False,events=[])
    for injection in ('focus_irq','ucl_irq','lof_irq','db_irq','table_irq','cursor_irq'):
        n+=m.setup(db=True)
        n+=m.publish(injection=injection,expected=-211,state=3,written=False,events=irq)
    for injection in ('lost_after','db_after'):
        n+=m.setup(db=True)
        n+=m.publish(injection=injection,expected=-211,state=3,events=full)
    n+=m.setup(db=True)
    n+=m.publish(injection='db_tof',expected=0,written=False,events=['tof'])
    m.l(w.DB+20,0)
    n+=m.publish(injection='focus_tof',expected=-211,state=3,written=False,events=['tof'])
    n+=m.setup()
    h=w.hdr(154,75);q=[1,h,h|128,B0,B1,64]
    for field,values in ((0,(2,-1)),(2,(h,(h|128)^1)),(3,(0,1,0xfffffffe,f.S0,REQ)),
                         (4,(B0,B0+2,f.S1,REQ)),(5,(0,63,65))):
        for value in values:
            t=q.copy();t[field]=value
            assert t!=q,('negative request unchanged',field,value)
            n+=m.publish(request=t,expected=0,written=False,events=[])
    n+=m.publish(request=(0,h,h|128,B0,0,0),expected=0,written=False,events=[])
    n+=m.publish(proof=0,expected=0,written=False,events=[])
    print('I2E2_PUBLISH16_MC68020_PASS',hex(base),n,flush=True)
    return n


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    code=p.parse_args().binary.read_bytes()
    n=sum(qualify(code,base) for base in (0x10000,0x18000))
    print('I2E2_PUBLISH16_PRIVATE_PASS',n,len(code),sha256(code).hexdigest(),flush=True)
