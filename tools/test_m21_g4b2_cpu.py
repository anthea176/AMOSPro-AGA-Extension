#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact MC68020 DPF BankFont paths, two AP20 placements; modeled OS only."""
import argparse
from itertools import product
from pathlib import Path
from struct import pack,pack_into,unpack_from
from unicorn import UC_HOOK_CODE
from amos_main_abi import main_index
from amos_link_test_support import main_table,relocate
from amcaf_font_r38_layout import read_abk,synthetic_abk
from test_m21_g4b1_cpu import Machine as FontMachine, Open as FontOpen, db,b,SELECT,BANKPTR,BANKNUM,FONT,FONT2,STR,routes as font_routes
from test_m21_g3c1_cpu import NODE,START,BANK
from test_hwarf_dpf2b_cpu import HEAD

ROOT=Path(__file__).resolve().parents[1]
GUARD=b'G4B2guard'
SLOTS=(0xb80000,0xba0000)

def fixtures():
    paths=[ROOT/'examples/AMCAF_FONT9.abk',*sorted((ROOT/'examples/Amcaf Fonts').glob('*.abk'))]
    assert len(paths)==5
    raw=[p.read_bytes() for p in paths]+[synthetic_abk()]
    return [(v[20:],read_abk(v)[1]) for v in raw]

def relocated(raw,desc,base):
    r=bytearray(raw)
    r[24:32]=bytes(8)
    pack_into('>I',r,34,base+76)
    r[38:44]=bytes(6);r[54:56]=bytes(2)
    pack_into('>I',r,58,base+desc.bitmap_at)
    pack_into('>I',r,64,base+desc.loc_at)
    pack_into('>II',r,68,base+desc.loc_at+4*desc.glyphs if desc.proportional else 0,
              base+desc.loc_at+6*desc.glyphs if desc.proportional else 0)
    r[47]&=0xfc
    return bytes(r)

class BankModel:
    def bank_init(self):
        self.font_heap={};self.committed=set();self.stripped=set()
        self.alloc_fail=False;self.after_alloc=None;self.after_copy=None
        self.font_allocs=self.font_frees=self.font_strips=self.font_draws=0
        self.source=None;self.linked=True
    def bank_install(self,raw,desc=None,num=BANK,flags=1,name=b'BankFont'):
        self.source=(raw,desc)
        self.linked=True;self.bank_no=num
        self.mem.mem_write(NODE,pack('>IIIHH8s',0,len(raw)+16,num,flags,0,name)+raw+GUARD)
        self.mem.mem_write(HEAD,pack('>I',NODE))
    def bank_erase(self):
        self.linked=False
        self.mem.mem_write(HEAD,bytes(4))
        self.mem.mem_write(START,bytes(len(self.source[0])))
    def check_private(self,base,raw,desc):
        assert base in self.font_heap
        assert bytes(self.mem.mem_read(base,len(raw)))==relocated(raw,desc,base)
        assert self.get32(base+34)==base+76 and self.get32(base+58)==base+desc.bitmap_at
    def get32(self,p):
        return int.from_bytes(self.mem.mem_read(p,4),'big')
    def bank_op(self,op,a0,a1,a6,d0,d1):
        m=getattr(self,"mem",None)
        if op=='allocvec':
            assert a6==self.execbase and d1==0x10003 and 112<=d0<=65535
            if self.alloc_fail:return 0
            base=next(p for p in SLOTS if p not in self.font_heap)
            self.font_heap[base]=d0;self.font_allocs+=1
            m.mem_write(base-8,b'Z'*8+bytes(d0)+b'Z'*8)
            if self.after_alloc:self.after_alloc()
            return base
        if op=='copymem':
            assert a6==self.execbase and a0==START and self.linked and d0==self.font_heap[a1]
            m.mem_write(a1,bytes(m.mem_read(a0,d0)))
            if self.after_copy:self.after_copy()
            return 0
        if op=='stripfont':
            base=a0-24
            assert a6==db.GFX and base in self.font_heap and base not in self.stripped
            assert base in self.committed and not getattr(self,'tpending',None)
            self.stripped.add(base);self.font_strips+=1
            return 0
        if op=='freevec':
            assert a6==self.execbase and a1 in self.font_heap
            n=self.font_heap.pop(a1)
            assert bytes(m.mem_read(a1-8,8))==bytes(m.mem_read(a1+n,8))==b'Z'*8
            if a1 in self.committed:
                assert a1 in self.stripped
                self.committed.remove(a1);self.stripped.remove(a1)
            else:assert a1 not in self.stripped
            m.mem_write(a1,b'\xdd'*n)
            self.font_frees+=1
            return 0
        if op=='setfont' and a0-24 in self.font_heap:
            assert a6==db.GFX and a1==self.rp
            assert a0-24 in self.committed and a0-24 not in self.stripped
            self.mem.mem_write(a1+52,pack('>I',a0));self.selections.append(a0)
            self.font_draws+=1
            return 0
        return None

