#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G4: actual MC68020 dynamic-screen Sprite geometry CPU test.

Derived from S2j CPU harness tools/test_m19_s2j_native_geometry_gate_a.py blob 52ac4ba5ba9f7f0d1ee915c8ea6dc399ab339fe5.
New 52-byte request carries true screen width/height in the final 8 bytes.
Two independent control routes: old 320x256 pixel oracle and variable
screen geometry 16..32767 width, 1..32767 height; existing sprite widths
remain 16/32/64 and the historical sprite frame height cap stays 256.
No actual Intuition/graphics.library, Compiler C or WinUAE Runtime B.
"""
import argparse
import random
from hashlib import sha256
from itertools import product
from pathlib import Path
from struct import pack, unpack
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from m19_s2j_geometry import MIN, MAX, SCREEN, EMPTY, geometry, plane, intersection, number

CODE, STOP, SRC, DST, REQ, STACK = 0x10000,0x20000,0x30000,0x40000,0x50000,0x70000
D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)
MASK=0xffffffff


class Machine:
    def __init__(self, code):
        self.u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.u.mem_map(0,0x80000)
        self.u.mem_write(CODE,code)
        self.code_size=len(code)
        self.read_regions=[]
        self.write_regions=[]
        self.u.hook_add(UC_HOOK_MEM_READ,self.read)
        self.u.hook_add(UC_HOOK_MEM_WRITE,self.write)

    def read(self,uc,access,address,size,value,user):
        assert any(lo<=address and address+size<=hi for lo,hi in self.read_regions),(
            'unexpected read',hex(address),size)

    def write(self,uc,access,address,size,value,user):
        assert any(lo<=address and address+size<=hi for lo,hi in self.write_regions),(
            'unexpected write',hex(address),size)

    def call(self,entry,words,n,raw=None,ptrs=None):
        u=self.u
        if len(words)==11:words=tuple(words)+(320,256)
        assert len(words)==13
        request=pack('>13I',*(v&MASK for v in words))
        u.mem_write(REQ-8,b'\x35'*8+request+b'\x53'*8)
        before=b'\xa5'*(n+16)
        u.mem_write(DST-8,before)
        if raw is not None:
            u.mem_write(SRC-8,b'\x91'*8+raw+b'\x19'*8)
        for i,reg in enumerate(D+A):
            u.reg_write(reg,0x12340000+i)
        if ptrs is None:
            ptrs=(REQ,DST) if entry==0 else (SRC,DST,REQ)
        for reg,val in zip(A,ptrs):
            u.reg_write(reg,val&MASK)
        keep={reg:u.reg_read(reg) for reg in D[1:]+A}
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,STACK)
        u.mem_write(STACK,pack('>I',STOP))
        self.read_regions=[(STACK-128,STACK+4),(REQ,REQ+52),
                           (CODE,CODE+self.code_size)]
        self.write_regions=[(STACK-128,STACK),(DST,DST+n)]
        if raw is not None:
            self.read_regions.append((SRC,SRC+len(raw)))
        u.emu_start(CODE+entry,STOP,count=2000000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert all(u.reg_read(reg)==val for reg,val in keep.items())
        self.read_regions=[];self.write_regions=[]
        assert bytes(u.mem_read(REQ-8,68))==b'\x35'*8+request+b'\x53'*8
        if raw is not None:
            assert bytes(u.mem_read(SRC-8,len(raw)+16))==b'\x91'*8+raw+b'\x19'*8
        out=bytes(u.mem_read(DST-8,n+16))
        assert out[:8]==before[:8] and out[-8:]==before[-8:]
        rc=u.reg_read(D[0])
        if not rc:
            assert out==before
        return rc,out[8:-8]


def geometries(m):
    count=0
    def case(args):
        nonlocal count
        x,y,hx,hy,w,h,mode,*clip=args
        try:
            want=geometry(x,y,hx,hy,w,h,mode,tuple(clip))
        except ValueError:
            want=None
        rc,out=m.call(0,args,32)
        if want is None:
            assert rc==0,args
        else:
            assert (rc,unpack('>8i',out))==(want.status,want.words),(args,rc,out,want)
        count+=1
    for w,h,mode,hots in product((16,32,64),(1,16,256),range(4),
                                  ((-32768,32767),(3,-5),(32767,-32768))):
        hx,hy=hots
        for ox,oy in ((-w,0),(1-w,-1),(-3,-3),(0,0),(27,31),
                      (320-w,256-h),(319,255),(320,256)):
            x=ox+(w-1-hx if mode&1 else hx)
            y=oy+(h-1-hy if mode&2 else hy)
            for clip in (SCREEN,(3,5,317,253),(29,32,31,34),EMPTY):
                case((x,y,hx,hy,w,h,mode,*clip))
    for w,h,mode in product((0,15,17,16,32,64,128,-1),
                            (0,1,256,257,-1),(0,3,4,-1)):
        case((0,0,0,0,w,h,mode,*SCREEN))
    for args in ((MIN,0,1,0,16,1,0,*SCREEN),
                 (MAX,0,-1,0,16,1,0,*SCREEN),
                 (MIN,0,-32768,0,64,1,1,*SCREEN),
                 (0,MIN,0,-32768,16,256,2,*SCREEN),
                 (0,0,32768,0,16,1,0,*SCREEN),
                 (0,0,0,-32769,16,1,0,*SCREEN),
                 (0,0,0,0,16,1,0,-1,0,320,256),
                 (0,0,0,0,16,1,0,1,2,0,4),
                 (0,0,0,0,16,1,0,0,0,321,256)):
        case(args)
    rng=random.Random(0x52A1)
    for _ in range(256):
        case((rng.randint(MIN,MAX),rng.randint(MIN,MAX),
              rng.randint(-32768,32767),rng.randint(-32768,32767),
              rng.choice((16,32,64)),rng.randint(1,256),rng.randrange(4),*SCREEN))
    for ptrs in ((0,DST),(REQ,0),(REQ+1,DST),(REQ,DST+1),
                 (REQ,REQ+2),(0xfffffff0,DST),(REQ,0xfffffff0)):
        rc,_=m.call(0,(0,0,0,0,16,1,0,*SCREEN),32,ptrs=ptrs)
        assert rc==0,ptrs
        count+=1
    print('S2J_GEOMETRY_MC68020_PASS',count,flush=True)


def planes(m):
    rng=random.Random(0x52A2)
    count=0
    def case(w,h,mode,dx,dy,clip,raw):
        nonlocal count
        want=plane(raw,w,h,mode,dx,dy,clip)
        args=(w,h,mode,dx,dy,*clip,len(raw),len(raw))
        rc,got=m.call(4,args,len(raw),raw)
        assert (rc,got)==(1,want),(args,got.hex(),want.hex())
        count+=1
    for w,mode in product((16,32,64),range(4)):
        for dx in range(1-w,w):
            clip=(max(0,dx),0,min(w,w+dx),1)
            case(w,1,mode,dx,0,clip,rng.randbytes(w//8))
        for h in (7,16,256):
            # Both signed translations and internal, sub-byte mask edges.
            for ox,oy,clip in ((0,0,SCREEN),(-3,-2,SCREEN),
                                (319,255,SCREEN),(25,31,(28,32,36,36)),
                                (25,31,EMPTY)):
                p=geometry(ox+(w-1 if mode&1 else 0),
                           oy+(h-1 if mode&2 else 0),0,0,w,h,mode,clip)
                case(w,h,mode,p.dx,p.dy,p.clip,rng.randbytes(w//8*h))
    for w,depth,mode in product((16,32,64),(2,4),range(4)):
        h=7
        for _ in range(depth):
            case(w,h,mode,0,0,(3,1,7,6),rng.randbytes(w//8*h))
    # Distinct masks inside a byte and across word/long boundaries.
    for l,r in ((0,1),(2,7),(3,11),(7,8),(8,9),(15,17),(31,33),(63,64)):
        case(64,1,3,0,0,(l,0,r,1),bytes([255])*8)
    bad=0
    raw=bytes(32)
    valid=(16,16,0,0,0,0,0,16,16,32,32)
    for field,values in ((0,(0,17,128,-1)),(1,(0,257,-1)),(2,(4,-1)),
                         (3,(-16,16,MIN,MAX)),(4,(-16,16,MIN,MAX)),
                         (5,(-1,17)),(6,(-1,17)),(7,(17,-1)),(8,(17,-1)),
                         (9,(31,33)),(10,(31,33))):
        for value in values:
            args=list(valid);args[field]=value
            rc,_=m.call(4,args,32,raw)
            assert rc==0,(field,value)
            bad+=1
    for args in ((16,16,0,1,0,0,0,16,16,32,32),
                 (16,16,0,0,-1,0,0,16,16,32,32)):
        rc,_=m.call(4,args,32,raw)
        assert rc==0
        bad+=1
    for ptrs in ((0,DST,REQ),(SRC,0,REQ),(SRC,DST,0),
                 (SRC,SRC,REQ),(SRC,SRC+1,REQ),(REQ,DST,REQ),
                 (SRC,REQ+2,REQ),(SRC,DST,REQ+1),
                 (0xfffffff0,DST,REQ),(SRC,0xfffffff0,REQ),
                 (SRC,DST,0xfffffff0)):
        rc,_=m.call(4,valid,32,raw,ptrs)
        assert rc==0,ptrs
        bad+=1
    print('S2J_PLANES_MC68020_PASS',count,'REFUSALS',bad,flush=True)



def expected_dynamic(x,y,hx,hy,w,h,mode,clip,sw,sh):
    """Independent dimensions/clip oracle with checked signed32 origins."""
    if type(sw)!=int or not 16<=sw<=32767:
        raise ValueError('invalid screen width')
    if type(sh)!=int or not 1<=sh<=32767:
        raise ValueError('invalid screen height')
    if w not in (16,32,64) or w>sw:
        raise ValueError('invalid sprite width')
    if type(h)!=int or not 1<=h<=min(256,sh):
        raise ValueError('invalid sprite height')
    number(mode,0,3)
    number(x);number(y)
    number(hx,-32768,32767);number(hy,-32768,32767)
    l,t,r,b=clip
    number(l,0,sw);number(r,l,sw)
    number(t,0,sh);number(b,t,sh)
    ox=number(x-(w-1-hx if mode&1 else hx))
    oy=number(y-(h-1-hy if mode&2 else hy))
    visible=intersection((ox,oy,ox+w,oy+h),clip)
    if visible==EMPTY:
        return (3,(0,)*8)
    px=min(max(ox,0),sw-w)
    py=min(max(oy,0),sh-h)
    loc=(visible[0]-px,visible[1]-py,
         visible[2]-px,visible[3]-py)
    dx,dy=ox-px,oy-py
    status=1 if (dx,dy,loc)==(0,0,(0,0,w,h)) else 2
    return (status,(px,py,dx,dy,*loc))


def dynamic_screens(m):
    count=0
    cases=((64,64),(128,128),(256,192),(320,256),
           (352,288),(640,480),(720,576),(1280,720))
    for sw,sh in cases:
        for w in (16,32,64):
            for h in (1,17,64,256):
                if h>sh:continue
                for mode in range(4):
                    for ox,oy in ((0,0),(-8,-6),(sw-w,sh-h),
                                  (sw-3,sh-2),(sw,sh),
                                  (sw//2,sh//2)):
                        x=ox+(w-1 if mode&1 else 0)
                        y=oy+(h-1 if mode&2 else 0)
                        for clip in ((0,0,sw,sh),(3,2,sw-5,sh-2),
                                     (0,0,0,0)):
                            inp=(x,y,0,0,w,h,mode,*clip,sw,sh)
                            expect=expected_dynamic(
                                x,y,0,0,w,h,mode,clip,sw,sh)
                            rc,out=m.call(0,inp,32)
                            got=(rc,unpack('>8i',out))
                            assert got==expect,('G4 wrong geometry',inp,
                                                got,expect)
                            count+=1
    # Guard high resolution/faults: invalid input never writes the output
    # and never reads beyond the 52-byte request or its own stack.
    valid=(0,0,0,0,16,1,0,0,0,640,480,640,480)
    for sw,sh in ((0,480),(15,480),(32768,480),
                  (640,0),(640,32768),(32,0xffffffff)):
        inp=list(valid);inp[11:]=(sw,sh)
        rc,_=m.call(0,tuple(inp),32)
        assert rc==0,(sw,sh)
        count+=1
    for inp in (
        (0,0,0,0,64,1,0,0,0,32,32,32,32),
        (0,0,0,0,16,65,0,0,0,64,64,64,64),
        (0,0,0,0,16,257,0,0,0,640,480,640,480),
        (0,0,0,0,16,1,0,0,0,641,480,640,480),
        (0,0,0,0,16,1,0,0,0,640,481,640,480),
        (0,0,0,0,16,1,0,-1,0,640,480,640,480),
        (0,0,0,0,16,1,0,0,-1,640,480,640,480),
        (0,0,0,0,16,1,0,0,0,640,480,0,480),
    ):
        rc,_=m.call(0,inp,32)
        assert rc==0,('guard failed',inp)
        count+=1
    print('G4_DYNAMIC_SPRITE_GEOMETRY_CPU_PASS',count,
          'variable physical W/H, clipping, screen bounds, no DMA',
          flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',required=True,type=Path)
    args=p.parse_args()
    code=args.binary.read_bytes()
    m=Machine(code)
    geometries(m)
    planes(m)
    dynamic_screens(m)
    print('S2J_PRIVATE_KERNEL_GATE_A_PASS',len(code),sha256(code).hexdigest(),flush=True)
