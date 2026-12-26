#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact R2 public AP20 diagnostic; fault injection on modeled OS, not WinUAE."""
import argparse
from pathlib import Path
from struct import pack
from hashlib import sha256
import test_m21_alpha36_public_db_cpu as pub
from build_m21_alpha36_public_in_memory import build, ALPHA36_SHA, ALPHA36_R2_SHA
from compiler_relocation import unpack_ap20

db=pub.db

class Machine(pub.Machine):
    def __init__(self,image,layout,d1=1,d2=1,fault=''):
        super().__init__(image,layout,320,200,d1,d2,False,fault)
        # Public Open uses equal visible/allocation dimensions for both PFs.
        self.ctx(48,320); self.ctx(52,200)
        for bm in (db.BMP2,db.ALT2):
            self.spec[bm]=(40,200,d2)
            self.m.mem_write(bm,pack('>HH',40,200))
        self.ctx(144+16,40); self.ctx(144+20,200); self.ctx(144+24,8000)
        self.write_copper('unobservable' if fault=='unobservable' else '')

    def os(self,m,addr,*args):
        op=db.V[addr]
        if self.fault=='badflags' and op=='attr' and self.rg(db.A[0])==db.ALT and self.rg(db.D[1])==12:
            super().os(m,addr,*args)
            m.reg_write(db.D[0],14)
            return
        return super().os(m,addr,*args)


def main(vasm):
    normal=build(vasm); image=build(vasm,True)
    assert sha256(normal).hexdigest()==ALPHA36_SHA and sha256(image).hexdigest()==ALPHA36_R2_SHA
    assert image==build(vasm,True)
    nt,np,nn=unpack_ap20(normal); dt,dp,dn=unpack_ap20(image)
    assert nt==dt and np[:-3]==dp[:-3] and np[-2:]==dp[-2:]==[b'',b''] and nn!=dn
    checks=0
    for layout in ('runtime','direct'):
        for d1 in range(1,5):
            for d2 in range(1,5):
                m=Machine(image,layout,d1,d2)
                m.invoke('aga double buffer'); assert m.c(140)==m.c(176)==1
                m.invoke('aga swap'); m.invoke('aga screen close'); assert m.context_freed
                checks+=1
        for fault,rc,hold in (('unobservable',-112244,False),('port',-114000,False),
                              ('allocsb',-116000,False),('alloc2',-130000,False),
                              ('badflags',-125203,False),('alias',-1128000,True)):
            m=Machine(image,layout,fault=fault)
            m.invoke('aga double buffer',expected=rc)
            assert m.c(180)==(2 if hold else 0)
            m.sealed(); assert not m.swaps
            if hold:
                assert len(m.ports)==len(m.buffers)==2
                m.invoke('aga screen close'); assert not m.context_freed
            else:
                assert not m.ports and not m.buffers and not m.alloc2
            checks+=1
        # First guard and nested palette/chain errors discriminated before allocation.
        for fault,rc in (('state',-101000),('chain',-111226),('palette',-111230)):
            m=Machine(image,layout)
            if fault=='state': m.ctx(180,1)
            elif fault=='chain': m.ctx(72,1)
            else: m.raw_bases=(8,0)
            m.invoke('aga double buffer',expected=rc)
            assert not m.ports and not m.buffers and not m.alloc2
            checks+=1
        m=Machine(image,layout); m.write_copper('missing')
        # Missing last pointer half in two-plane mode triggers terminator before full mask.
        m.invoke('aga double buffer',expected=-112270); assert not m.ports
        checks+=1
    print('M21_ALPHA36_R2_CPU_PASS',checks,'relocated AP20 profiles and injected guard failures; original exact')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
