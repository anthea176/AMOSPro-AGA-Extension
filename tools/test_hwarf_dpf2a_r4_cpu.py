#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact R4 pacing, both AP20 routes and R3 fixed-front regressions.
Beam positions and DMA/OS are modeled, not hardware timing measurements.
"""
import argparse
from pathlib import Path
from build_hwarf_dpf2a_r4_in_memory import build
import test_hwarf_dpf2a_r3_cpu as r3

db = r3.db
db.V[db.GFX-384] = 'beam'

# Typical PAL/NTSC, edge values, ambiguous observations, invalid readings.
# Third member is whether the final WaitTOF must still be called.
CASES = (
    (300, 12, False), (250, 8, False), (511, 0, False),
    (300, 297, False), (300, 298, True), (300, 299, True),
    (300, 300, True), (300, 310, True), (0, 0, True),
    (-1, 0, True), (300, -1, True), (512, 0, True),
    (500, 512, True),
)

class Machine(r3.Machine):
    def __init__(self, *args):
        super().__init__(*args)
        self.case = None
        self.beams = []
        self.completed_swaps = 0

    def os(self, m, addr, *args):
        if db.V[addr] != 'beam':
            return super().os(m, addr, *args)
        assert self.rg(db.A[6]) == db.GFX
        assert not self.forbidden and not self.pending_copy
        self.sealed()
        assert self.case is not None and len(self.beams) < 2
        value = self.case[len(self.beams)] & 0xffffffff
        self.beams.append(value)
        self.events.append('beam')
        for r,v in ((db.D[0],value),(db.D[1],0xdeadbeef),
                    (db.A[0],0xbad000),(db.A[1],0xbad100)):
            m.reg_write(r,v)

    def invoke(self, name, args=(), expected=1):
        if name != 'aga swap':
            return super().invoke(name,args,expected)
        if self.case is None:
            self.case = CASES[self.completed_swaps % len(CASES)]
        start = len(self.events)
        self.beams = []
        parity = self.c(620)
        tofs = self.tofs
        super().invoke(name,args,expected)
        seen = self.events[start:]
        if self.beams:
            # PF2 one-shot rebuild may precede the PF1 publication.
            # Only inspect the cadence segment after the last BOVP.
            at = len(seen)-1-seen[::-1].index('bottom')
            assert seen[at-1] == 'wait'
            if self.fault == 'shortcopy':
                assert len(self.beams) == 1
                assert seen[at:at+4] == ['bottom','beam','copy','wait']
                assert 'tof' not in seen[at:]
                assert self.c(620) == parity
            else:
                assert len(self.beams) == 2
                assert seen[at:at+5] == ['bottom','beam','copy','wait','beam']
                assert seen[at+5:].count('tof') == int(self.case[2])
                assert self.tofs >= tofs + int(self.case[2])
                if expected == 1:
                    assert self.c(620) == parity ^ 1
                else:
                    assert self.c(620) == parity
            assert not self.pending_copy
        elif expected == 1:
            raise AssertionError('successful Swap without pacing observations')
        self.completed_swaps += 1
        self.case = None


def main(vasm):
    image = build(vasm)
    # Explicitly exercise every sample pair, including invalid results,
    # after PF2 has already been published. Test both direct and Runtime.
    cases = 0
    for layout in ('runtime','direct'):
        q = Machine(image,layout,4,4,320,256)
        q.invoke('aga double buffer')
        q.invoke('aga swap')
        for case in CASES:
            q.case = case
            before = q.tofs
            q.invoke('aga swap')
            assert q.tofs - before == int(case[2])
            cases += 1
        q.invoke('aga screen close')
        assert q.context_freed and not q.allocations
        # Both pace outcomes must still reject a changed Copper witness.
        for case in (CASES[0],CASES[5]):
            q = Machine(image,layout,4,4,320,256)
            q.invoke('aga double buffer')
            q.invoke('aga swap')
            q.fault = 'witness'
            q.case = case
            q.invoke('aga swap',expected=0)
            q.sealed()
            assert q.c(180) == 2 and not q.pending_copy
            q.invoke('aga screen close')
            assert not q.context_freed
        # LOF/SHF interlaced model: independent geometry and mixed depths.
        q = Machine(image,layout,1,3,641,400)
        q.lace = True
        q.write_copper()
        q.invoke('aga double buffer')
        q.invoke('aga swap')
        for case in CASES:
            q.case = case
            before = q.tofs
            q.invoke('aga swap')
            assert q.tofs-before == int(case[2])
            cases += 1
        q.invoke('aga screen close')
        assert q.context_freed and not q.allocations
        # A pre-copy witness mismatch must not begin DMA or beam sampling.
        q = Machine(image,layout,4,4,320,256)
        q.invoke('aga double buffer')
        q.invoke('aga swap')
        q.write_copper('ptr')
        before = len(q.events)
        q.invoke('aga swap',expected=0)
        assert not any(e in ('copy','beam','bottom','tof') for e in q.events[before:])
        q.sealed()
        assert q.c(180) == 2 and not q.pending_copy
        q.invoke('aga screen close')
        assert not q.context_freed
    print('HWARF_DPF2A_R4_PACING_PASS',cases,'sample pairs (incl. interlace), 4 post-copy and 2 pre-copy witness faults')
    r3.main(vasm,builder=build,machine=Machine,label='R4')

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
