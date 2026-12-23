#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P4a-R2: real relocated 68020, simulated OS Copper updates.
Inject a corrupt PF2 pointer after each successful ChangeScreenBuffer;
ScrollVPort repairs it in the model. Persistent defects must retain.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from test_m21_p4a_hunk import P4a, b, A, D, relocate
VIEW, CPR, LOF=0x65000,0x65100,0x66000
b.OS_VECTORS.update({b.GFX-402:'bottom',b.GFX-588:'scrollvp'})

class R2(P4a):
    pass_marker=b"P4R2 32 SWAPS SAFE+DISP; COPPER 8 PTR + 2 MOD OK"

    def __init__(self, *, copperfault='', **kw):
        super().__init__(**kw)
        self.copperfault=copperfault
        self.refreshes=self.bottoms=0
        self.bad_swaps=0
        self.need_refresh=False

    def write_lof(self, fault=''):
        self.memput(b.GFX+34,VIEW)
        self.memput(b.GFX+50,LOF)
        self.memput(VIEW,b.SCREEN+44)
        self.memput(VIEW+4,CPR)
        self.memput(CPR,0)
        self.memput(CPR+4,LOF)
        self.uc.mem_write(CPR+8,pack('>H',64))
        pf1=self.read(b.RAS1+4)
        pf2=self.read(self.read(b.RAS1)+4)
        seq=[(0x108,0),(0x10a,4),(0x2c01,0xfffe)]
        for n in range(8):
            addr=self.read((pf1,pf2)[n%2]+8+4*(n//2))
            if fault=='ptr' and n==3:
                addr+=0x10000
            # Nonzero but stable fetch displacement on each plane.
            addr-=2
            seq.extend([(0xe0+n*4,addr>>16),(0xe2+n*4,addr&0xffff)])
        if fault=='mod':
            seq[1]=(0x10a,6)
        if fault=='missing':
            seq.pop()
        seq.append((0xffff,0xfffe))
        self.uc.mem_write(LOF,b''.join(pack('>HH',*pair) for pair in seq))
        if fault=='unobservable':
            self.memput(VIEW,0)

    def os_call(self, uc, address, size, user):
        name=b.OS_VECTORS.get(address)
        if name in ('bottom','scrollvp'):
            self.check_sealed()
            assert self.reg(A[0])==b.SCREEN+44 and self.reg(A[6])==b.GFX and not self.forbidden
            if name=='bottom':
                self.bottoms+=1
                assert not self.need_refresh
            else:
                assert self.need_refresh
                self.refreshes+=1
                self.need_refresh=False
                # A misbehaving OS may leave wrong pointers after refresh.
                self.write_lof(self.copperfault if self.copperfault in ('ptr','mod','missing') else '')
            self.events.append(name)
            for reg,val in ((D[0],0),(D[1],0xdeadbeef),(A[0],0xbad000),(A[1],0xbad100)):
                self.set(reg,val)
            return
        if name=='swap':
            assert self.bottoms==self.attempts+1
            prev=self.swaps
            super().os_call(uc,address,size,user)
            if self.swaps!=prev:
                # Model the suspected fast-update error, not claim ROM trace.
                self.write_lof('ptr')
                self.bad_swaps+=1
                self.need_refresh=True
            return
        if name=='getmsg':
            assert not self.need_refresh
        if name=='make' and self.read(b.RAS1):
            super().os_call(uc,address,size,user)
            self.write_lof('unobservable' if self.copperfault=='unobservable' else '')
            return
        return super().os_call(uc,address,size,user)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--p4r2',type=Path,required=True)
    raw=parser.parse_args().p4r2.read_bytes()
    assert sha256(raw).hexdigest()=="8a59c61b6b03fb444b78e84d5cc53933d2401214555725451e2a1162cefe49c9"
    R2.binary_b,R2.data_image=relocate(raw)
    m=R2()
    m.run_probe(0)
    assert m.refreshes==m.bottoms==m.bad_swaps==64
    assert m.log.count(b'P4R2 COPPER BASELINE: 8 PTR + 2 MOD')==2
    for fault in ('port','alloc','refuse','refuse_second'):
        R2(fault=fault).run_probe(10)
    for fault in ('foreign','timeout','pf2','restore','alias'):
        R2(fault=fault).run_probe(0,hold=True)
    for fault in ('ptr','mod','missing'):
        m=R2(copperfault=fault)
        m.run_probe(0,hold=True)
        assert m.swaps==m.refreshes==1 and m.frames==0
        stage={'ptr':4,'mod':5,'missing':3}[fault]
        assert f'P4R2 COPPER MISMATCH OR UNOBSERVABLE STAGE=${stage:08X}'.encode() in m.log
    m=R2(copperfault='unobservable')
    m.run_probe(10)
    assert m.swaps==0 and b'P4R2 COPPER MISMATCH' in m.log
    print('M21 P4a R2 HUNK CPU PASS',len(raw),sha256(raw).hexdigest(),
          '64 injected wrong PF2 pointers refreshed; 5 clean refusals, 8 unsafe holds; OS modeled')

if __name__=='__main__':
    main()
