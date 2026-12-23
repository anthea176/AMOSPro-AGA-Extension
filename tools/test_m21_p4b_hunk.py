#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Relocated 68020 P4b, mocked OS; PF2 pages never writable once attached."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from unicorn import UC_HOOK_MEM_WRITE
from test_m21_p4a_r2_hunk import R2, P4a, b, A, D, relocate
from test_m21_p4a_hunk import ALT, VECTORS

PF2ALT=0x5b000
BASE=0x980000
class P4b(R2):
    pass_marker=b"P4B 32 PF1 SWAPS SAFE+DISP; 4 PF2 SWITCHES; ORIGINALS RESTORED"

    def __init__(self, *, pf2fault='', **kw):
        super().__init__(**kw)
        self.pf2fault=pf2fault
        self.alt_alive=False
        self.alt_draw=None
        self.alt_fixed=None
        self.pf2_switches=self.pf2_tofs=self.alt_frees=0
        self.last_pf2=b.BMP2
        self.last_pf1=b.BMP1
        self.switch_tofs=0
        self.uc.hook_add(UC_HOOK_MEM_WRITE,self.forbid_alt_cpu_write,begin=BASE-1,end=BASE+0x10000)

    def forbid_alt_cpu_write(self,uc,access,addr,size,value,user):
        raise AssertionError(f"unexpected CPU write into alternate PF2 {addr:x}")


    def alt_bytes(self):
        return tuple(bytes(self.uc.mem_read(BASE+i*0x4000-1,9858)) for i in range(4))

    def check_alt(self):
        assert self.alt_bytes()==self.alt_fixed

    def check_alt_pixels(self):
        for i in range(4):
            expected=bytearray(9856)
            for y in range(200):
                for x in range(320):
                    pen=14 if y<40 else 9 if 40<=x<280 and 65<=y<177 else 0
                    if 104<=x<216 and 92<=y<150: pen=0
                    if pen&(1<<i): expected[y*44+x//8]|=128>>(x%8)
            assert self.alt_bytes()[i]==b'\xcc'+expected+b'\xcc'
        self.alt_fixed=self.alt_bytes()

    def os_call(self, uc, address, size, user):
        name=b.OS_VECTORS.get(address)
        a0,a1=self.reg(A[0]),self.reg(A[1])
        result=0
        live=self.screen_alive and self.read(b.RAS1)!=0
        if name=='alloc' and self.bitmap_alive:
            assert not live and not self.alt_alive
            assert tuple(self.reg(D[i]) for i in range(4))==(352,224,4,3)
            if self.pf2fault!='alloc':
                self.alt_alive=True
                result=PF2ALT
                uc.mem_write(PF2ALT,pack('>HHBBH',44,224,0,4,0))
                for i in range(4):
                    addr=BASE+i*0x4000
                    self.memput(PF2ALT+8+4*i,addr)
                    uc.mem_write(addr-1,b'\xcc'+bytes(9856)+b'\xcc')
        elif name=='attr' and a0==PF2ALT:
            result={0:224,4:4,8:352,12:10}[self.reg(D[1])]
        elif name=='chip' and BASE<=a1<BASE+0x10000:
            result=2
        elif not live and self.alt_alive and self.desc()[12]==PF2ALT and name in (*VECTORS.values(),'wait'):
            t=self.desc()
            assert t[0]==1 and t[2]==2 and t[11]==0 and t[20]==1
            if name=='initrp':
                self.rp=a1
                uc.mem_write(a1,bytes(128))
            elif name=='apen':
                self.pen=self.reg(D[0])
            elif name=='drmd':
                assert self.reg(D[0])==0
            elif name=='rect':
                assert self.read(a1+4)==PF2ALT and self.alt_draw is None
                self.alt_draw=(*[self.reg(D[i]) for i in range(4)],self.pen)
            elif name=='wait':
                if self.alt_draw:
                    x,y,x2,y2,pen=self.alt_draw
                    for i in range(4):
                        addr=BASE+i*0x4000
                        data=bytearray(uc.mem_read(addr,9856))
                        for yy in range(y,y2+1):
                            for xx in range(x,x2+1):
                                n=yy*44+xx//8; mask=128>>(xx%8)
                                data[n]=data[n]|mask if pen&(1<<i) else data[n]&~mask
                        uc.mem_write(addr,bytes(data))
                    self.alt_draw=None
            else:
                raise AssertionError(name)
        elif name=='make' and live:
            self.check_alt_pixels()
            self.last_pf2=b.BMP2
            self.last_pf1=b.BMP1
            return super().os_call(uc,address,size,user)
        elif name=='bottom':
            self.check_sealed()
            assert live and not self.need_refresh and not self.forbidden
            assert a0==b.SCREEN+44
            self.bottoms+=1
        elif name=='swap':
            self.check_alt()
            assert self.switch_tofs==0
            prev=self.swaps
            P4a.os_call(self,uc,address,size,user)
            if self.swaps!=prev:
                self.write_lof('ptr')
                self.bad_swaps+=1
                self.need_refresh=True
            return
        elif name=='scrollvp':
            self.check_sealed()
            assert live and not self.forbidden
            pf2=self.read(self.read(b.RAS1)+4)
            if self.need_refresh:
                assert pf2==self.last_pf2 or self.fault=='pf2'
                self.need_refresh=False
                self.refreshes+=1
                self.last_pf1=self.read(b.RAS1+4)
                self.write_lof()
            else:
                assert pf2!=self.last_pf2 and pf2 in (b.BMP2,PF2ALT)
                assert self.read(b.RAS1+4)==self.last_pf1
                assert not any(self.queue.values()) and not self.delayed
                self.last_pf2=pf2
                self.pf2_switches+=1
                self.switch_tofs=2
                self.write_lof('ptr' if self.pf2fault=='copper' else '')
        elif name=='tof' and live and self.switch_tofs:
            self.check_alt()
            self.switch_tofs-=1
            self.pf2_tofs+=1
        elif name=='wait' and not self.screen_alive and self.alt_alive and not self.bitmap_alive:
            pass
        elif name=='free' and a0==PF2ALT:
            assert not self.screen_alive and not self.bitmap_alive and self.alt_alive
            self.alt_alive=False
            self.alt_frees+=1
        else:
            if live and self.alt_fixed is not None:
                self.check_alt()
            return super().os_call(uc,address,size,user)
        self.events.append(name)
        for reg,val in ((D[0],result),(D[1],0xdeadbeef),(A[0],0xbad000),(A[1],0xbad100)):
            self.set(reg,val)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--p4b',type=Path,required=True)
    raw=parser.parse_args().p4b.read_bytes()
    assert sha256(raw).hexdigest()=='7f7ec0a00412258050f3dafa99bea7fdb2f6abc9145226764f133789e4ed36f1'
    P4b.binary_b,P4b.data_image=relocate(raw)
    m=P4b()
    m.run_probe(0)
    assert m.swaps==64 and m.pf2_switches==8 and m.pf2_tofs==16
    assert m.alt_frees==2 and not m.alt_alive and m.last_pf2==b.BMP2
    m=P4b(pf2fault='alloc')
    m.run_probe(10)
    assert m.swaps==m.pf2_switches==m.alt_frees==0
    m=P4b(pf2fault='copper')
    m.run_probe(0,hold=True)
    assert m.pf2_switches==1 and m.swaps==8 and m.alt_alive and not m.alt_frees
    for fault in ('port','alloc','refuse','refuse_second'):
        m=P4b(fault=fault)
        m.run_probe(10)
        assert not m.alt_alive and m.alt_frees==1
    for fault in ('foreign','timeout','pf2','restore','alias'):
        m=P4b(fault=fault)
        m.run_probe(0,hold=True)
        assert m.alt_alive and not m.alt_frees
    print('M21 P4b HUNK CPU PASS',len(raw),sha256(raw).hexdigest(),
          '64 PF1 swaps, 8 independent PF2 switches; 5 clean refusals, 6 retained; modeled OS')

if __name__=='__main__':
    main()
