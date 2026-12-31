#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact DPF Font Select lifecycle via two AP20 placements, modeled OS only."""
import argparse
from pathlib import Path
from struct import pack
from itertools import product
from test_m21_g4a_cpu import Machine as TextMachine, TEXT, STR, FONT, LOC, SPACE, KERN, expected, db
from test_m21_alpha36_r3_cpu import Open as OpenParent
from test_m21_alpha36_public_cpu import b,EXEC,AMOS as OPEN_AMOS,ARGS as OPEN_ARGS
from test_m21_g3a_banks_cpu import BASE,PUB,STUB,STATE,OWNER,AMOS,STACK
from compiler_relocation import unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN
from unicorn.m68k_const import UC_CPU_M68K_M68020,UC_M68K_REG_PC,UC_M68K_REG_SR

SELECT='aga font select'
BANKPTR='aga font bank select'
BANKNUM='aga bank font select'
DISK=0x2e000
FONT2=0x7d000
FONT3=0x7e000

def fixture(m,font,prop=False):
    data=bytearray(64)
    data[20:28]=pack('>HBBHH',8,0,0x20 if prop else 0,6,6)
    data[32:52]=pack('>BBI H III',0,255,font+60,2,LOC,SPACE if prop else 0,KERN if prop else 0)
    m.mem_write(font,bytes(data))
    m.mem_write(LOC,pack('>HH',0,5)*257)
    m.mem_write(SPACE,pack('>h',6)*257)
    m.mem_write(KERN,pack('>h',0)*257)

class FontOS:
    def init_fonts(self):
        self.refs={};self.disk=False;self.lib_fail=False;self.open_fail=False
        self.return_font=FONT2;self.opens=0;self.closes=0;self.after_open=None
        self.selections=[];self.requests=[];self.blocked=None
    def os_font(self,m,op,a0,a1,a6,d0):
        out=0
        if op=='diskopenlib':
            assert not self.disk and a6==self.execbase and d0==0
            assert bytes(m.mem_read(a1,17))==b'diskfont.library\0'
            if not self.lib_fail:self.disk=True;out=DISK
        elif op=='diskcloselib':
            assert a6==self.execbase and self.disk and a1==DISK
            self.disk=False
        elif op=='opendiskfont':
            assert self.disk and a6==DISK
            from struct import unpack
            name,size,style,flags=unpack('>IHBB',m.mem_read(a0,8))
            assert 0<size<=255 and not style and not flags
            name=bytes(m.mem_read(name,128)).split(b'\0',1)[0]
            assert 0<len(name)<=127
            self.requests.append((name,size))
            self.opens+=1
            if not self.open_fail:
                out=self.return_font;self.refs[out]=self.refs.get(out,0)+1
                if self.after_open:self.after_open()
        elif op=='closefont':
            assert a6==db.GFX and self.refs.get(a1,0)>0
            self.refs[a1]-=1
            if not self.refs[a1]:del self.refs[a1]
            self.closes+=1
        elif op=='setfont':
            assert a6==db.GFX and self.refs.get(a0,0)>0
            assert a1==self.rp
            self.put(a1+52,a0)
            self.selections.append(a0)
        else:raise AssertionError(op)
        return out

class Machine(TextMachine,FontOS):
    execbase=db.EXEC
    extra_entries=TextMachine.extra_entries+(SELECT,BANKPTR,BANKNUM)
    def __init__(self,*args):
        self.init_fonts()
        db.V.update({DISK-30:'opendiskfont',db.GFX-78:'closefont',db.GFX-66:'setfont'})
        super().__init__(*args)
        fixture(self.m,FONT2);fixture(self.m,FONT3,True)
        self.expected_font=FONT
    def os(self,m,addr,*args):
        op=db.V[addr];a0,a1,a6=[self.rg(db.A[i]) for i in (0,1,6)]
        d0=self.rg(db.D[0])
        if op=='g2dos' and self.cstring(a1)==b'diskfont.library':op='diskopenlib'
        if op=='closelib' and a1==DISK:op='diskcloselib'
        if op in ('diskopenlib','diskcloselib','opendiskfont','closefont','setfont'):
            out=self.os_font(m,op,a0,a1,a6,d0)
            self.events.append(op)
            for r,v in ((db.D[0],out),(db.D[1],0xdeadbeef),(db.A[0],0xbad000),(db.A[1],0xbad100)):
                m.reg_write(r,v)
            return
        if op in ('extent','text'):
            assert self.get(a1+52)==self.expected_font
        if op=='closelib' and a1==db.GFX:assert not self.refs
        return super().os(m,addr,*args)
    def select(self,name,size,rc=1):
        p=self.string(name) if isinstance(name,bytes) else name
        before=self.pages();colors=self.colors[:];state=bytes(self.m.mem_read(db.CTX,860))
        self.invoke(SELECT,(p,size),rc)
        assert not self.disk and before==self.pages() and colors==self.colors
        assert bytes(self.m.mem_read(db.CTX,848))==state[:848]
        if not rc:assert bytes(self.m.mem_read(db.CTX+848,12))==state[848:]
        else:
            assert self.c(852)==0 and self.c(856)==int(bool(size))
            assert self.c(848)==(self.return_font if size else 0)
        assert self.refs==({self.c(848):1} if self.c(848) else {})
    def text_check(self,s,x,y,pen):
        pf=self.c(104);bm=self.c(108 if pf==1 else 144)
        before=self.pages();self.expected_font=self.c(848) or FONT
        before[bm]=expected(before[bm],self.spec[bm][0],self.c(572 if pf==1 else 576),x,y,3,pen)
        self.invoke(TEXT,(x,y,pen,s));assert self.pages()==before

