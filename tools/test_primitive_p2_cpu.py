#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P2: compare actual MC68020 instruction counts, not cycles or DMA time."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack
import subprocess
from tempfile import TemporaryDirectory
from unittest.mock import patch

from unicorn import UC_HOOK_CODE
import build_primitives_in_memory as base
import test_primitive_bridge_cpu as bridge
from test_primitive_quad_cpu import ROOT, SRC, Test, assemble, suite
from test_primitive_area_cpu import Blitter, boundaries
from verify_hwarf_lq29 import BENCH, project, rows


def replay():
    src = BENCH.read_text('ascii')
    sine = sum(rows(src, 'SINTAB'), [])
    vertices = list(zip(*[iter(sum(rows(src, 'VERTICES'), []))]*3))
    for n in range(360):
        p = project(n, sine, vertices)
        for *idx, pen in rows(src, 'FACES'):
            face = [p[i] for i in idx]
            (x,y), (u,v), (w,h) = face[:3]
            if (u-x)*(h-y) > (v-y)*(w-x):
                yield face, pen


def object_code(vasm, source, options):
    with TemporaryDirectory() as work:
        obj = Path(work)/'p2.bin'
        asm = Path(work)/'p2.s'
        asm.write_text(source)
        subprocess.run([vasm, '-Fbin', '-m68020', '-no-opt', '-quiet',
                        *options, '-o', obj, asm], check=True, cwd=ROOT)
        return obj.read_bytes()


def profile(vasm, code, options, cls):
    # Append offsets after the assembled code. Assert the measured code is exact.
    source = f'block_start:\n    include "{SRC}"\n'
    for name in ('prim_quad', 'pq_span', 'pq_next', 'pq_done', 'prim_line'):
        source += f'    dc.l {name}-block_start\n'
    annotated = object_code(vasm, source, options)
    assert annotated[:-20] == code
    quad, span, nxt, done, end = unpack('>5I', annotated[-20:])
    assert 0 < quad < span < nxt < done < end
    pc = 0x40000
    m = cls(code, pc)
    counts = [0]*len(code)

    def visit(u, addr, size, data):
        counts[addr-pc] += 1

    m.u.hook_add(UC_HOOK_CODE, visit, begin=pc, end=pc+len(code)-1)
    for face, pen in replay():
        assert m.run(face, w=320, h=256, depth=4, pen=pen)
    assert m.n == 828 and not any(counts[end:])
    guard = sum(counts[:quad])
    write = sum(counts[span:nxt]) + sum(counts[done:end])
    divs = sum(n for i,n in enumerate(counts)
               if n and int.from_bytes(code[i:i+2], 'big') & 0xf1c0 == 0x81c0)
    total = sum(counts)
    print(options, 'total', total, 'checks', guard, 'geometry', total-guard-write,
          'spans+finish', write, 'DIVS.W', divs, 'DMA', getattr(m, 'launches', 0),
          'words', getattr(m, 'words', 0), 'peak', getattr(m, 'peak', 0))
    return total, guard, divs


def in_memory(vasm, cpu):
    parent = base.build(base.active(), vasm)[0]
    assert sha256(parent).hexdigest() == base.ALPHA29_SHA

    tokens, parts, title = base.unpack_ap20(parent)
    source = '    include "src/native/primitives/AMOS_BRIDGE_MC68020.s"\n'
    native = object_code(vasm, source, ['-DPRIM_P2=1'])
    assert native.endswith(cpu)
    assert native[:-len(cpu)] == parts[base.GROUP][len(base.DISPATCH_V2):-1280]
    parts[base.GROUP] = base.DISPATCH_V2 + native
    title = title.replace(b'alpha.29', b'alpha.30')
    image = base.repack_ap20(parent, tokens, parts, title)
    assert base.unpack_ap20(image) == (tokens, parts, title)
    assert not base.inspect(base.parse(image))['issues']
    assert max(map(abs, base.pc16_displacements(parts).values())) < 32768
    with patch.object(bridge.generic, 'UC_CPU_M68K_M68000', bridge.UC_CPU_M68K_M68020):
        assert bridge.run(image) == 218
    assert image == subprocess.check_output(['git','show','466dac919af87159b2a21e71982227d3fdff2506:dist/AMOSPro_AGA.Lib'], cwd=ROOT)
    assert sha256(image).hexdigest() == base.ALPHA30_SHA
    print('P2 exact test Lib', len(image), sha256(image).hexdigest(), '218 bridge calls')
    return image


def edge_cases(code, cls):
    m = cls(code, 0x81002)
    # First visible row far inside signed slopes, including dy=32766.
    for face in (
        [(-16383,-16383), (16383,-16383), (72,16383), (0,16383)],
        [(-16383,-16383), (-16301,-16383), (16383,16383), (16301,16383)],
        [(16301,-16383), (16383,-16383), (-16301,16383), (-16383,16383)],
        [(7,-33), (123,-29), (93,73), (-4,71)],
        [(0,0), (1,0), (65,1), (64,1)],
    ):
        for ordered in (face, face[::-1]):
            m.run(ordered, w=143, h=69, pen=10)
    for pen in range(16):
        for width in (1, 31, 32, 33, 63, 64, 65, 97):
            x = pen % 8
            m.run([(x,0),(x+width,0),(x+width,3),(x,3)], w=112, h=3, pen=pen)
    print('P2 clipping / pen / width PASS', m.n)


class LargeBitmap(Test):
    # Synthetic address space. The machine is not claiming a physical video mode.
    plane_slot = 0x50000


def surfaces(cpu):
    m = LargeBitmap(cpu, 0x40000)
    for depth in range(1, 9):
        pen = (1 << depth) - 1
        for w, h in ((1,1), (319,201), (320,256), (352,288), (640,512),
                     (1280,512), (1920,1080), (32767,4), (32,32767)):
            # Right/bottom clipping and offsets beyond 16 bits. Keep vertices
            # in alpha.29's signed coordinate range on the two limit surfaces.
            x, y = min(w,16380), min(h,16380)
            face = [(x-85,y-9),(x+3,y-11),(x+2,y+2),(x-88,y+3)]
            for colour in (0, pen):
                assert m.run(face, depth=depth, pen=colour, w=w, h=h)
        # Exceed both legacy BLTSIZE limits separately, at all depths.
        assert m.run([(0,1),(16383,1),(16383,3),(0,3)],
                     depth=depth, pen=pen, w=16383, h=4)
        assert m.run([(0,0),(7,0),(7,1100),(0,1100)],
                     depth=depth, pen=pen, w=32, h=1100)
    print('P2 CPU bitmap matrix PASS', m.n, 'calls across depths 1..8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--vasm', type=Path, required=True)
    vasm = parser.parse_args().vasm.resolve()
    p2 = ['-DPRIM_P2=1']
    dma = p2 + ['-DPRIM_BLITTER=1']
    old = assemble(vasm)
    cpu = assemble(vasm, *p2)
    area = assemble(vasm, *dma)
    assert sha256(old).hexdigest() == base.KERNEL_SHA
    assert in_memory(vasm, cpu) == in_memory(vasm, cpu)
    ref = profile(vasm, old, [], Test)
    fast = profile(vasm, cpu, p2, Test)
    hw = profile(vasm, area, dma, Blitter)
    assert fast[0] < ref[0] and fast[1] == ref[1] and fast[2] == hw[2] < ref[2]
    surfaces(cpu)
    edge_cases(cpu, Test)
    edge_cases(area, Blitter)
    suite(cpu)
    boundaries(area)
    suite(area, Blitter)


if __name__ == '__main__':
    main()
