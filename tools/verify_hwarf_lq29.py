#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Replay HWARF integer projection against the standalone emulated Quad."""
from pathlib import Path
import argparse
from test_current_amos_blocks import scan
from test_primitive_quad_cpu import ROOT, Test, assemble

BENCH = ROOT / 'tests/proto/hwarf_cracktro/HWARF_LQ29.asc'


def rows(src, label):
    data = src.split('\n_'+label+':\n')[1].split('\n_')[0]
    return [[int(v) for v in line[5:].split(',')]
            for line in data.splitlines() if line.startswith('Data ')]


def project(n, sine, vertices):
    a, b = 2*n % 360, 3*n % 360
    sx, cx = sine[a], sine[(a+90) % 360]
    sy, cy = sine[b], sine[(b+90) % 360]
    points = []
    # AMOS integer division truncates toward zero.
    for x, y, z in vertices:
        y, z = int((y*cx-z*sx)/256), int((y*sx+z*cx)/256)
        x, z = int((x*cy+z*sy)/256), int((z*cy-x*sy)/256)
        points.append((160+int(x*180/(180+z)), 136+int(y*180/(180+z))))
    return points


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--vasm', type=Path, required=True)
    args = parser.parse_args()
    src = BENCH.read_text('ascii')
    assert not scan(BENCH)
    profile = BENCH.with_name('HWARF_PROFILE.asc').read_text('ascii')
    assert src.split('_PROJECT:\n')[1].split('Return')[0] == profile.split('_PROJECT:\n')[1].split('Return')[0]
    assert src.split('_VERTICES:\n')[1] == profile.split('_VERTICES:\n')[1]
    sine = sum(rows(src, 'SINTAB'), [])
    vertices = list(zip(*[iter(sum(rows(src, 'VERTICES'), []))]*3))
    faces = rows(src, 'FACES')
    assert (len(sine), len(vertices), len(faces)) == (360, 8, 6)
    machine = Test(assemble(args.vasm), 0x40000)
    counts = []
    for n in range(360):
        p = project(n, sine, vertices)
        assert all(96 <= x < 224 and 76 <= y < 208 for x, y in p)
        counts.append(0)
        for *idx, pen in faces:
            face = [p[i] for i in idx]
            (x,y), (u,v), (w,h) = face[:3]
            if (u-x)*(h-y) > (v-y)*(w-x):
                assert machine.run(face, w=320, h=256, depth=4, pen=pen), (n, face)
                counts[-1] += 1
    assert min(counts) >= 1 and sum(counts) == 828
    assert [sum((counts*3)[:n]) for n in (1000, 500)] == [2293, 1154]
    print('PASS 360 poses, 828 visible faces, modeled Quad only')


if __name__ == '__main__':
    main()
