#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S2k-P2c exact source-built alpha.9 targeted Gate A.

Real existing BOBS context, identity, original image, hotspot and mode in
the Bob bridge fixture. Separate full public Sprite/Bob path on the exact
new AP20 image, with the six Bob callbacks explicitly modeled in the
Sprite OS fixture. The latter executes the actual bridge and resolver,
not a synthetic Bob witness. Neither is real Runtime/Compiler/WinUAE.
"""
import argparse,json,os
from itertools import product
from pathlib import Path
from struct import pack,unpack,unpack_from
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from compiler_relocation import GETP,RBSR,unpack_ap20
from build_m19_s2k_mixed_in_memory import build_mixed_collision,protected
from test_m19_s2k_sprite_gate_a import Col,cases as sprite_cases,sprite_view
from test_m19_s2k_native_collision_gate_a import descriptor
from test_m19_s2k_collision import sparse
from m19_s2k_collision import Image,view,collision,intersection,SCREEN,EMPTY
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_s1p1c_amos_bank_commit import CODE,AMOS
from test_m19_p2d_bob_auto_update_gate_a import AutoUpdateGateA
from test_m19_p1e_bank_edit_gate_a import snapshot
import test_m5_generic as bobabi
from m19_s2k_gate_identity import candidate_identity,protected_identity,receipt

MASK=0xffffffff
OUT=0x6b000
GUARD=b'\x9c'*16
CANARY=b'\xa7'*56


def bob_bridge_cases(image,info):
    """Use native P2d fixture callbacks at their original offsets."""
    _,parts,_=unpack_ap20(image)
    group=parts[info['bob_group']]
    AutoUpdateGateA.setUpClass()
    suite=AutoUpdateGateA()
    n=0
    for layout in ('interpreted','compiled'):
        m=suite.machine(layout)
        u=m.uc
        prefix=info['bob_prefix']
        at=info['bob_tail_start']
        base=m.entry-prefix
        # Each callback address must match the real source-emitted label,
        # rather than being installed from an arbitrary test pointer.
        labels={'CONTEXT':'p1c_context','IMAGE':'explicit_image_resolve_entry',
                'HOT':'p2a_pair_hotspot_entry','LOOKUP':'explicit_bank_lookup_entry',
                'MODE':'p2b_mode'}
        for k,label in labels.items():
            assert base+info['bob_callbacks'][k]==m.entry+m.labels[label]
        u.mem_write(base+at,group[at:])
        u.ctl_remove_cache(base+at,base+len(group))
        ctx=m.real_state+info['bob_context_delta']
        # The inherited Bob painter fixture is deliberately 65x45. Mixed
        # collision requires the 320x256 logical viewport. Change only
        # the read-only query's State dimensions, never the paint fixture.
        original_size=bytes(u.mem_read(m.real_state+12,8))
        assert unpack('>II',original_size)==(65,45)
        def resolve(ident,wide=True):
            if wide:
                u.mem_write(m.real_state+12,pack('>II',320,256))
            try:
                return resolve_current(ident)
            finally:
                u.mem_write(m.real_state+12,original_size)
        def resolve_current(ident):
            u.mem_write(OUT-16,GUARD+CANARY+GUARD)
            before=(snapshot(m),dict(m.variants),m.variant_allocations,
                    bytes(u.mem_read(ctx,1048)))
            for i,r in enumerate(bobabi.DR+bobabi.AR[:7]):
                u.reg_write(r,0x45000+32*i)
            u.reg_write(bobabi.DR[0],ident&MASK)
            u.reg_write(bobabi.AR[1],OUT)
            u.reg_write(bobabi.AR[5],bobabi.AMOS)
            keep={r:u.reg_read(r) for r in bobabi.DR[1:]+bobabi.AR[:7]}
            u.reg_write(UC_M68K_REG_SR,0x2000)
            u.reg_write(bobabi.AR[7],bobabi.STACK)
            m.put(bobabi.STACK,bobabi.STOP)
            u.emu_start(base+at,bobabi.STOP,count=30000000)
            assert u.reg_read(UC_M68K_REG_PC)==bobabi.STOP
            assert m.a(7)==bobabi.STACK+4
            assert all(u.reg_read(r)==v for r,v in keep.items())
            assert bytes(u.mem_read(OUT-16,16))==GUARD
            assert bytes(u.mem_read(OUT+56,16))==GUARD
            assert before==(snapshot(m),dict(m.variants),m.variant_allocations,
                            bytes(u.mem_read(ctx,1048)))
            return m.d(0),bytes(u.mem_read(OUT,56))
        # Wrong logical viewport must still fail before any descriptor write.
        assert resolve(1,wide=False)==(0,CANARY);n+=1
        for ident,mode in product((1,2),range(4)):
            assert m.flip(ident,mode)==1
            im=parse_payload(m.bank_payload(9+ident)).image(1)
            x,y=(5,7) if ident==1 else (9,11)
            expected=view(Image(im.width,im.height,int(im.mask is not None),im.mask or b''),
                          (x,y),(im.hotspot_x,im.hotspot_y),mode)
            rc,raw=resolve(ident)
            assert rc==1,(layout,ident,mode)
            got=unpack('>14I',raw)
            assert got==tuple(i&MASK for i in descriptor(expected,got[12]))
            if im.mask:
                assert any(p<=got[12] and got[12]+len(im.mask)<=p+s for p,s in m.chip_live.items())
                assert bytes(u.mem_read(got[12],len(im.mask)))==im.mask
            n+=1
        for ident in (0,-1,3,65):
            assert resolve(ident)==(0,CANARY);n+=1
    print('S2K_BOB_REAL_BRIDGE_MC68020_PASS',n,flush=True)


class Mixed(Col):
    def __init__(self,image,info,layout,w,version):
        super().__init__(image,info,layout,w,version)
        _,parts,_=unpack_ap20(image)
        s,b=info['sprite_group'],info['bob_group']
        i=info['sprite_mixed_entry']
        stub=parts[i]
        g,off=unpack_from('>HH',stub,2)
        assert parts[i-1]==GETP and stub[:2]==RBSR
        assert (g,off)==(s,info['sprite_mixed_at'])
        self.uc.mem_map(0x41000000,0x20000)
        self.bob_data=0x41018000
        self.bob_base=CODE+sum(map(len,parts[s:b])) if layout=='runtime' else 0x41000000
        self.uc.mem_write(self.bob_base,parts[b])
        site=CODE+info['mixed_site']
        assert self.read(site,8)==RBSR+pack('>HH',b,info['bob_at'])+b'\x4e\x75'
        target=self.bob_base
        if layout=='compiled':
            # AMOS Compiler LRou5: four-byte BSR to nearby absolute JMP
            # relay. This deliberately forces the out-of-range case.
            target=CODE+len(parts[s])
            assert abs(self.bob_base-site)>32767
            self.uc.mem_write(target,pack('>HI',0x4ef9,self.bob_base))
        disp=target-(site+2)
        assert -32760<disp<32760 and disp%2==0
        self.uc.mem_write(site,pack('>Hh',0x6100,disp))
        if layout=='runtime':
            self.mixed_pc=CODE-sum(map(len,parts[i:s]))
            public=pack('>Hh',0x6100,CODE-(self.mixed_pc+2))+stub[4:]
        else:
            self.mixed_pc=CODE-0x400+15*0x20
            public=pack('>HIH',0x4eb9,CODE,off)+b'\x4e\x75'
        self.uc.mem_write(self.mixed_pc,public)
        self.bob_ctx=self.get(AMOS+456)+info['bob_context_delta']
        self.bob_addresses={k:self.bob_base+v for k,v in info['bob_callbacks'].items()}
        self.bob_addresses['IDENTITY']=self.get(AMOS+456)+info['identity_delta']
        for k,p in self.bob_addresses.items():
            self.uc.hook_add(UC_HOOK_CODE,self.bob_callback,user_data=k,begin=p,end=p)
        self.bob_visits=0
        self.bob_active=True
        self.bob_drift=False
        self.bob_reads=0
        self.bob_mode=0
        self.bob_x,self.bob_y=80,80
        self.bob_hot=(3,-2)
        self.bob_global,self.bob_local=EMPTY,EMPTY
        self.bob_image=Image(17,9,0,b'')
        self.bob_setup()

    def bob_setup(self):
        im=self.bob_image
        self.uc.mem_write(self.bob_ctx,pack('>II',AMOS,0)+bytes(1040))
        self.uc.mem_write(self.bob_ctx+8,pack('>4i',*self.bob_global))
        self.uc.mem_write(self.bob_ctx+8+16*17,pack('>4i',*self.bob_local))
        self.uc.mem_write(self.bob_data,bytes(2*im.plane)+im.data)

    def bob_callback(self,u,address,size,k):
        # Explicit model boundary: independent native bridge fixture above
        # uses actual BOBS callbacks. Here check the exact private ABI and
        # lifetime of the Sprite borrow during every callback.
        assert self.named and self.get(self.named+72) and self.get(self.named+40)==self.task
        assert u.reg_read(UC_M68K_REG_A5)==AMOS
        self.bob_visits+=1
        d0=u.reg_read(UC_M68K_REG_D0)
        a0=u.reg_read(UC_M68K_REG_A0)
        a1=u.reg_read(UC_M68K_REG_A1)
        assert k!='LOOKUP','hotspot callback is independently modeled'
        if k=='CONTEXT':
            u.reg_write(UC_M68K_REG_A0,self.bob_ctx)
        elif k=='IDENTITY':
            self.bob_reads+=1
            ok=self.bob_active and d0==17
            if ok:
                x=self.bob_x+int(self.bob_drift and self.bob_reads==2)
                u.mem_write(a1,pack('>IIiiII',10,1,x,self.bob_y,1,0))
            u.reg_write(UC_M68K_REG_D3,int(ok))
        elif k=='IMAGE':
            assert d0==1 and u.reg_read(UC_M68K_REG_D3)==10
            im=self.bob_image
            mask=self.bob_data+2*im.plane if im.n else 0
            u.mem_write(a1,pack('>9I',self.bob_data,mask,im.w,im.h,im.stride,
                                 2,im.plane,self.bob_data,(2+im.n)*im.plane))
            u.reg_write(UC_M68K_REG_D3,1)
        elif k=='HOT':
            assert u.reg_read(UC_M68K_REG_A4)==self.bob_addresses['LOOKUP']
            assert self.read(a0,60)==self.read(a0+60,60)
            u.mem_write(a1,pack('>4h',*self.bob_hot,*self.bob_hot))
            u.reg_write(UC_M68K_REG_D3,1)
        elif k=='MODE':
            # P2b mode returns zero for an unused slot, before the
            # identity callback rejects an inactive Bob. Validate the
            # requested ID, not the sole live ID in this fixture.
            assert d0==self.bob_query_id and 1<=d0<=64
            u.reg_write(UC_M68K_REG_D3,self.bob_mode if d0==17 else 0)
        else:
            raise AssertionError(k)
        sp=u.reg_read(UC_M68K_REG_A7)
        u.reg_write(UC_M68K_REG_PC,self.get(sp))
        u.reg_write(UC_M68K_REG_A7,sp+4)

    def query(self,s,b,mode):
        before=self.witness()
        state=self.read(self.bob_ctx,1048)
        source=self.read(self.bob_data,(2+self.bob_image.n)*self.bob_image.plane)
        self.bob_reads=0
        self.bob_query_id=b
        r=self.invoke_any(self.mixed_pc,mode,(b,s))
        assert self.witness()==before
        assert self.read(self.bob_ctx,1048)==state
        assert self.read(self.bob_data,len(source))==source
        return r-(1<<32) if r&0x80000000 else r

    def bob_view(self):
        clip=SCREEN
        for q in (self.bob_global,self.bob_local):
            if q!=EMPTY:clip=intersection(clip,q)
        return view(self.bob_image,(self.bob_x,self.bob_y),self.bob_hot,self.bob_mode,clip)

    def check_mixed(self,av):
        bv=self.bob_view()
        for q in (0,1):
            assert self.query(17,17,q)==collision(av,bv,q),(av.rect,bv.rect,q)
            assert self.bob_reads==2


def mixed_cases(image,info,layout):
    count=0
    for w,version in product((16,32,64),(39,40)):
        m=Mixed(image,info,layout,w,version)
        assert m.query(17,17,0)==-1
        assert m.sprite5(n=17,image=1,layer=1,x=80,y=80)==1
        for n in (0,1):
            m.bob_image=(Image(17,9,0,b'') if not n else
                         sparse(17,9,1,[(0,0,0),(0,16,8),(0,5,3)]))
            for sm,bm in product(range(4),repeat=2):
                assert m.flip(17,sm)==1
                m.bob_mode=bm
                for x,y in ((80,80),(85,78),(80+w,80),(319,255),(-200,80)):
                    m.bob_x,m.bob_y=x,y
                    m.bob_setup()
                    m.check_mixed(sprite_view(m.payload,1,80,80,sm))
                    count+=2
        m.bob_x,m.bob_y=80,80
        m.bob_mode=3
        m.bob_global=(75,75,93,90)
        m.bob_local=(78,77,86,85)
        m.bob_setup()
        av=sprite_view(m.payload,1,80,80,3)
        assert m.limits(17,78,79,3,2)==1
        m.check_mixed(av)
        assert m.flip(17,3)==1
        m.check_mixed(sprite_view(m.payload,1,80,80,3,(78,79,81,81)))
        for args in ((0,17,0),(17,0,1),(17,65,0),(17,18,0),(17,17,2),(17,17,-1)):
            assert m.query(*args)==-1
            count+=1
        m.bob_drift=True
        assert m.query(17,17,1)==-1
        m.bob_drift=False
        m.bob_active=False
        assert m.query(17,17,0)==-1
        m.bob_active=True
        # A published invisible Sprite still validates both objects.
        assert m.limits(0,500,0,1,1)==1 and m.flip(17,3)==1
        assert m.query(17,17,1)==0
        m.bob_active=False
        assert m.query(17,17,1)==-1
        m.bob_active=True
        # Original Sprite cache remains usable after Erase.
        m.erase()
        assert m.query(17,17,0)==0
        assert m.off(17)==1
        assert m.query(17,17,0)==-1
        m.close()
        count+=10
    print('S2K_MIXED_PUBLIC_MC68020_PASS',layout,count,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--historical',required=True,type=Path)
    p.add_argument('--suite',required=True,choices=('link','bob','runtime','compiled'))
    p.add_argument('--receipt',type=Path)
    a=p.parse_args()
    for k in ('AGSP_GET_BIN','AGSP_PUBLISH_BIN','AGSP_PIPELINE_BIN'):
        os.environ[k]=str(a.historical)
    before=protected()
    protected_before=protected_identity()
    image,info=build_mixed_collision(a.vasm)
    candidate_identity(image,info)
    print('S2K_MIXED_BUILT '+json.dumps(info,sort_keys=True),flush=True)
    if a.suite=='link':
        again,meta=build_mixed_collision(a.vasm)
        assert image==again and info==meta
    elif a.suite=='bob':
        bob_bridge_cases(image,info)
    else:
        sprite_cases(image,info,a.suite)
        mixed_cases(image,info,a.suite)
    assert protected()==before
    receipt(a.receipt,'targeted-'+a.suite,image,info,protected_before)
    print('S2K_MIXED_TARGETED_SUITE_PASS',a.suite,info['sha256'],flush=True)


if __name__=='__main__':
    main()
