#!/usr/bin/env python3
"""A31 original B/C & P1 evidence and identity-only A32 comparison."""
from hashlib import sha256
from pathlib import Path
import re
from build_primitives_in_memory import ALPHA31_SHA, ALPHA32_SHA, ASC32_SHA

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'docs/evidence'
PROTO = ROOT / 'tests/proto/hwarf_cracktro'
HASHES = {
    'LQ_A31_RUNTIME.TXT': '4c649c8f8febf11d905ed48a5c8a24547d6fc3aeb2fe9247dacdcc5cd9ee7f4f',
    'LQ_A31_COMPILED.TXT': 'bd10d41f71f3ab4973552b26ebd1f642898083d9abec51a6ce433c962af9873c',
    'HWARF_P1_A31_R.TXT': 'a8f385cf853c5bbf1800458e04686e9ebbd3d9926c2ae6daf688a9d24fbc042b',
}

def main():
    for name, digest in HASHES.items():
        raw = (EVIDENCE / name).read_bytes()
        assert sha256(raw).hexdigest() == digest and b'\r\n' in raw
    r = (EVIDENCE / 'LQ_A31_RUNTIME.TXT').read_text().splitlines()
    c = (EVIDENCE / 'LQ_A31_COMPILED.TXT').read_text().splitlines()
    assert r[1] == 'PRG_STATE  1 RUN_MODE RUNTIME'
    assert c[1] == 'PRG_STATE -1 RUN_MODE COMPILED'
    assert len(r) == len(c) == 66 and r[:1] == c[:1] and r[2:] == c[2:]
    assert r[-4:] == ['CLOSE_RETURNED  2','WORDS  576 SWAPS  4','RESULT  1 ERR  0','VERDICT PASS']
    log = (EVIDENCE / 'HWARF_P1_A31_R.TXT').read_text()
    modes = re.findall(r'MODE\s+(\d+) SWAPS\s+(\d+) TICKS\s+(\d+) FPS_X100\s+\d+ QUADS\s+(\d+)',log)
    assert [(int(i),int(n),int(t),int(q)) for i,n,t,q in modes] == [
        (i,360,t,0 if i==0 else 828) for i,t in enumerate((363,728,660,742,728,646))]
    assert 'CLOSE_RETURNED  1 PHASES  6\nRESULT  1 ERR  0' in log
    def a32(raw):
        return raw.replace(b'A31_',b'A32_').replace(b'ALPHA31',b'ALPHA32').replace(b'alpha.31',b'alpha.32').replace(ALPHA31_SHA.encode(), ALPHA32_SHA.encode())
    for old,new in (('HWARF_P1_A31.asc','HWARF_P1_A32.asc'),('LQ_ALPHA31.asc','LQ_ALPHA32.asc')):
        assert a32((PROTO/old).read_bytes()) == (PROTO/new).read_bytes()
    current = (ROOT/'tests/current/LQ_ALPHA32.asc').read_bytes()
    assert current == (PROTO/'LQ_ALPHA32.asc').read_bytes()
    assert sha256(current).hexdigest() == ASC32_SHA
    assert sha256((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes()).hexdigest() == ALPHA32_SHA
    print('P3B evidence PASS: A31 originals, B/C matching, 6 P1 phases, A32 identity-only bench variants')

if __name__ == '__main__':
    main()
