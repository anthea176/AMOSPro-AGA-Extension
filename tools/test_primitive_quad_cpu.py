#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Checked Line/Quad ABI on MC68020. Independent directed half-plane oracle."""
import argparse
import hashlib
import math
from pathlib import Path
from struct import pack
import subprocess
import tempfile
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn import m68k_const as k

ROOT = Path(__file__).resolve().parents[1]
SRC = 'src/native/primitives/PRIMITIVES_MC68020.s'
D = [getattr(k,'UC_M68K_REG_D'+str(i)) for i in range(8)]
A = [getattr(k,'UC_M68K_REG_A'+str(i)) for i in range(8)]
BM, XY, EXEC, GFX, STOP, SP = 0x30000,0x31000,0x20000,0x24000,0x10000,0xf0000


def assemble(vasm, *options):
    with tempfile.TemporaryDirectory() as tmp:
        blobs = []
        for n in range(2):
            out = Path(tmp)/str(n)
            subprocess.run([str(vasm.resolve()),'-Fbin','-m68020','-no-opt','-quiet',
                            *options,'-o',str(out),SRC],cwd=ROOT,check=True)
            blobs.append(out.read_bytes())
        assert blobs[0]==blobs[1] and len(blobs[0])<65535
        print('MC68020 pair',len(blobs[0]),hashlib.sha256(blobs[0]).hexdigest())
        return blobs[0]


def coverage(points,w,h):
    edges = list(zip(points,points[1:]+points[:1]))
    def side(a,b,p):
        return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
    signs = [side(a,b,points[(i+2)%4]) for i,(a,b) in enumerate(edges)]
    if max(signs)<0:
        edges = [(b,a) for a,b in edges]
    elif min(signs)<=0:
        return set()
    # Increasing screen y. For this winding top goes right, left goes up.
    limits = [(a,b,0 if b[1]<a[1] or (a[1]==b[1] and b[0]>a[0]) else 1)
              for a,b in edges]
    xs,ys=zip(*points)
    return {(x,y) for y in range(max(min(ys),0),min(max(ys)+1,h))
            for x in range(max(min(xs),0),min(max(xs)+1,w))
            if all(side(a,b,(x,y))>=limit for a,b,limit in limits)}


