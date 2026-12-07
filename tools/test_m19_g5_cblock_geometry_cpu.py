#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P3 CBlock public native CPU tests; AMOS/Exec/graphics modeled."""
from __future__ import annotations
import argparse
from hashlib import sha256
from pathlib import Path
from m19_g5_cblock_geometry_source import build, pairs
import test_m18_r68_cblock_gate_a as legacy
from m18_cblock_copy_model import Surface, copy_pixel_oracle

def check(vasm, reference):
    candidate, report = build(vasm, reference, return_image=True)
    assert sha256(candidate).hexdigest() == report['sha256']
    parts = pairs()
    assert len(parts) == 3
    historical, _ = legacy.build()
    legacy.WIDTH, legacy.HEIGHT, legacy.DEPTH, legacy.RBYTES = 4144, 17, 4, 518
    checks = 0
    for layout in ('interpreted', 'compiled'):
        for method in (0, 1, 2):
            m = legacy.CBlockMachine(historical, layout)
            for i, (_name, _old, native, _labels) in enumerate(parts):
                m.parts[67+i] = native
            before, pointers = legacy.norm_surface(m.uc, legacy.BITMAP)
            assert before.stride == 526 and before.depth == 4
            assert m.invoke('capture', x=16, y=4, w=4112, h=1,
                            method=method) == 1
            checks += 1
            assert m.reserved == 1 and m.freed == 0
            blob = bytes(m.uc.mem_read(legacy.NEW, m.new_total))
            assert blob == legacy.valid_payload(4112, 1, 4, 16, 4, before, before)
            captured = blob[40:]
            bpr = ((4112+15)//16)*2
            planar = Surface(bpr*8, 1, 4, bpr,
                [bytearray(captured[i*bpr:(i+1)*bpr]) for i in range(4)])
            desired = before.clone()
            copy_pixel_oracle(planar, desired, 0, 0, 16, 7, 4112, 1)
            assert m.invoke('draw', x=16, y=7, method=method) == 1
            checks += 1
            assert [bytes(m.uc.mem_read(p,m.plane_size)) for p in pointers] == list(desired.signature())
            copy_pixel_oracle(planar, desired, 0, 0, 16, 4, 4112, 1)
            assert m.invoke('restore', method=method) == 1
            checks += 1
            assert [bytes(m.uc.mem_read(p,m.plane_size)) for p in pointers] == list(desired.signature())
            assert m.reserved == 1 and m.freed == 0
            assert bytes(m.uc.mem_read(legacy.NEW+m.new_total,len(legacy.GUARD))) == legacy.GUARD
            bad = legacy.CBlockMachine(historical, layout)
            for i, (_name, _old, native, _labels) in enumerate(parts):
                bad.parts[67+i] = native
            assert bad.invoke('capture', x=16, y=4, w=4111, h=1,
                              method=method, expected=0) == 0
            checks += 1
            assert bad.reserved == 0
    assert checks == 24
    print('G5_P3_CBLOCK_PUBLIC_CPU_PASS', checks, report['sha256'],
          'MC68020 source bytes / OS modeled / B,C,D not executed', flush=True)

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm', required=True, type=Path)
    p.add_argument('--reference-alpha14', required=True, type=Path)
    args = p.parse_args()
    check(args.vasm, args.reference_alpha14)
