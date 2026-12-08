#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5c native MC68020 external P0e table CPU tests (no AP20 linkage)."""
from __future__ import annotations

from struct import pack,unpack
from hashlib import sha256
from m19_g5_object_table_island_probe import emit,receipt,COUNT,ISLAND_BYTES
from test_m19_p0e_object_table_native import native_machine,invoke,OWNER,OTHER,EXEC
from m19_g5_object_capacity_probe import emit as original_variants

GUARD=bytes.fromhex("cafe5ac0deadc0de")*3

def check():
    code,labels=emit()
    assert code==emit()[0]
    _,static,_,_=original_variants()
    assert len(code)<len(static)
    total=0
    for base,island in ((0x10000,0x520000),(0x21000,0x620000)):
        uc,root,_ignored_table=native_machine(code,labels,base)
        uc.mem_write(island-24,GUARD)
        uc.mem_write(island,b"\0"*ISLAND_BYTES)
        uc.mem_write(island+ISLAND_BYTES,GUARD)
        uc.mem_write(root+4,pack(">I",island))
        assert invoke(uc,base,labels,"reset")[0]==1
        total+=1
        for ident in range(1,COUNT+1):
            bank=10+(ident%3)
            image=1+(ident%7)
            x=ident-90
            y=100-ident
            assert invoke(uc,base,labels,"put",
                          ident=ident,bank=bank,image=image,x=x,y=y)[0]==1
            status,record=invoke(uc,base,labels,"read",ident=ident)
            assert status==1 and unpack(">IIIIII",record)==(
                   bank,image,x&0xffffffff,y&0xffffffff,1,0)
            total+=2
        snapshot=bytes(uc.mem_read(island,ISLAND_BYTES))
        for invalid in (0,129,65536,-1):
            assert invoke(uc,base,labels,"put",ident=invalid)[0]==0
            assert bytes(uc.mem_read(island,ISLAND_BYTES))==snapshot
            total+=1
        assert invoke(uc,base,labels,"off",ident=128)[0]==1
        assert invoke(uc,base,labels,"read",ident=128)[0]==0
        assert bytes(uc.mem_read(island+127*24+16,4))==bytes(4)
        total+=2
        assert invoke(uc,base,labels,"put",ident=128,bank=11,image=3)[0]==1
        assert invoke(uc,base,labels,"read",ident=128)[0]==1
        total+=2
        snapshot=bytes(uc.mem_read(island,ISLAND_BYTES))
        for bad_ptr in (0,island+1):
            uc.mem_write(root+4,pack(">I",bad_ptr))
            assert invoke(uc,base,labels,"put",ident=128)[0]==0
            assert invoke(uc,base,labels,"off",ident=128)[0]==0
            assert invoke(uc,base,labels,"read",ident=128)[0]==0
            assert invoke(uc,base,labels,"reset")[0]==0
            assert bytes(uc.mem_read(island,ISLAND_BYTES))==snapshot
            total+=4
        uc.mem_write(root+4,pack(">I",island))
        assert invoke(uc,base,labels,"put",ident=128,owner=OTHER)[0]==0
        assert invoke(uc,base,labels,"off",ident=128,owner=OTHER)[0]==0
        assert bytes(uc.mem_read(island,ISLAND_BYTES))==snapshot
        total+=2
        uc.mem_write(EXEC+0x128,pack(">H",0))
        assert invoke(uc,base,labels,"reset")[0]==0
        assert bytes(uc.mem_read(island,ISLAND_BYTES))==snapshot
        total+=1
        uc.mem_write(EXEC+0x128,pack(">H",2))
        assert invoke(uc,base,labels,"reset",owner=OTHER)[0]==1
        assert bytes(uc.mem_read(island,ISLAND_BYTES))==bytes(ISLAND_BYTES)
        assert invoke(uc,base,labels,"put",ident=128,owner=OTHER)[0]==1
        assert invoke(uc,base,labels,"put",ident=128,owner=OWNER)[0]==0
        total+=3
        assert bytes(uc.mem_read(island-24,24))==GUARD
        assert bytes(uc.mem_read(island+ISLAND_BYTES,24))==GUARD
        total+=2
    assert total==2*(1+256+4+2+2+8+2+1+3+2)
    print("G5_P5C_EXTERNAL_ISLAND_CPU_PASS",total,
          "MC68020 external 128-slot data, no AP20 / lifecycle / OS allocation",
          receipt(),flush=True)

if __name__=="__main__":
    check()
