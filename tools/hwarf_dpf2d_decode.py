#!/usr/bin/env python3
"""Read private DPF2D AMOS logs; raster estimates modulo one PAL field."""
import argparse
from collections import defaultdict
from pathlib import Path
from statistics import median, mean

def decode(packet):
    if not 0x40000000<=packet<0x60000000:
        raise ValueError(f'not a profile packet: {packet}')
    return tuple(((packet>>shift)&127)*4 for shift in (21,14,7,0)), bool(packet&0x10000000)

def estimate(samples, field=313):
    if any(v>=field for v in samples):
        raise ValueError(f'out of PAL range: {samples}')
    return tuple((b-a)%field for a,b in zip(samples,samples[1:]))

def parse(path):
    groups=defaultdict(list)
    for line in path.read_text(encoding='ascii').splitlines():
        p=line.split()
        if p and p[0]=='P':
            _,phase,index,packet=p
            phase,index=int(phase),int(index)
            assert phase in (1,2,3) and index==len(groups[phase])+1, line
            s,tof=decode(int(packet))
            groups[phase].append((s,tof))
    assert [len(groups[i]) for i in (1,2,3)]==[300,200,200]
    return groups

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('log',type=Path)
    a=p.parse_args()
    for ph,rows in parse(a.log).items():
        spans=[estimate(s) for s,t in rows]
        print('PHASE',ph,'SAMPLES',len(rows),'TOF',sum(t for s,t in rows))
        for i,label in enumerate(('BOVP','COPY','TAIL')):
            values=[v[i] for v in spans]
            print(label,'mean_lines',round(mean(values),2),'median_lines',median(values),
                  'min',min(values),'max',max(values))
    print('Modulo-field estimates, 4-line quantization; not exact elapsed cycles.')
if __name__=='__main__':
    assert decode(0x40000000 | (1<<28) | (2<<21) | (70<<14) | (75<<7))==((8,280,300,0),True)
    assert estimate((8,280,300,0))==(272,20,13)
    main()