class Machine(FontMachine,BankModel):
    def __init__(self,*args):
        self.bank_init()
        db.V[db.GFX-822]='stripfont'
        super().__init__(*args)
        self.mem=self.m
    def os(self,m,addr,*args):
        op=db.V[addr]
        a0,a1,a6=[self.rg(db.A[i]) for i in (0,1,6)]
        d0,d1=[self.rg(db.D[i]) for i in (0,1)]
        out=0 if op=="chip" and (a1>=0x1000000 or a1==self.blocked) else self.bank_op(op,a0,a1,a6,d0,d1)
        if out is None:
            if op=='closelib' and a1==db.GFX:assert not self.font_heap
            return super().os(m,addr,*args)
        self.events.append(op)
        for r,v in ((db.D[0],out),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):
            m.reg_write(r,v)
    def bank(self,name,args,rc=1,ctx=True):
        before=self.pages();colors=self.colors[:]
        state=bytes(self.m.mem_read(db.CTX,860))
        data=bytes(self.m.mem_read(NODE,24+len(self.source[0])+len(GUARD))) if self.source else None
        self.invoke(name,args,rc)
        assert self.pages()==before and colors==self.colors
        if ctx:assert bytes(self.m.mem_read(db.CTX,848))==state[:848]
        if self.linked and data is not None:assert bytes(self.m.mem_read(NODE,len(data)))==data
        if rc:
            base=self.c(852);self.committed.add(base)
            assert self.c(856)==2 and self.c(848)==base+24
            assert len(self.font_heap)==1 and self.committed=={base} and not self.refs
            self.check_private(base,*self.source)
        else:
            assert bytes(self.m.mem_read(db.CTX+848,12))==state[848:]
        assert len(self.font_heap)==int(self.c(856)==2)
    def os_select(self,name,size,rc=1):
        p=self.string(name) if isinstance(name,bytes) else name
        before=self.pages();colors=self.colors[:];state=bytes(self.m.mem_read(db.CTX,860))
        self.invoke(SELECT,(p,size),rc)
        assert self.pages()==before and colors==self.colors
        assert bytes(self.m.mem_read(db.CTX,848))==state[:848]
        if rc:
            assert self.c(856)==int(bool(size)) and self.c(852)==0
            assert self.c(848)==(self.return_font if size else 0)
            assert not self.font_heap and not self.committed and not self.stripped
        else:assert bytes(self.m.mem_read(db.CTX+848,12))==state[848:]
        assert not self.disk