class Open(OpenParent,FontOS):
    execbase=EXEC
    context_size=860
    def __init__(self,image,compiled):
        self.init_fonts()
        b.OS_VECTORS.update({DISK-30:'opendiskfont',db.GFX-78:'closefont'})
        super().__init__(image,compiled,2,4)
        fixture(self.uc,FONT2)
        self.uc.mem_write(STR,pack('>H',10)+b'topaz.font')
    def end_checked(self):
        # Actual callback: tail RTS consumes its own pushed destination,
        # not the caller's original return address.
        ptr=self.read(OPEN_AMOS+460)
        for j,r in enumerate(b.D+b.A[:7]):self.set(r,0x12340000+j)
        self.set(b.A[3],OPEN_ARGS);self.set(b.A[5],OPEN_AMOS)
        self.set(UC_M68K_REG_SR,0x2000);self.set(b.A[7],b.STACK)
        self.memput(b.STACK,b.STOP)
        keep={r:self.reg(r) for r in b.D+b.A[:7]}
        self.uc.emu_start(ptr,self.oldend,count=2000000)
        assert self.reg(UC_M68K_REG_PC)==self.oldend
        assert self.reg(b.A[7])==b.STACK and self.read(b.STACK)==b.STOP
        assert all(self.reg(r)==v for r,v in keep.items())
    def os_call(self,m,addr,*args):
        op=b.OS_VECTORS.get(addr)
        a0,a1,a6=[self.reg(b.A[i]) for i in (0,1,6)]
        d0=self.reg(b.D[0])
        if op=='openlib' and bytes(m.mem_read(a1,17))==b'diskfont.library\0':op='diskopenlib'
        if op=='closelib' and a1==DISK:op='diskcloselib'
        if op in ('diskopenlib','diskcloselib','opendiskfont','closefont'):
            out=self.os_font(m,op,a0,a1,a6,d0)
            for r,v in ((b.D[0],out),(b.D[1],0xdeadbeef),(b.A[0],0xbad000),(b.A[1],0xbad100)):self.set(r,v)
            self.events.append(op)
            return
        if op=='closelib' and a1==db.GFX:assert not self.refs
        return super().os_call(m,addr,*args)

def routes(image,bank_targets=(1352,1276)):
    _,p,_=unpack_ap20(image)
    for layout,live,(off,target) in product(('runtime','direct'),(False,True),((0x512e,42976),(0x52ec,bank_targets[0]),(0x7856,bank_targets[1]),(0x324e,42118))):
        m=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);m.ctl_set_cpu_model(UC_CPU_M68K_M68020);m.mem_map(0,0x100000)
        m.mem_write(BASE,p[146]);m.mem_write(PUB,p[280])
        stub=pack('>HhHH',0x6100,BASE-STUB-2,off,0x4e75) if layout=='runtime' else pack('>HIHH',0x4eb9,BASE,off,0x4e75)
        m.mem_write(STUB,stub)
        put=lambda a,v:m.mem_write(a,pack('>I',v))
        put(AMOS+456,STATE);put(STATE+64926,OWNER if live else 0);put(OWNER+540,PUB+42)
        for i,r in enumerate(db.A+db.D):m.reg_write(r,0x12340000+i)
        m.reg_write(UC_M68K_REG_SR,0);m.reg_write(db.A[5],AMOS);m.reg_write(db.A[7],STACK)
        keep={r:m.reg_read(r) for r in db.D+db.A[:7]}
        dest=PUB+target if live else BASE+len(DISPATCH_V2)+off
        m.emu_start(STUB,dest,count=1000)
        assert m.reg_read(UC_M68K_REG_PC)==dest
        assert all(m.reg_read(r)==v for r,v in keep.items())
        assert m.reg_read(db.A[7])==STACK-4
    print('M21_G4B1_ROUTE_PASS 16 exact destinations')

