#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I2g linked native flow: actual geometry, pack, UCL, fusion, context,
retirement. OS calls are mocked; NO visual, DMA or timing proof."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
import test_m19_s3a3_exclusive_wide_gate_a as wide
import test_m19_s3a3_exclusive_stream_gate_a as stream

f,w,r=wide.f,wide.w,wide.r
PLAN,PACK,B0,B1=0x50000,0x50100,0x51000,0x53000
CINIT,CWAIT,CMOVE,CBUMP=(f.GFX-x for x in (594,378,372,366))
COPS={CINIT:'init',CWAIT:'wait',CMOVE:'move',CBUMP:'bump'}

class Machine(wide.Wide,r.Machine):
    natural=False
    def __init__(self,code,base,words,attach):
        self.words,self.attach,self.mode=words,attach,{1:0,2:4,4:12}[words]
        self.alloc=8192 if words==4 else 4096
        self.head=4*words;self.neutral_size=18*self.head
        self.phase=''
        r.Machine.__init__(self,code,code[12:],base)
        self.guard_code,self.gbase=code[4:],base+4
        for address in COPS:
            self.u.mem_write(address,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=address,end=address)
    execute=w.Machine.execute
    check=w.Machine.check
    swap=w.Machine.swap

    def write(self,u,access,address,size,value,user):
        if self.phase=='pack':
            if any(lo<=address and address+size<=lo+self.alloc for lo in (f.S0,f.S1)):
                assert self.rl(f.R)==2 and self.rl(f.VP+20)==0
                return
        assert any(lo<=address and address+size<=hi for lo,hi in (
            (f.STACK-512,f.STACK),(f.R,f.R+4),(f.R+12,f.R+28),
            (f.R+32,f.R+56),(f.VP+20,f.VP+24),(w.W,w.W+64),
            (PLAN+28,PLAN+44))),('write',hex(address),size)

    def expected_moves(self):
        reset=((self.top-3)&255)<<8
        return [(0x120,f.S0>>16),(0x122,f.S0&65535),
                (0x124,f.S1>>16),(0x126,f.S1&65535)]+([] if self.natural else [(x,reset) for x in (0x140,0x142,0x148,0x14a)])

    def reset(self,top=44,version=40,width=1,other=0):
        r.Machine.reset(self,top,version,width,other)
        if self.natural:
            self.l(f.CI+152,0x0c01fffe);self.l(f.CI+156,0x0c01fffe);self.l(f.CI+160,0x008a0000)
        self.w(f.NEUT+12,self.words)
        self.u.mem_write(f.DATA,bytes(self.neutral_size))
        if width==self.words:
            self.w(f.GFX+446,self.mode);self.w(f.CI+30,self.mode)
        self.u.mem_write(f.UCL,bytes(12))
        self.u.mem_write(f.CL,bytes(40))
        self.u.mem_write(f.INS,bytes(72))
        for addr in (f.S0,f.S1):
            self.u.mem_write(addr,bytes(self.alloc))
        self.phase='';self.pending=None;self.instructions=[]
        self.closed=False

    def list_image(self):
        moves=self.expected_moves()
        if self.natural:
            items=[0x0e41fffe]+[(reg<<16)|v for reg,v in moves]+[0x2201fffe,0x0104000c,0x010c0011,0x01fc0000|self.mode,0xfffffffe]
            if self.fail=='prefixlate':items.insert(0,0x1001fffe)
            if self.fail=='interpose':items.insert(2,0x01800000)
            if self.fail=='dma':items.insert(-1,0x00960020)
            if self.fail=='badwait':items[0]^=0x01000000
            if self.fail=='badmove':items[1]^=2
            if self.fail=='palette':items[7]^=1
            if self.fail=='fmode':items[8]^=4
            if self.fail=='startup':self.l(f.CI+156,0x0f01fffe)
            self.u.mem_write(f.LOF,b''.join(pack('>I',v) for v in items))
            self.w(f.CPR+8,len(items));self.l(f.CPR+4,f.LOF)
            self.l(f.VIEW+4,f.CPR);self.l(f.GFX+50,f.LOF)
            return
        wait=((self.top-4)<<24)|0x0041fffe
        items=[0x0104000c,0x010c0011,0x01fc0000|self.mode,wait]+[(reg<<16)|v for reg,v in moves]+[0xfffffffe]
        if self.fail=='prefixlate':items.insert(3,wait+0x01000000)
        if self.fail=='interpose':items.insert(6,0x01800000)
        if self.fail=='dma':items.insert(3,0x00960020)
        if self.fail=='badwait':items[3]^=0x01000000
        if self.fail=='badmove':items[5]^=2
        if self.fail=='palette':items[1]^=1
        if self.fail=='fmode':items[2]^=4
        self.u.mem_write(f.LOF,b''.join(pack('>I',v) for v in items))
        self.w(f.CPR+8,len(items));self.l(f.CPR+4,f.LOF)
        self.l(f.VIEW+4,f.CPR);self.l(f.GFX+50,f.LOF)

    def call(self,u,address,size,user):
        if address==f.EX-534 and w.BLANK<=u.reg_read(f.A[1])<w.BLANK+72:
            result=3
        elif address==f.EX-210 and self.retiring and u.reg_read(f.A[1])!=f.UCL:
            a,n=u.reg_read(f.A[1]),u.reg_read(f.D[0])
            assert self.closed and self.rl(f.R)==10 and not self.locked
            assert {f.S0:self.alloc,f.S1:self.alloc}[a]==n and a not in self.freed
            self.freed.add(a);self.calls.append('freemem');self.events.append('freemem')
            result=0
        elif address in COPS:
            assert not self.locked and self.rl(f.R)==2 and self.rl(f.VP+20)==0
            assert u.reg_read(f.A[6])==f.GFX
            op=COPS[address];self.calls.append(op)
            d0,d1=(u.reg_read(reg) for reg in f.D[:2])
            if op=='init':
                assert u.reg_read(f.A[0])==f.UCL and d0==12
                if self.fail=='null':
                    result=0
                else:
                    self.u.mem_write(f.UCL,pack('>3I',0,f.CL,f.CL))
                    self.l(f.CL+12,f.INS);self.w(f.CL+30,12)
                    result=f.CL if self.fail!='partial' else 0
            elif op in ('wait','move'):
                assert u.reg_read(f.A[1])==f.UCL and self.pending is None
                if op=='wait' and d0&0x80000000:d0-=1<<32
                expected=[('wait',-30 if self.natural else -4,64)]+[('move',0xdff000|reg,v) for reg,v in self.expected_moves()]+[('wait',10000,255)]
                self.pending=(op,d0,d1)
                assert self.pending==expected[len(self.instructions)]
                result=0xdead0000
            else:
                assert u.reg_read(f.A[1])==f.UCL and self.pending is not None
                op0,v0,v1=self.pending;i=len(self.instructions)
                self.instructions.append(self.pending);self.pending=None
                if self.fail=='badins' and i==(4 if self.natural else 5):v1^=1
                self.u.mem_write(f.INS+6*i,pack('>HHH',int(op0=='wait'),v0&0xffff if op0=='wait' else v0&0x1ff,v1&0xffff))
                self.w(f.CL+28,i+1);self.l(f.CL+16,f.INS+6*(i+1))
                result=0xdead0001
        else:
            return super().call(u,address,size,user)
        u.reg_write(f.D[0],result&0xffffffff);u.reg_write(f.D[1],0xdecade01)
        u.reg_write(f.A[0],0xdecade02);u.reg_write(f.A[1],0xdecade04)

    def prepare(self,expected=1,fail=None,calls=None):
        self.code,self.base=self.fusion[8:],self.fbase+8
        self.instructions=[];self.pending=None
        if calls is None:calls=('init','wait','bump')+('move','bump')*(4 if self.natural else 8)+('wait','bump')
        try:return self.invoke(1,expected,2,calls,fail)
        finally:self.code,self.base=self.fusion,self.fbase

    def pack_pair(self,h,y,x,visible=True,hide1=False):
        assert self.rl(f.R)==2
        width=self.words*16
        n=width//4*h
        self.u.mem_write(PLAN,pack('>7I',self.top,0,256,2 if self.natural else 1,y,h,x)+bytes(16))
        self.execute(self.fbase+20,(1,),(PLAN,),1)
        actual=self.rl(PLAN+40)
        assert actual==stream.header(x,self.top+y,self.top+y+h)
        h0=actual if visible else 0
        body0=bytes((17*i+5)&255 for i in range(n));body1=bytes((29*i+7)&255 for i in range(n))
        self.u.mem_write(B0,body0);self.u.mem_write(B1,body1)
        self.phase='pack'
        if self.attach:
            assert not hide1
            q=(width,h,4,int(visible),h0,B0,B1,f.S0,f.S1,n,self.alloc)
            self.u.mem_write(PACK,pack('>11I',*q))
            self.execute(self.fbase+24,(1,),(PACK,),1)
            assert bytes(self.u.mem_read(f.S0,self.alloc))==stream.oracle(width,h0,body0,self.alloc,visible)
            assert bytes(self.u.mem_read(f.S1,self.alloc))==stream.oracle(width,h0|128,body1,self.alloc,visible)
        else:
            self.u.mem_write(PLAN,pack('>7I',self.top,0,256,2 if self.natural else 1,y,h,x^0x55)+bytes(16))
            self.execute(self.fbase+20,(1,),(PLAN,),1)
            actual1=self.rl(PLAN+40)
            assert actual1==stream.header(x^0x55,self.top+y,self.top+y+h)
            for a,b,body,vis,header in ((f.S0,B0,body0,visible,actual),(f.S1,B1,body1,visible and not hide1,actual1)):
                header=header if vis else 0
                q=(width,h,2,int(vis),header,b,0,a,0,n,self.alloc)
                self.u.mem_write(PACK,pack('>11I',*q))
                self.execute(self.fbase+24,(1,),(PACK,),1)
                assert bytes(self.u.mem_read(a,self.alloc))==stream.oracle(width,header,body,self.alloc,vis)
        self.phase=''
        return 2 if self.attach else 4

    def context_setup(self,db=True):
        for a,k in ((w.W,64),(w.STATE,40),(w.WIN,82),(w.CACHE,8),(w.BLANK,72),
                    (w.RI,12),(w.BM0,40),(w.BM1,40),(w.DB,48),(w.SB0,8),(w.SB1,8),(w.TAIL,40)):
            self.u.mem_write(a,bytes(k))
        self.l(w.STATE,f.SCR);self.l(w.STATE+4,f.INT);self.l(w.STATE+8,f.GFX)
        self.l(w.STATE+36,w.WIN);self.l(f.SCR+4,w.WIN)
        self.l(w.WIN+24,0x2000);self.l(w.WIN+46,f.SCR)
        self.l(w.WIN+74,w.BLANK);self.l(w.WIN+78,0x10100000)
        self.l(w.CACHE,w.BLANK);self.l(w.CACHE+4,w.WIN)
        self.l(f.VP+36,w.RI);self.l(w.RI+4,w.BM0)
        for a in (w.BM0,w.BM1):
            self.w(a,40);self.w(a+2,256);self.b(a+5,8)
        if db:
            self.l(w.STATE+32,w.DB);self.l(w.DB,w.SB0);self.l(w.DB+4,w.SB1)
            self.l(w.DB+12,0x4b000);self.l(w.DB+16,0x4b100)
            self.l(w.SB0,w.BM0);self.l(w.SB0+4,0x4c000)
            self.l(w.SB1,w.BM1);self.l(w.SB1+4,0x4c100)

