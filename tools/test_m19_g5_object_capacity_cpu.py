#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5a MC68020 private object 128-slot reset and isolation gate."""
from __future__ import annotations

from struct import pack,unpack
from hashlib import sha256

from m19_g5_object_capacity_probe import emit,receipt
from test_m19_p0e_object_table_native import (
    native_machine,invoke,OWNER,OTHER,EXEC,STOP,SLOT_BYTES,
)

def check():
    old,new,labels,diffs=emit()
    assert len(new)==len(old)+1536
    counts={}
    for base in (0x10000,0x21000):
        uc,root,table=native_machine(new,labels,base)
        try:
            assert bytes(uc.mem_read(table,128*24))==bytes(128*24)
            cases=0
            assert invoke(uc,base,labels,"reset")[0]==1
            cases+=1
            for ident in range(1,129):
                bank=10+(ident%3)
                image=1+(ident%7)
                x=ident-90
                y=100-ident
                assert invoke(uc,base,labels,"put",
                    ident=ident,bank=bank,image=image,x=x,y=y)[0]==1
                status,record=invoke(uc,base,labels,"read",ident=ident)
                assert status==1
                assert unpack(">IIIIII",record)==(
                    bank,image,x&0xffffffff,y&0xffffffff,1,0)
                cases+=2
            snapshot=bytes(uc.mem_read(table,128*24))
            for invalid in (0,129,65536,-1):
                assert invoke(uc,base,labels,"put",ident=invalid)[0]==0
                assert bytes(uc.mem_read(table,128*24))==snapshot
                cases+=1
            assert invoke(uc,base,labels,"off",ident=128)[0]==1
            assert invoke(uc,base,labels,"read",ident=128)[0]==0
            assert bytes(uc.mem_read(table+127*24,16))==snapshot[127*24:127*24+16]
            assert bytes(uc.mem_read(table+127*24+16,4))==bytes(4)
            cases+=2
            assert invoke(uc,base,labels,"put",ident=128,bank=11,image=3,x=-15,y=15)[0]==1
            assert invoke(uc,base,labels,"read",ident=128)[0]==1
            cases+=2
            snapshot=bytes(uc.mem_read(table,128*24))
            assert invoke(uc,base,labels,"put",ident=128,owner=OTHER)[0]==0
            assert invoke(uc,base,labels,"off",ident=128,owner=OTHER)[0]==0
            assert bytes(uc.mem_read(table,128*24))==snapshot
            cases+=2
            uc.mem_write(EXEC+0x128,pack(">H",0))
            assert invoke(uc,base,labels,"reset")[0]==0
            assert bytes(uc.mem_read(table,128*24))==snapshot
            cases+=1
            uc.mem_write(EXEC+0x128,pack(">H",2))
            assert invoke(uc,base,labels,"reset",owner=OTHER)[0]==1
            assert bytes(uc.mem_read(table,128*24))==bytes(128*24)
            assert invoke(uc,base,labels,"put",ident=128,owner=OTHER)[0]==1
            assert invoke(uc,base,labels,"put",ident=128,owner=OWNER)[0]==0
            cases+=3
            counts[hex(base)]=cases
        finally:
            pass
    assert len(set(counts.values()))==1
    print("G5_P5A_PRIVATE_OBJECT_128_CPU_PASS",sum(counts.values()),counts,
          receipt(),"NOT AP20 INTEGRATED; B/C/D NOT RUN",flush=True)

if __name__=="__main__":
    check()
