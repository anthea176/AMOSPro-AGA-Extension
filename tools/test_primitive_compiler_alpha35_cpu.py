#!/usr/bin/env python3
"""Reproduce the two Compiler selection modes and exercise exact alpha.35 code."""
import argparse
from pathlib import Path
from unittest.mock import patch
from hashlib import sha256
from compiler_relocation import unpack_ap20
from build_quad_compiler_alpha35 import build, compiler_source_index
import test_primitive_bridge_cpu as bridge


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm', required=True, type=Path)
    args = parser.parse_args()
    image = build(args.vasm.resolve())
    _, parts, _ = unpack_ap20(image)
    # Regression: the former last two entries exactly reproduce the
    # error-on / error-off choice observed in binaries A and B.
    assert compiler_source_index(268, 270, True) == 268
    assert compiler_source_index(268, 270, False) == 269
    for errors in (True, False):
        assert compiler_source_index(268, len(parts), errors) == 268
        assert compiler_source_index(269, len(parts), errors) == 269
    with patch.object(bridge.generic, 'UC_CPU_M68K_M68000', bridge.UC_CPU_M68K_M68020):
        count = bridge.run(image, ((266, 269, 0), (268, 269, 4)))
    assert count == 218
    print('ALPHA35 PRIMITIVE BRIDGE CPU PASS', count, 'calls', sha256(image).hexdigest())


if __name__ == '__main__':
    main()
