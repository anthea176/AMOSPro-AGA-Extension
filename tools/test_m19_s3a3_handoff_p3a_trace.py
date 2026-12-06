#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Validate the exact P3a CPU/Intuition witness binary; never certify DMA.

Use --self-test before accepting uploaded RAM:M19_P3A_HANDOFF.BIN.
"""
import argparse
import json
from pathlib import Path
from struct import pack, unpack

WORDS=32
SIZE=128
MAGIC=0x50334131
P2_MAGIC=0x50324832
EXPECTED_STAGE=17
OS_REQUESTED=3
EXPECTED_RC=60

def validate(data: bytes):
    if len(data)!=SIZE:
        raise ValueError(f"expected exactly {SIZE} bytes, got {len(data)}")
    a=unpack(">"+str(WORDS)+"I",data)
    if a[30]!=MAGIC or a[31]!=SIZE:
        raise ValueError("not a P3a witness or wrong source revision")
    if a[9]!=EXPECTED_STAGE or a[10]!=EXPECTED_RC:
        raise ValueError(f"not a completed software handoff: stage={a[9]} rc={a[10]}")
    if a[11]!=2:
        raise ValueError("UCL B not recorded as attached")
    gfx,intui,screen,vp,ucla,uclb,chip=a[:7]
    view,lof_a,lof_b=a[14],a[12],a[13]
    if not all((gfx,intui,screen,vp,ucla,uclb,chip,view,lof_a,lof_b)):
        raise ValueError("missing nonzero OS/context address")
    if any(v&1 for v in (screen,vp,ucla,uclb,chip,view,lof_a,lof_b)):
        raise ValueError("unaligned address")
    if ucla==uclb or lof_a==0 or lof_b==0:
        raise ValueError("invalid distinct UCL or Copper pointer")
    p2=a[15:30]
    if p2[0]!=P2_MAGIC or p2[1]!=OS_REQUESTED:
        raise ValueError("native P2_OS did not accept the requested handoff")
    expect=(screen,vp,ucla,uclb,chip,chip+72,chip+144,chip+216,
            1,view,lof_a,0,1)
    if tuple(p2[2:])!=expect:
        raise ValueError("P2 context differs from screened owned resources")
    return {
        "mode":"P3a OS-only source, no sprite DMA writes",
        "cpu_intuition_request":"accepted",
        "software_stage":a[9],
        "dos_rc":a[10],
        "p2_private_state":p2[1],
        "view":f"0x{view:08x}",
        "owned_viewport":f"0x{vp:08x}",
        "old_ucl":f"0x{ucla:08x}",
        "new_ucl":f"0x{uclb:08x}",
        "old_lof_cpu":f"0x{lof_a:08x}",
        "new_lof_cpu":f"0x{lof_b:08x}",
        "lof_address_changed":lof_a!=lof_b,
        "sprite_dma_fence_proven":False,
        "copper_execution_proven":False,
        "can_release_sprite_streams":False,
        "evidence_kind":"CPU OS-return and View-side pointer snapshot only"
    }

def fixture():
    a=[0]*32
    a[:7]=(0x2a000,0x2b000,0x30000,0x3002c,0x31000,0x32000,0x40000)
    a[9:15]=(17,60,2,0x51000,0x52000,0x50000)
    a[15:30]=(P2_MAGIC,3,0x30000,0x3002c,0x31000,0x32000,
              0x40000,0x40048,0x40090,0x400d8,1,0x50000,0x51000,0,1)
    a[30:]=(MAGIC,SIZE)
    return pack(">32I",*a)

def self_test():
    assert not validate(fixture())["sprite_dma_fence_proven"]
    assert validate(fixture())["lof_address_changed"]
    tests=0
    for word,newval in ((9,16),(10,0),(11,0),(15,0),(16,2),
                        (20,0),(21,0),(22,0),(23,0),(24,0),
                        (26,0),(28,1),(29,0),(30,0),(31,129)):
        a=list(unpack(">32I",fixture()))
        a[word]=newval
        try:
            validate(pack(">32I",*a))
        except ValueError:
            tests+=1
        else:
            raise AssertionError(f"fixture mutation word{word} incorrectly passed")
    try:
        validate(fixture()[:-1])
    except ValueError:
        tests+=1
    else:
        raise AssertionError("truncation incorrectly passed")
    print("M19_P3A_TRACE_SELF_TEST_PASS",tests+2)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--receipt",type=Path)
    opt=p.parse_args()
    if opt.self_test:
        self_test()
    elif opt.receipt:
        print(json.dumps(validate(opt.receipt.read_bytes()),indent=2))
    else:
        p.error("specify --self-test or --receipt <file>")