class Open(FontOpen,BankModel):
    def __init__(self,image,compiled):
        self.bank_init()
        b.OS_VECTORS.update({self.execbase-684:'allocvec',self.execbase-690:'freevec',
                             self.execbase-624:'copymem',db.GFX-822:'stripfont'})
        super().__init__(image,compiled)
        self.mem=self.uc
        table,_=main_table(self.uc)
        addr=table[main_index('Bnk.GetAdr')]
        self.uc.mem_write(addr,b'\x4e\x75')
        self.uc.hook_add(UC_HOOK_CODE,self.lookup,begin=addr,end=addr)
        base=self.bases[280]
        self.uc.mem_write(base,relocate(self.parts[280],base,{},self.uc))
    def lookup(self,*_):
        addr=START if self.linked and self.reg(b.D[0])==self.bank_no else 0
        for r,v in ((b.A[0],addr),(b.D[0],int(bool(addr))),(b.D[1],0xdeadbeef),(b.A[1],0xbad100)):
            self.set(r,v)
    def os_call(self,m,addr,*args):
        op=b.OS_VECTORS.get(addr)
        a0,a1,a6=[self.reg(b.A[i]) for i in (0,1,6)]
        d0,d1=[self.reg(b.D[i]) for i in (0,1)]
        out=self.bank_op(op,a0,a1,a6,d0,d1)
        if out is None:
            if op=='closelib' and a1==db.GFX:assert not self.font_heap
            return super().os_call(m,addr,*args)
        self.events.append(op)
        for r,v in ((b.D[0],out),(b.D[1],0xdeadbeef),(b.A[0],0xbad000),(b.A[1],0xbad100)):
            self.set(r,v)
    def select_bank(self):
        self.invoke(BANKNUM,(BANK,),1)
        base=self.read(b.CTX+852);self.committed.add(base)
        assert self.read(b.CTX+848)==base+24 and self.read(b.CTX+856)==2
        self.check_private(base,*self.source)

