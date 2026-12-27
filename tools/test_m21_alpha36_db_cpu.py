#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Alpha36 DB owner: real relocated MC68020 with modeled V39 OS.
R5 pointer refresh, exact dual replies, original-PF1 PF2 staging and
retention failures; no actual AmigaOS display or DMA qualification.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from struct import pack, unpack
from hashlib import sha256
import argparse
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.m68k_const import UC_CPU_M68K_M68020, UC_M68K_REG_PC, UC_M68K_REG_SR
from test_m21_p1b_native_cpu import CODE,STOP,GFX,INTUI,CTX,SCREEN,RAS1,BMP1,BMP2,STACK,D,A

ROOT=Path(__file__).resolve().parents[1]
EXEC=0x28000
ALT=0x5a000
ALT2=0x5b000
SB=(0x61000,0x61100)
DBI=(0x62000,0x62100)
PORT=(0x63000,0x63100)
VIEW=0x65000
CPR=(0x65100,0x65200)
COP=(0x66000,0x67000)
BM=(BMP1,BMP2,ALT,ALT2)
OPEN,SWAP,CLOSE,RELEASE=range(0,16,4)
WRAPPER="""
    bra.w M21A36_DB_OPEN
    bra.w M21A36_DB_SWAP
    bra.w M21A36_DB_CLOSE
    bra.w M21A36_DB_RELEASE
    include "src/native/m21/M21_ALPHA36_DB_MC68020.s"
    include "src/native/m21/M21_P2A_DRAW_TARGET_MC68020.s"
; Palette is separately qualified. Here only spy the ABI/readback result.
M21A36_PALETTE_VERIFY:
    moveq #1,d0
    rts
"""
V={
EXEC-132:'forbid',EXEC-138:'permit',EXEC-666:'newport',EXEC-672:'delport',
EXEC-372:'getmsg',INTUI-768:'allocsb',INTUI-774:'freesb',INTUI-780:'swap',
INTUI-378:'make',INTUI-390:'rethink',GFX-918:'alloc',GFX-924:'free',
GFX-960:'attr',GFX-228:'wait',GFX-402:'bottom',GFX-588:'scroll',
GFX-270:'tof'
}

def assemble(vasm):
    with TemporaryDirectory() as work:
        source=Path(work)/'test.s'; source.write_text(WRAPPER,encoding='ascii')
        blobs=[]
        for i in range(2):
            dest=Path(work)/str(i)
            run([str(vasm),'-Fbin','-m68020','-no-opt','-quiet','-DPRIM_P2=1',
                 '-o',str(dest),str(source)],cwd=ROOT,check=True)
            blobs.append(dest.read_bytes())
        assert blobs[0]==blobs[1]
        print('M21_ALPHA36_DB reproducible test image',len(blobs[0]),sha256(blobs[0]).hexdigest())
        return blobs[0]

