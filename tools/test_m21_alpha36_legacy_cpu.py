#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Single-PF pixel oracles on the exact gated alpha36 dispatcher/body."""
import argparse
from pathlib import Path
from unittest.mock import patch
from struct import unpack_from
from hashlib import sha256
from audit_ap20 import walk_tokens
from compiler_relocation import unpack_ap20, RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from build_m21_alpha36_public_in_memory import build
import test_m19_g015_alpha26_g12_cpu as abi
import test_primitive_bridge_cpu as bridge

def gated_route(parts,rows,name):
    r=rows[name]
    i,=[v for v in (r['function'],r['instruction']) if v>1]
    stub=parts[i]
    assert stub[:2]==RBSR and stub[6:8]==b'\x4e\x75'
    g,o=unpack_from('>HH',stub,2)
    p=parts[g]
    assert p[:18]==DISPATCH_V2[:18] and p[18:20]==b'\x60\xff'
    assert p[24:34]==DISPATCH_V2[24:34]
    assert o<len(p)-len(DISPATCH_V2)
    return i,g,o

def main(vasm):
    image=build(vasm)
    tok,parts,_=unpack_ap20(image)
    rows={r['name']:r for r in walk_tokens(tok) if r['signature']}
    # Do NOT modify actual candidate bytes: only the route recognizer is
    # specialized for the new authenticated dispatcher branch. Fixtures
    # own synthetic single-PF State and clear the new anchor.
    with patch.object(abi,'route',gated_route), patch.object(bridge.generic,'UC_CPU_M68K_M68000',bridge.UC_CPU_M68K_M68020):
        abi.primitive_tests(image,parts,rows,expected_group=146)
        assert bridge.run(image,((266,269,0),(268,269,4)))==218
    print('M21_ALPHA36_LEGACY_CPU_PASS 704 G1 and 218 Line/Quad calls',sha256(image).hexdigest())

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--vasm',required=True,type=Path)
    main(p.parse_args().vasm.resolve())
