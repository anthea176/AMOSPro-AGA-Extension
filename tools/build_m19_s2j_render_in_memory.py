#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""S2j-P2a: assemble the detached render adapter from authoritative sources.
No library is generated or installed. Only the private CPU test image.
"""
import argparse
import shutil
import subprocess
import tempfile
from hashlib import sha256
from pathlib import Path
from m19_s2f_cache_source import (
    ROOT, S2, RAW, CACHE, KERNEL, ATTACH, VALIDATE, PREP, transform
)

GEOMETRY = 'M19_S2J_GEOMETRY_MC68020.s'
RENDER = 'M19_S2J_CACHE_RENDER_MC68020.s'


def build(vasm):
    vasm = Path(vasm).resolve()
    with tempfile.TemporaryDirectory(prefix='s2j_render_') as td:
        work = Path(td)
        for name in (RAW, CACHE, KERNEL, ATTACH, GEOMETRY, RENDER):
            shutil.copyfile(S2 / name, work / name)
        shutil.copyfile(ROOT / 'src/native/m19_s1' / VALIDATE, work / VALIDATE)
        (work / PREP).write_text(
            transform((S2 / PREP).read_text(encoding='ascii')), encoding='ascii')
        master = work / 'render.s'
        master.write_text(
            '    bra.w AGSP_S2F_CACHE_CREATE\n'
            '    bra.w AGSP_S2J_CACHE_RENDER\n'
            '    bra.w AGSP_S2F_CACHE_FREE\n'
            '    bra.w AGSP_S2F_CACHE_CHECK\n'
            + ''.join('    include "' + name + '"\n'
                      for name in (CACHE, KERNEL, PREP, GEOMETRY, RENDER)),
            encoding='ascii')
        out = work / 'render.bin'
        subprocess.run([str(vasm), '-Fbin', '-m68020', '-no-opt', '-quiet',
                        '-o', str(out), str(master)], cwd=work, check=True)
        return out.read_bytes()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    assert not a.output.resolve().is_relative_to(ROOT)
    data = build(a.vasm)
    assert data == build(a.vasm)
    with a.output.open('xb') as f:
        f.write(data)
    print('S2J_DETACHED_RENDER_BUILD', len(data), sha256(data).hexdigest(), flush=True)
