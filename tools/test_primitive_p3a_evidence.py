#!/usr/bin/env python3
"""Check exact A30 evidence and that A31 comparisons only change identity."""
from hashlib import sha256
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'docs/evidence'
PROTO = ROOT / 'tests/proto/hwarf_cracktro'
HASHES = {
    'LQ_A30_RUNTIME.TXT': '341b376b89f9e42306a637bc90e1a1bf0feb300ed61b6cb72d2715bfe9230569',
    'LQ_A30_COMPILED.TXT': 'c2d1754800324bfa5d5b0e36bbd5f37b13026a2071bddddccbd26c3fd4e632ff',
    'HWARF_P1_A30_R.TXT': 'e53947e1cce7fb3c8c463aea9df245386b2d375de79149baf78b3cd482d350b7',
}

def main():
    for name, digest in HASHES.items():
        raw = (EVIDENCE / name).read_bytes()
        assert sha256(raw).hexdigest() == digest and b'\r\n' in raw
    r = (EVIDENCE / 'LQ_A30_RUNTIME.TXT').read_text().splitlines()
    c = (EVIDENCE / 'LQ_A30_COMPILED.TXT').read_text().splitlines()
    assert r[1] == 'PRG_STATE  1 RUN_MODE RUNTIME'
    assert c[1] == 'PRG_STATE -1 RUN_MODE COMPILED'
    assert len(r) == len(c) == 66 and r[:1] == c[:1] and r[2:] == c[2:]
    assert r[-4:] == ['CLOSE_RETURNED  2','WORDS  576 SWAPS  4','RESULT  1 ERR  0','VERDICT PASS']
    log = (EVIDENCE / 'HWARF_P1_A30_R.TXT').read_text()
    modes = re.findall(r'MODE\s+(\d+) SWAPS\s+(\d+) TICKS\s+(\d+) FPS_X100\s+\d+ QUADS\s+(\d+)',log)
    assert [(int(i),int(n),int(t),int(q)) for i,n,t,q in modes] == [
        (i,360,t,0 if i==0 else 828) for i,t in enumerate((363,721,616,782,721,606))]
    assert 'CLOSE_RETURNED  1 PHASES  6\nRESULT  1 ERR  0' in log
    def a31(raw):
        return raw.replace(b'A30_',b'A31_').replace(b'ALPHA30',b'ALPHA31').replace(b'alpha.30',b'alpha.31')
    assert a31((PROTO/'HWARF_P1.asc').read_bytes()) == (PROTO/'HWARF_P1_A31.asc').read_bytes()
    old = a31(subprocess.check_output(['git','show','466dac919af87159b2a21e71982227d3fdff2506:tests/current/LQ_ALPHA30.asc'],cwd=ROOT))
    assert old.replace(
        b'6f303b9c4d5d69f62b272a969d40b5a4cc9de8ae2574703b52d16f4d0829cac6',
        b'038162c55412a418cb6d27a9cd2ca47e7eb392b8546de91ed0b46407fc335ba4'
    ) == (PROTO/'LQ_ALPHA31.asc').read_bytes()
    assert subprocess.check_output(['git','show','4c2714afbf8a30009c0f55d0aa37a1e91cd16230:tests/current/LQ_ALPHA31.asc'],cwd=ROOT) == (PROTO/'LQ_ALPHA31.asc').read_bytes()
    print('P3A evidence PASS: A30 originals, B/C matching, 6 P1 phases, A31 identity-only bench variants')

if __name__ == '__main__':
    main()
