#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exercise actual linked AP20 entries against the independent planar oracle."""
from build_primitives_in_memory import alpha30_reference
from mixed_depth_in_memory import build, ROOT
from m19_g5_agapic_test_support import PublicMachine, encode_image, decode_image, paint, BITMAP1
from test_m19_g5_agapic_public_cpu import Checks, draw, depth_matrix, refusals, bank_snapshot
from test_m19_g5_agapic_batch_cpu import descriptor


def main():
    parent = alpha30_reference()
    image, receipt = build(parent)
    assert build(parent) == (image, receipt)
    checks = Checks()
    for layout in ('runtime', 'direct'):
        for dst in range(1, 9):
            for src in range(1, 9):
                for version in (1, 2):
                    m = PublicMachine(image, layout, depth=dst, front=(dst+src)&1)
                    try:
                        w, h = 33, 11
                        pixels = bytes((x*7+y*3) % (1<<src)
                                       for y in range(h) for x in range(w))
                        mask = bytes((x+y)%3 != 0 for y in range(h) for x in range(w))
                        m.bank(10, encode_image(w,h,src,pixels,mask,version=version))
                        for mode in (0,1):
                            draw(m, checks, 10, x=-3+mode*5, y=-2+mode*3, mode=mode, raw=True, success=src<=dst)
                            draw(m, checks, 10, x=21+mode*3, y=8+mode*5, mode=mode, success=src<=dst)
                            draw(m, checks, 10, x=47+mode*2, y=40-mode*4, mode=mode,
                                 region=(2,1,25,9), success=src<=dst)
                        records = [(7, 4, 10, 0, 1, 0), (25, 16, 10, 0, 1, 1)]
                        m.bank(20, descriptor(records))
                        before, banks = m.page(), bank_snapshot(m)
                        expected = before
                        if src <= dst:
                            parsed = decode_image(m.bank_bytes(10))
                            for x,y,_,_,_,mode in records:
                                expected = paint(expected, parsed, x=x, y=y, mode=mode,
                                                 width=m.width, height=m.height, stride=m.stride)
                        assert m.call('aga bob batch', len(records), (20,)) == int(src<=dst)
                        assert m.page() == expected and bank_snapshot(m) == banks
                    finally:
                        checks.close(m)
        print('MIXED_DEPTH_MATRIX_PASS', layout, checks.counts, flush=True)
    # A missing extra destination plane must fail before any write.
    for layout in ('runtime', 'direct'):
        m = PublicMachine(image, layout, depth=8)
        try:
            m.bank(10, encode_image(17,9,4,bytes(i&15 for i in range(153)),None))
            draw(m, checks, 10, mode=0)
            m.mem.w32(BITMAP1 + 8 + 7*4, 0)
            for raw in (False, True):
                draw(m, checks, 10, mode=0, raw=raw, success=False)
            draw(m, checks, 10, mode=0, region=(1,1,7,5), success=False)
        finally:
            checks.close(m)
    depth_matrix(image, checks)
    refusals(image, checks)
    print('MIXED_DEPTH_AGAPIC_CPU_PASS', checks.counts, receipt, flush=True)


if __name__ == '__main__':
    main()
