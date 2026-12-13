# AGA_NATIVE_MIN_CPU: MC68020
"""Strict alpha.24 WinUAE field replay. Never infer unrecorded padding."""
from hashlib import sha256
from struct import pack
import re
from bench24 import decode
from rgb24 import context, moves, verify_merge

SHA='ea79da8e1e33b3d0ea82dff9af365055c1f68da670d567aaea5d863f0b3e8822'
OBSERVED=0xffd9fffe
MODEL=0xffdffffe


def read_trace(path):
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==SHA
    code,cursor,words=decode(raw)
    assert (code,cursor,len(words))==(38,2332,596)
    text=raw.decode('ascii').replace('\r\n','\n')
    assert 'D24 LOF CAP  571 CEND  558' in text and 'CAP_BYTES  2432' in text
    assert 'EXIT MODE  1 STAGE  305 RC  0 ERR  51' in text and 'VERDICT FAIL' in text
    rows=[(int(i),int(v)&0xffffffff) for i,v in re.findall(r'D24 LOF +(\d+) +(-?\d+)',text)]
    assert [i for i,v in rows]==list(range(559))
    pre=[v for i,v in rows]
    assert pre[-1]==0xfffffffe and pre[530]==0x008e2c81
    bands=[(int(y),0,int(c)) for y,c in re.findall(
        r'STAGE +\d+ WAIT +(\d+)\nRC +1\nSTAGE +\d+ RGB24 PEN 0 VALUE +(\d+)\nRC +1',text)]
    assert [y for y,p,c in bands]==[20,80,140,200,230,255]
    merged=pack('>596I',*words)
    expected=pre[:-1]
    ctx=context(pre,558)
    last=0
    for y,pen,value in bands:
        line=y+44
        if last<256<=line:
            expected.append(MODEL)
        last=line
        wait=(line%256)<<24 | 0x1fffe
        verify_merge(merged,len(expected),wait,ctx,pen,value)
        expected.append(wait)
        expected.extend(r<<16|v for r,v in moves(ctx,pen,value))
    expected.append(0xfffffffe)
    assert len(expected)==len(words)
    assert [(i,x,y) for i,(x,y) in enumerate(zip(expected,words)) if x!=y]==[(582,MODEL,OBSERVED)]
    print('G6_ALPHA25_TRACE 596 LONGs, only difference at 582, six exact RGB24 groups',flush=True)
    return pack('>559I',*pre),merged,bands


if __name__=='__main__':
    from pathlib import Path
    read_trace(Path('docs/evidence/M19_G6_ALPHA24_RUNTIME_2026-12-13.TXT'))
