#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact relocated native routes, bank stamps, epoch, ABI and metadata canaries."""
from pathlib import Path
from struct import pack,unpack_from
from itertools import product
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.m68k_const import UC_CPU_M68K_M68020, UC_M68K_REG_PC, UC_M68K_REG_SR
from compiler_relocation import unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from audit_ap20 import walk_tokens
from test_m21_g3a_banks_cpu import BASE,PUB,STUB,STATE,OWNER,AMOS,STACK,A,D
from amos_main_abi import main_index
from amos_link_test_support import main_table,relocate
from m19_p0a_multi_bob_abk import _build,pack_pixels

EX=0x10000
GFX=0x14000
ARGS=0xb0000
HEAD=0xb1000
BANKS={28:0xc0018,29:0xc1018}
INVALID=-32769
NAMES=('aga bob','aga bob off','aga x bob','aga y bob','aga i bob','aga bob bank free','aga bob draw','aga bob clear','aga bob update')
def run(image):
    t,p,_=unpack_ap20(image)
    entries={}
    for r in walk_tokens(t):
        if r['name'] in NAMES and r['signature']:
            idx=r['instruction'] if r['signature'].startswith('I') else r['function']
            entries[r['name']]=(r['signature'],unpack_from('>H',p[idx],4)[0])
    assert len(entries)==len(NAMES)
    cases=0
    for layout,l1,l2 in product(('runtime','direct'),(2,4),(2,4)):
        m=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        m.ctl_set_cpu_model(UC_CPU_M68K_M68020);m.mem_map(0,0x100000)
        put=lambda a,*v:m.mem_write(a,pack('>'+'I'*len(v),*(x&0xffffffff for x in v)))
        get=lambda a,n:bytes(m.mem_read(a,n))
        table,_=main_table(m)
        m.mem_write(BASE,p[250]);m.mem_write(PUB,relocate(p[280],PUB,{},m))
        put(4,EX);m.mem_write(EX+0x128,pack('>H',2))
        put(AMOS+456,STATE);put(STATE+64926,OWNER)
        put(AMOS+0x5ea,HEAD);put(OWNER,3);put(OWNER+540,PUB+42);put(OWNER+548,GFX);put(OWNER+552,AMOS)
        put(OWNER+96,1,7,1);put(OWNER+180,1);put(OWNER+572,l1,l2)
        depth=max(l1,l2)
        for n in range(2):
            bmp=0xd0000+n*0x80; planes=[0xd1000+n*0x10000+i*0x1000 for i in range(depth)]
            m.mem_write(bmp,pack('>HHBBH',4,16,0,depth,0));put(bmp+8,*planes)
            put(OWNER+108+36*n,bmp,32,16,depth,4,16,64,7,1)
            for ptr in planes:m.mem_write(ptr,bytes([0xa5+n])*64)
        m.mem_write(OWNER+2908,b'ENDGUARD')
        for n,ptr in BANKS.items():
            raw=_build((pack_pixels(1,16,2,l1,bytes([1])*32),),1)
            m.mem_write(ptr-24,pack('>IIIHH8s',0,len(raw)+16,n,1,0,b'AGABOBS ')+raw)
        live=dict(BANKS)
        events=[]
        def service(m,addr,size,_):
            if addr==table[main_index('Bnk.GetAdr')]:
                n=m.reg_read(D[0]);m.reg_write(A[0],live.get(n,0));m.reg_write(A[1],0)
            elif addr==EX-534:m.reg_write(D[0],1)
            else:raise AssertionError(hex(addr))
        for addr in (table[main_index('Bnk.GetAdr')],EX-534):
            m.mem_write(addr,b'\x4e\x75');m.hook_add(UC_HOOK_CODE,service,begin=addr,end=addr)
        def select(n):
            put(BASE+8354,n,BANKS[n],HEAD)
        def call(name,args=(),want=None,mono=False):
            sig,o=entries[name];ins=sig.startswith('I')
            blob=pack('>HhHH',0x6100,BASE-STUB-2,o,0x4e75) if layout=='runtime' else pack('>HIHH',0x4eb9,BASE,o,0x4e75)
            m.mem_write(STUB,blob);stop=STUB+len(blob)-2
            for i,r in enumerate(A+D):m.reg_write(r,0x12340000+i)
            m.reg_write(UC_M68K_REG_SR,0);m.reg_write(A[5],AMOS);m.reg_write(A[7],STACK);m.reg_write(A[3],ARGS)
            for i,arg in enumerate(reversed(args[:-1])):put(ARGS+i*4,arg)
            if args:m.reg_write(D[3],args[-1]&0xffffffff)
            keep={r:m.reg_read(r) for r in D+A[:7]}
            target=BASE+len(DISPATCH_V2)+o if mono else stop
            m.emu_start(STUB,target,count=200000)
            assert m.reg_read(UC_M68K_REG_PC)==target,(name,layout,hex(m.reg_read(UC_M68K_REG_PC)),hex(target))
            assert m.reg_read(A[7])==STACK-(4 if mono else 0)
            for r,v in keep.items():
                if not mono and r==A[3]:v+=4*max(0,len(args)-1)
                if not mono and not ins and r in (D[2],D[3]):v=0 if r==D[2] else want&0xffffffff
                assert m.reg_read(r)==v,(name,layout,r,hex(m.reg_read(r)),hex(v))
        def xyz(i,x,y,j=1):
            for name,v in zip(NAMES[2:5],(x,y,j)):call(name,(i,),v)
        def inval(i):xyz(i,INVALID,INVALID,INVALID)
        def notify():
            cb=unpack_from('>I',get(AMOS+468,4))[0];assert cb
            m.reg_write(A[5],AMOS);m.reg_write(A[7],STACK);put(STACK,0xf0000)
            m.emu_start(cb,0xf0000,count=1000)
            assert m.reg_read(A[7])==STACK+4,(hex(cb),hex(m.reg_read(A[7])),hex(m.reg_read(UC_M68K_REG_PC)))
        def snapshot():return get(OWNER+860,2048)
        before=get(0xd0000,0x20000)
        inval(1);select(28)
        for i in range(1,65):
            select(28 if i%2 else 29)
            call('aga bob',(i,-i,i,1));xyz(i,-i,i)
        old=snapshot()
        for arg in ((0,1,2,1),(65,1,2,1),(1,-32769,2,1),(1,1,32768,1),(1,1,2,2),(1,1,2,0)):
            call('aga bob',arg);assert snapshot()==old,arg
        select(28);call('aga bob',(1,-32768,32767,1));xyz(1,-32768,32767)
        put(OWNER+104,2);call('aga bob',(1,99,99,1));xyz(1,-32768,32767)
        call('aga bob off',(3,));inval(3);call('aga bob off',(3,));inval(3)
        call('aga bob bank free',(28,));inval(1);xyz(2,-2,2)
        assert not any(snapshot()[i*32:i*32+2]!=bytes(2) for i in range(0,64,2))
        assert get(BASE+8354,12)==bytes(12)
        put(OWNER+104,1);select(28);call('aga bob',(1,10,20,1));xyz(1,10,20)
        # Reused exact address/generation after notification is still rejected.
        notify();inval(1);inval(2)
        select(28);call('aga bob',(1,30,40,1));xyz(1,30,40)
        del live[28];inval(1);live[28]=BANKS[28]
        # Non-notified header shrink fails stamp verification.
        put(BANKS[28]-20,48);inval(1)
        for name in NAMES[-3:]:call(name,(),0)
        assert get(OWNER+2908,8)==b'ENDGUARD' and before==get(0xd0000,0x20000)
        put(STATE+64926,0)
        for name in NAMES:
            args=(1,2,3,1) if name=='aga bob' else () if name in NAMES[-3:] else (1,)
            call(name,args,mono=True)
        cases+=1
    print('M21_G5B1_CPU_PASS',cases,'layout/depth combinations, 64 slots, epoch, selective free, ABI, canary and unchanged pixels')

