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
    p1 = BENCH.with_name('HWARF_P1.asc')
    assert not scan(p1)
    diag = p1.read_text('ascii')
    assert diag.split('_PROJECT:\n')[1].split('_CLEANUP:')[0] == src.split('_PROJECT:\n')[1].split('_CLEANUP:')[0]
    assert diag.split('_VERTICES:\n')[1] == src.split('_VERTICES:\n')[1]
    loop = diag.split('For _FRAME=0 To 359')[1].split('Next _FRAME')[0]
    assert 'Print' not in loop and 'Aga Mouse' not in diag
    assert loop.index('Gosub _FILL') < loop.index('Gosub _DRAW_CUBE') < loop.index('Gosub _PRESENT')
    assert loop.count('Gosub _PROJECT') == 2
    assert 'For _MODE=0 To 5' in diag and '_PHASES=6' in diag
    for side in ('F', 'S'):
        assert f'For _TRY=1 To _{side}LIM+9' in diag
        assert f'If _TRY>=_{side}LIM and _TRY<_{side}LIM+9' in diag
        for limit in (1, 16):
            for failures in range(limit+9):
                waits = sum(limit <= i < limit+9 for i in range(1, failures+1))
                assert waits == max(0, failures-limit+1) <= 9
                assert (0 < failures < limit) == (failures > 0 and not waits)
    profile = BENCH.with_name('HWARF_PROFILE.asc').read_text('ascii')
    assert src.split('_PROJECT:\n')[1].split('Return')[0] == profile.split('_PROJECT:\n')[1].split('Return')[0]
    assert src.split('_VERTICES:\n')[1] == profile.split('_VERTICES:\n')[1]
    sine = sum(rows(src, 'SINTAB'), [])
    vertices = list(zip(*[iter(sum(rows(src, 'VERTICES'), []))]*3))
    faces = rows(src, 'FACES')
    assert (len(sine), len(vertices), len(faces)) == (360, 8, 6)
    # Intro: the four opposite vertices must be exactly equivalent to P1.
    intro = BENCH.with_name('HWARF_INTRO_A30.asc')
    assert not scan(intro)
    scene = intro.read_text('ascii')
    assert scene.split('_VERTICES:\n')[1] == diag.split('_VERTICES:\n')[1]
    loop = scene.split('For _FRAME=0 To 719')[1].split('Next _FRAME')[0]
    assert 'Print' not in loop and 'Aga Mouse' not in scene
    assert loop.index('Gosub _READY_PAGE') < loop.index('Gosub _DRAW_CUBE') < loop.index('Aga C Block Capture') < loop.index('Aga Image Region') < loop.index('Gosub _PRESENT')
    assert 'For _V=0 To 3' in scene and '_O=4+((_V+2) mod 4)' in scene
    assert '_PX(_O)=160-(_A/_DEN)' in scene and '_PY(_O)=136-(_B/_DEN)' in scene
    for n in range(360):
        a, b = 2*n % 360, 3*n % 360
        sx, cx = sine[a], sine[(a+90) % 360]
        sy, cy = sine[b], sine[(b+90) % 360]
        opposite = [None] * 8
        for i, (x, y, z) in enumerate(vertices[:4]):
            y, z = int((y*cx-z*sx)/256), int((y*sx+z*cx)/256)
            x, z = int((x*cy+z*sy)/256), int((z*cy-x*sy)/256)
            opposite[i] = (160+int(x*180/(180+z)), 136+int(y*180/(180+z)))
            opposite[4+(i+2)%4] = (160-int(x*180/(180-z)), 136-int(y*180/(180-z)))
        assert opposite == project(n, sine, vertices), n
    print('PASS intro opposite symmetry: 2880 identical projected vertices')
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
