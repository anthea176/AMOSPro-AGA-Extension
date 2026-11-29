#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private Bob descriptor and mixed P1 CPU gate on two relocated layouts.

Real P0f/P0j/P2a callbacks; P1c/P2b context and mode are modelled here.
No public mixed token, installed binary, Runtime or Compiler test.
"""
import argparse
from hashlib import sha256
from itertools import product
from pathlib import Path
from struct import pack,unpack
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from test_m19_p2a_pair_hotspot020_gate_a import HotNativeMachine
from test_m5_generic import AMOS,AR,DR,STACK,STOP
from m19_p0a_multi_bob_abk import parse_payload
from m19_s2k_collision import Image,SCREEN,EMPTY,intersection,view,at,collision
from test_m19_s2k_collision import sparse
from test_m19_s2k_native_collision_gate_a import descriptor

# Dedicated scratch below inherited screen-plane guard (0x600000..0xa00000).
# Keep clear of the inherited geometry limits at 0x69000..0x6940f.
CTX,OUT,CB,SPRITE,PIXELS=0x6a000,0x6b000,0x6b100,0x6b200,0x6b300
CANARY=b'\xa7'*56
GUARD=b'\x9c'*16
MASK=0xffffffff

class Machine(HotNativeMachine):
    def __init__(self,layout,code,hots):
        super().__init__(layout,*hots)
        self.base=self.pair_base+0x4000
        self.uc.mem_write(self.base,code)
        c=self.base+0x3000
        self.uc.mem_write(c,b'\x4e\x75\x4e\x71\x4e\x75')
        self.uc.hook_add(UC_HOOK_CODE,self.context,begin=c,end=c)
        self.uc.hook_add(UC_HOOK_CODE,self.orientation,begin=c+4,end=c+4)
        self.callbacks=(c,self.checked_entry,self.resolve_entry,
                        self.source_base,self.lookup_entry,c+4)
        self.mode=0
        self.context_calls=0
        self.mutate_context=False
        self.uc.mem_write(CTX,pack('>II',AMOS,0)+bytes(1040))
        self.state=self.get(AMOS+456)
        self.put(self.state+12,320)
        self.put(self.state+16,256)
        assert self.get(self.state)
        self.uc.hook_add(UC_HOOK_MEM_WRITE,self.scratch_write,
                         begin=CTX,end=PIXELS+0xfff)

    def scratch_write(self,uc,access,address,size,value,user):
        # Native calls may publish only the exact output; the inherited
        # plane guard remains unchanged. Host setup/mutation is not native.
        assert self.in_explicit_lookup and OUT<=address and address+size<=OUT+56,(
            'unexpected native scratch write',hex(address),size)

    def context(self,uc,address,size,user):
        self.context_calls+=1
        if self.mutate_context and self.context_calls==2:
            self.uc.mem_write(CTX+8,pack('>4i',1,0,320,256))
        uc.reg_write(AR[0],CTX if uc.reg_read(AR[5])==AMOS else 0)

    def orientation(self,uc,address,size,user):
        uc.reg_write(DR[3],self.mode)

    def limits(self,ident,g,l):
        self.uc.mem_write(CTX+8,pack('>4i',*g))
        self.uc.mem_write(CTX+8+16*ident,pack('>4i',*l))

    def snapshot(self):
        return (self.table(),self.shadows(),self.selected_triple(),dict(self.chip_live),
                bytes(self.uc.mem_read(CTX,1048)))

    def invoke(self,entry,d0,a0,a1,owner=AMOS):
        uc=self.uc
        for i,r in enumerate(DR):uc.reg_write(r,0x610000+i)
        for i,r in enumerate(AR[:7]):uc.reg_write(r,0x45000+i*256)
        uc.reg_write(DR[0],d0&MASK)
        for r,value in ((AR[0],a0),(AR[1],a1),(AR[4],CB),(AR[5],owner)):
            uc.reg_write(r,value)
        saved={r:uc.reg_read(r) for r in DR[1:]+AR[:7]}
        uc.reg_write(UC_M68K_REG_SR,0x2000)
        uc.reg_write(AR[7],STACK)
        self.put(STACK,STOP)
        uc.emu_start(entry,STOP,count=35000000)
        assert uc.reg_read(UC_M68K_REG_PC)==STOP
        assert self.a(7)==STACK+4
        assert all(uc.reg_read(r)==v for r,v in saved.items())
        rc=self.d(0)
        return rc if rc<0x80000000 else rc-0x100000000

    def resolve(self,ident,owner=AMOS,callbacks=None,out=OUT):
        self.uc.mem_write(OUT-16,GUARD+CANARY+GUARD)
        self.uc.mem_write(CB,pack('>6I',*(self.callbacks if callbacks is None else callbacks)))
        self.resolve_calls=self.check_calls=self.context_calls=0
        self.explicit_shadow_writes=[]
        self.in_explicit_lookup=True
        before=self.snapshot()
        try:
            rc=self.invoke(self.base,ident,0,out,owner)
        finally:
            self.in_explicit_lookup=False
        assert not self.explicit_shadow_writes
        if not self.mutate_late and not self.mutate_context:
            assert self.snapshot()==before
        assert bytes(self.uc.mem_read(OUT-16,16))==GUARD
        assert bytes(self.uc.mem_read(OUT+56,16))==GUARD
        raw=bytes(self.uc.mem_read(OUT,56))
        if not rc:assert raw==CANARY
        return rc,raw

    def mixed(self,bob,sprite,mode):
        self.uc.mem_write(PIXELS,sprite.image.data)
        self.uc.mem_write(SPRITE,pack('>14I',*(x&MASK for x in descriptor(sprite,PIXELS))))
        before=self.snapshot()
        # Second master branch enters the already-qualified P1 core.
        assert self.invoke(self.base+4,mode,SPRITE,OUT)==collision(sprite,bob,mode)
        assert self.snapshot()==before

def expected(m,ident,g,l):
    s=parse_payload(m.bank_payload(9+ident)).image(1)
    x,y=(27,41) if ident==1 else (33,43)
    clip=SCREEN
    for rect in (g,l):
        if rect!=EMPTY:clip=intersection(clip,rect)
    return view(Image(s.width,s.height,int(s.mask is not None),s.mask or b''),
                (x,y),(s.hotspot_x,s.hotspot_y),m.mode,clip)

def run(code):
    total=refusals=mixed=0
    for layout,hots in product(('interpreted','compiled'),
            (((0,0),(0,0)),((4,-3),(-2,5)),((-32768,32767),(32767,-32768)))):
        m=Machine(layout,code,hots)
        for ident,mode in product((1,2),range(4)):
            m.mode=mode
            for g,l in ((EMPTY,EMPTY),((-15,-10,200,180),(0,0,40,50)),
                    ((0,0,4,4),EMPTY),(EMPTY,(25,35,48,60)),
                    ((-100,-200,1000,1000),EMPTY)):
                m.limits(ident,g,l)
                bob=expected(m,ident,g,l)
                rc,raw=m.resolve(ident)
                assert rc==1,(layout,hots,ident,mode,g,l)
                got=unpack('>14I',raw)
                ptr=got[12]
                assert got==tuple(x&MASK for x in descriptor(bob,ptr))
                assert m.resolve_calls==2 and m.check_calls==2
                if bob.image.n:
                    assert any(p<=ptr and ptr+len(bob.image.data)<=p+n
                               for p,n in m.chip_live.items())
                    assert bytes(m.uc.mem_read(ptr,len(bob.image.data)))==bob.image.data
                total+=1
                for sx,sy,sm in ((25,35,0),(25,35,3),(310,250,1)):
                    sprite=at(sparse(32,16,4,[(0,0,0),(3,15,9)]),(sx,sy),sm)
                    for q in (0,1):
                        m.mixed(bob,sprite,q);mixed+=1
        m.mode=0
        m.limits(1,EMPTY,EMPTY)
        for ident in (0,65,-1,3):
            assert m.resolve(ident)==(0,CANARY);refusals+=1
        for i in range(6):
            cb=list(m.callbacks);cb[i]=0
            assert m.resolve(1,callbacks=cb)==(0,CANARY);refusals+=1
        assert m.resolve(1,owner=AMOS+0x1000)==(0,CANARY);refusals+=1
        assert m.resolve(1,out=OUT+1)==(0,CANARY);refusals+=1
        m.mode=4
        assert m.resolve(1)==(0,CANARY);refusals+=1
        m.mode=0
        m.limits(1,(10,0,5,6),EMPTY)
        assert m.resolve(1)==(0,CANARY);refusals+=1
        m.limits(1,EMPTY,EMPTY)
        m.mutate_context=True
        assert m.resolve(1)==(0,CANARY);refusals+=1
        m.mutate_context=False
        m.limits(1,EMPTY,EMPTY)
        m.mutate_late=True
        assert m.resolve(1)==(0,CANARY);refusals+=1
        m.restore_mutation()
        assert m.resolve(1)[0]==1
        addr=m.find(10)+24+24
        gen=m.get(addr)
        m.put(addr,gen+1)
        assert m.resolve(1)==(0,CANARY);refusals+=1
        m.put(addr,gen)
        assert m.public('off',ident=1)==1
        assert m.resolve(1)==(0,CANARY);refusals+=1
    print('S2K_BOB_PRIVATE_MC68020_PASS',total,'MIXED',mixed,'REFUSALS',refusals,
          'BYTES',len(code),'SHA256',sha256(code).hexdigest(),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',required=True,type=Path)
    run(p.parse_args().binary.read_bytes())
