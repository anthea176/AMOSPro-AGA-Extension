#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""R4 differential: actual relocated HUNK, modeled good and bad CSB."""
import argparse
from hashlib import sha256
from pathlib import Path
from test_m21_p4b_r3_hunk import R3, b, relocate
from test_m21_p4a_hunk import ALT


class R4(R3):
    expected_refreshes=259
    pass_marker=b'P4BR4 PHASE COMPLETE: 256 ITERATIONS; ORIGINALS RESTORED'

    def __init__(self, *, inject='', **kw):
        super().__init__(**kw)
        self.inject=inject

    def os_call(self, uc, address, size, user):
        name=b.OS_VECTORS.get(address)
        old_swaps=self.swaps
        old_switches=self.pf2_switches
        super().os_call(uc,address,size,user)
        if name=='swap' and self.swaps!=old_swaps:
            if self.inject=='unobservable' and self.swaps==1:
                self.write_lof('unobservable')
            elif self.swaps%2==0:
                self.write_lof()
                self.need_refresh=False
                self.last_pf1=self.read(b.RAS1+4)
        if (self.inject=='chain' and self.phase==3 and name=='rethink'
                and self.pf2_switches!=old_switches):
            assert self.read(b.RAS1+4)==ALT
            self.memput(b.RAS1+4,b.BMP1)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--p4br4',type=Path,required=True)
    raw=parser.parse_args().p4br4.read_bytes()
    assert sha256(raw).hexdigest()=='7ea24bad14cb8fd46d16e47707d413b350b02e6e600ce6b51bcd10fef748099d'
    R4.binary_b,R4.data_image=relocate(raw)
    m=R4()
    m.run_r3(0)
    assert m.log.count(b'CSB MATCH=$00000081 REFRESH=$00000081')==2
    assert m.log.count(b'CSB MATCH=$00000001 REFRESH=$00000001')==1
    m=R4(inject='unobservable')
    m.run_r3(0,hold=True)
    assert m.swaps==1 and m.refreshes==0
    assert b'WHERE=$00000011 GUARD=$00000000' in m.log
    assert b'COPPER_STAGE=$00000001' in m.log
    m=R4(fail_phase=2,pf2fault='make')
    m.run_r3(0,hold=True)
    assert b'WHERE=$00000024 GUARD=$00000000 OSRC=$00000001' in m.log
    m=R4(inject='chain')
    m.run_r3(0,hold=True)
    assert m.phase==3 and m.local_frames==9
    assert b'WHERE=$00000026 GUARD=$00000007' in m.log
    assert f'PF1 EXPECTED=${ALT:08X} ACTUAL=${b.BMP1:08X}'.encode() in m.log
    print('M21 P4b R4 HUNK CPU PASS',len(raw),sha256(raw).hexdigest(),
          '518 swaps, 259 good skipped, 259 repaired; 64 PF2 rebuilds; 3 retained; modeled OS')


if __name__=='__main__':
    main()
