#!/usr/bin/env python3
"""Independent S3a.1 channel allocation oracle; no OS/DMA side effects."""
from dataclasses import dataclass
from itertools import product

CHANNELS=tuple(range(2,8))
WIDTHS=(16,32,64)
ROOT_BYTES=1420
RECORD_BYTES=228
RECORD_BASE=52

@dataclass(frozen=True)
class Record:
    ident: int
    channel: int
    kind: int
    width: int=16
    state: int=31

def members(channel,kind):
    return {channel} if kind==2 else {channel,channel+1}

def palette_base(channel,kind):
    if channel not in CHANNELS or kind not in (2,4):
        return -1
    if kind==4:
        return 17 if channel%2==0 else -1
    return (21,25,29)[(channel-2)//2]

def plan(records,count,kind,layer,reserved,pairs,width,ident):
    if (len(records)!=6 or not 0<=count<=6 or kind not in (2,4)
        or layer not in (0,1,2,3) or not 0<=reserved<=255
        or not 0<=pairs<=7 or width not in WIDTHS or not 1<=ident<=64):
        return -2
    seen=set()
    used=set()
    widths=set()
    for channel,r in zip(CHANNELS,records):
        if r is None:
            continue
        if (r.channel!=channel or not 1<=r.ident<=64 or r.ident in seen
            or r.width not in WIDTHS or r.state!=31
            or palette_base(channel,r.kind)<0):
            return -2
        own=members(channel,r.kind)
        if used.intersection(own):
            return -2
        used.update(own)
        seen.add(r.ident)
        widths.add(r.width)
    os_used={ch for ch in range(8) if reserved//(2**ch)%2}
    if len(seen)!=count or len(widths)>1 or not used.issubset(os_used):
        return -2
    if ident in seen or (widths and width not in widths):
        return -1
    free=set(CHANNELS)-os_used-used
    for ch in sorted(free):
        pair=ch//2
        if layer not in (0,pair) or not pairs//(2**(pair-1))%2:
            continue
        if kind==4 and (ch%2 or ch+1 not in free):
            continue
        return ch
    return -1

def layouts(width=16):
    # Per pair: empty, even simple, odd simple, two simples, attached.
    for pattern in product(range(5),repeat=3):
        records=[]
        for ch,mode in zip((2,4,6),pattern):
            even=Record(ch,ch,4 if mode==4 else 2,width) if mode in (1,3,4) else None
            odd=Record(ch+1,ch+1,2,width) if mode in (2,3) else None
            records.extend((even,odd))
        yield tuple(records)

def owned(records):
    return sum(1<<ch for r in records if r is not None
               for ch in members(r.channel,r.kind))

def count(records):
    return sum(r is not None for r in records)
