#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P9d real MC68020 geometry/body, complete per-phase OS-call model and trace write.
The modeled OS constructs synthetic LOF words; NOT a Copper/DMA emulator.
"""
from pathlib import Path
from struct import pack, unpack_from
import sys
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn.m68k_const import *

raw=Path(sys.argv[1]).read_bytes()
assert raw.count(b'P9DM')==1
geo,copy,case,state,size,entry,trace,logentry,rec=unpack_from('>9I',raw,raw.index(b'P9DM')+4)
assert 0<geo<copy<len(raw) and 0<case<state<len(raw) and size==112 and rec==4160
CASES=((32,96,16,8),(14,96,16,4),(14,0,256,4),(14,0,256,8))
STOP,STACK,SRC,DST=0x80000,0x90000,0x50000,0x54000

def header(vs,ve,x):
    return ((vs&255)<<24)|((x>>1)<<16)|((ve&255)<<8)|((vs>>8)<<2)|((ve>>8)<<1)|(x&1)

def run(base):
    u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
    u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
    u.mem_map(0,0x100000)
    u.mem_write(base,raw)
    st=base+state
    def w(off,val):
        u.mem_write(st+off,pack('>I',val&0xffffffff))
    def r(off):
        return unpack_from('>I',u.mem_read(st+off,4))[0]
    def call(off):
        u.mem_write(STACK,pack('>I',STOP))
        u.reg_write(UC_M68K_REG_A7,STACK)
        u.reg_write(UC_M68K_REG_A5,st)
        u.emu_start(base+off,STOP,count=100000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        return u.reg_read(UC_M68K_REG_D0)
    n=0
    body=bytes((i*73+17)&255 for i in range(256))
    u.mem_write(SRC,body)
    for top in (29,30,31,44,48,49):
        for ph in range(5):
            for x in (100,101,158,159):
                original=header(top+96,top+112,x)
                u.mem_write(st,bytes(size))
                w(44,original);w(88,0x12345678);w(92,0xabcdef00)
                w(100,0xdeadbeef);w(104,0xabcdef00)
                u.mem_write(base+case,pack('>I',ph))
                before=bytes(u.mem_read(st,size))
                ok=30<=top<=48 and ph<4
                assert call(geo)==int(ok),(top,ph,x)
                if not ok:
                    assert bytes(u.mem_read(st,size))==before
                    n+=1
                    continue
                wval,y,h,moves=CASES[ph]
                line=top+wval if ph==0 else wval
                reset=top+33 if ph==0 else (top-1 if ph==3 else 0)
                assert r(44)==header(top+y,top+y+h,x)
                assert r(88)==(reset<<24)|0x5678
                assert r(92)==(line<<24)|0x0041fffe
                assert r(100)==h and r(104)==(line-top)&0xffffffff
                assert r(108)==moves
                # Both even and odd bodies use exactly the same copy helper.
                for k in range(2):
                    dst=DST+k*8192
                    u.mem_write(dst-8,b'\xa7'*(8192+16))
                    u.reg_write(UC_M68K_REG_A0,SRC)
                    u.reg_write(UC_M68K_REG_A1,dst)
                    call(copy)
                    nbytes=h*16
                    assert bytes(u.mem_read(dst,nbytes))==body*(h//16)
                    assert u.reg_read(UC_M68K_REG_A1)==dst+nbytes
                    assert bytes(u.mem_read(dst-8,8))==b'\xa7'*8
                    assert bytes(u.mem_read(dst+nbytes,8192-nbytes+8))==b'\xa7'*(8192-nbytes+8)
                    assert bytes(u.mem_read(SRC,256))==body
                n+=1
    print('P9D_GEOMETRY_CPU_PASS',hex(base),n,flush=True)
    return n

assert run(0x10000)+run(0x20000)==240

# Reuse P3c OS call model. REAL P9d case entry, synthetic LOF words.
import test_m19_s3a3_copper_attach64 as p
from struct import unpack
from unicorn import UC_HOOK_CODE
RP,CI=0x66100,0x70000

class Model(p.Model):
    def __init__(self,base,version,top,phase,fault=None):
        self.phase=phase
        super().__init__(raw,base,version,fault,top=top)
        self.w32(base+case,phase)
        self.w32(p.WIN+50,RP)
        self.w32(p.GFX+38,CI)
        self.w32(CI+28,0x01fc000c)
        self.w32(CI+152,0x0e01fffe)
        self.w32(CI+156,0x0e01fffe)
        self.w32(CI+160,0x008a0000)
        for off in (342,348,354,240,60,228):
            self.vectors[p.GFX-off]=(p.GFX,off)
            self.u.mem_write(p.GFX-off,b'\x4e\x75')
        self.labels=[]
    def on_write(self,u,access,addr,n,v,user):
        h=CASES[self.phase][2]
        if p.STREAM in self.alloc and any(q<=addr and addr+n<=q+p.HEAD+h*16 for q in (p.STREAM,p.ODD)):
            assert not self.seen_overlay
            return
        return super().on_write(u,access,addr,n,v,user)
    def os(self,u,pc,n,user):
        if pc==p.EX-534 and CI<=self.a(1)<CI+164:
            self.ret(2)
            return
        if pc in (p.GFX-x for x in (342,348,354,240,60,228)):
            off=p.GFX-pc
            assert not self.depth and p.GFX in self.open
            if off!=228:assert self.a(1)==RP
            if off==60:
                assert self.d(0)==24
                self.labels.append(bytes(u.mem_read(self.a(0),24)).decode().strip())
                if len(self.labels)==1:assert self.seen_overlay and self.r32(p.VP+20)==p.UCL
            return
        return super().os(u,pc,n,user)
    def merge(self):
        if not self.r32(p.VP+20):
            self.w32(p.LOF,0xfffffffe);self.w16(p.CPR+8,1)
            return
        w,y,h,moves=CASES[self.phase]
        line=self.top+w if self.phase==0 else w
        reset=self.top+33 if self.phase==0 else (self.top-1 if self.phase==3 else 0)
        assert self.ops[0]==('wait',(line-self.top)&0xffffffff,0x40)
        assert self.ops[-1]==('wait',10000,255)
        assert len(self.ops)==moves+2
        regs=[0x120,0x122,0x124,0x126]+([0x140,0x142,0x148,0x14a] if moves==8 else [])
        assert [x[1] for x in self.ops[1:-1]]==regs
        assert ((self.ops[1][2]<<16)|self.ops[2][2])==p.STREAM
        assert ((self.ops[3][2]<<16)|self.ops[4][2])==p.ODD
        assert all(x[2]==reset<<8 for x in self.ops[5:-1])
        stream=bytes(self.u.mem_read(p.STREAM,p.STREAM_BYTES))
        odd=bytes(self.u.mem_read(p.ODD,p.STREAM_BYTES))
        x=(self.calibration[1]<<1)|(self.calibration[3]&1)
        hdr=header(self.top+y,self.top+y+h,x)
        want=pack('>I',hdr)+bytes(4)+pack('>H',hdr&65535)+bytes(6)
        assert stream[:16]==want and odd[:16]==p.attached_header(want)
        for data,body in ((stream,self.source_pixels[0]),(odd,self.source_pixels[1])):
            assert data[16:16+h*16]==body*(h//16)
            assert data[16+h*16:]==bytes(p.STREAM_BYTES-16-h*16)
        assert self.placements=={ch:(20+72*(ch//2),96) for ch in range(1,8)}
        assert self.r32(p.TAB+4)==p.DESCS+16
        assert self.r16(p.GFX+444)==4 and self.r16(p.GFX+446)==12
        self.stream_snapshot=stream+odd
        words=[0x01fc000c,0x0801fffe,0x01fe0000,(line<<24)|0x0041fffe]
        words.extend((r<<16)|v for op,r,v in self.ops[1:-1])
        if self.fault=='merge':words[5]^=2
        if self.fault=='mergewait':words[3]^=0x01000000
        if self.fault=='mergeextra':words.append(0x01440000)
        if self.fault=='mergeskip':words[2]=0x0801ffff
        if self.fault=='mergejump':words[2]=0x008a0000
        if self.fault=='mergedma':words[2]=0x00960020
        words.append(0xfffffffe)
        self.u.mem_write(p.LOF,pack('>'+str(len(words))+'I',*words))
        self.w16(p.CPR+8,len(words))
        self.seen_overlay=True
        self.words=words
    def run_case(self):
        self.w32(p.STACK,p.STOP)
        self.u.reg_write(p.A[7],p.STACK)
        self.u.emu_start(self.base+entry,p.STOP,count=2500000)
        assert self.u.reg_read(UC_M68K_REG_PC)==p.STOP
        assert self.a(7)==p.STACK+4
        assert not self.depth and not self.open and not self.window and self.closed
        assert not self.own and not self.alloc and not self.data and not self.cl
        assert self.r8(p.GFX+166)==1 and self.r8(p.GFX+448)==1
        assert self.r32(p.TAB)==0x12345678 and self.r32(p.VP+20)==0
        assert self.stream_freed and self.copper_freed
        recaddr=self.base+trace+self.phase*rec
        meta=unpack('>16I',self.u.mem_read(recaddr,64))
        w,y,h,moves=CASES[self.phase]
        line=self.top+w if self.phase==0 else w
        reset=self.top+33 if self.phase==0 else (self.top-1 if self.phase==3 else 0)
        assert meta[0]==0x50394431 and meta[1]==self.phase
        assert meta[3:10]==((line<<24)|0x0041fffe,reset<<8,(line-self.top)&0xffffffff,h,moves,len(self.words),len(self.words))
        assert meta[10:16]==(0x01fc000c,0x0e01fffe,0x0e01fffe,0x008a0000,self.version,12)
        assert tuple(unpack('>'+str(len(self.words))+'I',self.u.mem_read(recaddr+64,len(self.words)*4)))==tuple(self.words)
        if not self.fault:
            assert len(self.labels)==2 and self.labels[0].startswith('P9D '+str(self.phase+1))
            assert self.labels[1]=='END - 3 REFERENCES' and self.normal_cursor
        return self.d(0)

cases=0
for base in (0x10000,0x20000):
    for phase in range(4):
        for version in (39,40,47):
            for top in (30,44,48):
                m=Model(base,version,top,phase)
                assert m.run_case()==0,(base,phase,version,top)
                cases+=1
        for fault in ('merge','mergewait','mergeextra','mergeskip','mergejump','mergedma'):
            m=Model(base,40,44,phase,fault)
            assert m.run_case()==19,(phase,fault,m.d(0))
            cases+=1
assert cases==120
print('P9D_COMPLETE_CASE_CPU_PASS',cases,flush=True)

# Real DOS writer against LVO mock. No actual DOS IO.
for base in (0x10000,0x20000):
    for fault in ('','library','open','write','close'):
        u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        u.mem_map(0,0x100000);u.mem_write(base,raw)
        EX,DOS=0x60000,0x62000
        u.mem_write(4,pack('>I',EX))
        vec={EX-552:'library',EX-414:'closelib',DOS-30:'open',DOS-48:'write',DOS-36:'close'}
        for pc in vec:u.mem_write(pc,b'\x4e\x75')
        expected=bytes((i*3)&255 for i in range(rec*4))
        u.mem_write(base+trace,expected)
        calls=[]
        def hook(u,pc,n,user):
            if pc not in vec:return
            op=vec[pc];calls.append(op)
            def reg(x):return u.reg_read(x)
            def ret(n):u.reg_write(UC_M68K_REG_D0,n&0xffffffff)
            if op=='library':
                assert bytes(u.mem_read(reg(UC_M68K_REG_A1),12))==b'dos.library\0'
                ret(0 if fault=='library' else DOS)
            elif op=='open':
                assert reg(UC_M68K_REG_D2)==1006
                assert bytes(u.mem_read(reg(UC_M68K_REG_D1),19))==b'RAM:P9D_COPPER.BIN\0'
                ret(0 if fault=='open' else 0x1234)
            elif op=='write':
                assert reg(UC_M68K_REG_D1)==0x1234 and reg(UC_M68K_REG_D3)==rec*4
                assert bytes(u.mem_read(reg(UC_M68K_REG_D2),rec*4))==expected
                ret(-1 if fault=='write' else rec*4)
            elif op=='close':
                assert reg(UC_M68K_REG_D1)==0x1234
                ret(0 if fault=='close' else 1)
            elif op=='closelib':assert reg(UC_M68K_REG_A1)==DOS
        u.hook_add(UC_HOOK_CODE,hook)
        u.mem_write(STACK,pack('>I',STOP));u.reg_write(UC_M68K_REG_A7,STACK)
        u.emu_start(base+logentry,STOP,count=100000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP and u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert u.reg_read(UC_M68K_REG_D0)==(0 if fault else 1)
        assert calls==(['library'] if fault=='library' else ['library','open','closelib'] if fault=='open' else ['library','open','write','close','closelib'])
print('P9D_DOS_WRITER_CPU_PASS',10,flush=True)

