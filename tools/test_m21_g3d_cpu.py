#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact relocated Batch dispatch, CPU pixel oracle, modeled AMOS/Exec/Gfx."""
from itertools import product
from struct import pack,unpack_from
from pathlib import Path
import argparse
from test_m21_g3c2_cpu import Machine as Parent, bank, FICON, db, oracle
from test_hwarf_dpf2b_cpu import HEAD
from m19_g5_agapic_test_support import encode_image,decode_image,paint
from build_m21_g3d_in_memory import build

BATCH='aga bob batch'
PIC=10; ICON=11; DESC=12
NODES={PIC:0xe00000,ICON:0xe10000,DESC:0xe20000}
GUARD=b'G3D-bank-guard'
def descriptor(records):
    return pack('>4sHHII',b'BOB1',1,20,len(records),0)+b''.join(
        pack('>iiIIHH',y,x,b,i,k,m) for y,x,b,i,k,m in records)

class Machine(Parent):
    def __init__(self,image,layout,*args):
        super().__init__(image,layout,*args)
        idx=207;g,o=unpack_from('>HH',self.parts[idx],2)
        assert (g,o)==(249,0)
        base=0xf60000;pc=base-0x6000+idx*0x20
        self.m.mem_write(base,self.parts[g])
        stub=pack('>HhHH',0x6100,base-pc-2,o,0x4e75) if layout=='runtime' else pack('>HIHH',0x4eb9,base,o,0x4e75)
        self.m.mem_write(pc,stub);self.entries[BATCH]=(pc,'00,0')
        self.bank_nodes={}
    def setup(self,banks):
        self.bank_nodes={}
        n=0
        for num,(raw,name,flags) in banks.items():
            at=NODES[num]
            self.m.mem_write(at,pack('>IIIHH8s',n,len(raw)+16,num,flags,0,name)+raw+GUARD)
            self.bank_nodes[num]=(at,24+len(raw)+len(GUARD))
            n=at
        self.put(HEAD,n)
    def bank_snapshot(self):
        return {num:bytes(self.m.mem_read(at,n)) for num,(at,n) in self.bank_nodes.items()}
    def checked(self,count,rc):
        banks=self.bank_snapshot();colors=self.colors[:]
        tofs=self.tofs;dmas=self.dmas;changes=self.changes
        self.alloc_calls=0
        self.invoke(BATCH,(DESC,count),rc)
        assert not self.g2b_heap and not self.alloc_calls
        assert self.colors==colors and self.tofs==tofs and self.dmas==dmas and self.changes==changes
        assert self.bank_snapshot()==banks
    def denied(self,count):
        pages=self.pages();ctx=bytes(self.m.mem_read(db.CTX,848));waits=self.waits
        self.checked(count,0)
        assert self.pages()==pages and bytes(self.m.mem_read(db.CTX,848))==ctx
        assert self.waits==waits

def route_gate(image):
    """Stop at actual mono or DPF destination, preserving all AP20 registers."""
    from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN
    from unicorn.m68k_const import UC_CPU_M68K_M68020,UC_M68K_REG_PC,UC_M68K_REG_SR
    from compiler_relocation import unpack_ap20
    from compiler_bridge_v2_probe import DISPATCH_V2
    from test_m21_g3a_banks_cpu import BASE,PUB,STUB,STATE,OWNER,AMOS,STACK
    _,p,_=unpack_ap20(image)
    for layout,live in product(('runtime','direct'),(False,True)):
        m=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        m.ctl_set_cpu_model(UC_CPU_M68K_M68020);m.mem_map(0,0x100000)
        m.mem_write(BASE,p[249]);m.mem_write(PUB,p[280])
        stub=pack('>HhHH',0x6100,BASE-STUB-2,0,0x4e75) if layout=='runtime' else pack('>HIHH',0x4eb9,BASE,0,0x4e75)
        m.mem_write(STUB,stub)
        put=lambda a,v:m.mem_write(a,pack('>I',v))
        put(AMOS+456,STATE);put(STATE+64926,OWNER if live else 0);put(OWNER+540,PUB+42)
        for i,r in enumerate(db.A+db.D):m.reg_write(r,0x12340000+i)
        m.reg_write(UC_M68K_REG_SR,0);m.reg_write(db.A[5],AMOS);m.reg_write(db.A[7],STACK)
        keep={r:m.reg_read(r) for r in db.D+db.A[:7]}
        dest=PUB+41456 if live else BASE+len(DISPATCH_V2)
        m.emu_start(STUB,dest,count=1000)
        assert m.reg_read(UC_M68K_REG_PC)==dest
        assert all(m.reg_read(r)==v for r,v in keep.items())
        assert m.reg_read(db.A[7])==STACK-4
    print('M21_G3D_GATE_PASS 4 exact destinations')