class Test:
    plane_slot = 0x20000

    def __init__(self,code,pc):
        self.pc = pc
        self.n = 0
        u = self.u = Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        u.ctl_set_cpu_model(k.UC_CPU_M68K_M68020)
        u.mem_map(0,0x400000)
        u.mem_write(pc,code)
        u.mem_write(4,pack('>I',EXEC))
        u.mem_write(GFX+16,pack('>HHH',960,0,40))
        for addr in [EXEC-534,GFX-960,GFX-228]:
            u.mem_write(addr,b'\x4e\x75')
            u.hook_add(UC_HOOK_CODE,self.os,begin=addr,end=addr)

    def os(self,u,pc,size,user):
        if pc==EXEC-534:
            addr=u.reg_read(A[1])
            assert u.reg_read(A[6])==EXEC
            result=2 if any(p<=addr<p+self.size for p in self.planes) and addr!=self.fast else 0
        elif pc==GFX-960:
            assert u.reg_read(A[0])==BM and u.reg_read(A[6])==GFX
            result=self.attrs[u.reg_read(D[1])]
        else:
            assert u.reg_read(A[6])==GFX
            self.waits+=1
            result=0
        u.reg_write(D[0],result)
        for reg in (A[0],A[1],D[1]):
            u.reg_write(reg,0xdeadbeef)

    def prepare(self):
        pass

    def run(self,points,depth=4,pen=5,w=67,h=51,refuse='',line=False):
        u=self.u
        self.n+=1
        self.waits=0
        stride=((w+15)//16)*2+4
        self.size=stride*h
        self.attrs={0:h,4:depth,8:w,12:10}
        assert self.size+16 <= self.plane_slot
        self.planes=[0x100000+i*self.plane_slot for i in range(depth)]
        self.fast=self.planes[-1] if refuse=='fast' else None
        if refuse=='flags': self.attrs[12]=2
        if refuse=='width': self.attrs[8]-=1
        if refuse=='depth': self.attrs[4]+=1
        u.mem_write(BM,pack('>HHBBH',2 if refuse=='stride' else stride,h,0,depth,0))
        u.mem_write(XY,b''.join(pack('>ii',*p) for p in points))
        for i,p in enumerate(self.planes):
            u.mem_write(BM+8+4*i,pack('>I',p))
            u.mem_write(p-8,bytes([0xa5^i])*(self.size+16))
        u.reg_write(k.UC_M68K_REG_SR,0)
        for i,reg in enumerate(D+A):
            u.reg_write(reg,0x98760000+i)
        for reg,val in zip(D[:4]+[A[0],A[1],A[6],A[7]],
                           [pen,w,h,int(refuse!='safe'),BM,XY,GFX,SP]):
            u.reg_write(reg,val)
        self.prepare()
        keep={r:u.reg_read(r) for r in D[2:]+A[:7]}
        u.mem_write(SP,pack('>I',STOP))
        u.emu_start(self.pc+(0 if line else 4),STOP,count=2000000)
        assert u.reg_read(k.UC_M68K_REG_PC)==STOP and u.reg_read(A[7])==SP+4
        assert all(u.reg_read(r)==v for r,v in keep.items())
        pixels=set() if refuse else ({(x,3) for x in range(8)} if line else coverage(points,w,h))
        assert u.reg_read(D[0])==int(bool(pixels)),(points,refuse,u.reg_read(D[0]))
        if refuse: assert self.waits==0
        for i,p in enumerate(self.planes):
            ref=bytearray([0xa5^i])*(self.size+16)
            for x,y in pixels:
                at=8+y*stride+x//8
                mask=128>>(x%8)
                if (pen>>i)&1: ref[at]|=mask
                else: ref[at]&=255^mask
            got=u.mem_read(p-8,len(ref))
            if ref!=got:
                j=next(j for j in range(len(ref)) if ref[j]!=got[j])
                raise AssertionError((points,i,j,ref[j],got[j]))
        return pixels


def cube(deg):
    # Synthetic perspective projection. The face nearest the camera on
    # each axis is selected by the outward normal and camera position.
    c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg))
    u,v=math.cos(0.52),math.sin(0.52)
    def project(p):
        x,y,z=p
        x,z=c*x+s*z,c*z-s*x
        y,z=u*y-v*z,u*z+v*y
        return round(160+130*x/(6+z)),round(142+130*y/(6+z))
    camera=(6*u*s,-6*v,-6*u*c)
    for axis,value in enumerate(camera):
        if abs(value)<=1:
            continue
        face=[]
        for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
            vertex=[a,b]
            vertex.insert(axis,1 if value>0 else -1)
            face.append(project(vertex))
        yield face


def suite(code, machine=Test):
    total=faces=thin=0
    for pc in (0x40000,0x81002):
        t=machine(code,pc)
        rect=[(0,0),(67,0),(67,51),(0,51)]
        for d in range(1,9):
            for pen in (0,(1<<d)-1):
                t.run(rect,d,pen)
        for points in ([(0,0),(12,0),(2,2),(0,13)],[(0,0),(9,9),(0,9),(9,0)],
                       [(1,1)]*4,[(1,1),(3,1),(4,1),(5,5)],
                       [(90,1),(99,2),(96,9),(83,8)],
                       [(-16383,0),(0,-16383),(16383,0),(0,16383)],
                       [(-3,4),(24,-5),(71,9),(21,54)],[(0,2),(1,2),(1,3),(0,3)]):
            t.run(points)
            t.run(points[::-1])
        a=t.run([(0,0),(19,0),(47,51),(0,51)])
        b=t.run([(19,0),(67,0),(67,51),(47,51)])
        assert not a&b and a|b==t.run(rect)
        for why in ('safe','stride','flags','fast','width','depth','pen','coords'):
            for line in (False,True):
                t.run([(16384,0)]+rect[1:] if why=='coords' else rect,
                      pen=16 if why=='pen' else 1,refuse=why,line=line)
        t.run([(-3,3),(7,3)],line=True)
        for deg in range(0 if pc==0x40000 else 180,180 if pc==0x40000 else 360):
            c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg))
            pts=[(round(32+x*c-y*s),round(25+x*s+y*c))
                 for x,y in ((-27,-17),(27,-17),(27,17),(-27,17))]
            t.run(pts if deg%2 else pts[::-1],pen=deg%16)
            for face in cube(deg):
                pixels=t.run(face,w=320,h=256,pen=1+faces%15)
                faces+=1
                thin+=int(not pixels)
        total+=t.n
    print('Synthetic cube:',faces,'projected faces, empty or degenerate:',thin)
    print('PASS',total,'checked calls, 360 angles, two placements, mocked OS')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--vasm',required=True,type=Path)
    suite(assemble(parser.parse_args().vasm))
