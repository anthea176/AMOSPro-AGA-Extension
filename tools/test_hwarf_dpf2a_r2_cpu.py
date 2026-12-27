#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact R2 routes, WaitBOVP -> WaitTOF -> CSB -> ScrollVPort, Safe/Disp."""
import argparse
from pathlib import Path
from build_hwarf_dpf2a_r2_in_memory import build
from test_hwarf_dpf2a_cpu import main

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm', required=True, type=Path)
    main(p.parse_args().vasm.resolve(), builder=build, r2=True)
