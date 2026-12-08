#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P4a actual 68020 Batch public AP20 count 256/257/512/513 gate."""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack

from m19_g5_batch_capacity_source import build
import test_m19_g5_agapic_batch_cpu as batch
from m19_g5_agapic_test_support import PublicMachine

def check(vasm, reference):
    candidate,report=build(vasm,reference,return_image=True)
    assert sha256(candidate).hexdigest()==report["sha256"]
    assert report["batch_capacity_source"]["new_count"]==512
    tiny=batch.Picture(1,1,1,b"\x01",None,
        batch.encode_image(1,1,1,b"\x01",version=1))
    checks=0
    for layout in ("runtime","direct"):
        for n in (256,257,512):
            records=[(i%17,i//17,10,0,1,0) for i in range(n)]
            checks+=batch._positive(candidate,layout,{10:tiny},records,
                width=17,height=33,depth=1)
        # 513 records with a consistent header/envelope: count must be refused
        # before consuming Safe or touching any pixel, bank or FRONT/BACK.
        m=PublicMachine(candidate,layout=layout,width=17,height=33,depth=1)
        try:
            m.bank(10,tiny.payload)
            records=[(i%17,i//17,10,0,1,0) for i in range(513)]
            m.bank(20,batch.descriptor(records),name=b"BOB1    ")
            before=m.page();front=m.page(front=True)
            bank_before=batch._snap_banks(m)
            assert m.call("aga bob batch",513,(20,))==0
            assert m.page()==before and m.page(front=True)==front
            batch._unchanged_banks(m,bank_before)
            m.guard_ok()
            checks+=1
        finally:
            m.close()
        # Header 257 while caller requests 256 must still fail before writing.
        m=PublicMachine(candidate,layout=layout,width=17,height=33,depth=1)
        try:
            m.bank(10,tiny.payload)
            records=[(i%17,i//17,10,0,1,0) for i in range(257)]
            m.bank(20,batch.descriptor(records),name=b"BOB1    ")
            before=m.page();front=m.page(front=True)
            assert m.call("aga bob batch",256,(20,))==0
            assert m.page()==before and m.page(front=True)==front
            m.guard_ok()
            checks+=1
        finally:
            m.close()
    assert checks==10
    print("G5_P4A_BATCH_CAPACITY_CPU_PASS",checks,report["sha256"],flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    a=p.parse_args()
    check(a.vasm,a.reference_alpha14)
