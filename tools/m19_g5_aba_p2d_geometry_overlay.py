#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-ABA P2d: transfer all 13 SOURCE-AUTHENTICATED G5 axis variants.

An AP20 candidate must preserve alpha.25's validated G5 wide image axes.
The P2d full source graph starts from historical source and does NOT yet
include those axis edits; this module applies the already-proven geometry
source variants as length-preserving changes at RELOCATED source labels.

Every old and new window is emitted from the SHA-pinned source, compares
all existing bytes, checks the original immediate CMP metadata and expected
change count. It rejects moving a changed window into P2a/P2b or breaking
the early P0c full-bank correction. No installed .Lib output.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path

from m19_g5_bob_geometry_source import (
    ROOT,SPECS,PINS,painter_marks,variant,emit_source,
)
from m19_g5_agbo_registry_full_source import extended_p0j_pair


def overlay_g5_geometry(native:bytes,labels:dict[str,int]):
    candidate=bytearray(native)
    occupied=set()
    changed=0
    windows=0
    components=[]
    _,fixed,lb=extended_p0j_pair()
    begin,end=lb['registry_find_next'],lb['registry_find_broken']
    if native[begin:end]!=fixed[begin:end]:
        raise ValueError('G5 257-bank fixed registry source missing')

    for name,function,entry,root_entry,expected in SPECS:
        path=ROOT/'tools'/(name+'.py')
        raw=path.read_bytes()
        if sha256(raw).hexdigest()!=PINS[name]:
            raise ValueError('G5 source component drift: '+name)
        source=raw.decode('utf-8')
        if name=='m19_p0d_private_blit_emit':
            source=painter_marks(source)
        edited=variant(name,source)
        old,old_l,cmp_old=emit_source(name,source,function)
        new,new_l,cmp_new=emit_source(name,edited,function)
        if len(old)!=len(new) or old_l!=new_l or old==new:
            raise ValueError('G5 variants no longer byte-compatible: '+name)
        if root_entry not in labels or entry not in old_l:
            raise ValueError('G5 P2d combined-source label missing: '+name)
        base=labels[root_entry]-old_l[entry]
        mapped={at:(end,op,value,dst,size) for at,end,op,value,dst,size in cmp_new}
        spans=[]
        cover=None
        if name=='m19_p0d_private_blit_emit':
            cover=(old_l['_g5_pitch_window_start'],old_l['_g5_pitch_window_end'])
            spans.append((*cover,'physical-pitch-parity'))
        ncmp=0
        for at,stop,op,value,dst,size in cmp_old:
            if cover and cover[0]<=at<cover[1]:
                continue
            if old[at:stop]==new[at:stop]:
                continue
            wanted=32767 if value==4096 else 4096
            if (mapped.get(at)!=(stop,'cmp',wanted,dst,size)
                or op!='cmp' or value not in (4096,512) or size!='l'):
                raise ValueError('G5 68020 CMP variant drift '+name)
            spans.append((at,stop,'axis-cmp'))
            ncmp+=1
        if ncmp!=expected:
            raise ValueError(f'G5 axis count drift {name}: {ncmp}/{expected}')
        allowed={j for a,b,_ in spans for j in range(a,b)}
        if any(a!=b and i not in allowed for i,(a,b) in enumerate(zip(old,new))):
            raise ValueError('G5 source edit outside approved windows: '+name)
        nbyte=0
        for lo,hi,purpose in spans:
            a,b=base+lo,base+hi
            if a<0 or b>len(native):
                raise ValueError('G5 moved outside full native source: '+name)
            indices=set(range(a,b))
            if indices & occupied:
                raise ValueError('G5 overlapping native source variants: '+name)
            occupied.update(indices)
            if candidate[a:b]!=old[lo:hi]:
                raise ValueError(f'G5 source window differs in P2d integrated source: {name} @{a}')
            candidate[a:b]=new[lo:hi]
            nbyte+=sum(x!=y for x,y in zip(old[lo:hi],new[lo:hi]))
            windows+=1
        components.append({'source':name,'source_sha256':PINS[name],
                           'windows':len(spans),'changed_bytes':nbyte})
        changed+=nbyte
    if len(components)!=13 or windows!=37 or changed!=117:
        raise ValueError(f'G5 geometry count drift: components={len(components)} '
                         f'windows={windows} changed={changed}')
    result=bytes(candidate)
    if len(result)!=len(native) or any(
        x!=y and i not in occupied for i,(x,y) in enumerate(zip(native,result))
    ):
        raise ValueError('G5 geometry overwrote code outside 37 vetted source windows')
    return result,{'components':len(components),'windows':windows,
                   'changed_bytes':changed,'source_sha256':sha256(native).hexdigest(),
                   'wide_geometry_sha256':sha256(result).hexdigest(),
                   'items':components}


if __name__=='__main__':
    from m19_g5_aba_p2d_full_layout_probe import source_native_probe
    native,labels,service,oldlen=source_native_probe()
    expanded,report=overlay_g5_geometry(native,labels)
    print('G5_P2D_GEOMETRY_SOURCE_OVERLAY_PASS',
          {k:v for k,v in report.items() if k!='items'},
          'len',len(expanded),flush=True)