def run(image,bank_targets=(1352,1276)):
    routes(image,bank_targets)
    good=bad=draw=0
    for layout,d1,d2 in product(('runtime','direct'),range(1,5),range(1,5)):
        q=Machine(image,layout,d1,d2,81,69)
        q.select(b'',0);good+=1
        q.select(0,0);good+=1
        q.select(b'topaz.font',8);good+=1
        q.select(b'topaz.font',9);good+=1 # same pointer, distinct OS reference
        assert q.opens==2 and q.closes==1 and q.requests==[(b"topaz.font",8),(b"topaz.font",9)]
        q.select(b"x"*127,255);good+=1
        assert q.requests[-1]==(b"x"*127,255)
        for name,size in ((b'',1),(b'topaz.font',0),(b'a',256),(b'a',-1),(b'x'*128,8),(b'a\0b',8),(0,8),(STR+1,8)):
            q.select(name,size,0);bad+=1
        q.blocked=STR+1;q.select(b'a',8,0);bad+=1;q.blocked=None
        q.blocked=STR+4;q.select(b'abc',8,0);bad+=1;q.blocked=None
        for prop in ('lib_fail','open_fail'):
            setattr(q,prop,True);q.select(b'a',8,0);bad+=1;setattr(q,prop,False)
        q.return_font=FONT3
        for off,raw in ((22,b'\x40'),(20,b'\0\0'),(26,b'\0\x08'),(24,b'\0\0'),(34,bytes(4)),(38,bytes(2)),(40,bytes(4)),(44,bytes(4)),(32,b'\xff\0')):
            old=bytes(q.m.mem_read(FONT3+off,len(raw)));q.m.mem_write(FONT3+off,raw)
            q.select(b'other.font',8,0);bad+=1;q.m.mem_write(FONT3+off,old)
        q.m.mem_write(LOC,pack('>HH',14,5));q.select(b'a',8,0);bad+=1;q.m.mem_write(LOC,pack('>HH',0,5))
        # Owner generation changed during OS open; no commit/old release.
        gen=q.c(100);q.after_open=lambda:q.ctx(100,gen+1)
        p=q.string(b'other.font');before=q.pages()
        q.invoke(SELECT,(p,8),0);assert q.refs=={FONT2:1} and q.c(848)==FONT2 and q.pages()==before and not q.disk
        q.ctx(100,gen);q.after_open=None;bad+=1
        q.select(b'other.font',8);good+=1
        q.invoke('aga double buffer')
        q.invoke('aga playfield select',(1,))
        # A selected proportional font's metrics, not the default ones,
        # must drive the pre-TextExtent signed-WORD range guard.
        q.m.mem_write(SPACE,pack('>h',32767)*257)
        q.deny((1,8,1,q.string(b'AGA')));bad+=1
        q.m.mem_write(SPACE,pack('>h',6)*257)
        for pf,depth in ((1,d1),(2,d2)):
            q.invoke('aga playfield select',(pf,))
            q.text_check(q.string(b'AGA'),1,8,(1<<depth)-1);draw+=1
        q.invoke('aga swap');q.invoke('aga playfield select',(2,))
        q.select(0,0);good+=1 # reset selected font via AMOS NULL after publication; drawing still refused
        q.deny((1,8,1,q.string(b'AGA')));bad+=1
        q.select(b'topaz.font',8);good+=1
        q.invoke('aga playfield select',(1,))
        q.text_check(q.string(b'AGA'),1,8,0);draw+=1
        q.select(b'',0);good+=1
        q.text_check(q.string(b'AGA'),1,8,1);draw+=1
        q.select(b'topaz.font',8);good+=1
        q.invoke(BANKPTR,(0,0),0);q.invoke(BANKNUM,(10,),0);bad+=2
        q.invoke('aga screen close');assert q.context_freed and not q.refs
        q.invoke(SELECT,(q.string(b'a'),8),0);bad+=1
    for compiled in (False,True):
        q=Open(image,compiled)
        q.invoke('aga dual playfield open',(320,256,4,16,0x440),1)
        q.invoke(SELECT,(STR,8),1);assert q.refs=={FONT2:1}
        q.fail_close_once=True
        q.invoke('aga screen close');assert q.alloc and q.refs=={FONT2:1}
        q.invoke(SELECT,(STR,8),0);assert q.refs=={FONT2:1}
        q.invoke('aga screen close');q.check_closed();assert not q.refs
        q.invoke('aga dual playfield open',(320,256,4,16,0x440),1)
        assert q.read(b.CTX+848)==q.read(b.CTX+856)==0
        q.invoke(SELECT,(STR,8),1);q.end_checked();q.check_closed();assert not q.refs
        q.invoke('aga dual playfield open',(320,256,4,16,0x440),1)
        q.invoke('aga screen close');q.check_closed()
    print('M21_G4B1_CPU_PASS',good,'selections',bad,'refusals',draw,'draws; both layouts; Open/Close retry/End/reopen')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',type=Path);p.add_argument('--image',type=Path);a=p.parse_args()
    if a.image:run(a.image.read_bytes())
    else:
        from build_m21_g4b1_in_memory import build
        run(build(a.vasm.resolve()))
