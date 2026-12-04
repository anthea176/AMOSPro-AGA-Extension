#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private wide modes: actual source-built MC68020, mocked OS, no DMA.
Use I1e/I2a/b LVO fixtures adapted for negotiated width and data layout.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
import test_m19_s3a3_exclusive_pair16_gate_a as b
import test_m19_s3a3_exclusive_fusion_gate_a as f
# Larger neutral descriptor data and detached builder buffers do not alias.
b.S1,b.O0,b.O1,b.UCL,b.CL,b.INS=0x40400,0x41000,0x44000,0x47000,0x47100,0x47200
f.DATA=0x4d000
import test_m19_s3a3_exclusive_witness_gate_a as w
import test_m19_s3a3_exclusive_retire_gate_a as r
from unicorn.m68k_const import *


def stream(header,body,words,alloc):
    ctl=words*2
    out=header+bytes(ctl-4)+header[2:4]+bytes(ctl-2)+body
    return out+bytes(alloc-len(out))


class Builder(b.Machine):
    def __init__(self,code,base,words,attach):
        self.words,self.attach=words,attach
        self.alloc=4096 if words==2 else 8192
        super().__init__(code,base)

    def write(self,u,access,address,size,value,user):
        assert any(lo<=address and address+size<=hi for lo,hi in
            ((b.STACK-256,b.STACK),(b.O0,b.O0+self.alloc),
             (b.O1,b.O1+self.alloc))),('write',hex(address),size)

    def build(self,top=44,dy=96,x=64,version=40,request=None,
              header0=None,header1=None,fail=None,expected=1,call_count=21):
        u=self.u
        h0=b.header(top+dy,x)
        h1=h0[:3]+bytes((h0[3]|128,)) if self.attach else b.header(top+96,65)
        if header0 is not None:h0=header0
        if header1 is not None:h1=header1
        length=64*self.words
        p0=bytes((17*i+3)&255 for i in range(length))
        p1=bytes((29*i+7)&255 for i in range(length))
        q=request if request is not None else (top,b.S0,b.S1,b.O0,b.O1,b.UCL,b.GFX)
        raw=pack('>7I',*(v&0xffffffff for v in q))
        u.mem_write(b.REQ,raw);u.mem_write(b.S0,h0+p0);u.mem_write(b.S1,h1+p1)
        for out in (b.O0,b.O1):u.mem_write(out-8,b'\xa7'*(self.alloc+16))
        u.mem_write(b.UCL-8,b'\xa7'*28);u.mem_write(b.UCL,bytes(12))
        u.mem_write(b.GFX+16,pack('>HHH',594,34,version))
        u.mem_write(b.STACK-272,b'\xb6'*16);u.mem_write(b.STACK+4,b'\xb6'*16)
        u.mem_write(b.STACK,pack('>I',b.STOP))
        for i,reg in enumerate(b.D+b.A):u.reg_write(reg,0x12340000+4*i)
        u.reg_write(b.D[0],1);u.reg_write(b.A[0],b.REQ)
        keep={reg:u.reg_read(reg) for reg in b.D[1:]+b.A}
        u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,b.STACK)
        self.calls=[];self.instructions=[];self.pending=None;self.fail=fail
        reset=(top+33)<<8
        self.expected=[('wait',32,64)]+[
            ('move',0xdff120,b.O0>>16),('move',0xdff122,b.O0&65535),
            ('move',0xdff124,b.O1>>16),('move',0xdff126,b.O1&65535)]+[
            ('move',reg,reset) for reg in (0xdff140,0xdff142,0xdff148,0xdff14a)]+[('wait',10000,255)]
        u.emu_start(self.base,b.STOP,count=100000)
        assert u.reg_read(UC_M68K_REG_PC)==b.STOP
        assert u.reg_read(UC_M68K_REG_A7)==b.STACK+4
        assert u.reg_read(b.D[0])==expected&0xffffffff,(top,dy,fail,expected,hex(u.reg_read(b.D[0])))
        assert len(self.calls)==call_count,(fail,self.calls)
        assert all(u.reg_read(reg)==val for reg,val in keep.items())
        if call_count==21:assert self.instructions==self.expected
        for addr,header,body in ((b.S0,h0,p0),(b.S1,h1,p1)):
            assert bytes(u.mem_read(addr,4+length))==header+body
        for addr,header,body in ((b.O0,h0,p0),(b.O1,h1,p1)):
            want=stream(header,body,self.words,self.alloc) if expected==1 else b'\xa7'*self.alloc
            assert bytes(u.mem_read(addr,self.alloc))==want
            assert bytes(u.mem_read(addr-8,8))==bytes(u.mem_read(addr+self.alloc,8))==b'\xa7'*8
        assert bytes(u.mem_read(b.UCL-8,8))==bytes(u.mem_read(b.UCL+12,8))==b'\xa7'*8
        assert bytes(u.mem_read(b.REQ,28))==raw
        assert bytes(u.mem_read(b.STACK-272,16))==bytes(u.mem_read(b.STACK+4,16))==b'\xb6'*16
        assert bytes(u.mem_read(self.base,len(self.code)))==self.code
        return 1