def qualify(code,base,words,attach):
    m=Machine(code,base,words,attach);n=0
    for version in (39,40,47):
        for top in (30,44,48):
            for h,y,x in ((1,255,511),(16,0,20),(128,64,256),(256,0,20)):
                n+=m.prep(top,version,width=words,other=0xfc)
                n+=m.pack_pair(h,y,x)
                n+=m.prepare();n+=m.invoke(3,1,4,('make','rethink','tof','tof'))
                n+=m.invoke(4,1,4)
                m.context_setup()
                n+=m.check(0,1);n+=m.check(1,1)
                m.swap(1,relocate=True);m.l(w.DB+20,3);n+=m.check(2,0)
                m.l(w.DB+20,0);n+=m.check(2,1);n+=m.check(1,1)
                n+=m.run_retire(1,10,r.LIVE);n+=m.run_retire(1,10)
                m.close();n+=m.run_retire(1,11,r.DISPOSE,action=2)
                assert m.freed=={'cop','ucl','data',f.S0,f.S1}
    for visible,hide1 in ((False,False),(True,False)) if attach else ((False,False),(True,True)):
        n+=m.prep(width=words);n+=m.pack_pair(256,0,20,visible,hide1)
        n+=m.prepare();n+=m.invoke(3,1,4,('make','rethink','tof','tof'))
        m.context_setup(False);n+=m.check(0,1)
    for top in (0,29,49,64):
        n+=m.prep(top,width=words)
        n+=m.prepare(0,calls=())
    for fail,rc,calls in (('null',0,('init',)),('partial',-211,('init',)),('badins',-211,None)):
        n+=m.prep(width=words);n+=m.pack_pair(16,0,20)
        n+=m.prepare(rc,fail,calls)
        assert m.rl(f.VP+20)==0
    for fail in ('prefixlate','interpose','dma','badwait','badmove','palette','fmode'):
        n+=m.prep(width=words);n+=m.pack_pair(256,0,20);n+=m.prepare()
        n+=m.invoke(3,-211,3,('make','rethink','tof','tof'),fail)
    n+=m.prep(width=words);n+=m.pack_pair(256,0,20)
    m.l(f.S0+257*m.head,1);n+=m.prepare(0,calls=())
    n+=m.prep(width=words);n+=m.pack_pair(16,0,20);n+=m.prepare()
    m.l(f.R+40,f.S0);n+=m.invoke(3,0,2)
    n+=m.prep(width=words);n+=m.pack_pair(16,0,20);n+=m.prepare()
    n+=m.invoke(3,1,4,('make','rethink','tof','tof'));m.context_setup(False);n+=m.check(0,1)
    m.l(f.S0+17*m.head,1);n+=m.check(1,-211,3)
    print('I2G_FULLPAIR_MC68020_PASS',words*16,attach,hex(base),n,flush=True)
    return n

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    p.add_argument('--words',type=int,choices=(1,2,4),required=True)
    p.add_argument('--attach',type=int,choices=(0,1),required=True)
    a=p.parse_args();code=a.binary.read_bytes()
    n=sum(qualify(code,b,a.words,bool(a.attach)) for b in (0x10000,0x18000))
    print('I2G_FULLPAIR_PRIVATE_PASS',a.words*16,a.attach,n,len(code),sha256(code).hexdigest(),flush=True)
