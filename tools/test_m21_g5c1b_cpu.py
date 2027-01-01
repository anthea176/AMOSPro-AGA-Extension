#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact two-group AP20 capture; independent pixel/payload oracle and mocks."""
from itertools import product
from struct import pack,unpack_from
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from test_m21_g5c1a_cpu import Machine as Parent,D,A,STATE,OWNER,SCREEN,CELL,ARGS,CODE,EXEC,AMOS,STACK
from compiler_relocation import unpack_ap20
from m19_s1_agsp_bank import put_capture,empty_bank,parse_payload

PUB=0x40000
GFX=0x290000
CM=SCREEN+0x800
W,H,PITCH=80,256,10
BMS=(0x131000,0x131080,0x131100)
PLANES=[[0x180000+page*0x10000+i*0x2000 for i in range(4)] for page in range(3)]

class Machine(Parent):
    def __init__(self,image,layout,l1,l2):
        super().__init__(image,layout)
        self.uc.mem_write(PUB,unpack_ap20(image)[1][280])
        self.put16(GFX+16,1000);self.put16(GFX+20,40)
        self.put16(EXEC+16,1000)
        self.put32(SCREEN+44+4,CM);self.put16(CM+2,256)
        self.rgb=bytearray(768);self.waits=0;self.on_wait=None
        for i in range(32):
            self.rgb[i*3:i*3+3]=bytes((i,(i*17+3)&255,(i*23+1)&255))
        self.rgb[0:3]=b'\0\0\0';self.rgb[48:51]=b'\0\0\0'
        self.rgb[6:9]=self.rgb[3:6] # distinct source pens with same RGB
        self.depth=max(l1,l2);self.logical=(l1,l2)
        for off,val in ((12,SCREEN+44),(36,W),(40,H),(60,0x440),(180,1),
                        (512,CM),(528,16),(532,0),(540,PUB+42),(548,GFX),
                        (572,l1),(576,l2),(620,0)):
            self.put32(OWNER+off,val)
        self.screens=[]
        for i,bm in enumerate(BMS):
            dep=l2 if i==1 else l1
            self.uc.mem_write(bm,pack('>HHBBH',PITCH,H,0,self.depth,0))
            for k,ptr in enumerate(PLANES[i]):self.put32(bm+8+4*k,ptr)
            pixels=bytes((x+3*y+i*5)% (1<<dep) for y in range(H) for x in range(W))
            self.screens.append(pixels)
            for k,ptr in enumerate(PLANES[i][:self.depth]):
                plane=bytearray(PITCH*H)
                for j,p in enumerate(pixels):
                    if (p>>k)&1 or k>=dep:plane[j//8]|=128>>(j%8)
                self.uc.mem_write(ptr,bytes(plane))
        self.desc(108,0);self.desc(144,1)
        for off in (960,792,708,900,228):self.uc.mem_write(GFX-off,b'\x4e\x75')
        # Only service traps need Python callbacks. Native instructions still execute
        # in Unicorn; unknown F-line instructions fail rather than being mocked.
        self.uc.hook_del(self.code_hook)
        sites={CODE+i for i in range(0,len(self.code)-1,2)
               if self.code[i:i+2]==b'\xfe\x11'}
        sites.update(EXEC-off for off in (534,294,132,138,594,576,570,684,690))
        sites.update(GFX-off for off in (960,792,708,900,228))
        for site in sorted(sites):
            self.uc.hook_add(UC_HOOK_CODE,self.on_code,begin=site,end=site)
    def desc(self,off,page):
        self.uc.mem_write(OWNER+off,pack('>9I',BMS[page],W,H,self.depth,PITCH,H,PITCH*H,7,1))
    def on_code(self,uc,addr,size,user):
        if addr==EXEC-534:
            p=uc.reg_read(A[1]);uc.reg_write(D[0],3 if 0<p<0x3fffff else 0);return
        op=GFX-addr
        a0=uc.reg_read(A[0]);a1=uc.reg_read(A[1])
        if op==960:
            assert a0 in BMS
            uc.reg_write(D[0],{0:H,4:self.depth,8:W,12:10}[uc.reg_read(D[1])]);return
        if op==792:
            assert a0==SCREEN+44
            uc.reg_write(D[0],0x440);return
        if op==708:
            assert a0==CM
            self.uc.mem_write(a1,pack('>8I',0x8000002a,16,0x8000002b,0,0x80000038,1,0,0))
            uc.reg_write(D[0],0);return
        if op==900:
            assert a0==CM
            first,count=uc.reg_read(D[0]),uc.reg_read(D[1])
            assert first in (0,16) and count in (4,16)
            uc.mem_write(a1,b''.join(pack('>I',c*0x01010101) for c in self.rgb[first*3:(first+count)*3]))
            return
        if op==228:
            self.waits+=1
            if self.on_wait:
                fn=self.on_wait;self.on_wait=None;fn(self)
            return
        return super().on_code(uc,addr,size,user)
    def capture(self,args,want,mono=False):
        stub=CODE-0x100
        blob=pack('>HhHH',0x6100,CODE-stub-2,8,0x4e75) if self.layout=='runtime' else pack('>HIHH',0x4eb9,CODE,8,0x4e75)
        self.uc.mem_write(stub,blob)
        end=CODE+42 if mono else stub+len(blob)-2
        for i,r in enumerate(D+A):self.uc.reg_write(r,0x12340000+i)
        self.uc.reg_write(UC_M68K_REG_SR,0)
        for r,v in ((A[3],ARGS),(A[5],AMOS),(A[7],STACK),(D[3],args[-1]&0xffffffff)):self.uc.reg_write(r,v)
        for i,v in enumerate(reversed(args[:-1])):self.put32(ARGS+4*i,v&0xffffffff)
        saved={r:self.uc.reg_read(r) for r in D+A[:7]}
        self.uc.emu_start(stub,end,count=12000000)
        assert self.uc.reg_read(UC_M68K_REG_PC)==end,(self.layout,self.logical,args,hex(self.uc.reg_read(UC_M68K_REG_PC)),hex(end))
        assert self.uc.reg_read(A[7])==STACK-(4 if mono else 0)
        for r,v in saved.items():
            if not mono and r==A[3]:v+=20
            if not mono and r in (D[2],D[3]):v=0 if r==D[2] else want
            assert self.uc.reg_read(r)==v,(self.layout,args,r,hex(self.uc.reg_read(r)),hex(v))
        assert not self.forbidden and not self.sem_owner
    def pixels(self):
        return tuple(self.read(p,PITCH*H) for row in PLANES for p in row)
    def reject_capture(self,args):
        before=(self.snapshot(),self.pixels(),bytes(self.rgb))
        self.capture(args,0)
        assert before==(self.snapshot(),self.pixels(),bytes(self.rgb))
    def good(self,pf,page,args):
        old=self.bank(29);i,x,y,x2,y2,t=args
        start=0 if pf==1 else 48
        want=put_capture(old,i,self.screens[page],W,H,x,y,x2-x+1,y2-y+1,bytes(self.rgb[start:start+3*(1<<self.logical[pf-1])]),t,mode='s2')
        state=self.read(OWNER,8332);pixels=self.pixels();allocs=len(self.allocations)
        self.capture(args,1)
        assert self.bank(29)==want and self.pixels()==pixels and self.read(OWNER,8332)==state
        assert len(self.allocations)==allocs
        # recycle test allocator address only by resetting between Machine instances
        return parse_payload(want).image(i)

def run(image):
    cases=0
    for layout,l1,l2 in product(('runtime','direct'),(2,4),(2,4)):
        print("G5C1B_CPU_CASE",layout,l1,l2,flush=True)
        m=Machine(image,layout,l1,l2)
        m.select(29);assert m.bank(29)==empty_bank()
        for pf,page in ((2,1),(1,0),(1,2)):
            m.put32(OWNER+104,pf)
            if page==2:m.put32(OWNER+620,1);m.desc(108,2)
            depth=m.logical[pf-1]
            m.good(pf,page,(1,1,3,16,10,1))
            m.good(pf,page,(2,16,0,79,0,0))
            if pf==1 and page==2:m.good(pf,page,(3,0,0,63,255,1))
            m.reject_capture((4,0,0,14,7,0))
            m.reject_capture((4,0,0,15,7,1<<depth))
        m.put32(OWNER+104,1)
        args=(7,3,2,34,9,1)
        for off,value in ((180,0),(140,0),(136,8),(3052,1),(2908+72,1),(760,1)):
            old=m.get(OWNER+off);m.put32(OWNER+off,value)
            m.reject_capture(args);m.put32(OWNER+off,old)
        m.put32(OWNER+104,2);m.put32(OWNER+192,1);m.reject_capture(args)
        m.put32(OWNER+192,0);m.put32(OWNER+104,1)
        for args_bad in ((0,0,0,15,7,0),(4097,0,0,15,7,0),(1,-1,0,14,7,0),(1,70,0,85,7,0),(1,0,255,15,256,0),(1,0,0,15,7,-1)):
            m.reject_capture(args_bad)
        m.stage_fail=True;m.reject_capture(args);m.stage_fail=False
        m.alloc_fail=True;m.reject_capture(args);m.alloc_fail=False
        m.put32(CELL,0x170000);m.reject_capture(args);m.put32(CELL,0)
        for field in ('on_stage','on_wait','on_node'):
            bank=m.bank(29);allocs=set(m.allocations)
            setattr(m,field,lambda q:q.put32(OWNER+104,2))
            m.capture(args,0)
            assert m.bank(29)==bank and set(m.allocations)==allocs
            m.put32(OWNER+104,1)
        m.put32(STATE+64926,0);m.capture(args,0,mono=True)
        cases+=1
    print('M21_G5C1B_CPU_PASS',cases,'layouts/depth pairs; full AGSP payload, two PF1 pages and PF2, rollback and ABI')
