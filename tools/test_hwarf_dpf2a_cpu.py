#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Actual candidate AP20 routes; model the refresh order, reply and fault paths."""
import argparse
from itertools import product
from pathlib import Path
from build_hwarf_dpf2a_in_memory import build
import test_hwarf_dpf1_cpu as dpf1

def main(vasm, *, builder=build, r2=False):
    image=builder(vasm)
    calls=0
    for layout in ('runtime','direct'):
        for l1,l2 in product(range(1,5),repeat=2):
            q=dpf1.Machine(image,layout,l1,l2,320,256)
            q.invoke('aga double buffer')
            q.invoke('aga playfield select',(2,))
            q.invoke('aga blit fill',(5,6,40,30,1))
            q.invoke('aga playfield select',(1,))
            for _ in range(8):
                q.invoke('aga swap')
                calls+=1
            q.invoke('aga screen close')
            assert q.context_freed and q.refreshes==q.swaps and q.rebuilds==3,(layout,l1,l2,q.context_freed,q.refreshes,q.swaps,q.rebuilds,q.events[-25:])
            # No OS call (in particular Forbid/Copper witness) before refresh.
            for i,event in enumerate(q.events):
                if event=='swap':
                    assert q.events[i+1]=='scroll'
                    if r2: assert q.events[i-2:i]==['bottom','tof'], q.events[i-5:i+3]
        q=dpf1.Machine(image,layout,4,4,320,256)
        q.invoke('aga double buffer'); q.fault='refuse'
        q.invoke('aga swap',expected=0)
        assert not q.refreshes and q.c(140)==q.c(176)==1
        if r2:
            i=q.events.index('swap')
            assert q.events[i-2:i]==['bottom','tof'] and q.events[i+1]!='scroll'
        q.invoke('aga swap')
        assert q.refreshes==1
        q.invoke('aga screen close'); assert q.context_freed
        for fault in ('foreign','timeout','ptr','mod','missing'):
            q=dpf1.Machine(image,layout,4,4,320,256)
            q.invoke('aga double buffer'); q.fault=fault
            q.invoke('aga swap',expected=0)
            assert q.c(180)==2 and q.refreshes==1
            q.sealed()
            q.invoke('aga screen close')
            assert not q.context_freed and len(q.ports)==len(q.buffers)==2
    print('HWARF_DPF2A_R2_ORDER_PASS' if r2 else 'HWARF_DPF2A_ORDER_PASS',calls,'swaps, 32 lifecycles, 2 refusals, 10 sticky faults')
    dpf1.main(vasm,builder=builder)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
