#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact DPF2D AP20 raster packet, phase order and failure gates; OS modeled."""
import argparse
from pathlib import Path
from build_hwarf_dpf2d_in_memory import build
import test_hwarf_dpf2b_cpu as b
from test_m21_alpha36_public_db_cpu import Machine as Public

db=b.db
class Machine(b.Machine):
    def os(self,m,addr,*args):
        if db.V[addr]!='beam':
            return super().os(m,addr,*args)
        assert self.rg(db.A[6])==db.GFX
        assert not self.pending_copy and not self.forbidden
        self.sealed()
        value=self.samples[len(self.beams)]
        self.beams.append(value)
        self.events.append('beam')
        for r,v in ((db.D[0],value&0xffffffff),(db.D[1],0xdeadbeef),
                    (db.A[0],0xbad000),(db.A[1],0xbad100)):
            m.reg_write(r,v)
    def swap(self,samples,final_wait,success=True,short=False):
        self.samples=samples
        self.beams=[]
        parity=self.c(620)
        before=len(self.events)
        tofs=self.tofs
        expected=0
        if success:
            expected=1
            if all(0<=v<=511 for v in samples):
                expected=0x40000000 | (int(final_wait)<<28)
                for i,v in enumerate(samples):
                    expected |= (v//4) << (7*(3-i))
        Public.invoke(self,'aga swap',expected=expected)
        seen=self.events[before:]
        assert self.c(620)==(parity^int(success))
        assert not self.pending_copy
        if samples:
            at=len(seen)-1-seen[::-1].index('bottom')
            assert seen[at-2:at+3]==['wait','beam','bottom','beam','copy']
            assert seen[at+3]=='wait'
            if short:
                assert self.beams==samples[:2]
                assert 'tof' not in seen[at:]
            else:
                assert self.beams==samples
                wanted=['beam']+(['tof'] if final_wait else [])+['beam']
                assert seen[at+4:at+4+len(wanted)]==wanted
                assert self.tofs-tofs>=int(final_wait)
        else:
            assert not self.beams and not any(x in seen for x in ('beam','copy','bottom','tof'))

def main(vasm):
    image=build(vasm)
    cases=[([10,280,18,19],False),([140,280,302,1],True),
           ([300,300,298,0],True),([511,511,0,1],False),
           ([-1,280,300,1],True),([10,512,300,1],True),
           ([10,280,300,-1],True)]
    count=0
    for layout in ('runtime','direct'):
        for d1,d2,w,h in ((4,4,320,256),(1,3,641,400),(2,1,81,69)):
            q=Machine(image,layout,d1,d2,w,h)
            q.invoke('aga double buffer')
            q.invoke('aga playfield select',(2,))
            q.invoke('aga blit fill',(1,2,20,10,1))
            q.invoke('aga playfield select',(1,))
            for s,t in cases:
                q.swap(s,t);count+=1
            q.invoke('aga screen close')
            assert q.context_freed and not q.allocations
        for fault in ('shortcopy','witness','prewitness'):
            q=Machine(image,layout,4,4,320,256)
            q.invoke('aga double buffer')
            q.swap(cases[0][0],False)
            if fault=='prewitness':
                q.write_copper('ptr')
                q.swap([],False,False)
            else:
                q.fault=fault
                q.swap(cases[1][0],True,False,short=fault=='shortcopy')
            q.sealed()
            assert q.c(180)==2
            q.invoke('aga screen close')
            assert not q.context_freed
    print('HWARF_DPF2D_PROFILE_PASS',count,'successful swap packets, 6 retained failures; two AP20 layouts')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