def run_integration(image):
    from test_m21_g5a1_cpu import Machine as Parent,db
    from test_hwarf_dpf2b_cpu import AMOS
    class Machine(Parent):
        extra_entries=Parent.extra_entries+NAMES
    for layout,l1,l2 in product(('runtime','direct'),(2,4),(2,4)):
        q=Machine(image,layout,l1,l2,81,69)
        q.invoke('aga double buffer')
        q.invoke('aga blit fill',(2,3,7,5,(1<<l1)-1))
        for bank in (28,29):
            q.invoke('aga bob bank',(bank,))
            q.invoke('get aga bob',(1,2,3,34,10))
        before=q.pages();allocs=q.chip_allocs
        for n in (28,29):
            q.invoke('aga bob bank',(n,));q.invoke('aga bob',(n,-n,n,1))
        q.invoke('aga x bob',(28,),-28)
        q.invoke('aga y bob',(29,),29)
        q.invoke('aga i bob',(29,),1)
        q.invoke('aga bob bank free',(28,))
        q.invoke('aga x bob',(28,),INVALID);q.invoke('aga x bob',(29,),-29)
        q.invoke('aga bob off',(29,));q.invoke('aga i bob',(29,),INVALID)
        assert q.pages()==before and q.chip_allocs==allocs and not q.vec
        q.invoke('aga screen close')
        assert q.context_freed and not q.get(AMOS+468)
    print('M21_G5B1_INTEGRATION_PASS 8 layout/depth pairs')

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('image',type=Path);p.add_argument('--integration',action='store_true');a=p.parse_args()
    image=a.image.read_bytes();run(image)
    if a.integration:run_integration(image)
