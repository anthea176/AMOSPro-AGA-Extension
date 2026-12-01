#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2b: execute actual V39/V40 pointer guard and guarded Get path.

OS vectors alone are modeled. No native Intuition, physical DMA, AP20 or
AMOS qualification is inferred. The opaque OS descriptor is not mapped:
any accidental dereference of it is a hard test failure.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from
import shutil
import tempfile
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from build_m19_s2r_in_memory import assemble_bin
from emit_m19_s2d_ext_close_slice import emit, section
from m19_s3a2_lifecycle_source import blank_source, GUARD
from m19_s3a1_lifecycle_source import BLANK, S2, S3

D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
EXEC,GFX,VIEW,VP,CI,TAB,CPR1,CPR2,LOF,SHF,REC,TAGS,BLANKPTR=(
    0x28000,0x30000,0x31000,0x32000,0x33000,0x34000,0x35000,
    0x35100,0x36000,0x37000,0x38000,0x39000,0x3a000)
STOP,STACK=0x20000,0x50000
NEUTRAL=CI+176
POINTER=0x40000000
MASK=0xffffffff
VP_TAIL=0x3d000


def build(vasm):
    with tempfile.TemporaryDirectory(prefix='s3a2_pointer_') as tmp:
        work=Path(tmp)
        for name,folder in ((GUARD,S3),('M19_S2D_EXT_ATTACH_V39_MC68020.s',S2)):
            shutil.copyfile(folder/name,work/name)
        (work/BLANK).write_text(blank_source((S2/BLANK).read_text(encoding='ascii')),encoding='ascii')
        source=(
            '; AGA_NATIVE_MIN_CPU: MC68020\n'
            '    bra.w AGSP_S3A2_POINTER_PROOF\n'
            '    bra.w AGSP_S3A2_GET_ONE\n'
            '    bra.w AGSP_S2D_ACQUIRE_BLANK_PAIR\n'
            '    bra.w AGSP_S3A2_POINTER_RECEIPT\n'
            '    include "'+GUARD+'"\n'
            '    include "'+BLANK+'"\n'
            +section(emit(compact=True),'s2d_c_span:\n'))
        master=work/'guarded_get.s'
        master.write_text(source,encoding='ascii')
        raw=assemble_bin(vasm,work,master,'guard.bin')
        assert raw==assemble_bin(vasm,work,master,'guard-second.bin')
        return raw


