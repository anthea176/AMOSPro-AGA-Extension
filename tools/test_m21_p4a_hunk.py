#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Relocated P4a MC68020 HUNK; model OS messages and exclusive draw rights."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from test_m21_p2b_hunk import P2b, VECTORS, Cli, relocate, b, c, A, D, PLANES
from unicorn.m68k_const import UC_M68K_REG_PC, UC_M68K_REG_SR

ALT=0x5a000
ALTBASE=0x900000
SB=(0x61000,0x61100)
DBI=(0x62000,0x62100)
PORT=(0x63000,0x63100)
b.OS_VECTORS.update({b.INTUI-768:'allocsb',b.INTUI-774:'freesb',b.INTUI-780:'swap',
                     c.EXEC-666:'newport',c.EXEC-672:'delport',c.EXEC-372:'getmsg'})

class P4a(P2b):
    expected_frames=64
    pass_marker=b"P4A 32 SWAPS SAFE+DISP; PF2 FIXED; ORIGINAL RESTORED"
    def __init__(self, *, fault='', **kw):
        super().__init__(**kw)
        self.uc.mem_write(b.INTUI+16,pack('>H',780))
        self.uc.mem_write(ALT,pack('>HHBBH',40,200,0,4,0))
        for i in range(4):
            addr=ALTBASE+i*0x4000
            self.memput(ALT+8+4*i,addr)
            self.uc.mem_write(addr-1,b'\xcc'+b'\xee'*8000+b'\xcc')
        self.fault=fault
        self.ports=[]
        self.buffers=[]
        self.queue={p:[] for p in PORT}
        self.delayed=[]
        self.swaps=self.attempts=self.frames=self.safe=self.disp=self.polls=0
        self.fixed=None
        self.drawing=None

    def check_pixels(self):
        # Before attach, full P2b oracle. Later PF2 must retain exact bytes.
        super().check_pixels()
        self.fixed=self.pf2_bytes()

    def pf2_bytes(self):
        return tuple(bytes(self.uc.mem_read(0x880000+i*0x4000-1,9858)) for i in range(4))

    def active_draw(self):
        t=self.desc()
        assert t[0]==1 and t[2]==1 and t[11]==1 and t[20]==0,t
        assert t[3] in (b.BMP1,ALT) and t[3]!=self.read(b.RAS1+4)
        assert not any(self.queue.values()) and not self.delayed
        assert self.safe==self.disp==self.swaps
        assert self.pf2_bytes()==self.fixed
        return t[3]

    def finish_db_draw(self):
        bm,x,y,w,h,pen=self.drawing
        assert bm==self.active_draw()
        for i in range(4):
            addr=self.read(bm+8+4*i)
            data=bytearray(self.uc.mem_read(addr,8000))
            masks=bytearray(40)
            for xx in range(x,x+w):
                masks[xx//8]|=128>>(xx%8)
            for yy in range(y,y+h):
                row=yy*40
                data[row:row+40]=bytes((a|m if pen&(1<<i) else a&~m)
                                       for a,m in zip(data[row:row+40],masks))
            self.uc.mem_write(addr,bytes(data))
        self.drawing=None

    def check_frame_pixels(self, bm, frame):
        x0=(frame%32)*4
        for i in range(4):
            addr=self.read(bm+8+i*4)
            expected=bytearray(40)
            if 12&(1<<i):
                for x in range(x0,x0+96):
                    expected[x//8]|=128>>(x%8)
            assert bytes(self.uc.mem_read(addr-1,8002))==b'\xcc'+bytes(expected)*200+b'\xcc'
        assert self.pf2_bytes()==self.fixed

    def os_call(self, uc, address, size, user):
        name=b.OS_VECTORS.get(address)
        a0,a1=self.reg(A[0]),self.reg(A[1])
        result=0
        live=self.screen_alive and self.read(b.RAS1)!=0
        if name=='open':
            # Real OS owns a new original screen bitmap per cycle.
            for i in range(4):
                addr=0x800000+i*0x4000
                self.uc.mem_write(addr-1,b'\xcc'+b'\xee'*8000+b'\xcc')
            return super().os_call(uc,address,size,user)
        elif name=='newport':
            assert live and len(self.ports)<2
            if self.fault=='port' and len(self.ports)==1:
                result=0
            else:
                result=PORT[len(self.ports)]
                self.ports.append(result)
        elif name=='allocsb':
            n=len(self.buffers)
            assert live and a0==b.SCREEN and a1==0 and self.reg(D[0])==1-n
            if self.fault=='alloc' and n==1:
                result=0
            else:
                result=SB[n]
                self.memput(result,(b.BMP1,ALT)[n])
                self.memput(result+4,DBI[n])
                self.uc.mem_write(DBI[n],bytes(80))
                self.buffers.append(result)
                if self.fault=='alias' and n==1:
                    self.memput(ALT+8,self.read(b.BMP1+8))
        elif name=='attr' and a0==ALT:
            result={0:200,4:4,8:320,12:10}[self.reg(D[1])]
        elif name=='chip' and ALTBASE<=a1<ALTBASE+0x10000:
            result=2
        elif live and name in VECTORS.values():
            bm=self.active_draw()
            if name=='initrp':
                self.rp=a1
                self.uc.mem_write(a1,bytes(128))
            else:
                assert a1==self.rp and self.read(a1+4)==bm
                if name=='setrast':
                    self.drawing=(bm,0,0,320,200,self.reg(D[0]))
                elif name=='apen':
                    self.pen=self.reg(D[0])
                elif name=='drmd':
                    assert self.reg(D[0])==0
                elif name=='rect':
                    x,y,x2,y2=[self.reg(D[i]) for i in range(4)]
                    self.drawing=(bm,x,y,x2-x+1,y2-y+1,self.pen)
        elif live and name=='wait':
            if self.drawing:
                self.finish_db_draw()
            else:
                self.check_sealed()
        elif name=='swap':
            self.check_sealed()
            assert live and a0==b.SCREEN and a1 in self.buffers
            assert not self.drawing and not self.delayed and not any(self.queue.values())
            n=SB.index(a1)
            assert self.read(DBI[n]+22)==PORT[0] and self.read(DBI[n]+54)==PORT[1]
            bm=self.read(a1)
            assert bm!=self.read(b.RAS1+4)
            self.attempts+=1
            if ((self.fault=='refuse' and self.attempts==1) or
                (self.fault=='restore' and self.attempts>=2) or
                (self.fault=='refuse_second' and self.attempts==2)):
                result=0
            else:
                self.check_frame_pixels(bm,self.frames)
                self.memput(b.RAS1+4,bm)
                self.swaps+=1
                # Alternate order, reply for exact new DBI. Delayed Safe
                # exposes any premature draw before a real GetMsg.
                first=(PORT[0],DBI[n]+8)
                second=(PORT[1],DBI[n]+40)
                if self.fault=='foreign':
                    first=(PORT[0],0x77700)
                self.queue[(first,second)[n][0]].append((first,second)[n][1])
                if self.fault!='timeout':
                    self.delayed.append((second,first)[n])
                if self.fault=='pf2':
                    self.memput(self.read(b.RAS1)+4,ALT)
                result=1
        elif name=='getmsg':
            assert a0 in self.ports
            if self.queue[a0]:
                result=self.queue[a0].pop(0)
                if a0==PORT[0]: self.safe+=1
                else: self.disp+=1
        elif name=='delay' and live and self.reg(D[1]) in (1,2):
            self.check_sealed()
            if self.reg(D[1])==1:
                self.polls+=1
                for port,msg in self.delayed:
                    self.queue[port].append(msg)
                self.delayed=[]
            else:
                assert self.safe==self.disp==self.swaps
                self.check_frame_pixels(self.read(b.RAS1+4),self.frames)
                self.frames+=1
        elif name=='freesb':
            assert self.read(b.RAS1+4)==b.BMP1 and live and a1 in self.buffers
            assert not any(self.queue.values()) and not self.delayed
            self.check_sealed()
            self.buffers.remove(a1)
        elif name=='delport':
            assert not self.buffers and a0 in self.ports and not self.queue[a0]
            self.ports.remove(a0)
        elif name=='make' and not self.read(b.RAS1):
            assert not self.ports and not self.buffers
            return super().os_call(uc,address,size,user)
        elif name=='avail':
            assert not self.ports and not self.buffers
            return super().os_call(uc,address,size,user)
        else:
            return super().os_call(uc,address,size,user)
        self.events.append(name)
        for reg,val in ((D[0],result),(D[1],0xdeadbeef),(A[0],0xbad000),(A[1],0xbad100)):
            self.set(reg,val)

    def run_probe(self, expected, hold=False):
        self.hold_expected=hold
        self.set(UC_M68K_REG_SR,0)
        self.set(A[7],b.STACK)
        self.memput(b.STACK,b.STOP)
        for i,r in enumerate(D[2:]+A[2:7]):
            self.set(r,0x98760000+i)
        self.uc.emu_start(b.CODE,b.STOP,timeout=45000000)
        if hold:
            assert self.held and self.screen_alive and self.bitmap_alive
            self.check_sealed()
            assert len(self.ports)==len(self.buffers)==2
            assert not self.events.count('free') and b'CLEAN:' not in self.log
        else:
            assert self.reg(UC_M68K_REG_PC)==b.STOP and self.reg(A[7])==b.STACK+4
            for i,r in enumerate(D[2:]+A[2:7]):
                assert self.reg(r)==0x98760000+i
            assert self.reg(D[0])==expected,self.log
            assert not self.ports and not self.buffers and not self.libs
            assert not self.screen_alive and not self.bitmap_alive
            assert self.desc()[0]==0
            if expected==0:
                assert self.frames==self.swaps==self.safe==self.disp==self.expected_frames
                assert self.polls==self.expected_frames
                assert self.log.count(self.pass_marker)==2
            else:
                assert self.log.count(b'CLEAN:')==1 and self.pass_marker not in self.log

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--p4a',type=Path,required=True)
    raw=parser.parse_args().p4a.read_bytes()
    assert sha256(raw).hexdigest()=="b72d96397468df02182903d6fc1e72981ab6427e87617c89c90923039a25b5b8"
    P4a.binary_b,P4a.data_image=relocate(raw)
    P4a().run_probe(0)
    for fault in ('port','alloc','refuse','refuse_second'):
        P4a(fault=fault).run_probe(10)
    for fault in ('foreign','timeout','pf2','restore','alias'):
        P4a(fault=fault).run_probe(0,hold=True)
    print('M21 P4a HUNK CPU PASS',len(raw),sha256(raw).hexdigest(),
          '64 swaps, 128 exact acknowledgements, PF2 invariant, 4 clean refusals, 5 unsafe holds; OS modeled')

if __name__=='__main__':
    main()