def run(image):
    route_gate(image)
    good=bad=0
    for layout,d1,d2 in product(('runtime','direct'),range(1,5),range(1,5)):
        q=Machine(image,layout,d1,d2,81,69)
        basic=(0,0,PIC,0,1,0)
        q.setup({DESC:(descriptor([basic]),b'BOB1    ',1)})
        q.denied(1);bad+=1
        q.invoke('aga double buffer')
        for pf,depth in ((1,d1),(2,d2)):
            q.invoke('aga playfield select',(pf,))
            bm=q.c(108 if pf==1 else 144)
            pitch,_,physical=q.spec[bm]
            limit=(1<<depth)-1
            pen=lambda x,y:(x+3*y)&limit
            icon=bank(FICON,pen,lambda x,y:pen(x,y)!=0)
            for version,mode in product((1,2),(0,1)):
                raw=encode_image(19,9,depth,bytes((x+2*y)&limit for y in range(9) for x in range(19)),
                    bytes((x+y)%3!=0 for y in range(9) for x in range(19)),version=version,mode_id=q.c(60))
                records=[(5,-3,PIC,0,1,mode),(7,3,ICON,2,2,1-mode),
                         (62,73,PIC,0,1,1-mode),(65,78,ICON,2,2,mode),
                         (0,81,PIC,0,1,mode),(-16,0,ICON,2,2,mode)]
                banks={PIC:(raw,b'AGAPIC  ',1),ICON:(icon,FICON,0),DESC:(descriptor(records),b'BOB1    ',1)}
                q.setup(banks)
                expected=q.pages()
                for y,x,b,i,k,m in records:
                    if k==1:
                        expected[bm]=paint(expected[bm],decode_image(raw),x=x,y=y,mode=m,width=q.w,height=q.h,stride=pitch)
                    else:
                        dx,dy=max(0,x),max(0,y);sx,sy=max(0,-x),max(0,-y)
                        w=max(0,min(16-sx,q.w-dx));h=max(0,min(16-sy,q.h-dy))
                        old=expected[bm]
                        def bit(p,a,b):
                            v=pen(sx+a,sy+b)
                            if m and not v:return (old[p][(dy+b)*pitch+(dx+a)//8]>>(7-(dx+a)%8))&1
                            return (v>>p)&1
                        if w and h:expected[bm]=oracle(old,pitch,depth,(dx,dy,w,h),bit)
                before=q.pages()
                q.checked(len(records),1);assert q.pages()==expected,(layout,d1,d2,pf,version,mode)
                # Compare the same physical page, same initial bytes, exact public individual calls.
                for plane,rawplane in enumerate(before[bm]):q.m.mem_write(q.get(bm+8+4*plane),rawplane)
                for y,x,b,i,k,m in records:
                    q.invoke('aga bank image draw' if k==1 else 'aga f icon',
                             (b,x,y,m) if k==1 else (b,i,x,y,m))
                assert q.pages()==expected
                good+=1
            # Invalid final descriptor is rejected BEFORE the valid first one.
            for rec in ((0,0,PIC,1,1,0),(0,0,ICON,0,2,0),(0,0,ICON,4097,2,0),
                        (0,0,PIC,0,3,0),(0,0,PIC,0,1,2),(0,32768,PIC,0,1,0),
                        (-32769,0,PIC,0,1,0),(0,0,4,0,1,0),(0,0,65536,0,1,0)):
                banks[DESC]=(descriptor([basic,rec]),b'BOB1    ',1);q.setup(banks)
                q.denied(2);bad+=1
            rawdesc=descriptor([basic])
            for broken in (rawdesc[:-1],rawdesc+b'\0',b'FAIL'+rawdesc[4:],
                           rawdesc[:4]+b'\0\2'+rawdesc[6:],rawdesc[:6]+b'\0\x13'+rawdesc[8:],
                           rawdesc[:8]+pack('>I',2)+rawdesc[12:],rawdesc[:12]+pack('>I',1)+rawdesc[16:]):
                banks[DESC]=(broken,b'BOB1    ',1);q.setup(banks);q.denied(1);bad+=1
            banks[DESC]=(rawdesc,b'BOB1    ',4);q.setup(banks);q.denied(1);bad+=1
            banks[DESC]=(rawdesc,b'BOB1    ',0);q.setup(banks)
            for count in (0,-1,65536,65535):q.denied(count);bad+=1
            for off in (100,108+28,144+28,108+32 if pf==1 else 144+32):
                old=q.c(off);q.ctx(off,0);q.denied(1);q.ctx(off,old);bad+=1
            # Late missing source: first draw retained only on selected Safe page.
            q.setup({**banks,DESC:(descriptor([basic,(0,0,99,0,1,0)]),b'BOB1    ',1)})
            want=q.pages();want[bm]=paint(want[bm],decode_image(raw),x=0,y=0,mode=0,width=q.w,height=q.h,stride=pitch)
            q.checked(2,0);assert q.pages()==want;bad+=1
            # A source cannot alias a live destination plane, even with plausible DATA header.
            addr=q.get(bm+8)+32;baseline=q.pages()
            q.setup({**banks,DESC:(rawdesc,b'BOB1    ',1)})
            q.m.mem_write(addr,pack('>IIIHH8s',q.get(NODES[PIC]),len(raw)+16,PIC,1,0,b'AGAPIC  ')+raw)
            q.put(NODES[ICON],addr)
            # Snapshot includes injected alias bytes, so any native write is detected.
            injected=q.pages();q.checked(1,0);assert q.pages()==injected
            for plane,p in enumerate(baseline[bm]):q.m.mem_write(q.get(bm+8+4*plane),p)
            bad+=1
            # Descriptor envelope overlapping the other PF must be refused too.
            other=q.c(144 if pf==1 else 108);baseline=q.pages()
            q.setup({**banks,DESC:(rawdesc,b'BOB1    ',1)})
            addr=q.get(other+8)+32
            q.m.mem_write(addr,pack('>IIIHH8s',q.get(NODES[DESC]),len(rawdesc)+16,DESC,1,0,b'BOB1    ')+rawdesc)
            q.put(HEAD,addr);q.denied(1)
            for plane,p in enumerate(baseline[other]):q.m.mem_write(q.get(other+8+4*plane),p)
            bad+=1
        q.erase();q.invoke('aga swap');q.invoke('aga playfield select',(2,))
        q.setup({DESC:(descriptor([basic]),b'BOB1    ',1)});q.denied(1);bad+=1
        q.erase();q.invoke('aga playfield select',(1,));q.invoke('aga screen close')
    # Capacity beyond old 512; a late malformed record must refuse before drawing.
    for layout in ('runtime','direct'):
        q=Machine(image,layout,1,1,81,69);q.invoke('aga double buffer')
        raw=encode_image(1,1,1,b'\x01',version=1)
        for count in (513,1024):
            records=[(0,i%81,PIC,0,1,0) for i in range(count)]
            q.setup({PIC:(raw,b'AGAPIC  ',1),DESC:(descriptor(records),b'BOB1    ',1)})
            bm=q.c(108);pitch=q.spec[bm][0];want=q.pages()
            for y,x,_,_,_,_ in records:want[bm]=paint(want[bm],decode_image(raw),x=x,y=y,mode=0,width=q.w,height=q.h,stride=pitch)
            q.checked(count,1);assert q.pages()==want;good+=1
        records=[(0,0,PIC,0,1,0)]*4096+[(0,0,PIC,0,3,0)]
        q.setup({PIC:(raw,b'AGAPIC  ',1),DESC:(descriptor(records),b'BOB1    ',1)})
        q.denied(4097);bad+=1
        q.erase();q.invoke('aga screen close')
    print('M21_G3D_CPU_PASS',good,'successes',bad,'refusals')
    return good,bad
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args()
    run(build(a.vasm.resolve()))
