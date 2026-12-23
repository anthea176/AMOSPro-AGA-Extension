#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P4b R2 dedicated checks: PF2 switches rebuild, PF1 swaps remain P4a R2."""
import argparse
from hashlib import sha256
from pathlib import Path
from test_m21_p4b_hunk import P4b, PF2ALT, b, A, D, relocate
from test_m21_p4a_hunk import PORT


class R2(P4b):
    expected_frames=256
    pass_marker=b"P4BR2 128 PF1 SWAPS SAFE+DISP; 16 PF2 REBUILDS; ORIGINALS RESTORED"

    def __init__(self, **kw):
        super().__init__(**kw)
        self.rebuild_pending=False
        self.pf2_makes=self.pf2_merges=0

    def os_call(self, uc, address, size, user):
        name=b.OS_VECTORS.get(address)
        live=self.screen_alive and self.read(b.RAS1)!=0
        pf2=self.read(self.read(b.RAS1)+4) if live else 0
        if name=='make' and live and pf2!=self.last_pf2:
            self.check_sealed()
            self.check_alt()
            assert self.pf2_bytes()==self.fixed
            assert pf2 in (b.BMP2, PF2ALT)
            assert self.read(b.RAS1+4)==self.last_pf1
            assert self.reg(A[0])==b.SCREEN and self.reg(A[6])==b.INTUI
            assert not self.forbidden and not self.need_refresh
            assert not any(self.queue.values()) and not self.delayed
            assert not self.rebuild_pending and not self.switch_tofs
            self.pf2_makes+=1
            self.rebuild_pending=True
            result=int(self.pf2fault=='make')
        elif name=='rethink' and self.rebuild_pending:
            assert live and not self.forbidden and self.reg(A[6])==b.INTUI
            assert self.read(b.RAS1+4)==self.last_pf1
            assert not any(self.queue.values()) and not self.delayed
            self.pf2_merges+=1
            self.rebuild_pending=False
            result=int(self.pf2fault=='rethink')
            if not result:
                self.last_pf2=pf2
                self.pf2_switches+=1
                self.switch_tofs=2
                self.write_lof('ptr' if self.pf2fault=='copper' else '')
        else:
            if name=='scrollvp':
                # R2 never patches PF2 independently with ScrollVPort.
                assert self.need_refresh and pf2==self.last_pf2 or self.fault=='pf2'
            if name in ('swap','scrollvp'):
                assert not self.rebuild_pending
            if name=='tof' and self.switch_tofs==1 and self.pf2fault=='reply':
                self.queue[PORT[0]].append(0x77700)
            return super().os_call(uc,address,size,user)
        self.events.append(name)
        for reg,val in ((D[0],result),(D[1],0xdeadbeef),(A[0],0xbad000),(A[1],0xbad100)):
            self.set(reg,val)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--p4br2',type=Path,required=True)
    raw=parser.parse_args().p4br2.read_bytes()
    assert sha256(raw).hexdigest()=='43ef0badc88662aad0a27371e54edcf438e45face09707a3bc2715f2e8cec3c0'
    R2.binary_b,R2.data_image=relocate(raw)
    m=R2()
    m.run_probe(0)
    assert m.swaps==m.refreshes==256
    assert m.pf2_switches==m.pf2_makes==m.pf2_merges==32
    assert m.pf2_tofs==64 and m.alt_frees==2 and not m.alt_alive and m.last_pf2==b.BMP2
    for fault in ('make','rethink','copper','reply'):
        m=R2(pf2fault=fault)
        m.run_probe(0,hold=True)
        assert m.swaps==8 and m.pf2_makes==1 and m.alt_alive and not m.alt_frees
        assert m.pf2_merges==int(fault!='make')
        assert m.pf2_tofs==2*int(fault in ('copper','reply'))
        assert m.pf2_switches==int(fault in ('copper','reply'))
    m=R2(pf2fault='alloc')
    m.run_probe(10)
    assert m.swaps==m.pf2_makes==m.alt_frees==0
    for fault in ('port','alloc','refuse','refuse_second'):
        m=R2(fault=fault)
        m.run_probe(10)
        assert not m.alt_alive and m.alt_frees==1
    for fault in ('foreign','timeout','pf2','restore','alias'):
        m=R2(fault=fault)
        m.run_probe(0,hold=True)
        assert m.alt_alive and not m.alt_frees
    print('M21 P4b R2 HUNK CPU PASS',len(raw),sha256(raw).hexdigest(),
          '256 PF1 swaps, 32 PF2 rebuilds, 5 clean refusals, 9 retained; modeled OS')


if __name__=='__main__':
    main()
