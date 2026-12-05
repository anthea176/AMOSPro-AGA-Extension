#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exercise actual AMOS function dispatch, not a second low service.

The fixture prepares genuine native receipts and immutable caches using
the already qualified owner. New public bank acquisition and full mixed
lifecycle remain separate release blockers. No Runtime/Compiler claim.
"""
from struct import pack,unpack_from
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from compiler_relocation import unpack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from audit_ap20 import walk_tokens
import m19_s3a3_dispatch_source as dispatch
import test_m19_s3a3_query_gate_a as query

public,prior,logic=query.public,query.prior,query.logic
f,w,D,A=query.f,query.w,query.D,query.A
ROOT,R0,R1,CORE,SPR,ANCHOR=query.ROOT,query.R0,query.R1,query.CORE,query.SPR,query.ANCHOR
WORK=public.WORK

class Mutation(query.Query):
    def __init__(self,width,relay,*,image,info,**kw):
        super().__init__(width,relay,image=image,info=info,**kw)
        self.mutation=False
        # The real public bridge uses the relocated CORE State. Bind it
        # BEFORE acquiring the pair; its exact address is part of the
        # immutable live context witness. Moving State after acquisition
        # is deliberately refused by the production lease guard.
        self.u.mem_write(self.state,bytes(self.u.mem_read(w.STATE,40)))
        self.l(prior.AMOS+456,self.state)
        self.l(ROOT+8,self.state)
        # Actual public display path also checks the native CM header.
        self.w(f.VP+32,0x5000)
        self.b(logic.CM+1,2)
        self.w(logic.CM+2,256)
        self.entries={}
        tok,parts,_=unpack_ap20(image)
        for row in walk_tokens(tok):
            name=row['name']
            if name not in ('aga sprite','aga sprite off','aga sprite flip','aga sprite limit','aga sprite bank free','aga sprite col'):continue
            stub=parts[row['function']]
            if stub[:2]!=RBSR or unpack_from('>H',stub,2)[0]!=info['sprite_group']:continue
            self.entries[name,row['signature']]=SPR+len(DISPATCH_V2)+unpack_from('>H',stub,4)[0]
        public.close.relay_core(self,image,info,CORE,[info['public_low_site']],[info['public_low_offset']])
        public.close.relay_core(self,image,info,CORE,info['slot0_sites'],info['slot0_offsets'])
        self.regions[0]=(CORE,bytes(self.u.mem_read(CORE,len(parts[142]))))
        at=prior.EX-684
        self.u.mem_write(at,b'\x4e\x75')
        self.u.hook_add(UC_HOOK_CODE,self.call,begin=at,end=at)

    def call(self,u,address,size,user):
        # The model's State lives inside the relocated CORE for both
        # seed and public calls, not at the old synthetic RAM address.
        if address==prior.TYPE and CORE<=u.reg_read(A[1])<CORE+len(self.regions[0][1]):
            self.clobber(u,5);return
        if getattr(self,'mutation',False):
            if address==prior.EX-684:
                assert not self.depth and not self.disabled
                assert u.reg_read(D[0])==16384 and u.reg_read(D[1])==1
                assert WORK not in self.extra
                self.extra[WORK]=16384
                self.clobber(u,WORK);return
            if address==prior.EX-690 and u.reg_read(A[1])==WORK:
                assert not self.depth and not self.disabled and WORK in self.extra
                del self.extra[WORK]
                self.clobber(u,0);return
        return super().call(u,address,size,user)

    def token(self,name,*args):
        choices=[v for (k,s),v in self.entries.items() if k==name and len(s.split(','))==len(args)]
        assert len(choices)==1,(name,args,self.entries)
        u=self.u
        p=f.STACK+64
        if len(args)>1:u.mem_write(p,pack('>'+str(len(args)-1)+'I',*(k&0xffffffff for k in reversed(args[:-1]))))
        self.extra.pop(WORK,None)
        self.query_mode=self.mutation=self.low_mode=self.logical_mode=True
        self.lease_mode=self.framing=self.publication=self.swapping=True
        self.retiring=name in ('aga sprite off','aga sprite bank free')
        self.depth=0;self.locked=False;self.waits=0;self.beams=[0,1]
        self.injection=None;self.calls=[];self.sem_calls=[];self.irq_events=[]
        self.pack_writes=[];self.patch_writes=[]
        self.rgb_calls=0
        self.l(f.STACK,f.STOP)
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,f.STACK)
        for i,reg in enumerate(D+A):u.reg_write(reg,0x12340000+4*i)
        u.reg_write(A[5],prior.AMOS);u.reg_write(A[3],p)
        u.reg_write(D[3],args[-1]&0xffffffff)
        keep={reg:u.reg_read(reg) for reg in D+A if reg not in (D[2],D[3],A[3])}
        try:
            u.emu_start(choices[0],f.STOP,count=2000000)
            assert u.reg_read(UC_M68K_REG_PC)==f.STOP
            assert u.reg_read(UC_M68K_REG_A7)==f.STACK+4
            assert u.reg_read(A[3])==p+4*(len(args)-1)
            assert all(u.reg_read(reg)==v for reg,v in keep.items())
            assert u.reg_read(D[2])==0 and not self.depth and not self.disabled
            assert not self.rl(ROOT+16) and not self.rl(ANCHOR+40)
            assert WORK not in self.extra
            assert self.sem_calls==['enter','leave']
            v=u.reg_read(D[3]);return v if v<0x80000000 else v-0x100000000
        finally:
            self.query_mode=self.mutation=self.low_mode=self.logical_mode=False
            self.lease_mode=self.framing=self.publication=self.swapping=False
            self.retiring=False

def qualify_mutations(view,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                m=Mutation(width,relay,image=view,info=info,layout=())
                p=m.cache(0,2);q=m.cache(1,2)
                assert m.low(0,10,cache=p,x=70,y=80,channel=1)==1
                assert m.low(0,11,cache=q,x=90,y=100,channel=0)==1
                # Release the modeled private borrow without moving the
                # State that was authenticated at acquisition.
                assert m.rl(prior.WITNESS+8)==m.state
                m.l(ROOT+16,0)
                m.l(ANCHOR+40,0)
                m.w(ANCHOR+14,0);m.w(ANCHOR+44,65535)
                m.b(ANCHOR+8,15)
                m.l(ANCHOR+10,ANCHOR+76)
                m.u.mem_write(ANCHOR+76,query.NAME)
                # Actual token routes, not calls to the private adapter.
                # Same-frame movement, local Limit and Flip share the
                # cache. The pair is already genuinely published.
                rc=m.token('aga sprite',10,90,100,1)
                assert rc==1,('move',width,relay,rc,m.calls)
                assert (m.rl(R1+188),m.rl(R1+192),m.rl(R1+172))==(90,100,p)
                for mode in (0,1):
                    rc=m.token('aga sprite col',10,11,mode)
                    assert rc==1,('col',width,relay,mode,rc)
                before=m.bodies()
                rc=m.token('aga sprite limit',10,0,0,128,128)
                assert rc==1,('limit',width,relay,rc,m.calls)
                assert m.rl(R1+220)==0x80000080 and m.rl(R1+224)==128
                assert m.bodies()==before
                rc=m.token('aga sprite flip',10,3)
                assert rc==1,('flip',width,relay,rc,m.calls)
                assert m.rl(R1+196)==3 and m.rl(R1+172)==p
                front=m.rl(logic.CTL+24)
                assert m.bodies()[2*front:2*front+2]==m.want((
                    logic.item(11,q,90,100),
                    logic.item(10,p,90,100,3,0x80000080,128)))
                before=m.records(),m.bodies()
                assert m.token('aga sprite',10,90,100,1,1)!=1
                assert (m.records(),m.bodies())==before
                # Exact public Off ABI, actual named borrow, real
                # transaction, receipt reclamation and second Off.
                rc=m.token('aga sprite off',10)
                assert rc==1,(width,relay,rc,m.rl(R0+96),m.rl(R1+96),m.rl(logic.JOURNAL),m.rl(logic.READY),m.calls,m.sem_calls,m.freed_caches)
                assert m.rl(R1+96)==0 and m.rl(R0+96)==11
                assert m.freed_caches==[p]
                assert m.token('aga sprite off',10)==1
                assert m.token('aga sprite bank free',29)==1
                assert m.rl(ROOT)==0 and m.rl(public.close.PAIR)==10
                assert m.freed_caches==[p,q]
                n+=9
    print('M19_PUBLIC_MUTATION_TOKEN_PASS',n,flush=True)

def build(*args):
    image,meta,view,info=dispatch.build(*args)
    assert not meta['installable'] and not meta['public_sprite_dispatch']
    qualify_mutations(view,info)
    return image,meta,view,info

if __name__=='__main__':
    query.source.build=build
    query.main()
