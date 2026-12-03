#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I1a private channel planning only. No OS, Copper or AMOS calls."""
import argparse
from dataclasses import replace
from hashlib import sha256
from itertools import product
from pathlib import Path
from struct import pack_into
import test_m19_s3a2_channel_plan_gate_a as harness
from m19_s3a2_channels import Record, plan as classic_plan, layouts as classic_layouts

CHANNELS=(2,3,4,5,6,7,1,0)
WIDTHS=(16,32,64)
VIEW_BYTES=1876
EMPTY=(None,)*8

def members(ch,kind):
    return {ch} if kind==2 else {ch,ch+1}

def oracle(records,n,kind,layer,osmask,pal,width,ident,proof,mode):
    if (len(records)!=8 or not 0<=n<=8 or kind not in (2,4)
        or layer not in range(4) or osmask not in range(256)
        or pal not in range(16) or width not in WIDTHS
        or not 1<=ident<=64 or proof not in range(16) or mode not in (0,1,2)):
        return -2
    logical,ids,widths=set(),set(),set()
    reserved={ch for ch in range(8) if osmask & (1<<ch)}
    for ch,r in zip(CHANNELS,records):
        if r is None:
            continue
        if (r.channel!=ch or not 1<=r.ident<=64 or r.ident in ids
            or r.width not in WIDTHS or r.state!=31
            or r.kind not in (2,4) or (r.kind==4 and ch%2)):
            return -2
        consumed=members(ch,r.kind)
        if logical & consumed:
            return -2
        logical |= consumed
        ids.add(r.ident)
        widths.add(r.width)
    if len(ids)!=n or len(widths)>1:
        return -2
    low=logical & {0,1}
    if mode==0:
        if 0 in logical or not logical<=reserved or (1 in logical and
            (proof!=15 or 0 not in reserved)):
            return -2
    elif (proof!=15 or 0 not in reserved or not (logical-{0,1})<=reserved
          or (mode==1 and low) or (mode==2 and (not low or 1 not in reserved))):
        return -2
    if ident in ids or (widths and width not in widths):
        return -1
    for ch in CHANNELS[:6]:
        if layer and ch//2!=layer:
            continue
        if not pal & (1<<(ch//2-1)) or (kind==4 and ch%2):
            continue
        if not members(ch,kind)&reserved:
            return ch
    if layer or not pal&8:
        return -1
    if mode==0:
        return 1 if kind==2 and proof==15 and 0 in reserved and 1 not in reserved else -1
    if mode==1 and 1 in reserved:
        return -1
    for ch in (1,0):
        if (kind==2 or ch==0) and not members(ch,kind)&logical:
            return ch
    return -1

def snapshot(records,n=None):
    raw=bytearray(VIEW_BYTES)
    pack_into('>I',raw,0,(sum(r is not None for r in records) if n is None else n)&0xffffffff)
    for i,r in enumerate(records):
        if r is None:
            continue
        at=52+i*228
        pack_into('>I',raw,at,0xdead0020) # never dereference unrelated pointers
        for offset,value in ((12,r.width),(16,r.kind),(20,r.channel),
                             (24,r.state),(96,r.ident)):
            pack_into('>I',raw,at+offset,value&0xffffffff)
    return bytes(raw)

def compare_classic():
    n=0
    for osmask,pal,kind,layer,proof in product(range(256),range(16),(2,4),range(4),(0,15)):
        args=(kind,layer,osmask,pal,16,64,proof)
        assert oracle(EMPTY,0,*args,0)==classic_plan(EMPTY[:7],0,*args)
        n+=1
    for records in classic_layouts():
        records=tuple(records)
        used=sum(1<<ch for r in records if r for ch in members(r.channel,r.kind))
        for kind,layer,pal,proof in product((2,4),range(4),(0,7,8,15),(0,15)):
            args=(kind,layer,used|1,pal,16,64,proof)
            count=sum(r is not None for r in records)
            assert oracle(records+(None,),count,*args,0)==classic_plan(records,count,*args)
            n+=1
    print('I1A_HOST_CLASSIC_ORACLE_PASS',n,flush=True)

def qualify(code,base):
    # Reuse the qualified emulator/ABI/canary harness unchanged on disk.
    # Its Python global selects ONLY the caller-owned planning-view length.
    harness.ROOT_BYTES=VIEW_BYTES
    m=harness.Machine(code,base)
    n=0
    def choose(records,kind=2,layer=0,osmask=1,pal=15,width=16,ident=64,proof=15,mode=1):
        nonlocal n
        args=(kind,layer,osmask,pal,width,ident,proof,mode)
        expected=oracle(records,sum(r is not None for r in records),*args)
        actual=m.invoke(0,args,snapshot(records))
        assert actual==expected,(hex(base),records,args,actual,expected)
        n+=1
        return actual

    for mode,osmask,pal,kind,layer in product((0,1,2,3),(0,1,2,3,0xfc,0xfd,0xfe,0xff),(0,7,8,15),(2,4),range(4)):
        choose(EMPTY,kind,layer,osmask,pal,mode=mode)
    for proof,mode in product(range(16),(0,1,2)):
        choose(EMPTY,osmask=0xfd,proof=proof,mode=mode)
    for width in WIDTHS:
        records=list(EMPTY); osmask=1; mode=1
        for i,ch in enumerate(CHANNELS):
            assert choose(tuple(records),osmask=osmask,width=width,ident=i+1,mode=mode)==ch
            records[i]=Record(i+1,ch,2,width)
            if ch>=2: osmask |= 1<<ch
            else: osmask |= 2; mode=2
        assert choose(tuple(records),osmask=osmask,width=width,mode=mode)==-1
        assert choose(tuple(records),osmask=osmask,width=width,mode=mode,proof=14)==-2
        assert choose(tuple(records),osmask=osmask&~2,width=width,mode=mode)==-2
        records[6]=None # retain shared neutral 1 while logical 0 lives
        assert choose(tuple(records),osmask=osmask,width=width,mode=mode)==1
        records[6]=Record(9,1,2,width)
        records[7]=None
        assert choose(tuple(records),osmask=osmask,width=width,mode=mode)==0
        assert choose(tuple(records),kind=4,osmask=osmask,width=width,mode=mode)==-1
        records[6]=None;mode=1;osmask &= ~2
        assert choose(tuple(records),kind=4,osmask=osmask,width=width,mode=mode)==0
        records[7]=Record(10,0,4,width);mode=2;osmask |= 2
        assert choose(tuple(records),osmask=osmask,width=width,mode=mode)==-1
        assert choose(tuple(records),osmask=osmask,width=width,mode=1)==-2
        assert choose(tuple(records),osmask=osmask,width=width,mode=0)==-2
        assert choose(tuple(records),osmask=osmask,width=width,mode=mode,ident=10)==-1
        for kind,layer,pal,proof in product((2,4),range(4),(0,7,8,15),(0,15)):
            choose(tuple(records),kind,layer,osmask,pal,width,proof=proof,mode=2)
        records=list(EMPTY);osmask=1;mode=1
        for i,ch in enumerate((2,4,6,0)):
            assert choose(tuple(records),4,osmask=osmask,width=width,ident=i+1,mode=mode)==ch
            records[CHANNELS.index(ch)]=Record(i+1,ch,4,width)
            osmask |= (3<<ch) if ch else 2
            if ch==0:mode=2
        assert choose(tuple(records),4,osmask=osmask,width=width,mode=mode)==-1
    # Representative upper layouts, all low combinations and mode/proof drifts.
    for i,layout in enumerate(classic_layouts()):
        if i%7:continue
        hi=tuple(layout[:6])
        own=sum(1<<ch for r in hi if r for ch in members(r.channel,r.kind))
        for low in ((None,None),(Record(61,1,2),None),(None,Record(62,0,2)),
                    (Record(61,1,2),Record(62,0,2)),(None,Record(62,0,4))):
            records=hi+low
            for mode,proof,kind in product((0,1,2),(14,15),(2,4)):
                choose(records,kind,osmask=own|1|(2 if any(low) else 0),proof=proof,mode=mode)
    valid=(2,0,1,15,16,64,15,1)
    bad=0
    for field,values in enumerate(((-1,0,3),(4,-1),(256,-1),(16,-1),(0,17,128,-1),(0,65,-1),(16,-1),(3,4,-1))):
        for v in values:
            args=list(valid);args[field]=v
            assert m.invoke(0,args,snapshot(EMPTY))==-2
            bad+=1
    for ptr in (0,harness.ROOT+1,0xfffffff0):
        assert m.invoke(0,valid,snapshot(EMPTY),ptr)==-2
        bad+=1
    for c in (-1,1,9):
        assert m.invoke(0,valid,snapshot(EMPTY,c))==-2
        bad+=1
    raw=bytearray(snapshot(EMPTY));raw[-1]=1
    assert m.invoke(0,valid,bytes(raw))==-2
    bad+=1
    for records in (
        EMPTY[:-1]+(Record(1,1,2),),
        EMPTY[:-1]+(Record(65,0,2),),
        EMPTY[:-1]+(Record(1,0,2,state=15),),
        EMPTY[:-2]+(Record(1,1,2),Record(2,0,4)),
        EMPTY[:-2]+(Record(1,1,2),Record(1,0,2)),
        EMPTY[:-2]+(Record(1,1,2,32),Record(2,0,2,16)),
        (Record(2,2,4),Record(3,3,2))+EMPTY[2:],
    ):
        assert m.invoke(0,(2,0,255,15,16,64,15,2),snapshot(records))==-2
        bad+=1
    p=0
    for ch,kind in product((-1,*range(9),255),(0,2,3,4,-1)):
        expected=(17+2*(ch&~1) if kind==2 else 17 if kind==4 and not ch%2 else -1) if 0<=ch<=7 else -1
        assert m.invoke(4,(ch,kind),snapshot(EMPTY),0)==expected
        p+=1
    print('I1A_MC68020_PASS',hex(base),'PLANS',n,'REFUSALS',bad,'PALETTE',p,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True)
    a=p.parse_args()
    compare_classic()
    code=a.binary.read_bytes()
    for base in (0x10000,0x18000):qualify(code,base)
    print('I1A_PRIVATE_PLAN_PASS',len(code),sha256(code).hexdigest(),flush=True)
