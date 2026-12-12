#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P4b public AP20 Batch: bank-sized descriptor counts through UWORD MAX."""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path

from m19_g5_batch_word_capacity_source import build
import test_m19_g5_agapic_batch_cpu as batch
from m19_g5_agapic_test_support import PublicMachine

def _source():
    value=b"\x01"
    return batch.Picture(1,1,1,value,None,batch.encode_image(1,1,1,value,version=1))

def _negative(image,layout,source,count,records,*,early=False,late=False):
    m=PublicMachine(image,layout=layout,width=37,height=37,depth=1)
    try:
        m.bank(10,source.payload)
        m.bank(20,batch.descriptor(records),name=b"BOB1    ")
        before,front=m.page(),m.page(front=True)
        original=batch._snap_banks(m)
        assert m.call("aga bob batch",count,(20,))==0,(layout,count)
        assert m.page()==before and m.page(front=True)==front
        batch._unchanged_banks(m,original)
        m.guard_ok()
        gets=[c for c in m.calls if c[0]=="Bnk.GetAdr"]
        if early:
            assert not gets,("overflowing count reached bank",count,gets)
        if late:
            assert gets,("valid count rejected before bank size",count)
    finally:
        m.close()

def check(vasm,reference):
    image,meta=build(vasm,reference,return_image=True)
    assert sha256(image).hexdigest()==meta["sha256"]
    assert meta["batch_word_capacity"]["exact_mulu_word_max"]==65535
    check_image(image)

def check_image(image):
    """Run the same public boundary suite on a caller-authenticated image."""
    tiny=_source()
    checks=0
    for layout in ("runtime","direct"):
        # Genuine public command execution beyond old 512; oracle covers every
        # physical plane byte and untouched FRONT on a legal BOB1 bank.
        for n in (513,1024):
            records=[(i%37,(i//37)%37,10,0,1,0) for i in range(n)]
            checks+=batch._positive(image,layout,{10:tiny},records,
                width=37,height=37,depth=1)
        # 4097 entries: the LAST bad descriptor must reject before any paint,
        # proving preflight walks past the historical 4096 count boundary.
        records=[(i%37,(i//37)%37,10,0,1,0) for i in range(4097)]
        records[-1]=(0,0,10,0,3,0)
        _negative(image,layout,tiny,4097,records,late=True)
        checks+=1
        # The UWORD maximum must pass the count guard and reach the exact
        # bank envelope check, which refuses a deliberately undersized bank.
        _negative(image,layout,tiny,65535,[(0,0,10,0,1,0)],late=True)
        checks+=1
        # 65536 would truncate to zero in MULU.W: block BEFORE bank lookup.
        _negative(image,layout,tiny,65536,[(0,0,10,0,1,0)],early=True)
        checks+=1
        _negative(image,layout,tiny,0,[(0,0,10,0,1,0)],early=True)
        checks+=1
        _negative(image,layout,tiny,-1,[(0,0,10,0,1,0)],early=True)
        checks+=1
        print("G5_P4B_BATCH_LAYOUT_PASS",layout,7,flush=True)
    assert checks==14
    print("G5_P4B_BATCH_WORD_CAPACITY_CPU_PASS",checks,sha256(image).hexdigest(),
          "source+public AP20 MC68020/AMOS-OS modeled; B/C/D NOT RUN",flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--vasm",type=Path,required=True)
    p.add_argument("--reference-alpha14",type=Path,required=True)
    args=p.parse_args()
    check(args.vasm,args.reference_alpha14)
