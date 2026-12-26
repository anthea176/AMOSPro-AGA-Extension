#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""R5: exact HUNK; model a rebuild which reinstalls original PF1."""
import argparse
from hashlib import sha256
from pathlib import Path
from test_m21_p4b_r3_hunk import R3, b, relocate
from test_m21_p4a_hunk import ALT


class R5(R3):
    switch_modulo=0
    pass_marker=b'P4BR5 PHASE COMPLETE: 256 ITERATIONS; ORIGINALS RESTORED'

    def __init__(self, *, inject='', **kw):
        super().__init__(**kw)
        self.inject=inject
        self.rebuild_frames={2:[],3:[]}

    def os_call(self, uc, address, size, user):
        name=b.OS_VECTORS.get(address)
        live=self.screen_alive and self.read(b.RAS1)!=0
        if name=='make' and live and self.read(self.read(b.RAS1)+4)!=self.last_pf2:
            assert self.phase in (2,3) and self.local_frames%8==0
            assert self.read(b.RAS1+4)==b.BMP1
            assert self.last_pf1==b.BMP1
            assert not any(self.queue.values()) and not self.delayed
            self.rebuild_frames[self.phase].append(self.local_frames)
        old_switches=self.pf2_switches
        super().os_call(uc,address,size,user)
        if name=='rethink' and self.pf2_switches!=old_switches:
            # Model the R4 observation: rebuilding reinstalls original PF1.
            self.memput(b.RAS1+4,b.BMP1)
            if self.inject=='chain' and self.phase==3:
                # A different unexpected page must STILL trigger retention.
                self.memput(b.RAS1+4,ALT)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--p4br5',type=Path,required=True)
    raw=parser.parse_args().p4br5.read_bytes()
    assert sha256(raw).hexdigest()=='5ddd4362b20c7bb3c7b90be2bac8eb446148bdaaa594e81f8ee98ec451b174f8'
    R5.binary_b,R5.data_image=relocate(raw)
    m=R5()
    m.run_r3(0)
    assert m.rebuild_frames=={2:list(range(8,257,8)),3:list(range(8,257,8))}
    assert m.log.count(b'P4BR5 CSB MATCH=$00000000 REFRESH=$00000102')==2
    assert m.log.count(b'P4BR5 CSB MATCH=$00000000 REFRESH=$00000002')==1
    m=R5(fail_phase=2,pf2fault='make')
    m.run_r3(0,hold=True)
    assert m.local_frames==8 and m.rebuild_frames[2]==[8]
    assert b'WHERE=$00000024 GUARD=$00000000 OSRC=$00000001' in m.log
    m=R5(inject='chain')
    m.run_r3(0,hold=True)
    assert m.phase==3 and m.local_frames==8
    assert b'WHERE=$00000026 GUARD=$00000007' in m.log
    assert f'PF1 EXPECTED=${b.BMP1:08X} ACTUAL=${ALT:08X}'.encode() in m.log
    print('M21 P4b R5 HUNK CPU PASS',len(raw),sha256(raw).hexdigest(),
          '518 swaps, 518 refreshes, 64 original-PF1 rebuilds, 2 retained; modeled OS')


if __name__=='__main__':
    main()