class Wide:
    def configure(self,words,attach,mode):
        self.words,self.attach,self.mode=words,attach,mode
        self.alloc=4096 if words==2 else 8192
        self.head=4*words
        self.neutral_size=18*self.head

    def reset(self,top=44,version=40,width=1,other=0):
        super().reset(top,version,width,other)
        self.w(f.NEUT+12,self.words)
        self.u.mem_write(f.DATA,bytes(self.neutral_size))
        if width==self.words:
            self.w(f.GFX+446,self.mode);self.w(f.CI+30,self.mode)
        h=pack('>I',w.hdr(top+96,64))
        h1=pack('>I',w.hdr(top+96,64)|128) if self.attach else pack('>I',w.hdr(top+96,65))
        for addr,header in ((f.S0,h),(f.S1,h1)):
            self.u.mem_write(addr,stream(header,bytes(range(64))*self.words,self.words,self.alloc))

    def call(self,u,address,size,user):
        op=f.LVO.get(address)
        if op=='type':
            p=u.reg_read(f.A[1])
            spans=((f.DATA,f.DATA+self.neutral_size),(f.S0,f.S0+self.alloc),
                   (f.S1,f.S1+self.alloc))
            if getattr(self,'shape',1)==2 and getattr(self,'closed',False):
                spans+=((f.S0,f.S0+2*self.alloc),)
            if any(lo<=p<hi for lo,hi in spans):
                u.reg_write(f.D[0],0 if p in self.unmapped else 3)
                u.reg_write(f.D[1],0xdecade01)
                u.reg_write(f.A[0],0xdecade02);u.reg_write(f.A[1],0xdecade04)
                return
        old=self.rw(f.GFX+444) if op=='get' else None
        super().call(u,address,size,user)
        if op=='get' and self.fail not in ('getfail','getambiguous','badwidth'):
            self.w(f.GFX+444,self.words);self.w(f.GFX+446,self.mode)
            self.w(f.CI+30,self.mode);self.b(f.GFX+452,int(old!=self.words))
        if op=='move':
            self.w(f.DATA+2*self.words,self.rw(f.DATA+2))
            if self.fail=='baddup':self.w(f.DATA+2*self.words,self.rw(f.DATA+2)^1)

    def list_image(self):
        super().list_image()
        for i in range(min(self.rw(f.CPR+8),20)):
            addr=f.LOF+4*i
            if self.rw(addr)==0x1fc:
                self.w(addr+2,self.mode^(4 if self.fail=='fmode' else 0))
        if self.fail=='lateheader':self.w(f.S1+2*self.words,self.rw(f.S1+2*self.words)^1)

    def prep(self,top=44,version=40,width=1,other=0):
        if other:width=self.words
        self.reset(top,version,width,other)
        n=self.invoke(1,1,1,('get',))
        assert self.rl(f.R+48)==width
        assert self.rl(f.R+52)==(self.mode if width==self.words else {1:0,2:4,4:12}[width])
        if width!=self.words:
            n+=self.invoke(2,0,1);self.b(f.GFX+452,0)
        n+=self.invoke(2,1,2,('move',))
        assert self.rl(f.R+44)==top and self.rl(f.VP+20)==0
        return n


class Witness(Wide,w.Machine):
    def __init__(self,code,base,words,attach,mode):
        self.configure(words,attach,mode)
        # Relative code remains valid when dropping leading entry stubs.
        super().__init__(code[4:],code[8:],base)


class Retire(Wide,r.Machine):
    def __init__(self,code,base,words,attach,mode):
        self.configure(words,attach,mode)
        super().__init__(code[4:],code[16:],base)
    def call(self,u,address,size,user):
        if address==f.EX-210 and self.retiring:
            a=u.reg_read(f.A[1]);n=u.reg_read(f.D[0])
            if a!=f.UCL:
                assert self.closed and self.rl(f.R)==10 and not self.locked
                expected={f.S0:self.alloc,f.S1:self.alloc} if self.shape==1 else {f.S0:2*self.alloc}
                assert expected[a]==n and a not in self.freed
                self.freed.add(a);self.calls.append('freemem');self.events.append('freemem')
                u.reg_write(f.D[0],0);u.reg_write(f.D[1],0xdecade01)
                u.reg_write(f.A[0],0xdecade02);u.reg_write(f.A[1],0xdecade04)
                return
        super().call(u,address,size,user)