class Machine:
    def __init__(self,code,w=320,h=256,d1=4,d2=4,lace=False,fault=''):
        self.m=m=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        m.ctl_set_cpu_model(UC_CPU_M68K_M68020); m.mem_map(0,0x1000000)
        m.mem_write(CODE,code); m.mem_write(STOP,b'\x4e\x71')
        for base,neg in ((GFX,960),(INTUI,780),(EXEC,672)):
            m.mem_write(base+16,pack('>HHH',neg,0,40))
        self.put(4,EXEC)
        for offset,value in ((0,3),(4,SCREEN),(8,BMP2),(12,SCREEN+44),(16,RAS1),
                  (36,w),(40,h),(44,d1),(48,w+32),(52,h+16),(56,d2),
                  (68,BMP2),(96,1),(100,7),(104,1)):
            self.ctx(offset,value)
        self.put(SCREEN+44+36,RAS1)
        m.mem_write(SCREEN+44+32,pack('>H',0x440))
        self.put(RAS1,CTX+64); self.put(RAS1+4,BMP1)
        self.spec={}
        for i,(bm,ww,hh,depth) in enumerate(zip(BM,(w,w+32,w,w+32),(h,h+16,h,h+16),(d1,d2,d1,d2))):
            stride=(ww+15)//16*2
            size=stride*hh
            base=0x200000+i*0x200000
            planes=[base+n*(size+64) for n in range(depth)]
            m.mem_write(bm,pack('>HHBBH8I',stride,hh,0,depth,0,*planes,*([0]*(8-depth))))
            self.spec[bm]=(stride,hh,depth)
            if i<2:
                m.mem_write(CTX+(108,144)[i],pack('>9I',bm,w,h,depth,stride,hh,size,7,0))
        self.fault=fault
        self.lace=lace
        self.forbidden=False
        self.ports=[]; self.buffers=[]
        self.queues={p:[] for p in PORT}
        self.delayed=[]
        self.alloc2=False
        self.refreshes=self.attempts=self.swaps=self.rebuilds=self.tofs=self.frees=0
        self.needs_refresh=False
        self.events=[]
        self.write_copper('unobservable' if fault=='unobservable' else '')
        for addr in V:
            m.mem_write(addr,b'\x4e\x75')
            m.hook_add(UC_HOOK_CODE,self.os,begin=addr,end=addr)

    def put(self,a,v): self.m.mem_write(a,pack('>I',v&0xffffffff))
    def get(self,a): return unpack('>I',self.m.mem_read(a,4))[0]
    def ctx(self,o,v): self.put(CTX+o,v)
    def c(self,o): return self.get(CTX+o)
    def rg(self,r): return self.m.reg_read(r)

    def write_copper(self,fault=''):
        m=self.m
        self.put(GFX+34,VIEW)
        self.put(VIEW,0 if fault=='unobservable' else SCREEN+44)
        m.mem_write(VIEW+16,pack('>H',4 if self.lace else 0))
        m.mem_write(GFX+158,pack('>H',4 if self.lace else 0))
        bm=(self.get(RAS1+4),self.c(68))
        for f in range(2 if self.lace else 1):
            self.put(VIEW+4+4*f,CPR[f])
            self.put(GFX+50+4*f,COP[f])
            self.put(CPR[f],0); self.put(CPR[f]+4,COP[f])
            words=[(0x108,2),(0x10a,8 if fault!='mod' else 12)]
            for slot in range(8):
                selected=bm[slot%2]
                stride,_,depth=self.spec[selected]
                if slot//2>=depth:
                    continue
                addr=self.get(selected+8+4*(slot//2))-2+f*stride
                if fault=='ptr' and slot==1:
                    addr+=0x10000
                words.extend([(0xe0+4*slot,addr>>16),(0xe2+4*slot,addr&65535)])
            if fault=='missing': words.pop()
            words.append((0xffff,0xfffe))
            m.mem_write(CPR[f]+8,pack('>H',len(words)))
            m.mem_write(COP[f],b''.join(pack('>HH',*pair) for pair in words))

    def sealed(self): assert self.c(140)==self.c(176)==0
    def empty(self): assert not any(self.queues.values()) and not self.delayed
    def os(self,m,addr,*_):
        op=V[addr]; self.events.append(op)
        a0,a1,a6=[self.rg(A[i]) for i in (0,1,6)]
        expected=EXEC if op in ('forbid','permit','newport','delport','getmsg') else INTUI if op in ('allocsb','freesb','swap','make','rethink') else GFX
        assert a6==expected,(op,hex(a6),hex(expected))
        out=0
        if op=='forbid':
            assert not self.forbidden; self.forbidden=True
        elif op=='permit':
            assert self.forbidden; self.forbidden=False
        elif op=='newport':
            if self.fault!='port' or not self.ports:
                out=PORT[len(self.ports)]; self.ports.append(out)
        elif op=='delport':
            assert not self.buffers and a0 in self.ports
            self.empty(); self.ports.remove(a0)
        elif op=='allocsb':
            n=len(self.buffers)
            assert a0==SCREEN and a1==0 and self.rg(D[0])==1-n
            if self.fault!='allocsb' or not n:
                out=SB[n]; self.buffers.append(out)
                self.put(out,(BMP1,ALT)[n]); self.put(out+4,DBI[n])
                m.mem_write(DBI[n],bytes(80))
                if self.fault=='alias' and n:
                    self.put(ALT+8,self.get(BMP1+8))
        elif op=='freesb':
            self.sealed(); self.empty()
            assert a0==SCREEN and self.get(RAS1+4)==BMP1 and a1 in self.buffers
            self.buffers.remove(a1)
        elif op=='alloc':
            assert not self.alloc2
            stride,h,d=self.spec[ALT2]
            assert self.rg(D[0])<=stride*8 and [self.rg(D[i]) for i in (1,2,3)]==[h,d,3]
            if self.fault!='alloc2':
                self.alloc2=True; out=ALT2
        elif op=='free':
            assert a0==ALT2 and self.alloc2
            assert not self.c(0) or not self.swaps
            self.alloc2=False; self.frees+=1
        elif op=='attr':
            stride,rows,depth=self.spec[a0]
            out={0:rows,4:depth,8:stride*8,12:10}[self.rg(D[1])]
        elif op in ('wait','bottom'):
            self.sealed()
            if op=='bottom': assert a0==SCREEN+44 and not self.needs_refresh
        elif op=='swap':
            self.sealed(); self.empty()
            assert a0==SCREEN and a1 in self.buffers
            self.attempts+=1
            if self.fault=='refuse' and self.attempts==1:
                out=0
            else:
                bm=self.get(a1); assert bm!=self.get(RAS1+4)
                self.put(RAS1+4,bm)
                n=SB.index(a1)
                assert [self.get(DBI[n]+22),self.get(DBI[n]+54)]==list(PORT)
                first,second=(PORT[0],DBI[n]+8),(PORT[1],DBI[n]+40)
                if self.fault=='foreign': first=(PORT[0],0x77000)
                if n: first,second=second,first
                self.queues[first[0]].append(first[1])
                if self.fault!='timeout': self.delayed=[second]
                self.swaps+=1; out=1
                self.needs_refresh=True
                self.write_copper('ptr')
        elif op=='scroll':
            assert self.needs_refresh and a0==SCREEN+44
            self.needs_refresh=False; self.refreshes+=1
            self.write_copper(self.fault if self.fault in ('ptr','mod','missing') else '')
        elif op=='getmsg':
            assert not self.needs_refresh
            if self.queues[a0]: out=self.queues[a0].pop(0)
        elif op=='tof':
            self.tofs+=1
            for port,msg in self.delayed: self.queues[port].append(msg)
            self.delayed=[]
        elif op=='make':
            self.sealed(); self.empty(); assert self.get(RAS1+4)==BMP1
            self.rebuilds+=1
            if self.fault=='make': out=1
        elif op=='rethink':
            self.sealed(); self.empty()
            self.put(RAS1+4,ALT if self.fault=='chain' else BMP1)
            self.write_copper()
        else: raise AssertionError(op)
        if op not in ('forbid','permit'): assert not self.forbidden
        for r,v in ((D[0],out),(D[1],0xdeadbeef),(A[0],0xbad000),(A[1],0xbad100)):
            m.reg_write(r,v)

    def call(self,op,expected=1):
        m=self.m
        m.reg_write(UC_M68K_REG_SR,0)
        for i,r in enumerate(D+A): m.reg_write(r,0x98760000+i)
        for r,v in ((A[0],CTX),(A[5],INTUI),(A[6],GFX),(A[7],STACK)):
            m.reg_write(r,v)
        keep={r:m.reg_read(r) for r in D[2:]+A[:7]}
        self.put(STACK,STOP)
        m.emu_start(CODE+op,STOP,count=5000000)
        assert m.reg_read(UC_M68K_REG_PC)==STOP and self.rg(A[7])==STACK+4
        assert all(self.rg(r)==v for r,v in keep.items())
        assert self.rg(D[0])==expected&0xffffffff,(op,hex(self.rg(D[0])),self.events[-30:],self.c(180))
        assert not self.forbidden

    def close(self):
        self.call(CLOSE)
        self.sealed(); self.empty()
        assert self.get(RAS1+4)==BMP1 and self.c(68)==BMP2
        assert not self.ports and not self.buffers
        self.call(RELEASE,0); assert self.alloc2
        self.ctx(0,0); self.call(RELEASE); assert not self.alloc2

def main(vasm):
    code=assemble(vasm)
    for d1 in range(1,5):
        for d2 in range(1,5):
            for lace in (False,True):
                m=Machine(code,319 if not lace else 641,200 if not lace else 512,d1,d2,lace)
                m.call(OPEN); assert (m.c(140),m.c(176))==(1,1)
                # First PF1 swap while PF2 clean; next dirty PF2 swap restores
                # original PF1 before full rebuild (the R5 bad parity path).
                m.call(SWAP); assert m.c(184)==1 and m.c(176)==1
                m.ctx(188,1); m.call(SWAP)
                assert m.rebuilds==1 and m.c(192)==1 and m.c(176)==0
                assert m.c(140)==1 and m.c(184)==0 and m.c(188)==0
                for _ in range(3): m.call(SWAP)
                m.close()
                assert m.rebuilds==2 and m.refreshes==m.swaps==6
    m=Machine(code); m.call(OPEN); m.ctx(188,1); m.call(SWAP)
    assert m.rebuilds==1 and m.c(176)==0; m.close()
    for fault in ('port','allocsb','alloc2','unobservable'):
        m=Machine(code,fault=fault); m.call(OPEN,0)
        assert not m.ports and not m.buffers and not m.alloc2
        m.sealed()
    m=Machine(code,fault='refuse'); m.call(OPEN); m.call(SWAP,0)
    assert m.c(140)==m.c(176)==1; m.call(SWAP); m.close()
    for fault in ('alias','foreign','timeout','ptr','mod','missing','make','chain'):
        m=Machine(code,fault=fault)
        if fault=='alias': m.call(OPEN,-211)
        else:
            m.call(OPEN)
            if fault in ('make','chain'): m.ctx(188,1)
            m.call(SWAP,-211)
        assert m.c(180)==2
        m.sealed(); m.call(CLOSE,-211)
        assert len(m.ports)==len(m.buffers)==2
    print('M21_ALPHA36_DB_CPU_PASS 32 mixed-depth progressive/interlaced profiles; R5 refresh/retention; OS modeled')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
