#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I2h: execute linked I2g/I2h MC68020. OS/beam/fences mocked.
Only eight WORD operands and receipt bookkeeping may change.
Not a DMA, bus timing, native focus or AMOS qualification."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
import test_m19_s3a3_exclusive_fullpair_gate_a as g

f,w,r,stream=g.f,g.w,g.r,g.stream
CTL=0x56000
BACK=(0x60080,0x74080)
BANKS=((f.S0,f.S1),BACK)
DISABLE,ENABLE,BEAM=f.EX-120,f.EX-126,f.GFX-384

class Machine(g.Machine):
    def __init__(self,code,base,words,attach):
        self.depth=0;self.disabled=False;self.irq_events=[];self.patch_writes=[]
        self.injection=None;self.beams=[];self.swapping=False
        super().__init__(code,base,words,attach)
        for address in (DISABLE,ENABLE,BEAM):
            self.u.mem_write(address,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=address,end=address)
    def write(self,u,access,address,size,value,user):
        if f.STACK-2048<=address and address+size<=f.STACK:
            return
        if self.phase=='backpack' and any(a<=address and address+size<=a+self.alloc for a in BANKS[1-self.rl(CTL+24)]):
            assert not self.disabled and self.rl(CTL)==1
            return
        if self.swapping:
            block=self.rl(f.GFX+50)+(0 if self.natural else 12)
            legal={block+x for x in (6,10,14,18)}|{f.INS+x for x in (10,16,22,28)}
            if address in legal and size==2:
                assert self.disabled and self.depth==1
                self.patch_writes.append((address,size,value))
                return
            assert not (f.LOF<=address<f.LOF+0x1000 or f.INS<=address<f.INS+72)
            if CTL<=address and address+size<=CTL+32:
                assert (address,size) in ((CTL,4),(CTL+24,4),(CTL+28,4))
                return
        super().write(u,access,address,size,value,user)
    def clobber(self,u,result):
        u.reg_write(f.D[0],result&0xffffffff)
        u.reg_write(f.D[1],0xdecade01)
        u.reg_write(f.A[0],0xdecade02);u.reg_write(f.A[1],0xdecade04)
    def call(self,u,address,size,user):
        if address==f.EX-132:
            self.depth+=1;self.locked=True;self.clobber(u,0);return
        if address==f.EX-138:
            assert self.depth>0 and not self.disabled
            self.depth-=1;self.locked=bool(self.depth);self.clobber(u,0);return
        if address==DISABLE:
            assert self.depth==1 and not self.disabled and u.reg_read(f.A[6])==f.EX
            self.disabled=True;self.irq_events.append('disable')
            if self.injection=='focus_irq':self.l(w.WIN+24,0)
            if self.injection=='lof_irq':self.l(f.GFX+50,f.LOF+4)
            if self.injection=='db_irq':self.l(w.DB+20,3)
            if self.injection=='ucl_irq':self.l(f.CL+12,f.INS+2)
            if self.injection=='word_irq':self.w(f.INS+10,self.rw(f.INS+10)^1)
            if self.injection=='mark_irq':self.w(f.INS+6,self.rw(f.INS+6)^0x2000)
            if self.injection=='dest_irq':self.w(f.INS+8,self.rw(f.INS+8)^0x8000)
            if self.injection=='opcode_irq':self.w(f.LOF+(4 if self.natural else 16),0x122)
            if self.injection=='startup_irq':self.l(f.CI+156,0x0f01fffe)
            self.clobber(u,0);return
        if address==ENABLE:
            assert self.disabled and self.depth==1 and u.reg_read(f.A[6])==f.EX
            self.disabled=False;self.irq_events.append('enable')
            if self.injection=='after':self.l(w.WIN+24,0)
            self.clobber(u,0);return
        if address==BEAM:
            assert self.disabled and self.depth==1 and u.reg_read(f.A[6])==f.GFX
            self.irq_events.append('beam');self.clobber(u,self.beams.pop(0));return
        assert not self.disabled,('OS call under Disable',hex(address))
        if address==f.EX-534 and any(a<=u.reg_read(f.A[1])<a+self.alloc for a in BACK):
            self.clobber(u,3);return
        if address==f.EX-210 and self.closed and u.reg_read(f.A[1]) in BACK:
            a=u.reg_read(f.A[1]);assert u.reg_read(f.D[0])==self.alloc and a not in self.freed
            assert not self.depth
            self.freed.add(a);self.calls.append('freemem');self.clobber(u,0);return
        super().call(u,address,size,user)
        if self.swapping and address==f.GFX-270:
            assert not self.depth
            self.irq_events.append('tof')
            if self.injection=='db_tof':self.l(w.DB+20,3)
            if self.injection=='focus_tof':self.l(w.WIN+24,0)
    def expected_moves(self):
        a,b=self.rl(f.R+36),self.rl(f.R+40)
        # During inherited reset R has already been initialized.
        reset=((self.top-3)&255)<<8
        return [(0x120,a>>16),(0x122,a&65535),(0x124,b>>16),(0x126,b&65535)]+([] if self.natural else [(x,reset) for x in (0x140,0x142,0x148,0x14a)])
    def setup(self,top=44,db=True,version=40):
        self.injection=None;self.depth=0;self.disabled=False;self.swapping=False
        n=self.prep(top,version,width=self.words,other=0xfc)
        n+=self.pack_pair(256,0,20)
        n+=self.prepare();n+=self.invoke(3,1,4,('make','rethink','tof','tof'))
        self.context_setup(db);n+=self.check(0,1)
        self.u.mem_write(CTL-8,b'\x91'*8+pack('>8I',0,f.R,*BANKS[0],*BANKS[1],0,0)+b'\x91'*8)
        for a in BACK:self.u.mem_write(a,bytes(self.alloc))
        return n
    def mark_ucl(self,mark=0x2000,upper=0):
        # V40 copper.c mark_coplist: WAIT and all MOVEs, CEND unchanged.
        self.w(f.INS,1|mark)
        for i in range(1,5 if self.natural else 9):
            self.w(f.INS+6*i,mark)
            self.w(f.INS+6*i+2,self.rw(f.INS+6*i+2)|upper)
        assert self.rw(f.INS+(30 if self.natural else 54))==1
    def stage(self,h,y,x,seed,visible=True):
        assert self.rl(CTL)==1
        bank=BANKS[1-self.rl(CTL+24)]
        width=self.words*16;n=width//4*h
        h0=stream.header(x,self.top+y,self.top+y+h) if visible else 0
        h1=stream.header(x^0x55,self.top+y,self.top+y+h) if visible else 0
        b0=bytes((17*i+seed)&255 for i in range(n));b1=bytes((29*i+seed+3)&255 for i in range(n))
        self.u.mem_write(g.B0,b0);self.u.mem_write(g.B1,b1)
        self.phase='backpack'
        if self.attach:
            self.u.mem_write(g.PACK,pack('>11I',width,h,4,int(visible),h0,g.B0,g.B1,*bank,n,self.alloc))
            self.execute(self.fbase+24,(1,),(g.PACK,),1)
            want=(stream.oracle(width,h0,b0,self.alloc,visible),stream.oracle(width,h0|128,b1,self.alloc,visible))
        else:
            for a,b,header in zip(bank,(g.B0,g.B1),(h0,h1)):
                self.u.mem_write(g.PACK,pack('>11I',width,h,2,int(visible),header,b,0,a,0,n,self.alloc))
                self.execute(self.fbase+24,(1,),(g.PACK,),1)
            want=(stream.oracle(width,h0,b0,self.alloc,visible),stream.oracle(width,h1,b1,self.alloc,visible))
        self.phase=''
        assert all(bytes(self.u.mem_read(a,self.alloc))==s for a,s in zip(bank,want))
        return 1 if self.attach else 2
    def tx(self,action,expected,phase,*,proof=None,beams=(0,1),injection=None,patch=False,events=None):
        u=self.u;self.swapping=True;self.injection=injection;self.beams=list(beams)
        self.irq_events=[];self.patch_writes=[];self.calls=[];self.depth=0;self.locked=False
        before=bytes(u.mem_read(CTL,32));idx=self.rl(CTL+24);gen=self.rl(CTL+28)
        loft=self.rl(f.GFX+50)
        size=self.rw(self.rl(f.VIEW+4)+8)*4 if self.rl(f.VIEW+4) else 0
        oldlof=bytes(u.mem_read(loft,size)) if loft and size else b''
        oldins=bytes(u.mem_read(f.INS,60))
        bodies=[bytes(u.mem_read(a,self.alloc)) for bank in BANKS for a in bank]
        u.mem_write(f.STACK-2064,b'\xa7'*16);u.mem_write(f.STACK+4,b'\xa7'*16)
        u.mem_write(f.STACK,pack('>I',f.STOP))
        for i,reg in enumerate(f.D+f.A):u.reg_write(reg,0x12340000+4*i)
        p=proof if proof is not None else (action if action>=2 else 1)
        u.reg_write(f.D[0],action);u.reg_write(f.D[1],p&0xffffffff)
        for reg,ptr in zip(f.A,(f.R,w.W,w.STATE,w.CACHE,CTL)):u.reg_write(reg,ptr)
        keep={reg:u.reg_read(reg) for reg in f.D[1:]+f.A}
        u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,f.STACK)
        u.emu_start(self.fbase+28,f.STOP,count=400000)
        assert u.reg_read(UC_M68K_REG_PC)==f.STOP
        assert u.reg_read(UC_M68K_REG_A7)==f.STACK+4
        assert all(u.reg_read(reg)==v for reg,v in keep.items())
        assert u.reg_read(f.D[0])==expected&0xffffffff,(action,injection,expected,hex(u.reg_read(f.D[0])))
        assert self.rl(CTL)==phase,(action,injection,self.rl(CTL),phase)
        assert not self.depth and not self.locked and not self.disabled
        if events is not None:assert self.irq_events==events,(action,injection,self.irq_events)
        assert len(self.patch_writes)==(8 if patch else 0),self.patch_writes
        assert [bytes(u.mem_read(a,self.alloc)) for bank in BANKS for a in bank]==bodies
        assert bytes(u.mem_read(CTL+4,20))==before[4:24]
        if patch:
            assert self.rl(CTL+24)==1-idx and self.rl(CTL+28)==gen+1
            assert (self.rl(f.R+36),self.rl(f.R+40))==BANKS[1-idx]
            wantlo, wantins=bytearray(oldlof),bytearray(oldins)
            words=[v for a in BANKS[1-idx] for v in (a>>16,a&65535)]
            for j,v in enumerate(words):
                offset=(6 if self.natural else 18)+4*j
                wantlo[offset:offset+2]=pack('>H',v)
                wantins[10+6*j:12+6*j]=pack('>H',v)
            assert bytes(u.mem_read(loft,size))==wantlo
            assert bytes(u.mem_read(f.INS,60))==wantins
        else:
            assert self.rl(CTL+24)==idx and self.rl(CTL+28)==gen
            if injection not in ('opcode_irq',):
                assert bytes(u.mem_read(loft,size))==oldlof if size else True
            if injection not in ('word_irq','mark_irq','dest_irq'):
                assert bytes(u.mem_read(f.INS,60))==oldins
        assert bytes(u.mem_read(CTL-8,8))==bytes(u.mem_read(CTL+32,8))==b'\x91'*8
        assert bytes(u.mem_read(f.STACK-2064,16))==bytes(u.mem_read(f.STACK+4,16))==b'\xa7'*16
        assert bytes(u.mem_read(self.fbase,len(self.fusion)))==self.fusion
        self.swapping=False;self.injection=None
        return 1

