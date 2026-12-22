#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Relocated P2b HUNK, real MC68020 instructions, mocked V40 OS.
Verify owner-derived permissions, pixels, retirement and failures.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.m68k_const import UC_M68K_REG_PC, UC_M68K_REG_SR
from test_m21_p1g_hunk import Cli, relocate, b, c, A, D, DATA, DOS, PLANES
from test_primitive_quad_cpu import coverage

VECTORS = {b.GFX-198:'initrp',b.GFX-234:'setrast',b.GFX-306:'rect',
           b.GFX-342:'apen',b.GFX-354:'drmd'}
b.OS_VECTORS.update(VECTORS)
EXPECTED_SHA='dd7fd53779dc4863c3882c771e177599f10d0dbe20cfbb4e5e90f6782b69c0d3'


class P2b(Cli):
    def __init__(self, *, bad_pf1=False, fast=False, fail_detach=False, **kw):
        super().__init__(**kw)
        self.bad_pf1=bad_pf1
        self.fast=fast
        self.fail_detach=fail_detach
        self.uc.mem_write(b.BMP1,pack('>HHBBH',40,200,0,4,0))
        self.target=DATA+self.data_image.index(bytes(84)+pack('>4I',0,0,20,40))
        assert bytes(self.uc.mem_read(self.target,100))==bytes(84)+pack('>4I',0,0,20,40)
        self.draws=self.shows=self.binds=self.draw_waits=0
        self.rp=None
        self.pending=None
        self.uc.hook_add(UC_HOOK_MEM_WRITE,self.plane_write,begin=0x800000,end=0x890000)

    def desc(self):
        return [self.read(self.target+4*i) for i in range(21)]

    def check_sealed(self):
        t=self.desc()
        assert t[0]==2 and t[11]==0 and t[20]==0,t

    def check_bind(self):
        t=self.desc()
        assert t[:3]==[1,self.events.count('open'),2],t
        assert t[3:12]==[b.BMP1,320,200,4,40,200,8000,t[1],0],t
        assert t[12:21]==[b.BMP2,320,200,4,44,224,9856,t[1],1],t
        assert self.read(b.RAS1)==0 and self.bitmap_alive and self.screen_alive

    def plane_write(self,uc,access,addr,size,value,user):
        # CPU writes only; modeled gfx writes use uc.mem_write and also
        # validate permission in the OS mock. No PF1 or post-attach write.
        self.check_bind()
        assert any(base+i*0x4000<=addr and addr+size<=base+i*0x4000+stride*rows
                   for _,base,stride,rows in PLANES[1:] for i in range(4)),hex(addr)

    def finish_rect(self):
        x,y,w,h,pen=self.pending
        _,base,stride,rows=PLANES[1]
        for i in range(4):
            addr=base+i*0x4000
            data=bytearray(self.uc.mem_read(addr,stride*rows))
            for yy in range(y,y+h):
                for xx in range(x,x+w):
                    p=yy*stride+xx//8
                    bit=128>>(xx%8)
                    data[p]=data[p]|bit if pen&(1<<i) else data[p]&~bit
            self.uc.mem_write(addr,bytes(data))
        self.pending=None

    def os_call(self,uc,address,size,user):
        name=b.OS_VECTORS.get(address)
        if not name:
            return
        a0,a1=self.reg(A[0]),self.reg(A[1])
        result=0
        if name=='attr' and a0==b.BMP1 and self.bad_pf1 and self.reg(D[1])==12:
            result=14 # standard but interleaved must refuse
        elif name=='chip' and self.fast:
            result=0
        elif name in VECTORS.values():
            self.check_bind()
            assert self.reg(A[6])==b.GFX
            if name=='initrp':
                self.rp=a1
                assert b.STACK-1024<a1<b.STACK
                uc.mem_write(a1,bytes(128))
                self.pen=self.mode=None
            else:
                assert a1==self.rp and self.read(a1+4)==b.BMP2
                if name=='apen':
                    self.pen=self.reg(D[0])
                elif name=='drmd':
                    self.mode=self.reg(D[0])
                elif name=='rect':
                    assert self.mode==0 and 0<=self.pen<16 and self.pending is None
                    x,y,x2,y2=[self.reg(D[i]) for i in range(4)]
                    assert 0<=x<=x2<320 and 0<=y<=y2<200
                    self.pending=x,y,x2-x+1,y2-y+1,self.pen
                    self.draws+=1
                else:
                    raise AssertionError('SetRast cannot cover physical padding')
        elif name=='wait' and self.screen_alive:
            t=self.desc()
            if t[0]==1:
                self.check_bind()
                self.draw_waits+=1
                if self.pending is not None:
                    self.finish_rect()
            else:
                self.check_sealed()
                assert self.pending is None
            assert not self.forbidden
        elif name=='delay' and self.reg(D[1])==250:
            self.check_sealed()
            assert self.read(b.RAS1)!=0 and self.colors==[0x100000,0x100010]
            self.check_pixels()
            self.shows+=1
        else:
            if name=='make':
                self.check_sealed()
                assert self.pending is None
                if self.read(b.RAS1):
                    self.check_pixels()
                    self.binds+=1
                elif self.fail_detach and self.shows:
                    self.make_fail=1
            if name in ('close','free') and self.bitmap_alive:
                self.check_sealed()
            if name=='avail':
                t=self.desc()
                assert t[0]==0 and t[2:]==[0]*19,t
            return super().os_call(uc,address,size,user)
        self.events.append(name)
        for reg,val in ((D[0],result),(D[1],0xdeadbeef),(A[0],0xbad000),(A[1],0xbad100)):
            self.set(reg,val)

    def check_pixels(self):
        # Every visible pixel; both entire allocation guards/padding intact.
        face=coverage([(65,65),(257,82),(217,177),(43,153)],320,200)
        for pf,(_,base,stride,rows) in enumerate(PLANES):
            for plane in range(4):
                addr=base+plane*0x4000
                actual=bytes(self.uc.mem_read(addr-1,stride*rows+2))
                expected=bytearray(b'\xcc'+b'\xee'*(stride*rows)+b'\xcc')
                if pf==1:
                    for y in range(200):
                        expected[1+y*stride:1+y*stride+40]=bytes(40)
                        for x in range(320):
                            pen=x//20 if y<40 else 0
                            if (x,y) in face:
                                pen=10
                            if 120<=x<184 and 105<=y<131:
                                pen=0
                            if y==185:
                                pen=15
                            if pen&(1<<plane):
                                expected[1+y*stride+x//8]|=128>>(x%8)
                assert actual==expected,(pf,plane,next((i for i,(a,z) in enumerate(zip(actual,expected)) if a!=z),-1))

    def execute_p2b(self,expected,hold=False):
        self.hold_expected=hold
        self.fail_close_once=hold and not self.fail_detach
        self.set(UC_M68K_REG_SR,0)
        self.set(A[7],b.STACK)
        self.memput(b.STACK,b.STOP)
        for i,r in enumerate(D[2:]+A[2:7]):
            self.set(r,0x98760000+i)
        self.uc.emu_start(b.CODE,b.STOP,timeout=45000000)
        if hold:
            assert self.held and self.screen_alive and self.bitmap_alive
            self.check_sealed()
            assert not self.events.count('free') and b'CLEAN:' not in self.log
            assert self.events.count('close')==int(not self.fail_detach)
            return
        assert self.reg(UC_M68K_REG_PC)==b.STOP and self.reg(A[7])==b.STACK+4
        for i,r in enumerate(D[2:]+A[2:7]):
            assert self.reg(r)==0x98760000+i
        assert self.reg(D[0])==expected,(self.reg(D[0]),self.log)
        assert not self.libs and not self.bitmap_alive and not self.screen_alive
        assert self.pending is None and self.desc()[0]==0
        assert self.desc()[2:]==[0]*19
        # PF1 untouched even on refusal; two clean cycles only on success.
        _,base,stride,rows=PLANES[0]
        for i in range(4):
            assert bytes(self.uc.mem_read(base+i*0x4000-1,stride*rows+2))==b'\xcc'+b'\xee'*(stride*rows)+b'\xcc'
        if expected==0:
            assert self.shows==self.binds==2 and self.desc()[1]==2
            assert self.draws==36 and self.draw_waits==40,(self.draws,self.draw_waits)
            assert self.log.count(b'P2B PF1 FRONT REFUSED; PF2 DETACHED DRAW OK')==2
            assert self.log.count(b'P2B PUBLISHED: SELECT AND DRAW REFUSED')==2
            assert self.events.count('close')==self.events.count('free')==2
            assert self.samples==[2,4,2,4]*2
        else:
            assert self.shows==0
            assert b'P2B PUBLISHED:' not in self.log
            if expected==5:
                assert 'open' not in self.events
            elif expected==10:
                assert self.events.count('close')==1
                assert self.events.count('free')==int('alloc' in self.events and not self.fail_alloc)
        return self


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--p2b',type=Path,required=True)
    args=parser.parse_args()
    raw=args.p2b.read_bytes()
    assert sha256(raw).hexdigest()==EXPECTED_SHA
    P2b.binary_b,P2b.data_image=relocate(raw)
    assert sha256(P2b.binary_b[4456:4456+2544]).hexdigest()==(
        '77be0a313e4eb8bb3ee731c8f3555e1f8b935e504115caef3c469f3f6d04285d')
    P2b().execute_p2b(0)
    P2b(priority=False).execute_p2b(5)
    P2b(bad_pf1=True).execute_p2b(10)
    P2b(fast=True).execute_p2b(10)
    P2b(count=32).execute_p2b(10)
    P2b(fail_set=True).execute_p2b(10)
    P2b(bad_readback=True).execute_p2b(10)
    m=P2b()
    m.make_fail=1
    m.execute_p2b(10)
    m=P2b()
    m.fail_alloc=True
    m.execute_p2b(10)
    P2b().execute_p2b(0,hold=True)
    P2b(fail_detach=True).execute_p2b(0,hold=True)
    print('M21 P2b HUNK CPU PASS',len(raw),sha256(raw).hexdigest(),
          '2 generations, 40 detached draw waits, 8 clean refusals, Detach and Close refusal held; OS modeled')


if __name__=='__main__':
    main()
