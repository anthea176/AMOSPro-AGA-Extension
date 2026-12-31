#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact AP20 runtime/direct route and native registry release with OS stubs."""
from itertools import product
from pathlib import Path
from struct import pack
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.m68k_const import UC_CPU_M68K_M68020, UC_M68K_REG_PC, UC_M68K_REG_SR
from compiler_relocation import unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from test_m21_g3a_banks_cpu import BASE,PUB,STUB,STATE,OWNER,AMOS,STACK,A,D

EX,GFX,ROOT,N1,N2,C1,C2,HEAD=0x10000,0x14000,BASE+18124,0xc0000,0xc0100,0xc2000,0xc3000,0xd0000
SHADOW,VAR=BASE+8354,BASE+44144

def run(image):
    _,p,_=unpack_ap20(image)
    assert p[245][:6]==bytes.fromhex('fe3100faefe2')
    cases=0
    for layout,case in product(('runtime','direct'),('first','second','last','absent','invalid','large','foreign','cookie','non_chip','foreign_variant','foreign_shadow','no_gfx','mono','wrong_context','repeat','other_selected')):
        m=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        m.ctl_set_cpu_model(UC_CPU_M68K_M68020);m.mem_map(0,0x100000)
        m.mem_write(BASE,p[250]);m.mem_write(PUB,p[280])
        def put(a,*v):m.mem_write(a,pack('>'+'I'*len(v),*v))
        def get(a,n):return bytes(m.mem_read(a,n))
        put(4,EX);m.mem_write(EX+0x128,pack('>H',2))
        put(AMOS+456,STATE);put(AMOS+0x5ea,HEAD)
        put(STATE+64926,0 if case=='mono' else OWNER)
        put(OWNER,2 if case=='wrong_context' else 3)
        put(OWNER+540,PUB+42);put(OWNER+548,0 if case=='no_gfx' else GFX)
        put(OWNER+552,AMOS);put(OWNER+628,1);put(OWNER+192,1)
        put(ROOT,AMOS+4 if case=='foreign' else AMOS,N1)
        put(N1,0 if case=='last' else N2,10,C1,128,0xd2000,1,0x1234 if case=='cookie' else 0x43484950,1)
        put(N2,0,11,C2,128,0xd3000,1,0x43484950,1)
        bank={'second':11,'absent':12,'invalid':4,'large':65536}.get(case,10)
        chosen=11 if case=='other_selected' else 10
        put(SHADOW,chosen,0xd2000,HEAD+4 if case=='foreign_shadow' else HEAD)
        put(VAR,AMOS+4 if case=='foreign_variant' else 0)
        b=pack('>HhHH',0x6100,BASE-STUB-2,0xefe2,0x4e75) if layout=='runtime' else pack('>HIHH',0x4eb9,BASE,0xefe2,0x4e75)
        m.mem_write(STUB,b)
        stop=STUB+(6 if layout=='runtime' else 8)
        events=[]
        def hook(m,addr,size,_):
            if addr==EX-534:
                arg=m.reg_read(A[1]);events.append(('Type',arg));m.reg_write(D[0],0 if case=='non_chip' else 2)
            elif addr==EX-690:events.append(('Free',m.reg_read(A[1])))
            elif addr==GFX-228:events.append(('Wait',0))
        for addr in [EX-534,EX-690,GFX-228]:
            m.mem_write(addr,b'\x4e\x75');m.hook_add(UC_HOOK_CODE,hook,begin=addr,end=addr)
        for i,r in enumerate(A+D):m.reg_write(r,0x12340000+i)
        m.reg_write(UC_M68K_REG_SR,0);m.reg_write(A[5],AMOS);m.reg_write(A[7],STACK);m.reg_write(D[3],bank)
        keep={r:m.reg_read(r) for r in D+A[:7]}
        before=(get(ROOT,8), get(N1,32),get(N2,32),get(SHADOW,12),get(VAR,4+64*64),get(OWNER,624),get(OWNER+628,232))
        if case=='mono':
            target=BASE+len(DISPATCH_V2)+0xefe2
            m.emu_start(STUB,target,count=1000)
            assert m.reg_read(UC_M68K_REG_PC)==target and m.reg_read(A[7])==STACK-4
        else:
            m.emu_start(STUB,stop,count=100000)
            assert m.reg_read(UC_M68K_REG_PC)==stop and m.reg_read(A[7])==STACK,case
            assert get(OWNER+624,4)==pack('>I',BASE+len(DISPATCH_V2))
        assert all(m.reg_read(r)==v for r,v in keep.items()),case
        assert get(VAR,4+64*64)==before[4] and get(OWNER,624)==before[5] and get(OWNER+628,232)==before[6],case
        if case in ('first','second','last','repeat','other_selected'):
            node,chip=(N2,C2) if case=='second' else (N1,C1)
            assert events==[('Type',chip),('Type',chip+127),('Wait',0),('Free',chip),('Free',node)],(case,events)
            root=(0,0) if case=='last' else (AMOS,N1 if case=='second' else N2)
            assert get(ROOT,8)==pack('>II',*root)
            if case=='second':
                assert get(N1+4,28)==before[1][4:] and get(N1,4)==bytes(4)
            else:assert get(N2,32)==before[2]
            assert get(SHADOW,12)==(bytes(12) if bank==chosen else before[3])
            if case=='repeat':
                events.clear();snap=(get(ROOT,8),get(N2,32),get(SHADOW,12))
                m.emu_start(STUB,stop,count=100000)
                assert not events and snap==(get(ROOT,8),get(N2,32),get(SHADOW,12))
        else:
            assert (get(ROOT,8),get(N1,32),get(N2,32),get(SHADOW,12))==before[:4],case
            assert not any(e[0] in ('Wait','Free') for e in events),case
        cases+=1
    print('M21_G5A2_NATIVE_PASS',cases,'exact dispatcher/registry CPU cases')