def qualify(code,base,words,attach):
    build=Builder(code,base,words,attach)
    n=0
    for v in (39,40,47):
        for top in (0,32,44,60,64):
            for dy in (96,239-top):
                for x in (0,65,255):
                    n+=build.build(top=top,dy=dy,x=x,version=v)
    no=dict(expected=0,call_count=0)
    for field in range(1,6):
        for value in (0,1,0xfffffffe):
            q=[44,b.S0,b.S1,b.O0,b.O1,b.UCL,b.GFX];q[field]=value
            n+=build.build(request=q,**no)
    for value in (b.O0+2,b.O0+4 if words==4 else b.O0+2,b.O1):
        n+=build.build(request=(44,b.S0,b.S1,value,b.O1,b.UCL,b.GFX),**no)
    for i in range(1,6):
        for j in range(i):
            q=[44,b.S0,b.S1,b.O0,b.O1,b.UCL,b.GFX]
            q[i]=b.REQ if not j else q[j]
            n+=build.build(request=q,**no)
    h0=b.header(140,64)
    h1=h0[:3]+bytes((h0[3]|128,)) if attach else b.header(140,65)
    n+=build.build(header1=h1[:3]+bytes((h1[3]^128,)),**no)
    if attach:n+=build.build(header1=b.header(141,64)[:3]+bytes((128,)),**no)
    for fail in ('null','partial','foreign','capacity'):
        n+=build.build(fail=fail,expected=0 if fail=='null' else -211,call_count=1)
    for fail in ('count','chain','badreg','badvalue','badop','badend'):
        n+=build.build(fail=fail,expected=-211)
    n+=build.build()
    for mode in ((4,8) if words==2 else (12,)):
        m=Witness(code,base,words,attach,mode)
        for v in (39,40,47):
            for top in (0,44,64):
                for initial,other in ((1,0),(2,0),(4,0),(words,0xfc)):
                    m.code,m.base=m.fusion_code,m.fbase
                    n+=m.prep(top,v,initial,other)
                    n+=build.build(top=top,version=v)
                    for dst,src in ((f.S0,b.O0),(f.S1,b.O1)):
                        m.u.mem_write(dst,bytes(build.u.mem_read(src,build.alloc)))
                    n+=m.invoke(3,1,4,('make','rethink','tof','tof'))
                    n+=m.invoke(4,1,4)
        for addr,val in ((f.S0+2*words,0),(f.S1+2*words,0),
                         (f.S0+17*4*words,1),(f.R+40,f.S0+2)):
            m.code,m.base=m.fusion_code,m.fbase
            n+=m.prep()
            if addr in (f.S0+2*words,f.S1+2*words):m.w(addr,val)
            else:m.l(addr,val)
            n+=m.invoke(3,0,2)
            assert m.rl(f.VP+20)==0
        m.code,m.base=m.fusion_code,m.fbase
        m.reset(width=1,other=4);n+=m.invoke(1,0,0)
        m.reset();n+=m.invoke(1,-211,6,('get',),'badwidth')
        m.reset();n+=m.invoke(1,1,1,('get',))
        m.b(f.GFX+452,0);n+=m.invoke(2,-211,6,('move',),'baddup')
        for fail in ('badwait','badmove','skip','jump','fmode','palette','lateheader'):
            n+=m.prep()
            n+=m.invoke(3,-211,3,('make','rethink','tof','tof'),fail)
        for top in (0,32,64):
            for db in (False,True):
                n+=m.start(top,db=db,tail=True,other=0xfc)
                n+=m.check(0,1);n+=m.check(1,1)
                if db:
                    m.swap(1,relocate=True);m.l(w.DB+20,3);n+=m.check(2,0)
                    m.l(w.DB+20,0);n+=m.check(2,1)
                m.w(f.S1+2*words,0);n+=m.check(1,-211,3)
        for top in range(65):
            h=w.hdr(top+96,65);h1=h|128 if attach else w.hdr(239,64)
            for beam in (0,top+16,top+17,top+31,top+32):
                n+=m.raster(top,h,h1,beam,-1,int(beam<=top+16))
                n+=m.raster(top,h,h1,beam,top+16,1 if top+16<=beam<top+32 else -211)
            n+=m.raster(top,h,h1^128,0,-1,0)
        z=Retire(code,base,words,attach,mode)
        for v in (39,40,47):
            for initial,other in ((1,0),(words,0xfc)):
                n+=z.start(version=v,width=initial,other=other)
                n+=z.run_retire(1,10,r.LIVE)
                assert z.freed=={'cop','ucl'} and z.release_count==1
                n+=z.run_retire(1,10)
                z.close();n+=z.run_retire(1,11,r.DISPOSE,action=2)
                n+=z.run_retire(1,11,action=2)
        n+=z.start()
        n+=z.run_retire(-211,7,('make','rethink','tof','tof'),'stale')
        assert not z.freed and not z.release_count
        n+=z.run_retire(1,10,r.LIVE)
        z.close();z.l(f.R+40,f.S0+z.alloc)
        n+=z.run_retire(1,11,('freedata','freemem'),action=2,shape=2)
    print('I2CD_WIDE_MC68020_PASS',words*16,attach,hex(base),n,flush=True)
    return n


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    p.add_argument('--words',type=int,choices=(2,4),required=True)
    p.add_argument('--attach',type=int,choices=(0,1),required=True)
    a=p.parse_args();code=a.binary.read_bytes()
    n=sum(qualify(code,base,a.words,bool(a.attach)) for base in (0x10000,0x18000))
    print('I2CD_WIDE_PRIVATE_PASS',a.words*16,a.attach,n,len(code),sha256(code).hexdigest(),flush=True)