class Machine:
    def __init__(self,code,base,width=16,priority=4,shared=False,version=40):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x60000)
        self.code,self.base=code,base
        self.u.mem_write(base,code)
        self.width=width
        self.depth=0
        self.gets=0
        self.calls=[]
        self.refusal=False
        self.wrong=False
        self.ranges=[(GFX,453,1),(VIEW,18,1),(VP,41,1),(CI,192,3),
                     (TAB,32,1),(CPR1,10,1),(CPR2,10,1),
                     (LOF,32,3),(SHF,32,3),(REC,96,1),(TAGS,24,1),
                     (BLANKPTR,16,1)]
        self.w32(4,EXEC)
        for off in (132,138,534):
            self.u.mem_write(EXEC-off,b'\x4e\x75')
        self.u.mem_write(GFX-930,b'\x4e\x75')
        self.w16(GFX+16,1100);self.w16(GFX+18,453);self.w16(GFX+20,version)
        self.w32(GFX+34,VIEW);self.w32(GFX+38,CI)
        self.w32(GFX+50,LOF);self.w32(GFX+54,LOF if shared else SHF)
        self.w8(GFX+166,0xfd);self.w32(GFX+208,TAB)
        self.w8(GFX+237,3);self.w16(GFX+444,width//16)
        fmode={16:0,32:4,64:12}[width]
        self.w16(GFX+446,fmode);self.w8(GFX+448,1)
        self.w16(GFX+450,width//16);self.w8(GFX+452,0)
        self.w32(VIEW,VP);self.w32(VIEW+4,CPR1)
        self.w32(VIEW+8,0 if shared else CPR2)
        self.w16(VP+24,320);self.w16(VP+26,256);self.w16(VP+32,0x5000)
        self.w8(VP+34,priority*8+4)
        self.w16(CI+28,0x1fc);self.w16(CI+30,fmode|3)
        for ch in range(8):
            self.w16(CI+88+8*ch,0x120+4*ch)
            self.w16(CI+92+8*ch,0x122+4*ch)
            self.copper(ch,NEUTRAL)
        self.w32(TAB,POINTER);self.copper(0,0x110000)
        for cpr,stream in ((CPR1,LOF),(CPR2,SHF)):
            self.w32(cpr+4,stream);self.w16(cpr+8,5)
            self.u.mem_write(stream,pack('>5I',0x01040000|priority*8|4,
                0x010c0011,0x01fc0000|fmode|3,0x01070000,0xfffffffe))
        for off,value in ((0,GFX),(4,BLANKPTR),(12,width),(16,2),(20,1),
                          (28,width),(36,VP),(40,VIEW),(44,CI),(48,TAB),
                          (88,LOF),(92,LOF if shared else SHF)):
            self.w32(REC+off,value)
        self.u.mem_write(TAGS,pack('>6I',0x82000020,1,0,0,0,0))
        self.w16(BLANKPTR+10,65535)
        self.w16(BLANKPTR+12,width//16)
        self.u.hook_add(UC_HOOK_MEM_READ,self.on_read)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.on_write)
        self.u.hook_add(UC_HOOK_CODE,self.os)

    def read(self,a,n):return bytes(self.u.mem_read(a,n))
    def get(self,a):return unpack_from('>I',self.read(a,4))[0]
    def word(self,a):return unpack_from('>H',self.read(a,2))[0]
    def w8(self,a,v):self.u.mem_write(a,bytes([v]))
    def w16(self,a,v):self.u.mem_write(a,pack('>H',v))
    def w32(self,a,v):self.u.mem_write(a,pack('>I',v&MASK))
    def copper(self,ch,p):
        self.w16(CI+90+8*ch,p>>16);self.w16(CI+94+8*ch,p&65535)
    def span(self,a,n):
        return next((flags for p,size,flags in self.ranges if p<=a and a+n<=p+size),0)
    def on_read(self,u,access,a,n,v,user):
        assert ((STACK-4096<=a and a+n<=STACK+4)
                or (self.base<=a and a+n<=self.base+len(self.code))
                or (4<=a and a+n<=8)
                or self.span(a,n)),('unexpected read',hex(a),n)
    def on_write(self,u,access,a,n,v,user):
        assert ((STACK-4096<=a and a+n<=STACK)
                or (self.entry in (4,8) and REC+24<=a and a+n<=REC+28)),(
                    'native write outside stack or sticky receipt',hex(a),n)
    def volatile(self,rc):
        for r,v in ((D[0],rc),(D[1],0xdead1001),(A[0],0xdead2000),(A[1],0xdead3000)):
            self.u.reg_write(r,v&MASK)
    def os(self,u,address,size,user):
        if address==EXEC-132:
            assert self.depth==0
            self.depth=1;self.calls.append('Forbid');self.volatile(0)
        elif address==EXEC-138:
            assert self.depth==1
            self.depth=0;self.calls.append('Permit');self.volatile(0)
        elif address==EXEC-534:
            assert self.depth==1
            self.volatile(self.span(u.reg_read(A[1]),1))
        elif address==GFX-930:
            assert self.depth==1 and u.reg_read(A[2])==BLANKPTR
            assert self.get(REC+24)==4
            assert unpack_from('>6I',self.read(u.reg_read(A[1]),24))==(0x82000020,1,0,0,0,0)
            assert self.read(GFX+166,1)[0]&3==1
            assert self.word(GFX+444)==self.width//16
            self.gets+=1;self.calls.append('Get1')
            if self.refusal:self.volatile(-1);return
            if self.wrong:self.volatile(0);return
            self.w8(GFX+166,self.read(GFX+166,1)[0]|2)
            self.w16(BLANKPTR+10,1)
            self.volatile(1)
    def invoke(self,entry):
        self.entry=entry
        u=self.u
        # Direct proof models its caller already inside Forbid.
        self.depth=int(entry in (0,12))
        before=(self.read(CI,192),self.read(TAB,32),self.read(VIEW,18),
                self.read(VP,41),self.read(LOF,32),self.read(SHF,32))
        for i,r in enumerate(D+A):u.reg_write(r,0x55000000+i)
        u.reg_write(D[0],self.width);u.reg_write(A[0],GFX if entry==0 else REC)
        u.reg_write(A[1],VP if entry==0 else TAGS)
        u.reg_write(A[2],BLANKPTR);u.reg_write(A[3],REC);u.reg_write(A[6],GFX)
        keep={r:u.reg_read(r) for r in (D[1:] if entry in (0,12) else D[2:])+A}
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,STACK);self.w32(STACK,STOP)
        u.emu_start(self.base+entry,STOP,count=1000000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP and u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert all(u.reg_read(r)==v for r,v in keep.items())
        assert self.depth==int(entry in (0,12))
        assert before==(self.read(CI,192),self.read(TAB,32),self.read(VIEW,18),
                        self.read(VP,41),self.read(LOF,32),self.read(SHF,32))
        assert self.read(self.base,len(self.code))==self.code
        rc=u.reg_read(D[0]);reason=u.reg_read(D[1])
        return (rc,reason)


def qualify(code,base,version):
    good=bad=0
    for width in (16,32,64):
        for priority in range(1,5):
            for shared in (False,True):
                m=Machine(code,base,width,priority,shared,version)
                assert m.invoke(0)[0]==7 and not m.gets
                assert m.invoke(8)==(1,0) and m.gets==1 and m.get(REC+24)==5
                assert m.calls==['Forbid','Get1','Permit']
                assert m.invoke(12)[0]==7  # held but unpublished
                good+=1
    # Progressive LoadView can leave a residual short-list pointer.
    # An inactive stream must not be scanned or dereferenced.
    for width in (16,32,64):
        for residual in (SHF,CI+164,0,0xdead0000):
            m=Machine(code,base,width=width,shared=True,version=version)
            m.w32(GFX+54,residual);m.w32(REC+92,residual)
            m.w32(SHF,0x01240000)
            assert m.invoke(0)[0]==7 and not m.gets
            assert m.invoke(8)==(1,0) and m.invoke(12)[0]==7
            assert m.calls==['Forbid','Get1','Permit']
            good+=1
        for address in (VIEW+16,GFX+158):
            m=Machine(code,base,width=width,shared=True,version=version)
            m.w32(GFX+54,SHF);m.w32(REC+92,SHF)
            m.w16(address,4)
            assert m.invoke(0)[0]==0
            assert m.invoke(4)==(MASK,1) and not m.gets
            bad+=1
        # The same short list becomes relevant on an interlaced
        # transition: unsafe SPR1 writes must refuse, safe lists pass.
        m=Machine(code,base,width=width,shared=True,version=version)
        m.w32(GFX+54,SHF);m.w32(REC+92,SHF)
        m.w32(SHF+12,0x01240000)
        assert m.invoke(0)[0]==7
        m.w16(VIEW+16,4);m.w16(GFX+158,4);m.w32(VIEW+8,CPR2)
        assert m.invoke(0)[0]==0 and not m.gets
        m.w32(SHF+12,0x01070000)
        assert m.invoke(0)[0]==7
        m.w32(VIEW+8,0)
        assert m.invoke(0)[0]==0
        m.w16(VIEW+16,0);m.w16(GFX+158,0)
        assert m.invoke(0)[0]==7
        good+=1;bad+=2
    # The real Intuition View can retain successors behind the AGA head.
    # No foreign writes or dereferences beyond validated Next fields.
    def tail(m,count):
        for i in range(count):
            p=VP_TAIL+i*64
            m.ranges.append((p,41,1))
            m.u.mem_write(p,bytes([0xa7])*41)
            m.w32(p,VP_TAIL+(i+1)*64 if i+1<count else 0)
        m.w32(VP,VP_TAIL if count else 0)
    for width in (16,32,64):
        for count in (1,2,16):
            for shared in (False,True):
                m=Machine(code,base,width=width,shared=shared,version=version)
                if shared:
                    m.w32(GFX+54,CI+164);m.w32(REC+92,CI+164)
                    m.w16(VIEW+16,0x5000);m.w16(GFX+158,0x5000)
                tail(m,count)
                before=m.read(VP_TAIL,count*64)
                assert m.invoke(0)[0]==7 and not m.gets
                assert m.invoke(8)==(1,0) and m.invoke(12)[0]==7
                assert m.calls==['Forbid','Get1','Permit']
                assert m.read(VP_TAIL,count*64)==before
                good+=1
        for link in (VP,VP_TAIL,VP_TAIL+1,0xdead0000,0xfffffff0):
            m=Machine(code,base,width=width,version=version)
            tail(m,1);m.w32(VP_TAIL,link)
            assert m.invoke(0)[0]==0 and m.invoke(4)==(MASK,1) and not m.gets
            assert m.calls==['Forbid','Permit']
            bad+=1
        for count,cycle in ((17,False),(3,True)):
            m=Machine(code,base,width=width,version=version)
            tail(m,count)
            if cycle:m.w32(VP_TAIL+2*64,VP_TAIL+64)
            assert m.invoke(0)[0]==0 and m.invoke(4)==(MASK,1) and not m.gets
            bad+=1
        # A legal chain does NOT excuse a conflict in either active list.
        for stream in (LOF,SHF):
            for word in (0x01240000,0x014a0080,0x01040004,0x010c0021,0x01fc000c if width!=64 else 0x01fc0000):
                m=Machine(code,base,width=width,version=version)
                tail(m,2);m.w32(stream+12,word)
                assert m.invoke(0)[0]==0 and m.invoke(4)==(MASK,1) and not m.gets
                bad+=1
    # Recreate the actual 16px V40.24 witness from the author's log:
    # linked VP, progressive SHF residue, BPLCON2/4, FMODE and end index.
    # Other Copper instructions are safe synthetic placeholders.
    m=Machine(code,base,width=16,priority=4,shared=True,version=version)
    tail(m,1)
    m.w16(GFX+16,1076);m.w16(GFX+18,544);m.w16(GFX+22,24)
    m.w16(GFX+158,0x5000);m.w16(VIEW+16,0x5000)
    m.w16(CI+30,0);m.w32(GFX+54,CI+164);m.w32(REC+92,CI+164)
    stream=[0x01800000]*571
    stream[529]=0x010c0011;stream[532]=0x01040224
    stream[557]=0x01fc0003;stream[558]=0xfffffffe
    m.ranges=[r for r in m.ranges if r[0]!=LOF]+[(LOF,len(stream)*4,3)]
    m.u.mem_write(LOF,pack('>571I',*stream));m.w16(CPR1+8,571)
    assert m.invoke(0)[0]==7 and m.invoke(8)==(1,0) and m.invoke(12)[0]==7
    good+=1
    # Mutations cover the actual native proof, including both Copper lists
    # and access bounds. No Get should start, not even a speculative one.
    mutations=(
        (GFX+20,2,38),(GFX+18,2,450),
        (GFX+16,2,1026),(GFX+166,1,0xfc),(GFX+166,1,0xff),
        (GFX+448,1,0),(GFX+448,1,3),(GFX+452,1,1),
        (GFX+452,1,2),(GFX+444,2,2),(GFX+237,1,4),
        (GFX+208,4,0),(GFX+208,4,0xdead0000),
        (TAB,4,0),(TAB,4,POINTER+1),(TAB+4,4,POINTER),
        (GFX+38,4,0),(CI+28,2,0x1fe),(CI+30,2,4),
        (CI+96,2,0x120),(CI+100,2,0x122),(CI+102,2,0),
        (GFX+34,4,0),(VIEW,4,0),(VP,4,VP),(VP+12,4,0x1000),
        (VP+20,4,0x1000),(VP+24,2,640),(VP+26,2,512),
        (VP+32,2,0x5001),(VP+34,1,4),(VP+34,1,0x25),
        (VIEW+4,4,0),(CPR1+4,4,SHF),(CPR1+8,2,0),
        (CPR1+8,2,8193),(CPR1+8,2,9),(VIEW+8,4,0xdead0000),
        (GFX+54,4,0),(LOF,4,0x01240000),(LOF,4,0x01260000),
        (SHF,4,0x01480000),(SHF,4,0x014a0080),
        (SHF,4,0x014c0000),(SHF,4,0x014e0000),
        (LOF,4,0x00880000),(SHF,4,0x008a0000),
        (LOF,4,0x01040004),(SHF+4,4,0x010c0021),
        (SHF+8,4,0x01fc0004),(LOF+16,4,0x01070000),
        (LOF,4,0x01800000),(LOF+4,4,0x01800000),
        (LOF+8,4,0x01800000),(LOF+12,4,0x00010001),
    )
    for a,n,v in mutations:
        m=Machine(code,base,version=version)
        {1:m.w8,2:m.w16,4:m.w32}[n](a,v)
        assert m.invoke(0)[0]==0,(hex(a),v)
        assert m.invoke(4)==(MASK,1) and not m.gets and not m.get(REC+24)
        assert m.calls==['Forbid','Permit']
        bad+=1
    # Correct proof but stale receipt or invalid exact tag list.
    for a,v in ((REC+40,0),(REC+44,0),(REC+48,0),(REC+88,SHF),
                (REC+92,LOF),(REC+20,0),(REC+16,4),(REC+8,BLANKPTR),
                (TAGS,0),(TAGS+4,0),(TAGS+8,1)):
        m=Machine(code,base,version=version);m.w32(a,v)
        assert m.invoke(4)==(MASK,1) and not m.gets and not m.get(REC+24)
        bad+=1
    for mode in ('refusal','wrong'):
        m=Machine(code,base,version=version)
        setattr(m,mode,True)
        assert m.invoke(8)==((0,2) if mode=='refusal' else (0,3))
        assert m.gets==1 and m.get(REC+24)==(4 if mode=='refusal' else 0x80000004)
    # Actual descriptor width must be checked before invoking Get.
    m=Machine(code,base,version=version);m.w16(BLANKPTR+12,2)
    assert m.invoke(4)==(MASK,1) and not m.gets and not m.get(REC+24)
    bad+=1
    # A published odd receipt must be the exact table and stream owner.
    frame,stream=0x3b000,0x3c000
    for width in (16,32,64):
        m=Machine(code,base,width=width,version=version)
        assert m.invoke(12)[0]==7  # private vacant receipt
        assert m.invoke(8)==(1,0) and m.invoke(12)[0]==7
        m.ranges.extend(((frame,16,1),(stream,18*width//4,3)))
        m.w32(frame,stream);m.w16(frame+4,16)
        m.w16(frame+10,1);m.w16(frame+12,width//16)
        m.w32(REC+52,frame);m.w32(REC+60,16);m.w32(REC+24,31)
        m.w32(TAB+4,frame);m.copper(1,stream)
        assert m.invoke(12)[0]==7
        for address,n,wrong in ((TAB+4,4,POINTER),(TAB,4,frame),
                (GFX+166,1,0xfd),(GFX+448,1,3),(GFX+452,1,2),
                (REC+24,4,15),(REC+84,4,0x80000001),(frame+10,2,0),
                (frame+12,2,8),(stream+3,1,128),(stream+width//8+1,1,128),
                (CI+102,2,0),(SHF+4,4,0x010c0021)):
            original=m.read(address,n)
            {1:m.w8,2:m.w16,4:m.w32}[n](address,wrong)
            assert m.invoke(12)[0]==0,(version,width,hex(address))
            m.u.mem_write(address,original)
            assert m.invoke(12)[0]==7
            bad+=1
        good+=1
    print('S3A2_V39PLUS_GUARDED_GET_CPU_PASS',hex(base),'V'+str(version),'success',good,
          'refusals',bad,'sticky OS refusal/quarantine PASS',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    a=p.parse_args()
    code=build(a.vasm.resolve())
    for base in (0x10000,0x18000):
        for version in (39,40,41,46,47,54):qualify(code,base,version)
    print('S3A2_V39PLUS_POINTER_GUARD_TARGETED_PASS',len(code),sha256(code).hexdigest(),flush=True)


if __name__=='__main__':main()