def run_integration(image):
    # Real detached page fixture: public capture, lazy restage and close.
    from test_m21_g5a1_cpu import Machine as Parent, db
    from test_hwarf_dpf2b_cpu import AMOS
    from m19_p0a_multi_bob_abk import parse_payload
    class Machine(Parent):
        extra_entries=Parent.extra_entries+('aga bob bank free',)
    for layout,l1,l2 in product(('runtime','direct'),(2,4),(2,4)):
        q=Machine(image,layout,l1,l2,81,69)
        q.invoke('aga double buffer')
        q.invoke('aga blit fill',(2,3,7,5,(1<<l1)-1))
        for bank in (28,29):
            q.invoke('aga bob bank',(bank,))
            q.invoke('get aga bob',(1,2,3,34,10))
            q.invoke('make aga bob mask',(1,0))
        def payload(bank):
            n=q.find(bank)
            return bytes(q.m.mem_read(n+24,q.get(n+4)-16))
        original={n:payload(n) for n in (28,29)}
        for bank in (28,29):
            q.invoke('aga bob bank',(bank,))
            q.invoke('aga bob blit',(1,3,21))
        before=q.pages();changes=q.changes;allocs=q.chip_allocs
        vec=dict(q.vec)
        q.invoke('aga bob bank free',(28,))
        assert q.pages()==before and q.changes==changes
        assert len(set(vec)-set(q.vec))==2 and len(q.vec)==len(vec)-2
        assert original=={n:payload(n) for n in (28,29)}
        q.invoke('aga bob bank free',(28,))
        assert q.pages()==before and q.changes==changes
        q.invoke('aga bob blit',(1,3,21))
        assert q.chip_allocs==allocs
        q.invoke('aga bob bank free',(29,))
        assert not q.vec and q.pages()==before
        q.invoke('aga bob blit',(1,3,21),0)
        assert q.pages()==before and q.chip_allocs==allocs
        q.invoke('aga bob bank',(28,))
        img=parse_payload(original[28]).image(1)
        expected=q.expected(q.pages(),q.c(108),img,15,32)
        q.invoke('aga bob blit',(1,15,32))
        assert q.pages()==expected and q.chip_allocs==allocs+1
        q.invoke('aga playfield select',(2,));q.invoke('aga blit fill',(0,0,10,10,1))
        q.invoke('aga swap');assert q.c(192)==1
        before=q.pages();q.invoke('aga bob bank free',(28,))
        assert q.pages()==before and not q.vec and q.changes==changes
        q.invoke('aga bob blit',(1,0,0),0)
        q.invoke('aga playfield select',(1,));q.invoke('aga screen close')
        assert q.context_freed and not q.vec and not q.get(AMOS+468)
    print('M21_G5A2_INTEGRATION_PASS 8 layout/depth pairs')

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('image',type=Path)
    run(parser.parse_args().image.read_bytes())
