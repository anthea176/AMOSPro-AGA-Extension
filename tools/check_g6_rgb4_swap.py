#!/usr/bin/env python3
"""Read the G6_SWAP.asc log. No emulator or state changes."""
import argparse
import re
from pathlib import Path

PHASES = 'BASE CLEAR ON SWAP1 SWAP2 IDLE SWAP3 OFF'.split()
END = 0xfffffffe


def read_log(text):
    lines=iter(' '.join(s.split()) for s in text.splitlines() if s.strip())
    def row(pattern):
        line=next(lines,'')
        match=re.fullmatch(pattern,line)
        if not match:
            raise ValueError(f'expected {pattern}, found {line!r}')
        return tuple(map(int,match.groups()))

    row('SOURCE_TAG G6_SWAP_V1')
    row(r'PRG_STATE (-?\d+)')
    row(r'GRAPHICS (\d+) SIZE (\d+)')
    samples={}
    for phase in PHASES:
        if phase=='OFF':
            row('OFF_RC 1')
        row('PHASE '+phase)
        view,vp,user=row(r'VIEW (\d+) VP (\d+) USER (\d+)')
        cpr,lof,count=row(r'CPR (\d+) LOF (\d+) COUNT (\d+)')
        used,diff=row(r'USED (\d+) DIFF (\d+)')
        if not (1<=used<=count<=8192 and 0<=diff<=used):
            raise ValueError(phase+' invalid lengths')
        words=[]
        for _ in range(used):
            value,=row(r'W (-?\d+)')
            if not -(1<<31)<=value<1<<31:
                raise ValueError(phase+' invalid LONG')
            words.append(value & 0xffffffff)
        if words[-1]!=END or END in words[:-1]:
            raise ValueError(phase+' CEND mismatch')
        samples[phase]=(view,vp,user,cpr,lof,count,diff,words)
    row('CLOSE_RETURNED 1')
    row('RESULT ERR 0 SAMPLES 8')
    if next(lines,None) is not None:
        raise ValueError('unexpected trailing data')
    return samples


def report(samples):
    ref=samples['ON']
    issues=[]
    def warn(phase,msg):
        issues.append(phase+' '+msg)
    for phase,(view,vp,user,cpr,lof,count,diff,words) in samples.items():
        print(f'{phase:6} VP {vp:x} USER {user:x} CPR {cpr:x} LOF {lof:x} '
              f'used {len(words)}/{count} double-read differences {diff}')
        active=phase not in ('BASE','CLEAR','OFF')
        if diff:
            warn(phase,'unstable double read')
        if not ref[2] or user!=(0 if phase in ('BASE','OFF') else ref[2]):
            warn(phase,'unexpected UCopIns')
        if not active:
            if len(words)>=9 and words[-9:]==ref[-1][-9:]:
                warn(phase,'same raster tail as ON')
            continue
        if count!=567 or len(words)!=567:
            warn(phase,'outside current 567/567 CPU fixture')
        if (view,vp,cpr,lof,count)!=(*ref[:2],*ref[3:6]):
            warn(phase,'changed view, descriptor, start or capacity since ON')
        bpl=None
        for word in words[:-9]:
            if word>>16==0x106:
                bpl=word & 65535
            if (word>>16 in (0x88,0x8a) or (word & 0x10001)==0x10001):
                warn(phase,'jump or SKIP, execution path uncertain')
                break
        if bpl is None or bpl & 0xe200:
            warn(phase,'unknown or unexpected BANK/LOCT')
        tail=words[-9:-1]
        if len(tail)!=8:
            warn(phase,'missing bands')
        else:
            origin=(tail[0]>>24)-20
            if origin<0 or origin>55 or any(
                tail[i*2] != ((y+origin)<<24 | 0x1fffe) or
                tail[i*2+1] != 0x01800000 | rgb
                for i,(y,rgb) in enumerate(((20,3840),(80,240),(140,15),(200,0)))):
                warn(phase,'unexpected RGB4 tail')
            print('  origin',origin,'BPLCON3',hex(bpl) if bpl is not None else '?')
        changes=[i for i,(a,b) in enumerate(zip(ref[-1],words)) if a!=b]
        def plane(i):
            a,b=ref[-1][i],words[i]
            return a>>16==b>>16 and a>>16 in range(0xe0,0x100,2)
        other=[i for i in changes if not plane(i)]
        print('  bitplane pointer words changed vs ON',len(changes)-len(other))
        if other or len(words)!=len(ref[-1]):
            warn(phase,'non-plane changes since ON '+str(other[:20]))
        if phase=='IDLE' and samples[phase]!=samples['SWAP2']:
            warn(phase,'changed without Swap')
    def planes(phase):
        return [(word>>16,word&65535) for word in samples[phase][-1]
                if word>>16 in range(0xe0,0x100,2)]
    for phase in ('ON','SWAP1','SWAP2','IDLE','SWAP3'):
        if [r for r,_ in planes(phase)]!=list(range(0xe0,0x100,2)):
            warn(phase,'unexpected bitplane register sequence')
    if planes('SWAP1')==planes('ON'):
        warn('SWAP1','no buffer pointer change observed')
    if planes('SWAP2')!=planes('ON') or planes('SWAP3')!=planes('SWAP1'):
        warn('SWAP3','expected A/B/A/B pointer alternation not seen')
    for problem in issues:
        print('REVIEW',problem)
    return issues


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log',type=Path)
    try:
        problems=report(read_log(parser.parse_args().log.read_text(encoding='latin-1')))
    except ValueError as exc:
        parser.error(str(exc))
    raise SystemExit(int(bool(problems)))
