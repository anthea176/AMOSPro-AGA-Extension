#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exercise actual AMOS function dispatch, not a second low service.

The fixture prepares genuine native receipts and immutable caches using
the already qualified owner. A separate public AGSP acquisition suite
starts with six upper receipts and no low pair. Full mixed lifecycle
remains a release blocker. No Runtime/Compiler claim.
"""
from struct import pack,unpack_from
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from compiler_relocation import unpack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from audit_ap20 import walk_tokens
from m19_s1_agsp_bank import empty_bank, put_capture, parse_payload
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
            if name not in ('aga sprite','aga sprite off','aga sprite flip','aga limit sprite','aga sprite bank free','aga sprite col','aga sprite bank'):continue
            # Bank selection is an AMOS instruction, not a function.
            role='instruction' if row['signature'].startswith('I') else 'function'
            if name=='aga sprite bank':
                assert role=='instruction' and row[role]==info['sprite_select_entry']
            stub=parts[row[role]]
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
            assert self.sem_calls==([] if name=='aga sprite bank' else ['enter','leave'])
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
                rc=m.token('aga limit sprite',10,0,0,128,128)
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


class PublicBank(Mutation):
    """Real AGSP selection, validation and cache creation; only OS/Main modeled.

    Upper receipts use the qualified six-channel fixture. No low cache,
    record or Copper pair is installed by the fixture.
    """
    CELL=logic.REQUEST+0x100
    NODE=0x31c000

    def __init__(self,width,relay,*,image,info):
        super().__init__(width,relay,image=image,info=info,
                         layout=tuple((ch,2) for ch in range(2,8)))
        self.bank_mode=True
        self.selecting=False
        self.selection_writes=[]
        self.bank_lookups=0
        self.new_caches=[]
        self.fail_cache=False
        # The upper receipts deliberately belong to a different bank.
        # Pair zero has its own three distinct opaque RGB24 entries.
        for ch in range(2,8):
            self.l(ROOT+52+228*(ch-2)+100,30)
        rgb=bytes([0x31]*3+[0x32]*3+[0x33]*3)
        self.palette=rgb+bytes([0x45])*36
        cmap=bytes(3)+rgb
        payload=empty_bank()
        for ident in (1,2):
            pixels=bytes((x+(0 if y==0 else (ident-1)*y))%4
                         for y in range(16) for x in range(width))
            payload=put_capture(payload,ident,pixels,width,16,
                                0,0,width,16,cmap,0,mode='s2')
        self.payload=payload
        self.parsed=parse_payload(payload)
        self.node_bytes=pack('>IIIHH',0,len(payload)+16,29,1,0)+b'AGASPRT '+payload
        self.extra[self.CELL]=4
        self.extra[self.NODE]=len(self.node_bytes)
        self.l(prior.AMOS+0x5ea,self.CELL)
        self.l(self.CELL,self.NODE)
        self.u.mem_write(self.NODE,self.node_bytes)
        # Exact inherited AMOS Main pseudo-call, not a bypass of AGSP_I_LIVE
        # or the production cache builder. Only Bnk.GetAdr(29) is modeled.
        pseudo=bytes.fromhex('fe11f700031d')
        sites=[SPR+i for i in range(0,len(self.sprite_bytes)-5,2)
               if self.sprite_bytes[i:i+6]==pseudo]
        assert sites
        for at in sites:
            self.u.hook_add(UC_HOOK_CODE,self.bank_lookup,begin=at,end=at)

    def bank_lookup(self,u,address,size,user):
        assert self.bank_mode and not self.disabled and not self.depth
        assert u.reg_read(A[5])==prior.AMOS
        assert u.reg_read(D[0])==29
        assert self.rl(prior.AMOS+0x5ea)==self.CELL
        assert self.rl(self.CELL)==self.NODE
        self.bank_lookups+=1
        u.reg_write(A[0],self.NODE+24)
        u.reg_write(UC_M68K_REG_PC,address+6)

    def call(self,u,address,size,user):
        if getattr(self,'bank_mode',False) and self.mutation:
            if address==logic.RGB:
                assert not self.depth and not self.disabled
                assert u.reg_read(A[6])==f.GFX and u.reg_read(A[0])==logic.CM
                first,count=u.reg_read(D[0]),u.reg_read(D[1])
                assert 17<=first<=31 and 1<=count<=32-first
                i=3*(first-17)
                rgb=self.palette[i:i+3*count]
                self.u.mem_write(u.reg_read(A[1]),b''.join(
                    pack('>I',v*0x01010101) for v in rgb))
                self.rgb_calls+=1
                self.clobber(u,0);return
            if address==prior.EX-684 and u.reg_read(D[0])!=16384:
                n=u.reg_read(D[0])
                assert not self.depth and not self.disabled
                assert u.reg_read(D[1])==1
                assert n==84+self.width//8*16*2
                if self.fail_cache:
                    self.clobber(u,0);return
                ptr=logic.CACHE+0x3000*len(self.new_caches)
                assert ptr+n+8<self.NODE and ptr not in self.extra
                self.new_caches.append(ptr)
                self.extra[ptr]=n
                self.u.mem_write(ptr-8,logic.GUARD+bytes([0xcd])*n+logic.GUARD)
                self.clobber(u,ptr);return
        return super().call(u,address,size,user)

    def write(self,u,access,address,size,value,user):
        if getattr(self,'bank_mode',False):
            if SPR<=address and address+size<=SPR+len(self.sprite_bytes):
                assert self.selecting and size==4 and not self.disabled
                self.selection_writes.append(address)
                return
            for p in self.new_caches:
                if p in self.extra and p<=address and address+size<=p+self.extra[p]:
                    assert not self.depth and not self.disabled
                    return
            if self.NODE<=address<self.NODE+len(self.node_bytes):
                raise AssertionError('public mutation wrote source AGSP')
        return super().write(u,access,address,size,value,user)

    def select_bank(self):
        self.start_queries()
        before=bytes(self.u.mem_read(SPR,len(self.sprite_bytes)))
        self.selecting=True
        try:assert self.token('aga sprite bank',29)==1
        finally:self.selecting=False
        assert self.bank_lookups
        at=min(self.selection_writes)
        assert set(self.selection_writes)=={at,at+4,at+8}
        assert before[at-SPR:at-SPR+12]==bytes(12)
        expected=before[:at-SPR]+pack('>3I',prior.AMOS,29,self.CELL)+before[at-SPR+12:]
        assert bytes(self.u.mem_read(SPR,len(expected)))==expected
        self.sprite_bytes=expected

    def check_cache(self,rec,ident):
        p=self.rl(rec+172)
        im=self.parsed.image(ident)
        n=84+len(im.planes)
        raw=pack('>8I2H',0x53324643,n,im.width,im.height,im.depth,
                 ident,self.parsed.generation,0,im.opaque_count,
                 im.source_transparent_pen)+im.palette+im.planes
        assert p in self.new_caches and self.extra[p]==n
        assert bytes(self.u.mem_read(p-8,n+16))==logic.GUARD+raw+logic.GUARD
        self.cache_info[p]=(im.depth,im.height,im.hotspot_x,im.hotspot_y,im.planes)
        return p

    def check_source(self):
        assert bytes(self.u.mem_read(self.NODE,len(self.node_bytes)))==self.node_bytes
        assert self.rl(self.CELL)==self.NODE
        assert bytes(self.u.mem_read(SPR,len(self.sprite_bytes)))==self.sprite_bytes


def qualify_public_bank(view,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                m=PublicBank(width,relay,image=view,info=info)
                m.select_bank()
                upper=m.upper_snapshot()
                saved=m.snapshot()
                assert m.token('aga sprite',10,70,80,99)!=1
                assert m.snapshot()==saved and not m.new_caches and not m.alloc_events
                m.fail_cache=True
                assert m.token('aga sprite',10,70,80,1)!=1
                assert m.snapshot()==saved and not m.new_caches and not m.alloc_events
                m.fail_cache=False
                # Six upper records are genuine checked receipts. Both
                # lower acquisitions must start from the public bank.
                rc=m.token('aga sprite',10,70,80,1)
                assert rc==1,('first public AGSP',width,relay,rc,m.calls)
                assert m.rl(ROOT)==7 and m.rl(R1+96)==10
                p=m.check_cache(R1,1)
                rc=m.token('aga sprite',11,90,100,1)
                assert rc==1,('second public AGSP',width,relay,rc,m.calls)
                assert m.rl(ROOT)==8 and m.rl(R0+96)==11
                q=m.check_cache(R0,1)
                assert p!=q and m.upper_snapshot()==upper
                front=m.rl(logic.CTL+24)
                assert m.bodies()[2*front:2*front+2]==m.want((
                    logic.item(11,q,90,100),logic.item(10,p,70,80)))
                saved=m.snapshot(),m.bodies()
                assert m.token('aga sprite',12,120,100,1)!=1
                assert (m.snapshot(),m.bodies())==saved and len(m.new_caches)==2
                rc=m.token('aga sprite',10,71,81,2)
                assert rc==1,('public frame replacement',width,relay,rc,m.calls)
                t=m.check_cache(R1,2)
                assert t!=p and m.freed_caches==[p]
                front=m.rl(logic.CTL+24)
                assert m.bodies()[2*front:2*front+2]==m.want((
                    logic.item(11,q,90,100),logic.item(10,t,71,81)))
                assert m.token('aga sprite off',10)==1
                assert m.token('aga sprite off',11)==1
                assert m.rl(ROOT)==6 and m.rl(public.close.PAIR)==10
                assert m.freed_caches==[p,t,q] and m.upper_snapshot()==upper
                m.check_source()
                n+=9
    print('M19_PUBLIC_AGSP_ACQUIRE_PASS',n,flush=True)



class UpperMoves(PublicBank):
    """Model the real OS MoveSprite vector only; no modeled native guard."""
    def __init__(self,width,relay,*,image,info):
        super().__init__(width,relay,image=image,info=info)
        self.upper_moves=[]
        self.upper_fault=None
        for ch in range(2,8):
            rec=ROOT+52+228*(ch-2)
            # Fully visible current raster key, no hotspot/flip/limit.
            self.l(rec+188,24+20*ch);self.l(rec+192,64)
            self.l(rec+200,width);self.l(rec+204,16)
            desc=self.rl(rec+52)
            self.w(desc+6,24+20*ch);self.w(desc+8,64)

    def call(self,u,address,size,user):
        if getattr(self,'bank_mode',False) and self.mutation and address==f.GFX-426:
            desc=u.reg_read(A[1])
            if desc in self.upper:
                assert not self.depth and not self.disabled
                assert u.reg_read(A[6])==f.GFX and u.reg_read(A[0])==f.VP
                ch=self.rw(desc+10)
                assert 2<=ch<=7 and self.rl(f.TABLE+4*ch)==desc
                rec=ROOT+52+228*(ch-2)
                assert self.rl(rec+52)==desc and self.rl(rec+24)==31
                x,y=u.reg_read(D[0]),u.reg_read(D[1])
                assert 0<=x<=320-self.width and 0<=y<=240
                self.upper_moves.append((ch,x,y))
                if self.upper_fault!='no_move':
                    self.w(desc+6,x);self.w(desc+8,y)
                    self.l(self.rl(desc),logic.header(x,44+y,60+y))
                if self.upper_fault=='generation':
                    self.l(f.GFX+472,self.rl(f.GFX+472)+1)
                self.clobber(u,0);return
        return super().call(u,address,size,user)

    def write(self,u,access,address,size,value,user):
        if getattr(self,'upper_moves',None) and self.mutation:
            if size==4 and any(address==ROOT+52+228*(ch-2)+off
                               for ch in range(2,8) for off in (188,192)):
                assert not self.depth and not self.disabled
                assert self.upper_moves[-1][0]==2+(address-ROOT-52)//228
                return
        return super().write(u,access,address,size,value,user)

    def eight(self):
        self.select_bank()
        assert self.token('aga sprite',10,70,80,1)==1
        assert self.token('aga sprite',11,90,100,1)==1
        assert self.rl(ROOT)==8
        return self

    def low_witness(self):
        return (self.records(),self.bodies(),self.rl(logic.CTL+24),
                self.rl(logic.CTL+28),self.rl(logic.READY),
                bytes(self.u.mem_read(f.INS,72)),
                bytes(self.u.mem_read(self.rl(f.GFX+50),20)))


def qualify_upper_moves(view,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                def fresh():return UpperMoves(width,relay,image=view,info=info).eight()
                m=fresh()
                low=m.low_witness()
                for ch in range(2,8):
                    before=m.upper_snapshot()
                    rc=m.token('aga sprite',ch,40+20*ch,100,1)
                    assert rc==1,('mixed upper move',width,relay,ch,rc,m.upper_moves,m.calls)
                    rec=ROOT+52+228*(ch-2)
                    assert (m.rl(rec+188),m.rl(rec+192))==(40+20*ch,100)
                    assert m.upper_moves[-1]==(ch,40+20*ch,100)
                    after=m.upper_snapshot()
                    off=228*(ch-2)
                    assert after[0][:off+188]==before[0][:off+188]
                    assert after[0][off+196:]==before[0][off+196:]
                    assert after[1:3]==before[1:3]
                    target=m.rl(rec+52)
                    stream=m.rl(target)
                    for (p,a),(q,b) in zip(before[3],after[3]):
                        assert p==q
                        if p==target:assert a[:6]==b[:6] and a[10:]==b[10:]
                        elif p==stream:assert a[4:]==b[4:]
                        else:assert a==b
                    assert m.low_witness()==low and m.rl(ROOT)==8
                    assert len(m.new_caches)==2 and not m.freed_caches
                    n+=1
                saved=m.snapshot(),m.upper_snapshot(),m.low_witness()
                for args in ((2,-1,100,1),(2,40,100,2),(2,40,100,1,2)):
                    assert m.token('aga sprite',*args)!=1
                    assert (m.snapshot(),m.upper_snapshot(),m.low_witness())==saved
                    assert len(m.upper_moves)==6
                    n+=1
                assert m.token('aga sprite flip',2,1)!=1
                assert (m.snapshot(),m.upper_snapshot(),m.low_witness())==saved
                n+=1
                # A DB publication is pending: refuse without moving.
                m.l(f.GFX+476,1)
                assert m.token('aga sprite',2,120,110,1)!=1
                assert len(m.upper_moves)==6 and m.low_witness()==low
                m.l(f.GFX+476,0)
                n+=1
                for fault in ('no_move','generation'):
                    m=fresh();low=m.low_witness()
                    m.upper_fault=fault
                    rc=m.token('aga sprite',2,130,110,1)
                    assert rc==-211,(fault,width,relay,rc,m.upper_moves)
                    assert m.rl(logic.JOURNAL)&0x80000000
                    assert m.rl(ROOT+52+188)==64
                    assert m.low_witness()==low and not m.freed_caches
                    assert m.token('aga sprite',10,100,120,1)!=1
                    assert len(m.upper_moves)==1
                    n+=1
    print('M19_PUBLIC_MIXED_UPPER_MOVE_PASS',n,flush=True)


def build(*args):
    image,meta,view,info=dispatch.build(*args)
    assert not meta['installable'] and not meta['public_sprite_dispatch']
    qualify_mutations(view,info)
    qualify_public_bank(view,info)
    qualify_upper_moves(view,info)
    return image,meta,view,info

if __name__=='__main__':
    query.source.build=build
    query.main()