def run(image):
    from compiler_relocation import unpack_ap20
    parts=unpack_ap20(image)[1]
    targets=tuple(1398+unpack_from('>i',parts[280],at)[0] for at in (1786,1842))
    assert targets==(43684,43696)
    font_routes(image,targets)
    fs=fixtures();good=bad=draw=stress=0
    for layout,d1,d2 in product(('runtime','direct'),range(1,5),range(1,5)):
        q=Machine(image,layout,d1,d2,81,69)
        for i,(raw,desc) in enumerate(fs):
            # Real fixed and proportional fixtures, all four bank flag combinations.
            q.bank_install(raw,desc,flags=i%4)
            q.bank(BANKPTR,(START,len(raw)));good+=1
            q.bank(BANKNUM,(BANK,));good+=1
            assert q.font_strips==q.font_allocs-1 and q.font_frees==q.font_strips
        raw,desc=fs[0]
        q.bank_install(raw,desc)
        q.bank(BANKNUM,(BANK,));good+=1
        base=q.c(852);q.bank_erase();q.check_private(base,raw,desc)
        q.invoke('aga double buffer')
        for pf,depth in ((1,d1),(2,d2)):
            q.invoke('aga playfield select',(pf,))
            q.text_check(q.string(b'AGA'),1,12,(1<<depth)-1);draw+=1
        q.invoke('aga swap');q.invoke('aga playfield select',(2,))
        q.bank_install(*fs[1]);q.bank(BANKNUM,(BANK,));good+=1
        q.deny((1,25,1,q.string(b'AGA')));bad+=1  # PF2 immutable after publication
        q.invoke('aga playfield select',(1,))
        q.text_check(q.string(b'AGA'),1,25,1);draw+=1
        q.os_select(b'no.font',8,1);good+=1
        q.bank_install(raw,desc);q.bank(BANKPTR,(START,len(raw)));good+=1
        q.open_fail=True;q.os_select(b'no.font',8,0);bad+=1;q.open_fail=False
        for args in ((0,len(raw)),(START+1,len(raw)),(START,len(raw)-1),(START,0),(START,-1),(START,65536),(0xfffffff0,len(raw))):
            q.bank(BANKPTR,args,0);bad+=1
        for num in (0,4,65536,-1,11):
            q.bank(BANKNUM,(num,),0);bad+=1
        for off,patch in ((0,b'BAD!'),(32,b'\x00'),(10,b'\x00\x4d'),(14,b'\x00\x10'),(44,bytes(2)),(48,bytes(2)),(50,b'\x00\xff'),(46,b'\x40'),(56,b'\xff\x00'),(62,b'\x00\x01'),(68,b'\x00\x00\x00\x01'),(72,b'\x00\x00\x00\x01'),(desc.loc_at,b'\xff\xff\x00\xff'),(76,bytes(1))):
            corrupt=bytearray(raw);corrupt[off:off+len(patch)]=patch
            q.bank_install(bytes(corrupt));q.bank(BANKNUM,(BANK,),0);bad+=1
        q.bank_install(raw,desc,flags=4);q.bank(BANKNUM,(BANK,),0);bad+=1
        q.bank_install(raw,desc,name=b'NotFont!');q.bank(BANKPTR,(START,len(raw)),0);bad+=1
        q.bank_install(raw,desc)
        for addr in (NODE,START-1,START,START+len(raw)-1):
            q.blocked=addr;q.bank(BANKPTR,(START,len(raw)),0);bad+=1;q.blocked=None
        q.alloc_fail=True;q.bank(BANKNUM,(BANK,),0);bad+=1;q.alloc_fail=False
        gen=q.c(100);q.after_alloc=lambda:q.ctx(100,gen+1)
        q.bank(BANKNUM,(BANK,),0,ctx=False);bad+=1
        q.ctx(100,gen);q.after_alloc=None
        q.after_copy=lambda:q.ctx(100,gen+1)
        q.bank(BANKNUM,(BANK,),0,ctx=False);bad+=1
        q.ctx(100,gen);q.after_copy=None
        q.after_alloc=q.bank_erase;q.bank(BANKNUM,(BANK,),0);bad+=1;q.after_alloc=None
        q.os_select(b'',0);good+=1
        q.bank_install(raw,desc);q.bank(BANKNUM,(BANK,));good+=1
        q.invoke('aga screen close')
        assert q.context_freed and not q.font_heap and not q.refs and q.font_allocs==q.font_frees
    # Owner absent delegates to legacy, verified by font_routes; this fixture
    # only models the DPF owner and not live mono-PF R54.
    # 500 alternations per AP20 layout, two private slots reused. No leak in model.
    for layout in ('runtime','direct'):
        q=Machine(image,layout,4,2,81,69)
        q.invoke('aga double buffer')
        for i in range(500):
            if i%5==3:q.os_select(b'topaz.font',8)
            elif i%5==4:q.os_select(b'',0)
            else:
                q.bank_install(*fs[i%len(fs)])
                q.bank(BANKNUM if i&1 else BANKPTR,(BANK,) if i&1 else (START,len(q.source[0])))
            stress+=1
        q.invoke('aga screen close')
        assert q.font_allocs==q.font_frees==q.font_strips and not q.refs
    for compiled in (False,True):
        q=Open(image,compiled);q.bank_install(*fs[0])
        q.invoke('aga dual playfield open',(320,256,4,16,0x440),1);q.select_bank()
        q.fail_close_once=True;q.invoke('aga screen close');assert q.alloc and len(q.font_heap)==1
        q.invoke(BANKNUM,(BANK,),0);assert len(q.font_heap)==1
        q.invoke('aga screen close');q.check_closed();assert not q.font_heap
        q.invoke('aga dual playfield open',(320,256,4,16,0x440),1)
        assert q.read(b.CTX+848)==q.read(b.CTX+852)==q.read(b.CTX+856)==0
        q.select_bank();q.end_checked();q.check_closed();assert not q.font_heap
        q.invoke('aga dual playfield open',(320,256,4,16,0x440),1)
        q.invoke('aga screen close');q.check_closed()
        assert q.font_allocs==q.font_frees==q.font_strips
    print('M21_G4B2_CPU_PASS',good,'selections',bad,'refusals',draw,'draws',stress,'stress switches; both AP20 layouts; Close retry/End/reopen')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',type=Path);p.add_argument('--image',type=Path);a=p.parse_args()
    if a.image:run(a.image.read_bytes())
    else:
        from build_m21_g4b2_in_memory import build
        run(build(a.vasm.resolve()))
