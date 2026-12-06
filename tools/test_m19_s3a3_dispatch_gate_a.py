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
from m19_p2d_bob_auto_update_emit import emit_bob_auto_update
from m19_p0j_swap_barrier_emit import DIRTY,READY
from build_m19_p2d_l2_first_bind_in_memory import GROUP_SIZE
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
            budget=getattr(self,'token_budget',2000000)
            u.emu_start(choices[0],f.STOP,count=budget)
            assert u.reg_read(UC_M68K_REG_PC)==f.STOP,(
                'token did not return within CPU instruction budget',
                name,args,budget,hex(u.reg_read(UC_M68K_REG_PC)),
                'bank_lookups',getattr(self,'bank_lookups',None))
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

    def __init__(self,width,relay,*,image,info,db=False):
        super().__init__(width,relay,image=image,info=info,
                         layout=tuple((ch,2) for ch in range(2,8)),db=db)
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
                assert n in {84+len(im.planes) for im in self.parsed.images}
                if self.fail_cache:
                    self.clobber(u,0);return
                ptr=logic.CACHE+0x1000*len(self.new_caches)
                assert ptr+n+8<self.NODE and ptr not in self.extra and ptr not in self.new_caches and ptr not in self.freed_caches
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
    def __init__(self,width,relay,*,image,info,db=False):
        super().__init__(width,relay,image=image,info=info,db=db)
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
                for args in ((2,40,100,99),(2,40,100,2),(2,40,100,1,2)):
                    assert m.token('aga sprite',*args)!=1
                    assert (m.snapshot(),m.upper_snapshot(),m.low_witness())==saved
                    assert len(m.upper_moves)==6
                    n+=1
                # A valid Flip while DB publication is pending must
                # reach the borrowed guard (invalid mode4 returns before it).
                m.l(f.GFX+476,1)
                assert m.token('aga sprite flip',2,1)!=1
                m.l(f.GFX+476,0)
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