def qualify(code,base,words,attach):
    m=Machine(code,base,words,attach);n=0
    full=['tof','disable','beam','beam','enable']
    for version in (39,40,47):
        for top in (30,44,48):
            for db in (False,True):
                n+=m.setup(top,db,version);n+=m.tx(0,1,1,events=[])
                for i,(h,y,x) in enumerate(((256,0,20),(128,64,256),(1,255,511),(16,0,64))):
                    n+=m.stage(h,y,x,11+i)
                    n+=m.tx(1,1,2,beams=(top-12,top-9),patch=True,events=full)
                    n+=m.tx(1,0,2,events=[])
                    n+=m.tx(2,0,2,proof=1,events=[])
                    n+=m.tx(2,1,1,events=['tof','tof'])
                    n+=m.check(1,1)
                    if db:
                        index=1-m.rl(w.DB+8)
                        m.swap(index,relocate=(i==0));m.l(w.DB+20,3);n+=m.check(2,0)
                        m.l(w.DB+20,0);n+=m.check(2,1);n+=m.check(1,1)
                # Rebuilt lists must use the current operands. Even swaps
                # return to A, so the exact historical close fixture applies.
                n+=m.run_retire(1,10,r.LIVE);m.close()
                n+=m.run_retire(1,11,r.DISPOSE,action=2)
                n+=m.tx(3,1,5,events=[]);n+=m.tx(3,1,5,events=[])
                assert m.freed=={'cop','ucl','data',*BANKS[0],*BANKS[1]}
    n+=m.setup();n+=m.tx(0,1,1);n+=m.stage(256,0,20,3)
    n+=m.tx(1,0,1,beams=(33,),events=['tof','disable','beam','enable'])
    n+=m.tx(1,1,2,patch=True,events=full);n+=m.tx(2,1,1)
    for beams in ((0,36),(32,31),(0,0xffffffff)):
        n+=m.setup();n+=m.tx(0,1,1);n+=m.stage(256,0,20,5)
        n+=m.tx(1,-211,3,beams=beams,patch=True,events=full)
        n+=m.tx(1,-211,3,events=[])
    for injection in ('focus_irq','lof_irq','db_irq','ucl_irq','word_irq','opcode_irq'):
        n+=m.setup();n+=m.tx(0,1,1);n+=m.stage(16,0,20,8)
        n+=m.tx(1,-211,3,injection=injection,events=['tof','disable','enable'])
        n+=m.tx(2,-211,3,events=[])
    n+=m.setup();n+=m.tx(0,1,1);n+=m.stage(256,0,20,9)
    n+=m.tx(1,-211,3,injection='after',patch=True,events=full)
    n+=m.setup();n+=m.tx(0,1,1)
    n+=m.tx(1,0,1,injection='db_tof',events=['tof'])
    m.l(w.DB+20,0);n+=m.tx(1,-211,3,injection='focus_tof',events=['tof'])
    for addr,val in ((CTL+16,f.S0),(CTL+20,BACK[0]),(CTL+16,0),(CTL+16,1),
                     (CTL+16,CTL),(CTL+16,0xfffffffe),(CTL+24,2)):
        n+=m.setup();m.l(addr,val);n+=m.tx(0,0,0,events=[])
    n+=m.setup();n+=m.tx(0,0,0,proof=0);n+=m.tx(0,1,1)
    n+=m.stage(256,0,20,5);m.l(BACK[0]+257*m.head,1)
    n+=m.tx(1,0,1,events=[])
    # Native P9 RC60 report: V40 USERCLIP fusion marks the intermediate
    # list; selected hardware LOF is identical.
    for upper in (0,0xf000):
        n+=m.setup();m.mark_ucl(upper=upper);n+=m.tx(0,1,1,events=[])
        n+=m.stage(256,0,20,7)
        n+=m.tx(1,1,2,patch=True,events=full)
        n+=m.tx(2,1,1,events=['tof','tof'])
        assert m.rw(f.INS)==0x2001
        assert all(m.rw(f.INS+6*i)==0x2000 for i in range(1,9))
        assert m.rw(f.INS+54)==1
    for offset,value in ((6,0),(6,0x6000),(0,0x8001),(54,0x2001)):
        n+=m.setup();m.mark_ucl();m.w(f.INS+offset,value)
        n+=m.tx(0,-211,3,events=[])
    for injection in ('mark_irq','dest_irq'):
        n+=m.setup();m.mark_ucl();n+=m.tx(0,1,1);n+=m.stage(16,0,20,8)
        n+=m.tx(1,-211,3,injection=injection,events=['tof','disable','enable'])
    print('I2H_SWAP_MC68020_PASS',words*16,attach,hex(base),n,flush=True)
    return n

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    p.add_argument('--words',type=int,choices=(1,2,4),required=True)
    p.add_argument('--attach',type=int,choices=(0,1),required=True)
    a=p.parse_args();code=a.binary.read_bytes()
    n=sum(qualify(code,b,a.words,bool(a.attach)) for b in (0x10000,0x18000))
    print('I2H_SWAP_PRIVATE_PASS',a.words*16,a.attach,n,len(code),sha256(code).hexdigest(),flush=True)