class UpperFrames(UpperMoves):
    """Canonical source/cache and real native raster/metadata.
    Only Exec/graphics.library calls are modeled, as in the S2j tests.
    """
    SCRATCH=0x31e000

    def __init__(self,width,relay,*,image,info,db=False):
        super().__init__(width,relay,image=image,info=info,db=db)
        self.frame_model=False
        self.frame_events=[]
        self.stage_allocs=0
        self.frame_fault=None
        self.scratch_size=0
        # Same selected bank, but independent pair RGB mappings.
        # All six seed receipts use exact AGSP image1 and generation.
        im=self.parsed.image(1)
        rgb=im.palette[3:12]
        pal=bytearray(self.palette)
        for i in (0,12,24,36):pal[i:i+9]=rgb
        self.palette=bytes(pal)
        for ch in range(2,8):
            rec=ROOT+52+228*(ch-2)
            self.l(rec+100,29);self.l(rec+108,self.parsed.generation)
            self.u.mem_write(rec+120,im.palette)
            cache=self.rl(rec+172)
            raw=pack('>8I2H',0x53324643,84+len(im.planes),width,16,2,
                     1,self.parsed.generation,0,im.opaque_count,0)+im.palette+im.planes
            self.u.mem_write(cache,raw)
            self.write_stream(self.rl(rec+52),im.planes,24+20*ch,64)
        at=f.GFX-1026
        self.u.mem_write(at,b'\x4e\x75')
        self.u.hook_add(UC_HOOK_CODE,self.call,begin=at,end=at)

    def write_stream(self,desc,planes,x,y):
        stride=self.width//8
        n=stride*16
        rawbase=2*self.rb(f.DATA+1)+(self.rb(f.DATA+3)&1)-20
        # Before owner acquisition the neutral calibration is not
        # established yet; the fixture's initial origin is irrelevant
        # to the raster conversion and will be checked on first Move.
        rawbase=max(0,rawbase)
        hdr=logic.header(x+rawbase,44+y,60+y)
        body=b''.join(planes[k*stride:(k+1)*stride]+
                      planes[n+k*stride:n+(k+1)*stride] for k in range(16))
        self.u.mem_write(self.rl(desc),logic.oracle(self.width,hdr,body,(16+2)*2*stride,1))

    def eight(self):
        super().eight()
        self.frame_model=True
        return self

    def model_move(self,desc,x,y):
        ch=self.rw(desc+10)
        assert 2<=ch<=7 and desc in self.upper
        self.w(desc+6,x);self.w(desc+8,y)
        self.l(f.TABLE+4*ch,desc)
        self.copper(ch,f.CI+176 if y==257 else self.rl(desc))
        if y!=257:
            base=2*self.rb(f.DATA+1)+(self.rb(f.DATA+3)&1)-20
            hdr=logic.header(x+base,44+y,60+y)
            data=self.rl(desc)
            self.l(data,hdr)
            if self.width>16:self.w(data+self.width//8,hdr&65535)

    def call(self,u,address,size,user):
        if getattr(self,'frame_model',False) and self.mutation:
            a0,a1,a2=(u.reg_read(a) for a in A[:3])
            d0,d1,d2=(u.reg_read(d) for d in D[:3])
            if address==prior.EX-684 and d0==self.width//8*16*2:
                assert not self.depth and not self.disabled and d1==1
                assert not self.scratch_size
                self.scratch_size=d0;self.extra[self.SCRATCH]=d0
                self.clobber(u,self.SCRATCH);return
            if address==prior.EX-690 and a1==self.SCRATCH:
                assert not self.depth and not self.disabled and self.scratch_size
                del self.extra[a1];self.scratch_size=0
                self.clobber(u,0);return
            if address==prior.EX-690 and a1 in self.upper:
                assert not self.depth and not self.disabled
                assert self.rl(a1)==0x53324643
                assert all(self.rl(ROOT+52+228*(ch-2)+off)!=a1
                           for ch in range(2,8) for off in (172,180))
                del self.upper[a1];self.freed_caches.append(a1)
                self.clobber(u,0);return
            if address==prior.INITBM and d0==2:
                assert not self.depth and not self.disabled
                assert (d1,d2)==(self.width,16)
                self.u.mem_write(a0,pack('>HHBBH',self.width//8,16,0,2,0)+bytes(32))
                self.clobber(u,0);return
            if address==prior.ALLOCDATA:
                assert not self.depth and not self.disabled
                assert self.rw(a2)==self.width//8 and self.rw(a2+2)==16
                assert self.rb(a2+5)==2 and self.rl(a1)==0x81000000
                assert self.rl(a1+4)==self.width
                if self.frame_fault=='alloc':
                    self.clobber(u,0);return
                # Dedicated unused slots in the already mapped upper
                # receipt arena; never overlap an existing allocation.
                k=self.stage_allocs
                assert k<16
                base=0x200000+0x20000*(k//4)
                desc=base+0x400+(k%4)*0x40
                data=base+0x18000+(k%4)*0x1000
                stride=self.width//8;n=stride*16
                self.alloc_upper(desc,12,5)
                self.alloc_upper(data,(16+2)*2*stride,3)
                self.l(desc,data);self.w(desc+4,16)
                planes=b''.join(bytes(u.mem_read(self.rl(a2+8+4*i),n)) for i in range(2))
                body=b''.join(planes[j*stride:(j+1)*stride]+
                              planes[n+j*stride:n+(j+1)*stride] for j in range(16))
                self.u.mem_write(data+2*stride,body)
                self.stage_allocs+=1;self.frame_events.append(('alloc',desc))
                self.clobber(u,desc);return
            if address==f.GFX-426 and a1 in self.upper:
                assert not self.depth and not self.disabled and a0==f.VP
                ch=self.rw(a1+10)
                rec=ROOT+52+228*(ch-2)
                assert a1 in (self.rl(rec+52),self.rl(rec+72))
                self.frame_events.append(('move',ch,d0,d1))
                self.model_move(a1,d0,d1)
                if self.frame_fault=='generation' and d1==257:
                    self.l(f.GFX+472,self.rl(f.GFX+472)+1)
                self.clobber(u,0);return
            if address==f.GFX-1026:
                assert not self.depth and not self.disabled and a0==f.VP
                assert a1 in self.upper and a2 in self.upper
                ch=self.rw(a1+10)
                assert self.rl(f.TABLE+4*ch)==a1 and self.rw(a1+8)==257
                assert bytes(u.mem_read(u.reg_read(A[3]),8))==bytes(8)
                self.frame_events.append(('change',ch))
                if self.frame_fault=='change':
                    self.clobber(u,0);return
                self.w(a2+10,ch);self.model_move(a2,0,257)
                self.clobber(u,0xffffffff);return
            if address==prior.FREEDATA and a2 in self.upper:
                assert not self.depth and not self.disabled
                assert all(self.rl(f.TABLE+4*c)!=a2 for c in range(8))
                data=self.rl(a2)
                assert all(a2!=self.rl(ROOT+52+228*(c-2)+off)
                           for c in range(2,8) for off in (4,8,52,56,72,76))
                del self.upper[a2];del self.upper[data]
                self.frame_events.append(('free',a2))
                self.clobber(u,0);return
        return super().call(u,address,size,user)

    def write(self,u,access,address,size,value,user):
        if getattr(self,'frame_model',False) and self.mutation:
            if self.scratch_size and self.SCRATCH<=address and address+size<=self.SCRATCH+self.scratch_size:
                assert not self.depth and not self.disabled
                return
            if ROOT+52<=address and address+size<=ROOT+52+6*228:
                off=(address-ROOT-52)%228
                # Only a single selected upper receipt, never peer
                # or lifetime/cursor fields. Actual byte comparisons
                # below prove every unselected receipt unchanged.
                assert not self.disabled and not self.depth
                assert size==4 and off in (24,52,56,72,76,80,104,112,168,172,176,180,184,188,192,196,200,204,208,212,216,220,224)
                return
        return super().write(u,access,address,size,value,user)

    def raster(self,ch,ident,x,y,flip=0,limit=None):
        from m19_s2j_geometry import geometry,plane,SCREEN
        im=self.parsed.image(ident);rec=ROOT+52+228*(ch-2)
        g=geometry(x,y,0,0,self.width,16,flip,SCREEN if limit is None else limit)
        assert self.rl(rec+104)==ident and self.rl(rec+196)==flip
        assert (self.rl(rec+188),self.rl(rec+192))==(x&0xffffffff,y&0xffffffff)
        desc=self.rl(rec+52);assert self.rl(f.TABLE+4*ch)==desc
        assert (self.rw(desc+6),self.rw(desc+8))==g.words[:2]
        stride=self.width//8;n=stride*16
        pp=[bytes(n) if g.status==3 else plane(im.planes[i*n:(i+1)*n],
             self.width,16,flip,g.dx,g.dy,g.clip) for i in range(2)]
        want=b''.join(pp[0][j*stride:(j+1)*stride]+pp[1][j*stride:(j+1)*stride] for j in range(16))
        assert bytes(self.u.mem_read(self.rl(desc)+2*stride,len(want)))==want
        assert not self.scratch_size and self.rl(rec+24)==31 and self.rl(rec+80)==3

def qualify_upper_frames(view,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                def fresh():return UpperFrames(width,relay,image=view,info=info).eight()
                m=fresh();low=m.low_witness()
                # Alternate images, then flip and clip using the same
                # actual native S2j renderer. Unselected peers exact.
                ch=2;rec=ROOT+52
                peers=bytes(m.u.mem_read(ROOT+52+228,5*228))
                for ident,x,y,flip,command in (
                    (2,80,100,0,('aga sprite',2,80,100,2)),
                    (1,81,101,0,('aga sprite',2,81,101,1)),
                    (1,81,101,1,('aga sprite flip',2,1)),
                    (1,-3,100,1,('aga sprite',2,-3,100,1)),
                ):
                    rc=m.token(*command)
                    assert rc==1,('mixed frame',width,relay,command,rc,m.frame_events,m.calls)
                    m.raster(ch,ident,x,y,flip)
                    assert m.low_witness()==low and m.rl(ROOT)==8
                    assert bytes(m.u.mem_read(ROOT+52+228,5*228))==peers
                    n+=1
                for fault in ('alloc','change','generation','stall'):
                    m=fresh();low=m.low_witness()
                    if fault=='stall':m.stall=True
                    old=m.rl(rec+52);m.frame_fault=fault
                    rc=m.token('aga sprite',2,80,100,2)
                    assert rc!=1 and m.low_witness()==low and m.rl(ROOT)==8
                    assert m.rl(rec+52)==old
                    if fault=='alloc':
                        assert m.rl(rec+24)==31 and not m.rl(rec+80)
                    else:
                        assert rc==-211 and m.rl(logic.JOURNAL)&0x80000000
                        assert m.rl(rec+24)==15 and m.rl(rec+80)==2
                        assert m.rl(rec+72) and m.rl(rec+52)==old
                        assert not any(e[0]=='free' for e in m.frame_events)
                    n+=1
    print('M19_PUBLIC_MIXED_UPPER_FRAME_PASS',n,flush=True)



class UpperRetire(UpperFrames):
    """Real public mixed retirement, exact OS release/failure model."""
    def __init__(self,width,relay,*,image,info,db=False):
        super().__init__(width,relay,image=image,info=info,db=db)
        self.release_fault=None
        self.fail_work=False
        self.off_target=None

    def token(self,name,*args):
        clearing=name=='aga sprite bank free'
        if clearing:
            before=bytes(self.u.mem_read(SPR,len(self.sprite_bytes)))
            at=min(self.selection_writes)
            self.selecting=True
        try:return super().token(name,*args)
        finally:
            if clearing:
                self.selecting=False
                after=bytes(self.u.mem_read(SPR,len(self.sprite_bytes)))
                assert after[:at-SPR]==before[:at-SPR]
                assert after[at-SPR+12:]==before[at-SPR+12:]
                expected=bytes(12) if args[0]==29 else before[at-SPR:at-SPR+12]
                assert after[at-SPR:at-SPR+12]==expected
                self.sprite_bytes=after

    def call(self,u,address,size,user):
        if getattr(self,'frame_model',False) and self.mutation:
            if address==prior.EX-684 and u.reg_read(D[0])==16384 and self.fail_work:
                assert not self.depth and not self.disabled
                self.clobber(u,0);return
            if address==f.GFX-414 and u.reg_read(D[0])>=2:
                ch=u.reg_read(D[0]);rec=ROOT+52+228*(ch-2)
                assert self.retiring and not self.depth and not self.disabled
                assert 2<=ch<=7 and self.other&(1<<ch)
                assert self.rl(rec+84)==0x80000001 and self.rl(rec+24)==4
                self.other &= ~(1<<ch)
                self.b(f.GFX+166,self.other|(1 if self.rl(prior.PAIR)==10 else 3))
                if self.release_fault!='stale':
                    self.l(f.TABLE+4*ch,0);self.copper(ch,f.CI+176)
                if self.release_fault=='generation':
                    self.l(f.GFX+472,self.rl(f.GFX+472)+1)
                self.released_upper.append(ch)
                self.clobber(u,0);return
        return super().call(u,address,size,user)

    def write(self,u,access,address,size,value,user):
        if getattr(self,'frame_model',False) and self.mutation and self.retiring:
            if ROOT<=address and address+size<=ROOT+52+6*228:
                if ROOT+52<=address:
                    assert not self.disabled and not self.depth and size==4
                    return
                if address==ROOT and size==4 and not self.depth:
                    assert not self.disabled
                    return
        return super().write(u,access,address,size,value,user)

def qualify_upper_retire(view,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                def fresh():return UpperRetire(width,relay,image=view,info=info).eight()
                m=fresh();low=m.low_witness()
                # Upper Off (with real staged frame) then independent
                # lower Move, then bank-specific upper-only Bank Free.
                assert m.token('aga sprite',2,80,100,2)==1
                rec=ROOT+52
                old=(m.rl(rec+4),m.rl(rec+52),m.rl(rec+72))
                oldcache=(m.rl(rec+172),m.rl(rec+180))
                assert m.token('aga sprite off',2)==1
                assert m.rl(ROOT)==7 and m.rl(prior.PAIR+28)==0xf8
                assert bytes(m.u.mem_read(rec,228))==bytes(228)
                assert m.released_upper==[2] and all(x not in m.upper for x in old)
                assert all(x in m.freed_caches for x in oldcache)
                assert m.low_witness()==low
                assert m.token('aga sprite off',2)==1
                assert m.released_upper==[2]
                assert m.token('aga sprite',10,72,84,1)==1
                for ch in (3,5):m.l(ROOT+52+228*(ch-2)+100,30)
                low=m.low_witness()
                assert m.token('aga sprite bank free',30)==1
                assert m.released_upper==[2,3,5] and m.rl(ROOT)==5
                assert m.rl(prior.PAIR+28)==0xd0 and m.low_witness()==low
                assert m.token('aga sprite bank free',29)==1
                assert m.rl(ROOT)==0 and m.rl(prior.PAIR)==10
                assert m.released_upper==[2,3,5,4,6,7] and not m.upper
                assert len(m.live)==6  # pair kept pinned until actual Close
                m.check_source()
                n+=5
                for fault in ('stale','generation','stall'):
                    m=fresh();low=m.low_witness()
                    before=dict(m.upper)
                    m.release_fault=fault
                    if fault=='stall':m.stall=True
                    rc=m.token('aga sprite off',2)
                    assert rc==-211,(width,relay,fault,rc,m.released_upper)
                    assert m.rl(logic.JOURNAL)&0x80000000
                    assert m.released_upper==[2] and m.upper==before
                    assert not m.freed_caches and m.low_witness()==low
                    assert m.token('aga sprite off',3)!=1
                    assert m.released_upper==[2]
                    n+=1
                m=fresh();low=m.low_witness();before=m.upper_snapshot()
                # A DB publication is pending; no OS release permitted.
                m.l(f.GFX+476,1)
                assert m.token('aga sprite off',2)!=1
                assert not m.released_upper and m.upper_snapshot()==before
                assert m.low_witness()==low
                n+=1
                m=fresh()
                # Selected LOF may not independently produce upper
                # pointers. A valid low witness alone is insufficient.
                cpr=m.rl(f.VIEW+4);lof=m.rl(f.GFX+50)
                count=m.rw(cpr+8)
                assert m.rl(lof+4*(count-1))==0xfffffffe
                m.l(lof+4*(count-1),0x01280020)
                m.l(lof+4*count,0xfffffffe);m.w(cpr+8,count+1)
                before=m.upper_snapshot();low=m.low_witness()
                assert m.token('aga sprite off',2)!=1
                assert m.upper_snapshot()==before and m.low_witness()==low
                assert not m.released_upper and not m.freed_caches
                n+=1
                m=fresh();low=m.low_witness()
                # A clean lower allocation refusal after upper
                # retirement is a partial bank operation, not success.
                # Pair4 still owns all seven allocations (including
                # the UCL); six is the retained Pair10 allocation set.
                live=dict(m.live)
                frees=list(m.free_events)
                retained=set(m.freed)
                lower={p:bytes(m.u.mem_read(p,n))
                       for p,n in m.extra.items() if p in m.new_caches}
                assert len(live)==7 and f.UCL in live
                assert m.rl(prior.PAIR)==4 and len(lower)==2
                m.fail_work=True
                rc=m.token('aga sprite bank free',29)
                assert rc==-211 and m.rl(logic.JOURNAL)==(0x80000000|width)
                assert m.rl(ROOT)==2 and not m.upper
                assert m.released_upper==list(range(2,8))
                assert m.rl(prior.PAIR)==4 and m.rl(prior.PAIR+28)==0
                assert m.rb(f.GFX+166)==3
                assert m.rl(f.VP+20)==f.UCL
                assert m.low_witness()==low
                assert m.live==live and m.free_events==frees and m.freed==retained
                assert all(p in m.extra and m.extra[p]==len(raw) and
                           bytes(m.u.mem_read(p,len(raw)))==raw
                           and p not in m.freed_caches for p,raw in lower.items())
                n+=1
    print('M19_PUBLIC_MIXED_UPPER_RETIRE_PASS',n,flush=True)



class UpperAcquire(UpperRetire):
    """Actual upper acquisition from canonical AGSP, then mixed reuse.
    The initial empty OS/record fixture contains no pre-made receipts.
    The only modeled effects are the existing Exec/graphics vectors.
    """
    def __init__(self,width,relay,*,image,info,empty=False,db=False):
        super().__init__(width,relay,image=image,info=info,db=db)
        self.acquire_fault=None
        self.acquiring=None
        self.gets=[]
        self.blank_allocs=0
        if empty:
            self.upper.clear()
            self.u.mem_write(ROOT+52,bytes(6*228))
            self.l(ROOT,0)
            self.other=0
            self.b(f.GFX+166,1)
            for ch in range(2,8):
                self.l(f.TABLE+4*ch,0);self.copper(ch,f.CI+176)
            # Before the first overlay MakeScreen/RethinkDisplay the
            # classic preget needs a genuine mapped progressive LOF.
            # Same four words as the qualified v12 public fixture,
            # without a lower producer or active SHF.
            self.u.mem_write(f.LOF,pack('>4I',0x0104000c,0x010c0011,
                0x01fc0000|self.mode,0xfffffffe))
            self.l(f.CPR+4,f.LOF);self.w(f.CPR+8,4)
            self.l(f.VIEW+4,f.CPR);self.l(f.GFX+50,f.LOF)
            self.l(f.VIEW+8,0);self.l(f.GFX+54,0)
            self.frame_model=True

    def new(self,ident,ch,x=80,y=100,image=1):
        self.acquiring=ch
        try:return self.token('aga sprite',ident,x,y,image,ch//2)
        finally:self.acquiring=None

    def call(self,u,address,size,user):
        if getattr(self,'frame_model',False) and self.mutation:
            a0,a1,a2=(u.reg_read(a) for a in A[:3])
            d0,d1,d2=(u.reg_read(d) for d in D[:3])
            if address==prior.EX-684 and d0==84+self.width//8*16*2:
                assert not self.depth and not self.disabled and d1==1
                ptr=logic.CACHE+0x1000*len(self.new_caches)
                assert ptr+d0+8<self.NODE and ptr not in self.extra and ptr not in self.new_caches and ptr not in self.freed_caches
                self.new_caches.append(ptr);self.extra[ptr]=d0
                self.u.mem_write(ptr-8,logic.GUARD+bytes([0xcd])*d0+logic.GUARD)
                self.clobber(u,ptr);return
            if self.acquiring is not None:
                ch=self.acquiring;rec=ROOT+52+228*(ch-2)
                if address==prior.INITBM and d0==2 and d2==1:
                    assert not self.depth and not self.disabled and d1==self.width
                    self.u.mem_write(a0,pack('>HHBBH',self.width//8,1,0,2,0)+bytes(32))
                    self.clobber(u,0);return
                if address==prior.ALLOCDATA and self.rw(a2+2)==1:
                    assert not self.depth and not self.disabled
                    assert self.rw(a2)==self.width//8 and self.rb(a2+5)==2
                    assert self.rl(a1)==0x81000000 and self.rl(a1+4)==self.width
                    if self.acquire_fault=='blank_oom':
                        self.clobber(u,0);return
                    k=self.blank_allocs;assert k<16
                    base=0x200000+0x20000*(k//4)
                    desc=base+0x800+(k%4)*0x40
                    data=base+0x1c000+(k%4)*0x1000
                    self.alloc_upper(desc,12,5);self.alloc_upper(data,3*self.width//4,3)
                    self.l(desc,data);self.w(desc+4,1)
                    self.blank_allocs+=1;self.frame_events.append(('blank',desc))
                    self.clobber(u,desc);return
                if address==f.GFX-930 and a2 in self.upper:
                    assert not self.depth and not self.disabled
                    assert u.reg_read(A[6])==f.GFX and a2==self.rl(rec+4)
                    assert self.rl(rec+24)==4 and self.rl(rec+96)
                    assert self.rl(a1)==0x82000020 and self.rl(a1+4)==ch
                    assert self.rl(a1+8)==0
                    assert self.rw(f.GFX+444)==self.width//16
                    assert not self.rb(f.GFX+166)&(1<<ch)
                    self.gets.append(ch)
                    if self.acquire_fault=='get_refuse':
                        self.clobber(u,0xffffffff);return
                    self.other|=1<<ch
                    self.b(f.GFX+166,self.rb(f.GFX+166)|(1<<ch))
                    self.w(a2+10,ch)
                    if self.acquire_fault=='generation':
                        self.l(f.GFX+472,self.rl(f.GFX+472)+1)
                    self.clobber(u,ch);return
                if address==f.GFX-426 and a1 in self.upper:
                    assert not self.depth and not self.disabled and a0==f.VP
                    assert a1 in (self.rl(rec+4),self.rl(rec+52))
                    assert self.rw(a1+10)==ch
                    self.frame_events.append(('move',ch,d0,d1))
                    # The initial acquisition has not calibrated the low
                    # neutral sprite yet. Keep the same body and shape.
                    if d1==257:
                        self.w(a1+6,d0);self.w(a1+8,d1)
                        self.l(f.TABLE+4*ch,a1);self.copper(ch,f.CI+176)
                    else:
                        self.w(a1+6,d0);self.w(a1+8,d1)
                        self.l(f.TABLE+4*ch,a1);self.copper(ch,self.rl(a1))
                        hdr=logic.header(d0,44+d1,60+d1)
                        self.l(self.rl(a1),hdr)
                        if self.width>16:self.w(self.rl(a1)+self.width//8,hdr&65535)
                    self.clobber(u,0);return
        return super().call(u,address,size,user)

    def write(self,u,access,address,size,value,user):
        if getattr(self,'acquiring',None) is not None and self.mutation:
            rec=ROOT+52+228*(self.acquiring-2)
            if rec<=address and address+size<=rec+228:
                assert not self.depth and not self.disabled and size==4
                return
            if (address,size)==(ROOT,4):
                assert not self.depth and not self.disabled
                return
            if size==4 and address in (ROOT+4,ROOT+8,ROOT+12,ROOT+48,self.cell):
                assert not self.depth and not self.disabled
                assert value==self.rl(address)
                return
        return super().write(u,access,address,size,value,user)

    def first_frame(self,ch,ident,x,y,im=1):
        rec=ROOT+52+228*(ch-2)
        assert self.rl(rec+96)==ident and self.rl(rec+24)==31 and not self.rl(rec+80)
        assert self.rl(rec+104)==im and (self.rl(rec+188),self.rl(rec+192))==(x,y)
        assert self.rl(rec+100)==29 and self.rl(rec+12)==self.width
        cache=self.check_cache(rec,im)
        desc=self.rl(rec+52);assert self.rl(f.TABLE+4*ch)==desc
        assert (self.rw(desc+6),self.rw(desc+8),self.rw(desc+10))==(x,y,ch)
        p=self.rl(desc);stride=self.width//8;n=stride*16
        planes=self.parsed.image(im).planes
        body=b''.join(planes[j*stride:(j+1)*stride]+
                      planes[n+j*stride:n+(j+1)*stride] for j in range(16))
        assert bytes(self.u.mem_read(p+2*stride,len(body)))==body
        return cache

def qualify_upper_acquire(view,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                # No seeded upper receipts: actual public bank, cache,
                # AllocSpriteDataA, Get, Move and Change for all eight.
                m=UpperAcquire(width,relay,image=view,info=info,empty=True)
                m.select_bank()
                for ch in range(2,8):
                    rc=m.new(ch,ch,40+ch,80,1)
                    assert rc==1,('initial upper',width,relay,ch,rc,m.frame_events,m.calls)
                    m.first_frame(ch,ch,40+ch,80)
                    assert m.rl(ROOT)==ch-1 and m.rl(logic.JOURNAL)==0
                    n+=1
                assert m.gets==list(range(2,8))
                m.frame_model=False  # neutral low allocation OS model
                assert m.token('aga sprite',10,70,80,1)==1
                assert m.token('aga sprite',11,90,100,1)==1
                m.frame_model=True
                assert m.rl(ROOT)==8 and m.rl(prior.PAIR)==4
                low=m.low_witness()
                assert m.token('aga sprite off',2)==1
                assert m.token('aga sprite off',3)==1
                peers=bytes(m.u.mem_read(ROOT+52+2*228,4*228))
                for ch in (2,3):
                    rc=m.new(ch+10,ch,82+ch,108,2)
                    assert rc==1,('mixed reacquire',width,relay,ch,rc,m.frame_events,m.calls)
                    m.first_frame(ch,ch+10,82+ch,108,2)
                    assert m.low_witness()==low
                    assert bytes(m.u.mem_read(ROOT+52+2*228,4*228))==peers
                    n+=1
                assert m.rl(ROOT)==8 and m.rl(prior.PAIR+28)==0xfc
                assert m.gets==list(range(2,8))+[2,3]
                m.check_source()
                assert m.token('aga sprite',12,93,110,1)==1
                m.raster(2,1,93,110)
                assert m.low_witness()==low
                n+=1
                def fresh():
                    x=UpperAcquire(width,relay,image=view,info=info).eight()
                    assert x.token('aga sprite off',2)==1
                    return x
                for fault in ('blank_oom','get_refuse','generation'):
                    m=fresh();low=m.low_witness();old=dict(m.upper);root=m.rl(ROOT)
                    m.acquire_fault=fault
                    rc=m.new(12,2)
                    assert rc!=1,('mixed acquire failure',width,relay,fault,rc)
                    assert m.low_witness()==low
                    assert all(p in m.upper and m.upper[p]==v for p,v in old.items())
                    rec=ROOT+52
                    if fault=='blank_oom':
                        assert m.rl(ROOT)==root and m.upper==old and not m.gets
                        assert bytes(m.u.mem_read(rec,228))==bytes(228)
                        assert m.rl(logic.JOURNAL)==width
                    else:
                        assert rc==-211 and m.rl(logic.JOURNAL)==(0x80000000|width)
                        assert m.gets==[2] and m.rl(ROOT)==root+1
                        assert m.rl(rec+4) in m.upper and m.rl(rec+52) in m.upper
                        assert m.rl(rec+172) in m.extra
                    n+=1
    print('M19_PUBLIC_MIXED_UPPER_ACQUIRE_PASS',n,flush=True)



class RetainedRearm(public.Low):
    """Reuse the actual owner/lease/backend; only OS vectors modeled."""
    def __init__(self,width,relay,**kw):
        super().__init__(width,relay,**kw)
        self.rearming=False
        self.rearm_oom=False
        self.rearm_allocs=0

    def call(self,u,address,size,user):
        if self.rearming and address==prior.ALLOC:
            assert not self.depth and not self.disabled
            assert self.rl(prior.PAIR)==10
            assert self.rl(logic.JOURNAL)==0x80000000|self.width
            assert u.reg_read(D[0])==12 and u.reg_read(D[1])==0x10001
            assert f.UCL not in self.live and len(self.live)==6
            self.rearm_allocs+=1
            if self.rearm_oom:
                self.clobber(u,0);return
            self.live[f.UCL]=(12,5)
            self.u.mem_write(f.UCL,bytes(12))
            self.u.mem_write(f.CL,bytes(40))
            self.u.mem_write(f.INS,bytes(72))
            self.instructions=[];self.pending=None
            self.freed.discard('cop');self.freed.discard('ucl')
            self.release_count=0
            self.clobber(u,f.UCL);return
        return super().call(u,address,size,user)

    def write(self,u,access,address,size,value,user):
        if self.rearming and logic.CTL<=address<logic.CTL+32:
            assert size==4 and not self.disabled
            return
        if self.framing and any(p<=address and address+size<=p+self.alloc
                                for bank in prior.BANKS for p in bank):
            assert not self.rearming, 'rearm wrote a retained DMA stream'
            back=1-self.rl(logic.CTL+24)
            assert any(self.rl(logic.CTL+8+back*8+j*4)<=address and
                       address+size<=self.rl(logic.CTL+8+back*8+j*4)+self.alloc
                       for j in (0,1))
            assert self.rl(logic.CTL)==1 and self.rl(logic.READY)==2
            assert self.depth>=1 and not self.disabled
            self.pack_writes.append((address,size))
            return
        return super().write(u,access,address,size,value,user)

    def rearm(self):
        self.rearming=True
        try:return self.low(8,0)
        finally:self.rearming=False


def qualify_rearm(view,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                for odd in (False,True):
                    def fresh():
                        m=RetainedRearm(width,relay,image=view,info=info,
                                        layout=((2,2),(4,2),(6,2)))
                        p=m.cache(0,2);q=m.cache(1,2)
                        assert m.low(0,10,cache=p,x=70,y=80,channel=1)==1
                        assert m.low(0,11,cache=q,x=90,y=100,channel=0)==1
                        if odd:assert m.low(0,10,cache=p,x=71,y=81,channel=1)==1
                        assert m.low(1,10)==1 and m.low(1,11)==1
                        assert m.rl(prior.PAIR)==10 and len(m.live)==6
                        assert m.rl(logic.CTL+24)==int(odd)
                        return m
                    m=fresh()
                    saved=m.snapshot();bodies=m.bodies()
                    upper=m.upper_snapshot();live=dict(m.live)
                    m.rearm_oom=True
                    assert m.rearm()==0 and m.rearm_allocs==1
                    assert m.snapshot()==saved and m.live==live and m.bodies()==bodies
                    m.rearm_oom=False
                    assert m.rearm()==1,('rearm',width,relay,odd,m.calls,m.rl(prior.PAIR),m.rl(logic.JOURNAL))
                    assert m.rl(prior.PAIR)==4 and m.rl(logic.READY)==1
                    assert m.rl(logic.CTL)==1 and m.rl(logic.CTL+24)==m.rl(logic.CTL+28)==0
                    assert m.bodies()==bodies and m.upper_snapshot()==upper
                    assert all(m.live[p]==v for p,v in live.items())
                    assert len(m.live)==7 and m.rl(f.VP+20)==f.UCL
                    assert m.rearm_allocs==2
                    p=m.cache(2,2)
                    assert m.low(0,12,cache=p,x=88,y=105,channel=0)==1
                    assert m.rl(R0+96)==12
                    assert m.rl(prior.PAIR)==4 and m.upper_snapshot()==upper
                    assert m.low(1,12)==1 and m.rl(prior.PAIR)==10
                    assert len(m.live)==6
                    n+=3
                    for fault in ('stall','db','producer','front'):
                        m=fresh()
                        if fault=='stall':m.stall=True
                        elif fault=='db':m.l(f.GFX+476,1)
                        elif fault=='producer':m.l(f.LOF,0x01200000)
                        else:m.l(m.rl(prior.PAIR+36),1)
                        saved=m.snapshot();bodies=m.bodies();live=dict(m.live)
                        assert m.rearm()==0,(fault,width,relay,odd)
                        assert not m.rearm_allocs and m.snapshot()==saved
                        assert m.live==live and m.bodies()==bodies
                        n+=1
    print('M19_PRIVATE_REARM_PASS',n,flush=True)



class PublicRearm(PublicBank,RetainedRearm):
    """Actual AMOS Show, bank/cache, retained rearm and publish path."""
    def __init__(self,width,relay,**kw):
        super().__init__(width,relay,**kw)
        self.raster_refusal=False

    def token(self,name,*args):
        self.rearming=name=='aga sprite' and self.rl(prior.PAIR)==10
        clearing=name=='aga sprite bank free'
        if clearing:
            before=bytes(self.u.mem_read(SPR,len(self.sprite_bytes)))
            at=min(self.selection_writes)
            self.selecting=True
        try:return super().token(name,*args)
        finally:
            self.rearming=False
            if clearing:
                self.selecting=False
                after=bytes(self.u.mem_read(SPR,len(self.sprite_bytes)))
                assert after[:at-SPR]==before[:at-SPR]
                assert after[at-SPR+12:]==before[at-SPR+12:]
                expected=bytes(12) if args[0]==29 else before[at-SPR:at-SPR+12]
                assert after[at-SPR:at-SPR+12]==expected
                self.sprite_bytes=after

    def call(self,u,address,size,user):
        if getattr(self,'rearming',False):
            if self.raster_refusal and address==f.GFX-384:
                self.beams=[7]   # qualified clean pre-write beam refusal
            if address==f.INT-378 and self.rl(prior.PAIR)==7:
                # The actual op10 cancel has detached its own UCL;
                # use the existing independent OS retirement model.
                self.retiring=True
        return super().call(u,address,size,user)

    def write(self,u,access,address,size,value,user):
        if (getattr(self,'rearming',False) and self.rl(prior.PAIR)==4 and
                self.rl(logic.JOURNAL)==self.width):
            # Private rearm is complete; subsequent writes must obey
            # the ordinary frame lease and the actual renamed bank map.
            self.rearming=False
            try:return super().write(u,access,address,size,value,user)
            finally:self.rearming=True
        return super().write(u,access,address,size,value,user)

    def front_bodies(self):
        front=self.rl(logic.CTL+24)
        return tuple(bytes(self.u.mem_read(self.rl(logic.CTL+8+front*8+4*j),self.alloc))
                     for j in (0,1))


def qualify_public_rearm(view,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                for odd in (False,True):
                    def fresh():
                        m=PublicRearm(width,relay,image=view,info=info)
                        m.select_bank()
                        assert m.token('aga sprite',10,70,80,1)==1
                        assert m.token('aga sprite',11,90,100,1)==1
                        if odd:assert m.token('aga sprite',10,71,81,1)==1
                        assert m.token('aga sprite off',10)==1
                        assert m.token('aga sprite off',11)==1
                        assert m.rl(prior.PAIR)==10 and m.rl(ROOT)==6
                        assert m.rl(logic.CTL+24)==int(odd)
                        assert len(m.live)==6
                        return m
                    m=fresh()
                    saved=m.snapshot();bodies=m.bodies()
                    upper=m.upper_snapshot();live=dict(m.live);oldc=len(m.new_caches)
                    assert m.getter(query.source.NAMES[0],2)==m.rl(ROOT+52+188)
                    assert m.getter(query.source.NAMES[0],10)==-32769
                    assert m.snapshot()==saved
                    assert m.token('aga sprite',12,88,105,99)!=1
                    m.fail_cache=True
                    assert m.token('aga sprite',12,88,105,1)!=1
                    m.fail_cache=False
                    assert not m.rearm_allocs and len(m.new_caches)==oldc
                    assert m.snapshot()==saved and m.bodies()==bodies and m.live==live
                    m.rearm_oom=True
                    assert m.token('aga sprite',12,88,105,1)!=1
                    assert m.rearm_allocs==1 and m.snapshot()==saved
                    assert m.bodies()==bodies and m.live==live
                    assert m.new_caches[-1] in m.freed_caches and m.new_caches[-1] not in m.extra
                    m.rearm_oom=False
                    rc=m.token('aga sprite',12,88,105,2)
                    assert rc==1,('public rearm',width,relay,odd,rc,m.calls,m.rl(prior.PAIR),m.rl(logic.JOURNAL))
                    p=m.check_cache(R1,2)
                    assert m.rl(R1+96)==12 and m.rl(ROOT)==7
                    assert m.rl(prior.PAIR)==4 and m.rl(logic.READY)==2
                    assert m.front_bodies()==m.want(((0,)*8,logic.item(12,p,88,105)))
                    assert all(m.live[a]==v for a,v in live.items())
                    assert len(m.live)==7 and m.rearm_allocs==2 and m.upper_snapshot()==upper
                    rc=m.token('aga sprite',13,99,106,1)
                    assert rc==1,('public rearm second',width,relay,odd,rc,m.calls)
                    q=m.check_cache(R0,1)
                    assert m.rl(R0+96)==13 and m.rl(ROOT)==8
                    assert m.front_bodies()==m.want((logic.item(13,q,99,106),logic.item(12,p,88,105)))
                    assert m.token('aga sprite off',12)==1
                    assert m.token('aga sprite off',13)==1
                    assert m.rl(prior.PAIR)==10 and m.rl(ROOT)==6
                    assert m.live==live and m.upper_snapshot()==upper
                    assert p in m.freed_caches and q in m.freed_caches
                    m.check_source();n+=8
                    # Clean post-rearm raster refusal must not strand
                    # a hidden reserved pair or transfer the new cache.
                    m=fresh();upper=m.upper_snapshot();live=dict(m.live)
                    m.raster_refusal=True
                    rc=m.token('aga sprite',12,88,105,1)
                    assert rc!=1 and rc!=-211,('rearm clean refusal',width,relay,odd,rc,m.calls)
                    assert m.rl(prior.PAIR)==10 and m.rl(logic.JOURNAL)==width
                    assert m.rl(ROOT)==6 and m.live==live and m.upper_snapshot()==upper
                    assert m.new_caches[-1] in m.freed_caches
                    m.raster_refusal=False
                    assert m.token('aga sprite',12,88,105,1)==1
                    assert m.token('aga sprite off',12)==1 and m.rl(prior.PAIR)==10
                    assert m.live==live and m.upper_snapshot()==upper
                    m.check_source();n+=3
                    # Get failed after starting a new epoch: sticky
                    # receipt retained, but Show never received cache.
                    m=fresh();upper=m.upper_snapshot();m.fail='getfail'
                    rc=m.token('aga sprite',12,88,105,1)
                    assert rc==-211,('public rearm Get',width,relay,odd,rc,m.calls)
                    assert m.rl(logic.JOURNAL)==0x80000000|width and m.rl(ROOT)==6
                    assert len(m.live)==7 and m.upper_snapshot()==upper
                    assert m.new_caches[-1] in m.freed_caches and m.new_caches[-1] not in m.extra
                    m.check_source();n+=1
    print('M19_PUBLIC_REARM_PASS',n,flush=True)



class PublicAttached(PublicRearm):
    """Four-plane AGSP with all fifteen opaque colors and actual low slots."""
    def __init__(self,width,relay,**kw):
        super().__init__(width,relay,**kw)
        self.palette=b''.join(bytes([v])*3 for v in range(0x31,0x40))
        # The six pinned upper simple receipts share the exact RGB
        # palette of their respective hardware pair with the attached
        # low sprite. Preserve their independent bank/generation.
        for ch in range(2,8):
            rec=ROOT+52+228*(ch-2)
            offset=6*(ch&~1)
            rgb=self.palette[offset:offset+9]
            self.u.mem_write(rec+123,rgb)
            cache=self.rl(rec+172)
            self.u.mem_write(cache+39,rgb)
        cmap=bytes(3)+self.palette
        payload=self.payload
        for ident in (3,4):
            pixels=bytes((x+(ident-3)*y)%16
                         for y in range(16) for x in range(width))
            payload=put_capture(payload,ident,pixels,width,16,
                                0,0,width,16,cmap,0,mode='s2')
        self.payload=payload
        self.parsed=parse_payload(payload)
        assert all(self.parsed.image(i).depth==4 and
                   self.parsed.image(i).opaque_count==15 for i in (3,4))
        self.node_bytes=pack('>IIIHH',0,len(payload)+16,29,1,0)+b'AGASPRT '+payload
        self.extra[self.NODE]=len(self.node_bytes)
        self.u.mem_write(self.NODE,self.node_bytes)

def qualify_public_attached(view,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                m=PublicAttached(width,relay,image=view,info=info)
                m.select_bank()
                upper=m.upper_snapshot()
                assert m.token('aga sprite',10,70,80,3)==1,('attached Show',width,relay,m.calls)
                p=m.check_cache(R0,3)
                assert m.rl(R0+96)==10 and m.rl(R0+16)==4
                assert not m.rl(R1+96) and m.rl(ROOT)==7
                assert m.front_bodies()==m.want((logic.item(10,p,70,80),logic.item()))
                assert m.upper_snapshot()==upper
                saved=m.snapshot();bodies=m.bodies()
                assert m.token('aga sprite',11,90,100,1)!=1
                assert m.snapshot()==saved and m.bodies()==bodies and len(m.new_caches)==1
                assert m.token('aga sprite',10,71,81,4)==1
                q=m.check_cache(R0,4)
                assert m.front_bodies()==m.want((logic.item(10,q,71,81),logic.item()))
                assert m.freed_caches==[p]
                assert m.token('aga sprite flip',10,1)==1
                assert m.front_bodies()==m.want((logic.item(10,q,71,81,1),logic.item()))
                assert m.token('aga sprite off',10)==1
                assert m.rl(prior.PAIR)==10 and m.rl(ROOT)==6
                assert len(m.live)==6 and m.freed_caches==[p,q]
                assert m.upper_snapshot()==upper
                live=dict(m.live)
                assert m.token('aga sprite',12,88,105,3)==1,('attached rearm',width,relay,m.calls)
                t=m.check_cache(R0,3)
                assert m.rl(R0+16)==4 and m.rl(R0+96)==12 and not m.rl(R1+96)
                assert m.front_bodies()==m.want((logic.item(12,t,88,105),logic.item()))
                assert m.rearm_allocs==1 and len(m.live)==7
                assert all(m.live[a]==v for a,v in live.items())
                assert m.token('aga sprite bank free',29)==1
                assert m.rl(prior.PAIR)==10 and m.rl(ROOT)==6
                assert m.live==live and m.freed_caches==[p,q,t]
                assert m.upper_snapshot()==upper
                # Bank Free clears selection; source bank itself remains.
                m.check_source()
                assert not any(m.rl(at) for at in sorted(set(m.selection_writes)))
                n+=8
    print('M19_PUBLIC_LOW_ATTACHED_PASS',n,flush=True)



def qualify_retired_upper(view,info):
    """Actual upper operations with six pinned low allocations, no UCL."""
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                def fresh():
                    m=UpperAcquire(width,relay,image=view,info=info).eight()
                    assert m.token('aga sprite off',10)==1
                    assert m.token('aga sprite off',11)==1
                    assert m.rl(prior.PAIR)==10 and m.rl(ROOT)==6
                    assert len(m.live)==6 and m.rb(f.GFX+166)==0xfd
                    return m
                def retained(m):
                    return (m.records(),m.bodies(),dict(m.live),
                            bytes(m.u.mem_read(prior.PAIR,28)),
                            bytes(m.u.mem_read(prior.PAIR+32,logic.JOURNAL-prior.PAIR-32)),
                            bytes(m.u.mem_read(f.LOF,4*m.rw(f.CPR+8))),
                            m.rl(f.VP+20))
                m=fresh();saved=retained(m)
                peers=bytes(m.u.mem_read(ROOT+52+228,5*228))
                assert m.token('aga sprite',2,80,100,2)==1
                m.raster(2,2,80,100)
                assert m.token('aga sprite flip',2,1)==1
                m.raster(2,2,80,100,1)
                assert m.token('aga sprite',2,-3,100,2)==1
                m.raster(2,2,-3,100,1)
                assert m.token('aga sprite',2,-2,101,2)==1
                m.raster(2,2,-2,101,1)
                assert retained(m)==saved
                assert bytes(m.u.mem_read(ROOT+52+228,5*228))==peers
                assert m.token('aga sprite off',2)==1
                assert m.rl(ROOT)==5 and m.rl(prior.PAIR+28)==0xf8
                assert m.rb(f.GFX+166)==0xf9 and retained(m)==saved
                assert m.new(12,2,82,108,2)==1
                m.first_frame(2,12,82,108,2)
                assert m.rl(ROOT)==6 and m.rl(prior.PAIR+28)==0xfc
                assert m.rb(f.GFX+166)==0xfd and retained(m)==saved
                assert m.token('aga sprite bank free',30)==1
                assert m.rl(ROOT)==6 and retained(m)==saved
                assert m.token('aga sprite bank free',29)==1
                assert m.rl(ROOT)==0 and not m.upper and m.rl(prior.PAIR+28)==0
                assert m.rb(f.GFX+166)==1 and retained(m)==saved
                assert m.rl(logic.JOURNAL)==width
                m.check_source();n+=8
                for fault in ('generation','stall','stale','db'):
                    m=fresh();saved=retained(m)
                    if fault=='generation':m.frame_fault='generation'
                    elif fault=='stall':m.stall=True
                    elif fault=='stale':m.release_fault='stale'
                    else:m.l(f.GFX+476,1)
                    command=('aga sprite off',2) if fault=='stale' else ('aga sprite',2,80,100,2)
                    rc=m.token(*command)
                    assert rc!=1,(width,relay,fault,rc,m.calls)
                    assert retained(m)==saved and m.rl(ROOT)==6
                    if fault!='db':assert rc==-211 and m.rl(logic.JOURNAL)==0x80000000|width
                    else:assert m.rl(logic.JOURNAL)==width
                    n+=1
    print('M19_PUBLIC_RETIRED_UPPER_PASS',n,flush=True)



class UpperAttached(UpperAcquire):
    """Native AGSP 4-plane upper path; model only documented OS effects."""
    def __init__(self,width,relay,**kw):
        super().__init__(width,relay,**kw)
        self.palette=b''.join(bytes([v])*3 for v in range(0x31,0x40))
        for ch in range(2,8):
            rec=ROOT+52+228*(ch-2)
            offset=6*(ch&~1)
            rgb=self.palette[offset:offset+9]
            self.l(rec+100,30)
            self.u.mem_write(rec+123,rgb)
            self.u.mem_write(self.rl(rec+172)+39,rgb)
        payload=self.payload
        for ident in (3,4):
            pixels=bytes((x+(ident-3)*y)%16
                         for y in range(16) for x in range(width))
            payload=put_capture(payload,ident,pixels,width,16,
                                0,0,width,16,bytes(3)+self.palette,0,mode='s2')
        self.payload=payload;self.parsed=parse_payload(payload)
        assert all(self.parsed.image(i).depth==4 and self.parsed.image(i).opaque_count==15
                   for i in (3,4))
        self.node_bytes=pack('>IIIHH',0,len(payload)+16,29,1,0)+b'AGASPRT '+payload
        self.extra[self.NODE]=len(self.node_bytes)
        self.u.mem_write(self.NODE,self.node_bytes)
        self.attached_fault=None

    def model_move(self,desc,x,y):
        ch=self.rw(desc+10)
        assert 2<=ch<=7 and desc in self.upper
        p=self.rl(desc);attach=bool(self.rb(p+3)&0x80)
        self.w(desc+6,x);self.w(desc+8,y)
        self.l(f.TABLE+4*ch,desc)
        self.copper(ch,f.CI+176 if y==257 else p)
        if y!=257:
            base=2*self.rb(f.DATA+1)+(self.rb(f.DATA+3)&1)-20
            hdr=logic.header(x+base,44+y,44+y+self.rw(desc+4))
            if attach:hdr|=0x80
            self.l(p,hdr)
            if self.width>16:self.w(p+self.width//8,hdr&65535)
        # V40 MoveSprite even follows the attached odd sprite from
        # the actual table and odd ATTACH flag, not a fixture ID.
        if not ch&1:
            odd=self.rl(f.TABLE+4*(ch+1))
            if odd in self.upper and self.rb(self.rl(odd)+3)&0x80:
                self.model_move(odd,x,y)

    def call(self,u,address,size,user):
        if getattr(self,'frame_model',False) and self.mutation:
            a0,a1,a2=(u.reg_read(a) for a in A[:3])
            d0,d1,d2=(u.reg_read(d) for d in D[:3])
            stride=self.width//8;n=stride*16
            if address==prior.EX-684 and d0==4*n:
                assert not self.depth and not self.disabled and d1==1 and not self.scratch_size
                self.scratch_size=d0;self.extra[self.SCRATCH]=d0
                self.clobber(u,self.SCRATCH);return
            if address==prior.INITBM and d0==4:
                assert not self.depth and not self.disabled
                assert d1==self.width and d2 in (1,16)
                self.u.mem_write(a0,pack('>HHBBH',stride,d2,0,4,0)+bytes(32))
                self.clobber(u,0);return
            if address==prior.ALLOCDATA and self.rb(a2+5)==4:
                assert not self.depth and not self.disabled
                ht=self.rw(a2+2)
                assert self.rw(a2)==stride and ht in (1,16)
                assert self.rl(a1)==0x81000000 and self.rl(a1+4)==self.width
                odd=self.rl(a1+8)==0x81000008
                assert (self.rl(a1+12)==1 and self.rl(a1+16)==0) if odd else self.rl(a1+8)==0
                if self.attached_fault=='odd_blank' and ht==1 and odd:
                    self.clobber(u,0);return
                k=self.blank_allocs if ht==1 else self.stage_allocs
                assert k<16
                base=0x200000+0x20000*(k//4)
                desc=base+(0x800 if ht==1 else 0x400)+(k%4)*0x40
                data=base+(0x1c000 if ht==1 else 0x18000)+(k%4)*0x1000
                self.alloc_upper(desc,12,5);self.alloc_upper(data,(ht+2)*2*stride,3)
                self.l(desc,data);self.w(desc+4,ht)
                if odd:
                    self.b(data+3,0x80);self.b(data+stride+1,0x80)
                p=[bytes(u.mem_read(self.rl(a2+8+4*i),stride*ht))
                   for i in ((2,3) if odd else (0,1))]
                body=b''.join(p[0][j*stride:(j+1)*stride]+p[1][j*stride:(j+1)*stride]
                              for j in range(ht))
                if ht==1:assert not any(body)
                self.u.mem_write(data+2*stride,body)
                if ht==1:self.blank_allocs+=1
                else:self.stage_allocs+=1
                self.frame_events.append(('blank' if ht==1 else 'alloc',desc))
                self.clobber(u,desc);return
            if self.acquiring is not None and address==f.GFX-930 and a2 in self.upper:
                base=self.acquiring;rec=ROOT+52+228*(base-2)
                if self.rl(rec+16)==4:
                    assert not self.depth and not self.disabled
                    ch=self.rl(a1+4)
                    assert ch in (base,base+1) and self.rl(a1)==0x82000020
                    assert self.rl(a1+8)==0 and a2==self.rl(rec+4+4*(ch-base))
                    assert self.rl(rec+24)==(4 if ch==base else 5)
                    assert self.rl(rec+96) and not self.rb(f.GFX+166)&(1<<ch)
                    self.gets.append(ch)
                    if self.attached_fault=='odd_get' and ch==base+1:
                        self.clobber(u,0xffffffff);return
                    self.other|=1<<ch
                    self.b(f.GFX+166,self.rb(f.GFX+166)|(1<<ch))
                    self.w(a2+10,ch)
                    self.clobber(u,ch);return
            if address==f.GFX-426 and a1 in self.upper:
                ch=self.rw(a1+10)
                rec=ROOT+52+228*((ch&~1)-2)
                if self.rl(rec+16)==4:
                    assert not self.depth and not self.disabled and a0==f.VP
                    assert a1 in tuple(self.rl(rec+off) for off in (4,8,52,56,72,76))
                    self.frame_events.append(('move',ch,d0,d1))
                    self.model_move(a1,d0,d1);self.clobber(u,0);return
            if address==f.GFX-414 and d0>=2:
                ch=d0;rec=ROOT+52+228*((ch&~1)-2)
                if self.rl(rec+16)==4:
                    assert self.retiring and not self.depth and not self.disabled
                    assert self.other&(1<<ch)
                    assert self.rl(rec+84)==0x80000003
                    assert self.rl(rec+24)==(5 if ch&1 else 4)
                    self.other &= ~(1<<ch)
                    self.b(f.GFX+166,self.other|(1 if self.rl(prior.PAIR)==10 else 3))
                    self.l(f.TABLE+4*ch,0);self.copper(ch,f.CI+176)
                    self.released_upper.append(ch);self.clobber(u,0);return
        return super().call(u,address,size,user)

    def attached_raster(self,ch,ident,x,y,flip=0,stage=0):
        from m19_s2j_geometry import geometry,plane,SCREEN
        im=self.parsed.image(ident);rec=ROOT+52+228*(ch-2)
        assert im.depth==4 and self.rl(rec+16)==4
        g=geometry(x,y,0,0,self.width,16,flip,SCREEN)
        assert self.rl(rec+104)==ident and self.rl(rec+196)==flip
        assert (self.rl(rec+188),self.rl(rec+192))==(x&0xffffffff,y&0xffffffff)
        stride=self.width//8;n=stride*16
        pp=[bytes(n) if g.status==3 else plane(im.planes[i*n:(i+1)*n],
             self.width,16,flip,g.dx,g.dy,g.clip) for i in range(4)]
        for j in (0,1):
            desc=self.rl(rec+52+4*j);p=self.rl(desc)
            assert self.rl(f.TABLE+4*(ch+j))==desc
            assert self.rw(desc+10)==ch+j and (self.rw(desc+6),self.rw(desc+8))==g.words[:2]
            assert bool(self.rb(p+3)&0x80)==bool(j)
            assert bool(self.rb(p+stride+1)&0x80)==bool(j)
            want=b''.join(pp[2*j][k*stride:(k+1)*stride]+
                          pp[2*j+1][k*stride:(k+1)*stride] for k in range(16))
            assert bytes(self.u.mem_read(p+2*stride,len(want)))==want
        assert not self.scratch_size and self.rl(rec+24)==31 and self.rl(rec+80)==stage
        assert bytes(self.u.mem_read(rec+228,228))==bytes(228)
        return self.check_cache(rec,ident)


def qualify_upper_attached(view,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                for retired in (False,True):
                    def fresh():
                        m=UpperAttached(width,relay,image=view,info=info).eight()
                        assert m.token('aga sprite off',2)==1
                        assert m.token('aga sprite off',3)==1
                        if retired:
                            assert m.token('aga sprite off',10)==1
                            assert m.token('aga sprite off',11)==1
                        assert m.rl(prior.PAIR)==(10 if retired else 4)
                        assert m.rl(prior.PAIR+28)==0xf0
                        return m
                    m=fresh();low=m.records(),m.bodies(),dict(m.live)
                    peers=bytes(m.u.mem_read(ROOT+52+2*228,4*228))
                    rc=m.new(12,2,82,108,3)
                    assert rc==1,('attached upper Show',width,relay,retired,rc,m.frame_events,m.calls)
                    p=m.attached_raster(2,3,82,108)
                    assert m.gets==[2,3] and m.rl(prior.PAIR+28)==0xfc
                    assert m.rl(ROOT)==(5 if retired else 7)
                    assert (m.records(),m.bodies(),m.live)==low
                    assert m.token('aga sprite',12,91,110,4)==1
                    m.attached_raster(2,4,91,110,stage=3)
                    assert m.token('aga sprite flip',12,1)==1
                    m.attached_raster(2,4,91,110,1,3)
                    assert m.token('aga sprite',12,-3,112,4)==1
                    m.attached_raster(2,4,-3,112,1,3)
                    assert m.token('aga sprite',12,-2,113,4)==1
                    m.attached_raster(2,4,-2,113,1,3)
                    assert bytes(m.u.mem_read(ROOT+52+2*228,4*228))==peers
                    assert (m.records(),m.bodies(),m.live)==low
                    assert m.token('aga sprite off',12)==1
                    assert m.released_upper==[2,3,3,2]
                    assert m.rl(prior.PAIR+28)==0xf0 and m.rl(ROOT)==(4 if retired else 6)
                    assert p in m.freed_caches and (m.records(),m.bodies(),m.live)==low
                    assert bytes(m.u.mem_read(ROOT+52,456))==bytes(456)
                    m.check_source();n+=6
                    for fault in ('odd_blank','odd_get'):
                        m=fresh();low=m.records(),m.bodies(),dict(m.live);old=dict(m.upper)
                        m.attached_fault=fault
                        rc=m.new(12,2,82,108,3)
                        assert rc!=1,(width,relay,retired,fault,rc)
                        assert (m.records(),m.bodies(),m.live)==low
                        assert all(m.upper.get(p)==v for p,v in old.items())
                        if fault=='odd_blank':
                            assert m.upper==old and not m.gets
                            assert bytes(m.u.mem_read(ROOT+52,456))==bytes(456)
                            assert m.rl(logic.JOURNAL)==width
                        else:
                            assert rc==-211 and m.gets==[2,3]
                            assert m.rl(logic.JOURNAL)==0x80000000|width
                            assert m.rl(ROOT+52+96)==12
                            assert all(m.rl(ROOT+52+off) in m.upper for off in (4,8,52,56))
                        n+=1
    print('M19_PUBLIC_UPPER_ATTACHED_PASS',n,flush=True)



class PublicDBMixin:
    """Actual CORE and public BOBS Swap entries, shared with retired fixtures."""
    def __init__(self,width,relay,*,image,info,db=True,**kw):
        super().__init__(width,relay,image=image,info=info,db=db,**kw)
        self.db_mode=False
        self.db_fault=None
        self.db_calls=[]
        self.db_ready=(0,0)
        self.db_replies=[]
        self.db_entries={}
        tok,parts,_=unpack_ap20(image)
        for row in walk_tokens(tok):
            if row['name'] not in ('aga swap','aga double buffer'):continue
            stub=parts[row['function']]
            assert stub[:2]==RBSR
            group,offset=unpack_from('>HH',stub,2)
            if row['name']=='aga swap':
                assert group==info['bob_group']
                # Run the authentic CORE callee of the existing BOBS
                # barrier; its token and native bytes are unchanged.
                self.db_entries[row['name']]=CORE+0xba2
                assert parts[142][0xba2:0xbac]==bytes.fromhex('48e7effe7600246d01c8')
                # Locate the real BOBS entry and guard from the frozen
                # production emitter, not a disassembly or synthetic shim.
                native,labels,_=emit_bob_auto_update(0xef08)
                prefix=GROUP_SIZE-len(native)
                assert prefix>=len(DISPATCH_V2)
                assert len(DISPATCH_V2)+offset==prefix+labels['p2d_public_swap']
                for lo,hi in (('guarded_swap_entry','guarded_close_entry'),
                              ('p2d_public_swap','p2d_close')):
                    start,end=labels[lo],labels[hi]
                    assert parts[group][prefix+start:prefix+end]==native[start:end]
                self.bob_base=0x44000000 if relay else 0x600000
                self.u.mem_map(self.bob_base,0x10000)
                self.u.mem_write(self.bob_base,parts[group])
                self.bob_entry=self.bob_base+len(DISPATCH_V2)+offset
                self.bob_guard=self.bob_base+prefix+labels['frame_guard_state']
                assert bytes(self.u.mem_read(self.bob_guard,24))==bytes(24)
                self.w(prior.EX+0x128,2)  # AFF_68020 for real BOBS CPU guard
            else:
                assert group==142
                self.db_entries[row['name']]=CORE+len(DISPATCH_V2)+offset
        assert set(self.db_entries)=={'aga swap','aga double buffer'}
        self.w(f.INT+16,780)
        for at in (f.GFX-228,f.INT-780,prior.EX-372):
            self.u.mem_write(at,b'\x4e\x75')
            self.u.hook_add(UC_HOOK_CODE,self.call,begin=at,end=at)

    def call(self,u,address,size,user):
        if getattr(self,'db_mode',False):
            a0,a1=u.reg_read(A[0]),u.reg_read(A[1])
            if address==f.GFX-228:
                assert not self.depth and not self.disabled and u.reg_read(A[6])==f.GFX
                self.db_calls.append('waitblit');self.clobber(u,0);return
            if address==f.INT-780:
                assert not self.depth and not self.disabled and u.reg_read(A[6])==f.INT
                assert a0==f.SCR and not self.rl(w.DB+20)
                idx=1-self.rl(w.DB+8)
                assert a1==(w.SB1 if idx else w.SB0)
                self.db_calls.append('change')
                if self.db_fault=='refused':self.clobber(u,0);return
                self.l(w.RI+4,w.BM1 if idx else w.BM0)
                self.l(f.GFX+472,self.rl(f.GFX+472)+1)
                # Reuse an independent relocated progressive merged list
                # with identical producers, not a byte-patched witness.
                old=self.rl(f.GFX+50);cpr=self.rl(f.VIEW+4)
                new=f.LOF+0x100 if old==f.LOF else f.LOF
                nxt=f.CPR+0x20 if cpr==f.CPR else f.CPR
                self.u.mem_write(new,bytes(u.mem_read(old,4*self.rw(cpr+8))))
                self.u.mem_write(nxt,bytes(u.mem_read(cpr,10)))
                self.l(nxt+4,new);self.l(f.VIEW+4,nxt);self.l(f.GFX+50,new)
                if self.db_fault=='focus':self.l(w.WIN+24,0)
                if self.db_fault=='producer':self.l(new+4,0x1280000)
                self.clobber(u,1);return
            if address==prior.EX-372:
                assert not self.depth and not self.disabled and u.reg_read(A[6])==prior.EX
                ports=(self.rl(w.DB+12),self.rl(w.DB+16))
                assert a0 in ports
                i=ports.index(a0)
                assert self.rl(w.DB+20)&(1<<i) and i not in self.db_replies
                self.db_calls.append(('getmsg',i))
                rc=0
                if self.db_fault!='timeout' and self.waits>=self.db_ready[i]:
                    self.db_replies.append(i)
                    rc=0x4c000+32*i
                self.clobber(u,rc);return
        return super().call(u,address,size,user)

    def write(self,u,access,address,size,value,user):
        if getattr(self,'db_mode',False):
            if address==self.bob_guard and size==4:
                assert value==0 and not self.depth and not self.disabled
                return
            if address in (w.DB+8,w.DB+20):
                assert size==4 and not self.depth and not self.disabled
                return
            assert not any(p<=address<p+self.alloc for bank in prior.BANKS for p in bank)
        return super().write(u,access,address,size,value,user)

    def seed_bob_guard(self,status):
        # Seed the exact guard receipt as produced by a Bob frame; this
        # does not pretend to execute the Bob draw/DMA itself.
        self.u.mem_write(self.bob_guard,pack('>6I',status,prior.AMOS,
            self.state,w.DB,self.rl(w.DB+8),f.SCR))

    def public_db(self,name,*,through_bobs=False,borrow=True):
        u=self.u;self.db_mode=True;self.query_mode=True;self.lease_mode=True
        self.db_calls=[];self.db_replies=[];self.sem_calls=[]
        self.depth=0;self.locked=False;self.waits=0
        self.l(f.STACK,f.STOP)
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,f.STACK)
        for i,reg in enumerate(D+A):u.reg_write(reg,0x12340000+4*i)
        u.reg_write(A[5],prior.AMOS)
        keep={reg:u.reg_read(reg) for reg in D+A if reg not in (D[2],D[3])}
        try:
            entry=self.bob_entry if through_bobs else self.db_entries[name]
            assert not through_bobs or name=='aga swap'
            u.emu_start(entry,f.STOP,count=2000000)
            assert u.reg_read(UC_M68K_REG_PC)==f.STOP
            assert u.reg_read(UC_M68K_REG_A7)==f.STACK+4
            assert all(u.reg_read(reg)==v for reg,v in keep.items())
            assert u.reg_read(D[2])==0 and not self.depth and not self.disabled
            assert not self.rl(ROOT+16) and not self.rl(ANCHOR+40)
            assert self.sem_calls==(['enter','leave'] if borrow else [])
            rc=u.reg_read(D[3])
            return rc if rc<0x80000000 else rc-0x100000000
        finally:self.db_mode=False;self.query_mode=False;self.lease_mode=False

class PublicDB(PublicDBMixin,Mutation):
    def __init__(self,width,relay,**kw):
        super().__init__(width,relay,layout=(),**kw)


class PublicRetiredDB(PublicDBMixin,PublicRearm):
    pass


class UpperRetiredDB(PublicDBMixin,UpperAcquire):
    pass


def qualify_public_db(view,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                def fresh(db=True):
                    m=PublicDB(width,relay,image=view,info=info,db=db)
                    p=m.cache(0,2);q=m.cache(1,2)
                    assert m.low(0,10,cache=p,x=70,y=80,channel=1)==1
                    assert m.low(0,11,cache=q,x=90,y=100,channel=0)==1
                    m.start_queries()
                    return m
                m=fresh();bodies=m.bodies();records=m.records()
                ctl=bytes(m.u.mem_read(logic.CTL,32))
                assert m.public_db('aga double buffer')==1
                assert not m.db_calls
                for delays in ((0,0),(1,3),(3,1)):
                    before=m.rl(w.DB+8);m.db_ready=delays
                    rc=m.public_db('aga swap')
                    assert rc==1,(width,relay,rc,m.db_calls,m.rl(logic.JOURNAL))
                    assert m.rl(w.DB+8)==1-before and not m.rl(w.DB+20)
                    assert set(m.db_replies)=={0,1} and m.db_calls.count('change')==1
                    assert m.rl(prior.WITNESS+40)==m.rl(w.RI+4)
                    assert m.rl(prior.WITNESS+44)==m.rl(w.DB+8)
                    assert m.rl(prior.WITNESS+24)==m.rl(f.GFX+50)
                    assert m.rl(ROOT+1828)==m.rl(f.GFX+472)
                    assert m.records()==records and m.bodies()==bodies
                    assert bytes(m.u.mem_read(logic.CTL,32))==ctl
                    n+=1
                # The public sprite transaction must work after a real
                # swap and new selected-list witness.
                assert m.token('aga sprite',10,71,81,1)==1
                n+=2
                for fault in ('refused','timeout','focus','producer','pending','lost'):
                    m=fresh();m.db_fault=fault
                    old=m.rl(w.DB+8);saved=m.bodies(),m.records(),dict(m.live)
                    if fault=='pending':m.l(w.DB+20,3)
                    if fault=='lost':m.l(w.WIN+24,0)
                    rc=m.public_db('aga swap')
                    assert rc!=1,(width,relay,fault,rc,m.db_calls)
                    assert (m.bodies(),m.records(),m.live)==saved
                    if fault in ('timeout','focus','producer'):
                        assert rc==0 and m.rl(logic.JOURNAL)==0x80000000|width
                        assert m.db_calls.count('change')==1 and m.rl(w.DB+8)==1-old
                    else:
                        assert m.rl(w.DB+8)==old
                        assert m.db_calls.count('change')==(1 if fault=='refused' else 0)
                    n+=1
                m=fresh(db=False)
                assert m.public_db('aga double buffer')==0 and not m.db_calls
                assert not m.rl(m.state+32) and m.rl(logic.JOURNAL)==width
                n+=1
    print('M19_PUBLIC_DB_SWAP_PASS',n,flush=True)


def qualify_bob_swap(view,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                def fresh():
                    m=PublicDB(width,relay,image=view,info=info,db=True)
                    assert m.low(0,10,cache=m.cache(0,2),x=70,y=80,channel=1)==1
                    assert m.low(0,11,cache=m.cache(1,2),x=90,y=100,channel=0)==1
                    m.start_queries()
                    return m
                # Execute the real remapped BOBS token target (not its
                # CORE callee). A READY guard commits only on public 1.
                for status in (0,READY,DIRTY):
                    m=fresh();m.seed_bob_guard(status)
                    before=m.rl(w.DB+8);saved=m.records(),m.bodies()
                    rc=m.public_db('aga swap',through_bobs=True,borrow=status!=DIRTY)
                    assert rc==(0 if status==DIRTY else 1)
                    assert m.rl(m.bob_guard)==(DIRTY if status==DIRTY else 0)
                    assert m.db_calls.count('change')==(0 if status==DIRTY else 1)
                    assert m.rl(w.DB+8)==(before if status==DIRTY else 1-before)
                    assert (m.records(),m.bodies())==saved
                    n+=1
                for fault in ('refused','timeout','focus','producer'):
                    m=fresh();m.seed_bob_guard(READY);m.db_fault=fault
                    before=m.rl(w.DB+8);saved=m.records(),m.bodies(),dict(m.live)
                    guard=bytes(m.u.mem_read(m.bob_guard,24))
                    assert m.public_db('aga swap',through_bobs=True)==0
                    assert bytes(m.u.mem_read(m.bob_guard,24))==guard
                    assert m.db_calls.count('change')==1
                    assert (m.records(),m.bodies(),m.live)==saved
                    if fault=='refused':
                        assert m.rl(w.DB+8)==before and m.rl(logic.JOURNAL)==width
                        m.db_fault=None
                        assert m.public_db('aga swap',through_bobs=True)==1
                        assert m.rl(m.bob_guard)==0 and m.db_calls.count('change')==1
                    else:
                        assert m.rl(w.DB+8)==1-before
                        assert m.rl(logic.JOURNAL)==0x80000000|width
                        # READY still names the former front: a repeat
                        # must not accidentally present another page.
                        assert m.public_db('aga swap',through_bobs=True,borrow=False)==0
                        assert not m.db_calls and bytes(m.u.mem_read(m.bob_guard,24))==guard
                    n+=1
    print('M19_PUBLIC_BOB_SWAP_PASS',n,flush=True)


def qualify_retired_db(view,info):
    assert info['retired_db_page']
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                def fresh(cls=PublicRetiredDB):
                    m=cls(width,relay,image=view,info=info,db=True)
                    if cls is UpperRetiredDB:m.eight()
                    else:
                        m.select_bank()
                        assert m.token('aga sprite',10,70,80,1)==1
                        assert m.token('aga sprite',11,90,100,1)==1
                    m.start_queries()
                    assert m.public_db('aga swap',through_bobs=True)==1
                    assert m.token('aga sprite off',10)==1
                    assert m.token('aga sprite off',11)==1
                    assert m.rl(prior.PAIR)==10 and m.rl(ROOT)==6 and len(m.live)==6
                    return m
                m=fresh();bodies=m.bodies();live=dict(m.live);upper=m.upper_snapshot()
                for delays in ((0,0),(1,3),(3,1)):
                    before=m.rl(w.DB+8);m.db_ready=delays;m.seed_bob_guard(READY)
                    assert m.public_db('aga swap',through_bobs=True)==1
                    assert m.rl(w.DB+8)==1-before and not m.rl(w.DB+20)
                    assert set(m.db_replies)=={0,1} and m.db_calls.count('change')==1
                    assert m.rl(m.bob_guard)==0 and m.bodies()==bodies and m.live==live
                    assert m.upper_snapshot()==upper and m.rl(prior.PAIR)==10
                    n+=1
                assert m.public_db('aga double buffer')==1 and not m.db_calls
                assert m.token('aga sprite',12,88,105,1)==1
                assert m.rl(prior.PAIR)==4 and m.rl(ROOT)==7
                assert m.rearm_allocs==1 and len(m.live)==7
                assert all(m.live[a]==v for a,v in live.items())
                assert m.public_db('aga swap',through_bobs=True)==1
                assert m.token('aga sprite off',12)==1
                assert m.rl(prior.PAIR)==10 and m.rl(ROOT)==6 and m.live==live
                assert m.upper_snapshot()==upper
                n+=3
                m=fresh(UpperRetiredDB);bodies=m.bodies();live=dict(m.live)
                assert m.token('aga sprite',2,80,100,2)==1
                m.raster(2,2,80,100)
                assert m.public_db('aga swap',through_bobs=True)==1
                assert m.token('aga sprite flip',2,1)==1
                m.raster(2,2,80,100,1)
                assert m.token('aga sprite off',2)==1
                assert m.new(12,2,82,108,2)==1
                m.first_frame(2,12,82,108,2)
                assert m.bodies()==bodies and m.live==live and m.rl(prior.PAIR)==10
                n+=4
                for fault in ('pending','index','ports','bitmap','dbinfo','focus_before',
                              'refused','timeout','focus','producer'):
                    m=fresh();m.seed_bob_guard(READY);m.db_fault=fault
                    old=m.rl(w.DB+8);saved=m.records(),m.bodies(),dict(m.live)
                    guard=bytes(m.u.mem_read(m.bob_guard,24))
                    if fault=='pending':m.l(w.DB+20,3)
                    elif fault=='index':m.l(w.DB+8,2)
                    elif fault=='ports':m.l(w.DB+16,m.rl(w.DB+12))
                    elif fault=='bitmap':m.l(w.RI+4,w.BM1 if old==0 else w.BM0)
                    elif fault=='dbinfo':m.l(w.SB1+4,m.rl(w.SB0+4))
                    elif fault=='focus_before':m.l(w.WIN+24,0)
                    # Invalid index is refused by the existing BOBS
                    # context before the CORE borrow.
                    borrow=fault!='index'
                    assert m.public_db('aga swap',through_bobs=True,borrow=borrow)==0
                    assert bytes(m.u.mem_read(m.bob_guard,24))==guard
                    assert (m.records(),m.bodies(),m.live)==saved
                    if fault in ('timeout','focus','producer'):
                        assert m.rl(logic.JOURNAL)==0x80000000|width
                        assert m.db_calls.count('change')==1 and m.rl(w.DB+8)==1-old
                    else:
                        assert m.db_calls.count('change')==(1 if fault=='refused' else 0)
                    n+=1
    print('M19_PUBLIC_RETIRED_DB_PASS',n,flush=True)


def qualify_focus_return(view,info):
    assert info['focus_return']
    n=0
    def rebuild(m):
        old=m.rl(f.GFX+50);cpr=m.rl(f.VIEW+4)
        new=f.LOF+0x100 if old==f.LOF else f.LOF
        nxt=f.CPR+0x20 if cpr==f.CPR else f.CPR
        m.u.mem_write(new,bytes(m.u.mem_read(old,4*m.rw(cpr+8))))
        m.u.mem_write(nxt,bytes(m.u.mem_read(cpr,10)))
        m.l(nxt+4,new);m.l(f.VIEW+4,nxt);m.l(f.GFX+50,new)
        m.l(f.GFX+472,m.rl(f.GFX+472)+1)
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                for db in (False,True):
                    def fresh():
                        m=PublicDB(width,relay,image=view,info=info,db=db)
                        assert m.low(0,10,cache=m.cache(0,2),x=70,y=80,channel=1)==1
                        assert m.low(0,11,cache=m.cache(1,2),x=90,y=100,channel=0)==1
                        m.start_queries()
                        return m
                    m=fresh()
                    saved=m.snapshot(),m.records(),m.bodies(),dict(m.live)
                    m.l(w.WIN+24,0)
                    assert m.token('aga sprite',10,71,81,1)!=1
                    assert (m.snapshot(),m.records(),m.bodies(),m.live)==saved
                    m.l(w.WIN+24,0x2000);rebuild(m)
                    before=m.records(),m.bodies(),dict(m.live)
                    # Queries retain their old read-only contract.
                    m.getter(query.source.NAMES[0],10)
                    assert (m.records(),m.bodies(),m.live)==before
                    assert m.rl(ROOT+1828)!=m.rl(f.GFX+472)
                    assert m.token('aga sprite',10,71,81,1)==1
                    assert m.rl(ROOT+1828)==m.rl(f.GFX+472)
                    assert m.rl(prior.WITNESS+24)==m.rl(f.GFX+50)
                    assert m.live==before[2] and m.rl(logic.JOURNAL)==width
                    n+=3
                    for fault in ('stall','producer','page'):
                        if fault=='page' and not db:continue
                        m=fresh();rebuild(m)
                        if fault=='stall':m.stall=True
                        elif fault=='producer':m.l(m.rl(f.GFX+50)+4,0x01280000)
                        else:m.l(w.RI+4,w.BM1)
                        saved=m.snapshot(),m.records(),m.bodies(),dict(m.live)
                        assert m.token('aga sprite',10,71,81,1)!=1
                        assert (m.snapshot(),m.records(),m.bodies(),m.live)==saved
                        n+=1
                    if db:
                        m=fresh();rebuild(m)
                        assert m.public_db('aga swap',through_bobs=True)==1
                        assert m.rl(ROOT+1828)==m.rl(f.GFX+472)
                        assert m.db_calls.count('change')==1
                        n+=1
                    # Actual CORE close hook, not a synthetic retirement.
                    class FocusClose(public.close.Machine):
                        def core_call(self,name):
                            self.lease_mode=True
                            try:return super().core_call(name)
                            finally:self.lease_mode=False
                    m=FocusClose(width,relay,image=view,info=info,layout=(),db=db,stage=True)
                    assert m.checked(1)==1;m.adopted()
                    p=m.cache(0,2);q=m.cache(1,2)
                    m.commit_items(logic.item(10,p,100,100),logic.item(11,q,120,100))
                    m.l(w.WIN+24,0)
                    saved=m.snapshot(),m.records(),m.bodies(),dict(m.live)
                    assert m.core_call('s3x_preclose')==-211
                    assert (m.snapshot(),m.records(),m.bodies(),m.live)==saved
                    m.l(w.WIN+24,0x2000);rebuild(m)
                    assert m.core_call('s3x_preclose')==1
                    assert m.rl(prior.PAIR)==10 and not m.rl(ROOT)
                    m.close_owned();assert m.core_call('s3x_postclose')==1
                    m.empty();n+=3
    print('M19_PUBLIC_FOCUS_RETURN_PASS',n,flush=True)



class FirstLowLate(PublicBank):
    """Inject the first late beam on the actual public acquisition path.

    The AGSP is the real unchanged 8308-byte Runtime fixture. OS and
    beam are still modeled; this is not a measurement of WinUAE timing.
    """
    def __init__(self,width,relay,*,image,info,abk,late):
        super().__init__(width,relay,image=image,info=info,db=True)
        # Match the user's logical IDs 1..6 (the seeded fixture uses 2..7).
        for ch in range(2,8):
            self.l(ROOT+52+228*(ch-2)+96,ch-1)
        from m19_s1_agsp_bank import parse_abk
        from hashlib import sha256
        assert len(abk)==8308 and sha256(abk).hexdigest()==(
            'b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0')
        number,flags,self.parsed=parse_abk(abk)
        assert (number,flags)==(29,1)
        im=self.parsed.image(25)
        assert (im.width,im.height,im.depth)==(16,16,2)
        self.palette=im.palette[3:12]+bytes([0x45])*36
        self.payload=abk[20:]
        self.node_bytes=pack('>IIIHH',0,len(self.payload)+16,29,1,0)+b'AGASPRT '+self.payload
        self.extra[self.NODE]=len(self.node_bytes)
        self.u.mem_write(self.NODE,self.node_bytes)
        # The full 30-image fixture is much larger than the normal
        # two-image model. The real validator scans every planar pixel;
        # use a separate finite instruction budget for this case only.
        # This is a CPU-model limit, not a hardware timing assertion.
        self.token_budget=20000000
        self.first_late=late
        self.late_reads=0

    def call(self,u,address,size,user):
        if (getattr(self,'first_late',False) and self.mutation
                and address==f.GFX-384):
            self.beams=[7]
            self.late_reads+=1
        return super().call(u,address,size,user)


def characterize_first_low_late(view,info,source_root):
    # The upper OS receipts use bank30 in this model; real Runtime uses
    # bank29 for both. Do not equate this with the entire failed cleanup.
    from pathlib import Path
    abk=(Path(source_root)/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes()
    with prior.v14_addresses():
        for relay in (False,True):
            for late in (False,True):
                m=FirstLowLate(16,relay,image=view,info=info,abk=abk,late=late)
                m.select_bank()
                upper=m.upper_snapshot()
                rc=m.token('aga sprite',7,16,200,25)
                state=(m.rl(prior.PAIR),m.rl(logic.JOURNAL),m.rl(logic.READY))
                print('M19_FIRST_LOW_BEAM', 'late' if late else 'control',
                      'relay',relay,'rc',rc,'pair/journal/ready',state,
                      'mask',m.rb(f.GFX+166),'low_ids',m.rl(R1+96),m.rl(R0+96),
                      'beam_reads',m.late_reads,'live',len(m.live),
                      'patch_writes',len(m.patch_writes),flush=True)
                assert m.upper_snapshot()==upper
                if late:
                    assert m.late_reads>0 and rc!=1
                    assert m.rl(ROOT)==6 and not m.rl(R0+96) and not m.rl(R1+96)
                    assert not m.patch_writes
                    # A zero-object retained pair is an observation of
                    # the present implementation, not a lifecycle PASS.
                    if rc!=-211:
                        assert m.new_caches[-1] in m.freed_caches
                else:
                    assert rc==1 and m.rl(ROOT)==7 and m.rl(R1+96)==7
                    m.check_cache(R1,25)
                m.check_source()
    print('M19_FIRST_LOW_BEAM_CHARACTERIZED',flush=True)



class FirstLowRollback(PublicBank):
    """Inject refusals after real owner acquisition, before first commit.

    Use the established two-image CPU fixture, not a second full-bank
    validation loop. The Runtime ABK characterization remains separate.
    No OS or native guard is bypassed.
    """
    def __init__(self,width,relay,*,image,info,fault):
        super().__init__(width,relay,image=image,info=info,db=True)
        self.first_fault=fault
        self.fault_seen=None

    def call(self,u,address,size,user):
        if getattr(self,'mutation',False):
            if (address==f.INT-378 and self.rl(prior.PAIR)==7):
                # Same actual detach and OS retirement model as PublicRearm.
                self.retiring=True
            if (self.first_fault=='palette' and self.fault_seen is None
                    and address==logic.RGB and self.rl(prior.PAIR)==4
                    and self.rl(logic.READY)==0):
                self.fault_seen=0
                old=self.palette
                self.palette=bytes([old[0]^1])+old[1:]
                try:return super().call(u,address,size,user)
                finally:self.palette=old
            if (self.first_fault=='beam' and self.fault_seen is None
                    and address==f.GFX-384 and self.rl(prior.PAIR)==4
                    and self.rl(logic.READY)==3):
                self.fault_seen=3
                self.beams=[7]
        return super().call(u,address,size,user)


def qualify_first_low_rollback(vasm,source_root,candidate):
    from m19_s3a3_first_low_fix_source import link_first_low_rollback
    fixed=link_first_low_rollback(vasm,source_root,candidate)
    _,_,view,info=fixed
    n=0
    with prior.v14_addresses():
        for relay in (False,True):
            for fault in ('control','palette','beam'):
                m=FirstLowRollback(16,relay,image=view,info=info,fault=fault)
                m.select_bank()
                upper=m.upper_snapshot()
                rc=m.token('aga sprite',10,70,80,1)
                print('M19_FIRST_LOW_ROLLBACK_CASE',fault,relay,rc,
                      'injected_ready',m.fault_seen,'pair',m.rl(prior.PAIR),
                      'journal',m.rl(logic.JOURNAL),'ready',m.rl(logic.READY),
                      'root',m.rl(ROOT),'live',len(m.live),flush=True)
                assert m.upper_snapshot()==upper
                if fault=='control':
                    assert rc==1 and m.rl(ROOT)==7 and m.rl(R1+96)==10
                    m.check_cache(R1,1)
                else:
                    assert m.fault_seen==(0 if fault=='palette' else 3)
                    assert rc not in (1,-211),('initial refusal did not retire cleanly',fault,rc)
                    assert m.rl(ROOT)==6 and m.rl(prior.PAIR)==10
                    assert m.rl(logic.JOURNAL)==16 and not m.rl(logic.READY)
                    assert not m.rl(R0+96) and not m.rl(R1+96)
                    assert not m.patch_writes and len(m.live)==6 and f.UCL not in m.live
                    assert m.new_caches[-1] in m.freed_caches
                m.check_source()
                n+=1
    print('M19_FIRST_LOW_ROLLBACK_GATE_A_PASS',n,flush=True)
    return fixed



class RasterRetryMixin:
    """Only model the actual beam vector; all assembly guards execute."""
    def call(self,u,address,size,user):
        if getattr(self,'mutation',False) and hasattr(self,'schedule'):
            if address==f.INT-378 and self.rl(prior.PAIR)==7:
                self.retiring=True
            if address==f.GFX-384:
                assert self.schedule,('unexpected additional beam read',self.sampled)
                v=self.schedule.pop(0)
                if self.sampled:
                    assert len(self.pack_writes)==self.packed
                else:
                    self.packed=len(self.pack_writes)
                self.sampled.append(v)
                self.beams=[v]
                if self.lose_context and len(self.sampled)==1:
                    self.injection='focus_tof'
        return super().call(u,address,size,user)

    def write(self,u,access,address,size,value,user):
        # The public submit_pending path records a possibly published
        # cache in the exact vacant slot's +180 quarantine receipt,
        # under the named borrow (not a logical record commit).
        # The general locked-commit assertion must remain strict.
        if (getattr(self,'mutation',False) and hasattr(self,'schedule')
                and address==R1+180 and size==4 and not self.depth):
            assert not self.disabled and self.sem_calls==['enter']
            assert self.rl(logic.JOURNAL)==(0x80000000|self.width)
            assert self.rl(ROOT)==6 and not self.rl(R1+96) and not self.rl(R1+172)
            assert not self.rl(R1+180) and value==self.new_caches[-1]
            assert value in self.extra and value not in self.freed_caches
            self.quarantine_cache_writes.append(value)
            return
        return super().write(u,access,address,size,value,user)

    def set_schedule(self,values,lose_context=False):
        self.quarantine_cache_writes=[]
        self.schedule=list(values)
        self.sampled=[]
        self.packed=None
        self.lose_context=lose_context


class RasterRetryFixture(RasterRetryMixin,PublicBank):
    pass


def captured_palette_moves(source_root):
    """The P9d capture supplies a full palette-load workload, not V2 RGB."""
    from pathlib import Path
    from hashlib import sha256
    raw=(Path(source_root)/'docs/evidence/M19_S3A3_P9D_COPPER.BIN').read_bytes()
    assert len(raw)==16640 and sha256(raw).hexdigest()==(
        '25a67d33924296c3a01522d3b0a9357d28be22e3841e946ea70fff375830bf38')
    words=unpack_from('>577I',raw,4160+64)
    assert words[0]==0x0e41fffe and words[5]==0x2201fffe
    assert words.index(0xfffffffe)==563
    # Sixteen BPLCON3 bank/LOCT selections followed by 32 COLOR MOVEs.
    block=words[6:534]
    for i in range(16):
        group=block[i*33:(i+1)*33]
        assert group[0]>>16==0x106
        assert tuple(v>>16 for v in group[1:])==tuple(range(0x180,0x1c0,2))
    return pack('>528I',*block)


class RasterRetryABK(RasterRetryMixin,FirstLowLate):
    """Observe the real first-low path without modifying the CPU image."""

    def list_image(self):
        super().list_image()
        payload=getattr(self,'palette_moves',b'')
        if not payload:
            return
        assert self.rl(f.GFX+50)==f.LOF and self.rl(f.CPR+4)==f.LOF
        n=self.rw(f.CPR+8)
        original=bytes(self.u.mem_read(f.LOF,4*n))
        assert unpack_from('>I',original,0)[0]==0x0e41fffe
        assert unpack_from('>I',original,20)[0]==0x2201fffe
        assert original[-4:]==b'\xff\xff\xff\xfe'
        assert len(original)+len(payload)<=0x1000
        # The modeled pointer operands and mapping are unchanged.
        # P9d colors are only a scanner workload; the V2 RGB query
        # remains the original independent modeled palette.
        self.u.mem_write(f.LOF,original[:24]+payload+original[24:])
        self.w(f.CPR+8,n+len(payload)//4)

    def observe_scan_work(self):
        self.scan_work=[]
        self.scan_instructions=None
        life,raw=self.regions[1]
        self.u.hook_add(UC_HOOK_CODE,self.scan_step,begin=life,end=life+len(raw)-1)

    def scan_step(self,u,address,size,user):
        if self.mutation and self.scan_instructions is not None:
            self.scan_instructions+=1

    def call(self,u,address,size,user):
        # Count actual linked LIFE instructions after the last modeled
        # WaitTOF up to the first VBeamPos. This is NOT a cycle count.
        if self.mutation and hasattr(self,'scan_work'):
            if address==f.GFX-270:
                self.scan_instructions=0
            elif address==f.GFX-384 and self.scan_instructions is not None:
                self.scan_work.append((self.rw(f.CPR+8),self.scan_instructions))
                self.scan_instructions=None
        # Reuse the proven FirstLowRollback palette injection, but
        # on the exact Runtime bank and seventh-sprite arguments.
        if (getattr(self,'trace_palette_fault',False)
                and getattr(self,'mutation',False)
                and not self.trace_palette_seen
                and address==logic.RGB and self.rl(prior.PAIR)==4
                and self.rl(logic.READY)==0):
            self.trace_palette_seen=True
            old=self.palette
            self.palette=bytes([old[0]^1])+old[1:]
            try:return super().call(u,address,size,user)
            finally:self.palette=old
        return super().call(u,address,size,user)

    def trace_first_low(self,points,palette_fault):
        self.trace_events=[]
        self.trace_palette_fault=palette_fault
        self.trace_palette_seen=False
        life=self.regions[1][0]
        self.trace_pcs={life+offset:name for name,offset in points.items()}
        assert len(self.trace_pcs)==len(points)
        for pc in self.trace_pcs:
            self.u.hook_add(UC_HOOK_CODE,self.trace_point,begin=pc,end=pc)

    def trace_point(self,u,address,size,user):
        # Observational hook only: no memory/register/PC writes.
        if self.mutation:
            name=self.trace_pcs[address]
            value=u.reg_read(D[0])
            d0=value if value<0x80000000 else value-0x100000000
            self.trace_events.append((name,d0,self.rl(prior.PAIR),
                self.rl(logic.READY),self.rl(logic.CTL+28),self.rl(f.VP)))


def first_low_trace_map(candidate):
    """Body/payload coordinates for the exact alpha.16 or combined image."""
    import json
    from hashlib import sha256
    from m19_s3a3_logical_source import FIRST_LOW_TRACE_LABELS
    image,meta,view,info=candidate
    expected=('8108f47ff2c25a711ee54a211307af8ad2a75d68de018a1e95207ac198a40458'
              if meta.get('palette_scan_fast') else
              '7c57385a831b79ffacbcbb0aeb7e2e1c7368326d1c45ee6114c854937e7263d7')
    assert sha256(image).hexdigest()==meta['sha256']==expected
    names=FIRST_LOW_TRACE_LABELS+('AGSP_S3A3_LEASE','AGSP_S3A3_FRAME')
    body={name:info['session_labels'][name] for name in names}
    assert body=={name:meta['session_labels'][name] for name in names}
    body['s3x_fl_first_return']=info['first_low_return_offset']
    assert body['s3x_fl_first_return']==meta['first_low_return_offset']
    payload={name:len(DISPATCH_V2)+offset for name,offset in body.items()}
    production_group=meta['lifecycle_group']
    real=unpack_ap20(image)[1][production_group]
    model=unpack_ap20(view)[1][143]
    assert len(real)==len(model)
    assert all(0<=at<len(real)-1 and not at&1 for at in payload.values())
    assert len(set(payload.values()))==len(payload)
    assert all(real[at:at+2]==model[at:at+2] for at in payload.values())
    print('M19_FIRST_LOW_TRACE_MAP',json.dumps(dict(
        source_sha256=meta['sha256'],production_group=production_group,
        dispatcher_bytes=len(DISPATCH_V2),
        points={name:dict(body_offset=body[name],payload_offset=at,
                          opcode=real[at:at+2].hex())
                for name,at in payload.items()}),sort_keys=True),flush=True)
    return payload


def qualify_raster_retry(vasm,source_root,rollback,*,candidate=None):
    from pathlib import Path
    from m19_s3a3_raster_retry_source import link_raster_retry
    if candidate is None:
        candidate=link_raster_retry(vasm,source_root,rollback)
    _,_,view,info=candidate
    abk=(Path(source_root)/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes()
    n=0
    cases=(('normal',(0,1),1),
           ('late_once',(7,0,1),1),
           ('late_twice',(7,7,0,1),1),
           ('exhausted',(7,7,7),-206),
           ('postwrite',(0,10),-211))
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                for name,beams,expect in cases:
                    m=RasterRetryFixture(width,relay,image=view,info=info,db=True)
                    m.select_bank()
                    m.set_schedule(beams)
                    m.token_budget=4000000
                    upper=m.upper_snapshot()
                    rc=m.token('aga sprite',10,70,80,1)
                    print('M19_RASTER_RETRY_CASE',width,relay,name,rc,
                          'samples',m.sampled,'pair',m.rl(prior.PAIR),
                          'ready',m.rl(logic.READY),'gen',m.rl(logic.CTL+28),
                          flush=True)
                    assert rc==expect and m.sampled==list(beams) and not m.schedule
                    assert m.upper_snapshot()==upper
                    if expect==1:
                        assert m.rl(ROOT)==7 and m.rl(R1+96)==10
                        assert m.rl(logic.CTL+28)==1 and m.rl(logic.READY)==2
                        m.check_cache(R1,1)
                    elif expect==-206:
                        assert m.rl(ROOT)==6 and m.rl(prior.PAIR)==10
                        assert m.rl(logic.READY)==0 and len(m.live)==6
                        assert m.new_caches[-1] in m.freed_caches
                        assert not m.rl(R1+96) and not m.rl(R0+96)
                    else:
                        assert m.rl(logic.JOURNAL)==(0x80000000|width)
                        assert m.rl(ROOT)==6 and not m.rl(R1+96)
                        assert m.new_caches[-1] not in m.freed_caches
                        assert m.rl(R1+180)==m.new_caches[-1]
                        assert m.quarantine_cache_writes==[m.new_caches[-1]]
                    if expect!=-211:
                        assert not m.quarantine_cache_writes
                    m.check_source()
                    n+=1
                # Context changes between attempts: no second beam and
                # no publication. A lost proof stays quarantined.
                m=RasterRetryFixture(width,relay,image=view,info=info,db=True)
                m.select_bank();m.set_schedule((7,),lose_context=True)
                m.token_budget=4000000
                rc=m.token('aga sprite',10,70,80,1)
                assert rc==-211 and m.sampled==[7] and m.rl(ROOT)==6
                assert m.rl(logic.JOURNAL)==(0x80000000|width)
                assert m.rl(R1+180)==m.new_caches[-1]
                assert m.quarantine_cache_writes==[m.new_caches[-1]]
                m.check_source();n+=1
        # Exact Runtime ABK / actual seventh-sprite arguments, with
        # source-linked observations BEFORE rollback. The six upper
        # receipts remain the existing synthetic bank30 model.
        points=first_low_trace_map(candidate)
        palette_moves=captured_palette_moves(source_root)
        for relay in (False,True):
            short_scan=None
            trace_cases=(
                    ('normal',(0,1),1),('full_palette',(0,1),1),
                    ('late_once',(7,0,1),1),
                    ('palette',(),-206),('exhausted',(7,7,7),-206))
            if info.get('palette_scan_fast'):
                trace_cases+=(('full_late_once',(7,0,1),1),
                              ('full_exhausted',(7,7,7),-206))
            for name,beams,expect in trace_cases:
                m=RasterRetryABK(16,relay,image=view,info=info,abk=abk,late=False)
                if name.startswith('full_'):
                    m.palette_moves=palette_moves
                if name in ('normal','full_palette'):
                    m.observe_scan_work()
                m.select_bank();m.set_schedule(beams)
                upper=m.upper_snapshot()
                m.trace_first_low(points,name=='palette')
                rc=m.token('aga sprite',7,16,200,25)
                events=[event[0] for event in m.trace_events]
                returns=[event for event in m.trace_events if event[0]=='s3x_fl_first_return']
                print('M19_FIRST_LOW_TRACE_CASE',relay,name,rc,
                      'samples',m.sampled,'events',m.trace_events,flush=True)
                assert rc==expect and m.sampled==list(beams) and not m.schedule
                if name in ('normal','full_palette'):
                    assert len(m.scan_work)==1,m.scan_work
                    count,instructions=m.scan_work[0]
                    assert instructions>0
                    if name=='normal':
                        short_scan=count,instructions
                    else:
                        assert short_scan is not None
                        assert count==short_scan[0]+528
                        assert instructions>=short_scan[1]+512
                        print('M19_FIRST_LOW_SCAN_WORK',relay,'short',short_scan,
                              'full',(count,instructions),
                              'LIFE instructions only; no cycle/timing claim',flush=True)
                assert len(returns)==1 and returns[0][2]==4
                assert m.upper_snapshot()==upper
                assert events.count('i3c16_i2h_irq_late')==beams.count(7)
                if expect==1:
                    assert returns[0][1:5]==(1,4,2,1)
                    assert m.rl(R1+96)==7
                    m.check_cache(R1,25)
                else:
                    # Same public -206, different first-return state.
                    assert returns[0][1:5]==(0,4,0 if name=='palette' else 1,0)
                    assert m.rl(prior.PAIR)==10 and not m.rl(logic.READY)
                    assert m.rl(ROOT)==6 and not m.rl(R1+96) and not m.rl(R0+96)
                    assert m.new_caches[-1] in m.freed_caches and not m.patch_writes
                    if name=='palette':
                        assert m.trace_palette_seen and 's3x_lr_pal_no' in events
                        assert 's3x_lr_send' not in events
                    else:
                        assert not m.trace_palette_seen and 's3x_lr_discard' in events
                        assert 's3x_lr_send' in events
                m.check_source();n+=1
    print('M19_RASTER_RETRY_GATE_A_PASS',n,flush=True)
    return candidate



class RuntimeRetiredCleanup(RasterRetryMixin, UpperAcquire):
    """Same-bank upper receipts; first low refuses before any write."""
    pass


def characterize_runtime_retired_cleanup(view,info):
    # Previous first-low tests used different upper/lower source banks
    # and stopped at Pair10. Exercise the missing Bank Free continuation.
    # A linked ViewPort is injected AFTER rollback to match the snapshot
    # observed in the Runtime log. This is a characterization of the
    # cleanup guard, NOT a proof of what caused the initial -206.
    n=0
    with prior.v14_addresses():
        for relay in (False,True):
            for linked in (False,True):
                m=RuntimeRetiredCleanup(16,relay,image=view,info=info,db=True)
                m.select_bank()
                assert all(m.rl(ROOT+52+228*(ch-2)+100)==29 for ch in range(2,8))
                m.set_schedule((7,7,7))
                m.token_budget=4000000
                rc=m.token('aga sprite',10,16,200,1)
                assert rc==-206 and m.sampled==[7,7,7]
                assert m.rl(prior.PAIR)==10 and m.rl(ROOT)==6
                assert m.rl(logic.JOURNAL)==16 and m.rl(logic.READY)==0
                assert m.rb(f.GFX+166)==0xfd and not m.rl(f.VP+20)
                assert m.new_caches[-1] in m.freed_caches
                del m.schedule
                m.frame_model=True
                assert not m.rl(f.VP)
                if linked:
                    # Independent mapped 40-byte descriptor with no
                    # producer. Same spare ViewPort as the focus model.
                    second=f.VP+0x100
                    m.u.mem_write(second,bytes(40))
                    m.l(f.VP,second)
                records=m.upper_snapshot()
                live=dict(m.live);upper=dict(m.upper)
                before=bytes(m.u.mem_read(SPR,len(m.sprite_bytes)))
                at=min(m.selection_writes)-SPR
                # The inherited p2i_bank_free clears the matching
                # owner's selection BEFORE p2i_context/p2i_live, even
                # on a refused cleanup. That is not an ABK mutation.
                assert before[at:at+12]==pack('>3I',prior.AMOS,29,m.CELL)
                writes_before=len(m.selection_writes)
                m.selecting=True
                try:rc=Mutation.token(m,'aga sprite bank free',29)
                finally:m.selecting=False
                after=bytes(m.u.mem_read(SPR,len(m.sprite_bytes)))
                print('M19_RUNTIME_RETIRED_CLEANUP_CASE',relay,linked,rc,
                      'root',m.rl(ROOT),'pair',m.rl(prior.PAIR),
                      'mask',m.rb(f.GFX+166),'next_vp',m.rl(f.VP),
                      'released',m.released_upper,flush=True)
                assert m.live==live and m.rl(prior.PAIR)==10
                assert m.rl(logic.JOURNAL)==16 and not m.rl(f.VP+20)
                assert after==before[:at]+bytes(12)+before[at+12:]
                assert m.selection_writes[writes_before:]==[SPR+at,SPR+at+4,SPR+at+8]
                if linked:
                    assert rc==0 and m.rl(ROOT)==6
                    assert m.upper_snapshot()==records and m.upper==upper
                    assert m.rb(f.GFX+166)==0xfd and not m.released_upper
                else:
                    assert rc==1 and m.rl(ROOT)==0 and not m.upper
                    assert m.rb(f.GFX+166)==1 and set(m.released_upper)==set(range(2,8))
                m.sprite_bytes=after
                m.check_source();n+=1
    print('M19_RUNTIME_RETIRED_CLEANUP_CHARACTERIZED',n,flush=True)




def check_runtime_palette_contract(source_root):
    """Check the exact V2 stage-413 settings against every stage-414/415 image.

    Read the real ASC and ABK, not a synthetic RGB fixture. This is a
    static request/asset contract, NOT proof of graphics.library VideoControl
    GET outputs, live upper receipt values, or any native timing.
    """
    import re
    from pathlib import Path
    from hashlib import sha256
    from m19_s1_agsp_bank import parse_abk
    root=Path(source_root)/'tests/current'
    asc=(root/'SPRITE_PUBLIC.asc').read_bytes()
    abk=(root/'AGSP_HOTSPOT_TEST.ABK').read_bytes()
    assert sha256(asc).hexdigest()==(
        'acbb5930875e6a9128b309049a39005b53e148b1f50e75b5313efb11c212918f'),(
        str(root/'SPRITE_PUBLIC.asc'),sha256(asc).hexdigest())
    assert sha256(abk).hexdigest()==(
        'b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0'),(
        str(root/'AGSP_HOTSPOT_TEST.ABK'),sha256(abk).hexdigest())
    source=asc.decode('ascii')
    block=source.split('_EX_PALETTE:',1)[1].split('_DIAG_POINTER:',1)[0]
    palette={int(k):bytes(map(int,(r,g,b))) for k,r,g,b in re.findall(
        r'Aga Palette Set\((\d+),(\d+),(\d+),(\d+)\)',block)}
    assert len(palette)==20 and all(i in palette for i in range(16,32))
    assert '_IM=_BASE+2*(_LAY-1)' in source
    assert '_WIDTH=16 : _BASE=1 : _PTR_ID=25' in source
    number,flags,bank=parse_abk(abk)
    assert (number,flags)==(29,1)
    for ident,layer in ((1,1),(3,2),(5,3),(25,0)):
        im=bank.image(ident)
        expected=b''.join(palette[17+4*layer+i] for i in range(3))
        assert (im.width,im.height,im.depth,im.opaque_count)==(16,16,2,3)
        assert im.palette[3:12]==expected
        print('M19_RUNTIME_PALETTE_CONTRACT',ident,layer,
              expected.hex(),im.hotspot_x,im.hotspot_y,flush=True)
    print('M19_RUNTIME_PALETTE_CONTRACT_PASS',4,flush=True)


def qualify_hidden_retired_cleanup(vasm,source_root,candidate,*,fixed=None):
    """Use a separate non-installable delta, never the active alpha.16.

    Verify the real public same-bank cleanup after the first refusal.
    Only OS/beam are modeled. Hidden successor descriptors are foreign
    memory, never writable by the extension.
    """
    if fixed is None:
        fixed=dispatch.link_hidden_retired_tail(vasm,source_root,candidate)
    _,_,view,info=fixed
    n=0
    cases=('none','hidden1','hidden16','visible','late_visible',
           'odd','unmapped','overflow','head_cycle','self_cycle',
           'internal_cycle','hidden17','upper_producer','dma_off')
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                for name in (cases if width==16 else ('hidden1','visible')):
                    m=RuntimeRetiredCleanup(width,relay,image=view,info=info,db=True)
                    m.select_bank()
                    m.set_schedule((7,7,7))
                    m.token_budget=4000000
                    assert m.token('aga sprite',10,16,200,1)==-206
                    assert m.sampled==[7,7,7]
                    assert m.rl(prior.PAIR)==10 and m.rl(ROOT)==6
                    assert m.rl(logic.JOURNAL)==width and not m.rl(logic.READY)
                    assert m.rb(f.GFX+166)==0xfd and not m.rl(f.VP+20)
                    assert m.new_caches[-1] in m.freed_caches
                    del m.schedule
                    m.frame_model=True
                    # A disjoint 17*64-byte modeled foreign tail area.
                    nodes=[w.TAIL+64*i for i in range(17)]
                    m.u.mem_write(nodes[0],bytes(17*64))
                    count={'none':0,'hidden16':16,'hidden17':17,
                           'late_visible':2,'internal_cycle':3}.get(name,1)
                    for i in range(count):
                        m.l(nodes[i],nodes[i+1] if i+1<count else 0)
                        m.w(nodes[i]+32,0x2000)
                    m.l(f.VP,nodes[0] if count else 0)
                    if name=='visible':m.w(nodes[0]+32,0)
                    elif name=='late_visible':m.w(nodes[1]+32,0)
                    elif name=='odd':m.l(f.VP,nodes[0]+1)
                    elif name=='unmapped':m.l(f.VP,0x50000000)
                    elif name=='overflow':m.l(f.VP,0xfffffffe)
                    elif name=='head_cycle':m.l(nodes[0],f.VP)
                    elif name=='self_cycle':m.l(nodes[0],nodes[0])
                    elif name=='internal_cycle':m.l(nodes[2],nodes[1])
                    elif name in ('upper_producer','dma_off'):
                        cpr=m.rl(f.VIEW+4);lof=m.rl(f.GFX+50)
                        length=m.rw(cpr+8)
                        assert m.rl(lof+4*(length-1))==0xfffffffe
                        m.l(lof+4*(length-1),
                            0x01280020 if name=='upper_producer' else 0x00960020)
                        m.l(lof+4*length,0xfffffffe);m.w(cpr+8,length+1)
                    foreign=bytes(m.u.mem_read(nodes[0],17*64))
                    head=m.rl(f.VP)
                    low=m.bodies(),dict(m.live)
                    records=m.upper_snapshot();upper=dict(m.upper)
                    before=bytes(m.u.mem_read(SPR,len(m.sprite_bytes)))
                    at=min(m.selection_writes)-SPR
                    assert before[at:at+12]==pack('>3I',prior.AMOS,29,m.CELL)
                    writes_before=len(m.selection_writes)
                    rc=m.token('aga sprite bank free',29)
                    expected=int(name in ('none','hidden1','hidden16'))
                    print('M19_HIDDEN_RETIRED_TAIL_CASE',width,relay,name,rc,
                          'root',m.rl(ROOT),'mask',m.rb(f.GFX+166),
                          'released',m.released_upper,flush=True)
                    assert rc==expected
                    assert m.rl(prior.PAIR)==10 and m.rl(logic.JOURNAL)==width
                    assert not m.rl(logic.READY) and not m.rl(f.VP+20)
                    assert (m.bodies(),m.live)==low
                    assert m.rl(f.VP)==head
                    assert bytes(m.u.mem_read(nodes[0],17*64))==foreign
                    assert m.sprite_bytes==before[:at]+bytes(12)+before[at+12:]
                    assert m.selection_writes[writes_before:]==[SPR+at,SPR+at+4,SPR+at+8]
                    if expected:
                        assert m.rl(ROOT)==0 and not m.upper
                        assert m.rb(f.GFX+166)==1
                        assert set(m.released_upper)==set(range(2,8))
                    else:
                        assert m.rl(ROOT)==6 and m.upper_snapshot()==records
                        assert m.upper==upper and m.rb(f.GFX+166)==0xfd
                        assert not m.released_upper
                    m.check_source();n+=1
    print('M19_HIDDEN_RETIRED_TAIL_TARGETED_PASS',n,flush=True)
    # op11 is shared: unchanged single-head upper operations and DB
    # must also remain valid on the source-only delta. Native AMOS
    # qualification and broader linked-tail operation tests are separate.
    qualify_retired_upper(view,info)
    qualify_retired_db(view,info)



class PaletteScanFault(RasterRetryABK):
    """Inject a forbidden MOVE after the last pre-publication wait."""
    def call(self,u,address,size,user):
        result=super().call(u,address,size,user)
        if (getattr(self,'scan_fault',False) and self.mutation
                and address==f.GFX-270 and self.rl(prior.PAIR)==4
                and self.rl(logic.READY)==3 and not self.scan_fault_seen):
            # Last register in the first full group; the fast helper
            # must refuse the group and the original DMA guard must run.
            lof=self.rl(f.GFX+50)
            at=lof+4*(6+1+31)
            assert self.rl(at)>>16==0x1be
            self.l(at,0x00960020)
            self.scan_fault_seen=True
        return result


def qualify_palette_scan(source_root,candidate):
    """Actual linked helper and full public first-low path on MC68020."""
    from pathlib import Path
    _,_,view,info=candidate
    assert info['palette_scan_fast'] and info['hidden_retired_tail']
    abk=(Path(source_root)/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes()
    palette=captured_palette_moves(source_root)
    helper_cases=0
    with prior.v14_addresses():
        for relay in (False,True):
            m=PaletteScanFault(16,relay,image=view,info=info,abk=abk,late=False)
            m.palette_moves=palette
            m.scan_fault=False
            m.observe_scan_work()
            m.select_bank()
            m.set_schedule((0,1))
            upper=m.upper_snapshot()
            assert m.token('aga sprite',7,16,200,25)==1
            assert m.sampled==[0,1] and not m.schedule
            assert m.upper_snapshot()==upper and m.rl(R1+96)==7
            m.check_cache(R1,25)
            assert len(m.scan_work)==1,m.scan_work
            count,instructions=m.scan_work[0]
            print('M19_PALETTE_SCAN_WORK',relay,'parent',30519,
                  'optimized',(count,instructions),flush=True)
            assert count==538 and 0<instructions<30519//2
            m.check_source()
            # Call the exact appended helper at its linked LIFE offset.
            # Every one of the 32 register positions must reject a
            # foreign pointer, odd WAIT/SKIP opcode or DMA clear.
            u=m.u
            entry=m.regions[1][0]+info['palette_group_offset']
            good=[((0x180+2*i)<<16)|(i*199&65535) for i in range(32)]
            def run(words,expected):
                u.mem_write(logic.WORK,pack('>32I',*words))
                m.l(f.STACK,f.STOP)
                u.reg_write(UC_M68K_REG_SR,0x2000)
                u.reg_write(UC_M68K_REG_A7,f.STACK)
                u.reg_write(A[0],logic.WORK)
                keep={reg:u.reg_read(reg) for reg in D+A if reg!=D[1]}
                u.emu_start(entry,f.STOP,count=150)
                assert u.reg_read(UC_M68K_REG_PC)==f.STOP
                assert u.reg_read(UC_M68K_REG_A7)==f.STACK+4
                assert u.reg_read(D[1])==expected
                assert all(u.reg_read(reg)==v for reg,v in keep.items())
            run(good,1);helper_cases+=1
            for i in range(32):
                for invalid in (0x01200000,0x01810001,0x00960020):
                    words=list(good);words[i]=invalid
                    run(words,0);helper_cases+=1
            m=PaletteScanFault(16,relay,image=view,info=info,abk=abk,late=False)
            m.palette_moves=palette
            m.scan_fault=True;m.scan_fault_seen=False
            m.select_bank();m.set_schedule(())
            upper=m.upper_snapshot()
            rc=m.token('aga sprite',7,16,200,25)
            assert m.scan_fault_seen and rc==-211
            assert not m.sampled and not m.patch_writes
            assert m.rl(ROOT)==6 and m.upper_snapshot()==upper
            m.check_source()
    print('M19_PALETTE_SCAN_TARGETED_PASS',helper_cases,4,flush=True)
    # All public acquisition/mutation widths, two AP20 relocations,
    # including short lists and original release paths on the delta.
    qualify_public_bank(view,info)
    qualify_mutations(view,info)


def require_native_first_publication(source_root,candidate):
    """Functional blocker, not another expected-refusal PASS.

    WinUAE Runtime on the exact alpha.17 reached the first late branch
    with D0=18, D1=6; it subsequently exhausted all three attempts.
    History VPOS after Enable was 18/14/14. Only the FIRST D0 value
    was separately read. The two 14 samples below are a representative
    delayed schedule, not claimed as separately measured return values.
    A second read in the SAME frame advances to 19, rather than replaying
    the next attempt's 14. This preserves post-write monotonicity checks
    when testing a future successful publication protocol.
    All native guards execute. No threshold, palette or DMA proof is
    bypassed. The old image MUST fail the publication requirement.
    A future fix must satisfy this check AND the producer/DMA lifetime
    model appropriate to its new publication protocol.
    """
    from pathlib import Path
    _,_,view,info=candidate
    abk=(Path(source_root)/'tests/current/AGSP_HOTSPOT_TEST.ABK').read_bytes()
    palette=captured_palette_moves(source_root)
    results=[]
    class NativeDeadline(PaletteScanFault):
        def call(self,u,address,size,user):
            if getattr(self,'native_clock',False) and self.mutation:
                if address==f.GFX-270 and self.native_read:
                    self.native_read=False
                    self.native_next=14
                elif address==f.GFX-384:
                    self.schedule=[self.native_next]
                    self.native_next+=1
                    self.native_read=True
            return super().call(u,address,size,user)
    with prior.v14_addresses():
        for relay in (False,True):
            m=NativeDeadline(16,relay,image=view,info=info,abk=abk,late=False)
            m.palette_moves=palette
            m.scan_fault=False
            m.select_bank()
            m.set_schedule(())
            m.native_read=False
            m.native_next=18
            m.native_clock=True
            upper=m.upper_snapshot()
            rc=m.token('aga sprite',7,16,200,25)
            assert m.upper_snapshot()==upper
            m.check_source()
            results.append((relay,rc,list(m.sampled),len(m.patch_writes)))
            print('M19_NATIVE_FIRST_PUBLICATION',results[-1],flush=True)
    assert all(rc==1 for _,rc,_,_ in results),(
        'Native first-exclusive publication remains blocked; '
        'expected public RC=1, do not classify clean refusal as functionality',results)


FINAL_CANDIDATE=None
COMBINED_CANDIDATE=None


def build(*args):
    global FINAL_CANDIDATE,COMBINED_CANDIDATE
    import os
    # The CI source-root intentionally restores a historical ASC for
    # reconstruction. Only the original checkout contains diagnostic V2.
    # Run this inexpensive check before any assembly or CPU regression.
    check_runtime_palette_contract(os.environ.get('GITHUB_WORKSPACE',args[3]))
    image,meta,view,info=dispatch.build(*args)
    assert not meta['installable'] and not meta['public_sprite_dispatch']
    # Audit the exact source-only parent and prospective single campaign
    # before the long CPU regression suites. No binary/ASC export here.
    import m19_s3a3_alpha15_receipt as alpha15
    alpha15.preview(image,meta,args[3])
    rollback=qualify_first_low_rollback(args[0],args[3],(image,meta,view,info))
    FINAL_CANDIDATE=qualify_raster_retry(args[0],args[3],rollback)
    characterize_first_low_late(view,info,args[3])
    _,_,fixed_view,fixed_info=FINAL_CANDIDATE
    characterize_runtime_retired_cleanup(fixed_view,fixed_info)
    hidden=dispatch.link_hidden_retired_tail(args[0],args[3],FINAL_CANDIDATE)
    from m19_s3a3_raster_retry_source import link_palette_scan
    optimized=link_palette_scan(args[0],args[3],rollback,hidden)
    qualify_palette_scan(args[3],optimized)
    require_native_first_publication(args[3],optimized)
    qualify_hidden_retired_cleanup(args[0],args[3],FINAL_CANDIDATE,fixed=optimized)
    # Replay every remaining linked suite on the exact combined image.
    # The helpers above already exercised public bank/mutation and
    # retired upper/DB on this same image; do not repeat those four.
    qualify_raster_retry(args[0],args[3],rollback,candidate=optimized)
    _,_,fixed_view,fixed_info=optimized
    qualify_focus_return(fixed_view,fixed_info)
    qualify_bob_swap(fixed_view,fixed_info)
    qualify_public_db(fixed_view,fixed_info)
    qualify_upper_attached(fixed_view,fixed_info)
    qualify_public_attached(fixed_view,fixed_info)
    qualify_public_rearm(fixed_view,fixed_info)
    qualify_rearm(fixed_view,fixed_info)
    qualify_upper_moves(fixed_view,fixed_info)
    qualify_upper_frames(fixed_view,fixed_info)
    qualify_upper_retire(fixed_view,fixed_info)
    qualify_upper_acquire(fixed_view,fixed_info)
    COMBINED_CANDIDATE=optimized
    # query.main now exercises all inherited query/mode/close/lease/
    # frame/owner/backend regressions on this exact optimized image.
    return optimized

if __name__=='__main__':
    query.source.build=build
    query.main()
    from m19_s3a3_alpha16_test_receipt import export_test_candidate,preview_combined_candidate
    preview_combined_candidate(COMBINED_CANDIDATE)
    # Keep the existing alpha.16 receipt historical; never export the
    # combined candidate or replace the active delivery automatically.
    export_test_candidate(FINAL_CANDIDATE)
