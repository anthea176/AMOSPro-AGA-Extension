#!/usr/bin/env python3
"""Alpha.35: reserve AP20's two final error entries, without changing native code."""
import argparse
from subprocess import check_output
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import RBSR, unpack_ap20, repack_ap20
from build_mixed_depth_release import build as build34, ALPHA34_SHA, verify_pair
from build_primitives_in_memory import active, ROOT


ALPHA35_SHA = 'b509a8e53f55f59dd9b7260f961d7efc4fc4faeecf36f80fcf9f07925b1f0208'


def alpha35_reference(root=ROOT):
    """Pinned historical alpha35; never depend on the mutable active slot."""
    raw=(root/'dist/AMOSPro_AGA.Lib').read_bytes()
    if sha256(raw).hexdigest()!=ALPHA35_SHA:
        raw=check_output(['git','cat-file','blob','b95c90a26d40a543c057ec0909aea292bb73b3a3'],cwd=root)
    assert sha256(raw).hexdigest()==ALPHA35_SHA
    return raw


def compiler_source_index(index, count, include_errors):
    # AMOS +APComp.s Lib_Extension: the penultimate unit is the
    # error-message handler; its alternative is the last unit.
    return index+1 if not include_errors and index == count-2 else index


def build(vasm):
    parent = build34(vasm)
    assert sha256(parent).hexdigest() == ALPHA34_SHA
    verify_pair(parent, active())
    tokens, parts, title = unpack_ap20(parent)
    assert len(parts) == 270 and title.count(b'alpha.34') == 2
    rows = list(walk_tokens(tokens))
    quad = next(r['function'] for r in rows if r['name'] == 'aga blit quad')
    assert quad == len(parts)-2 == 268
    assert parts[quad] == bytes.fromhex('fe31010d00044e75')
    assert compiler_source_index(quad, len(parts), False) == 269
    # +Music.s documents two Lib_Empty entries even without custom errors.
    corrected = parts + [b'', b'']
    name = title.replace(b'alpha.34', b'alpha.35')
    image = repack_ap20(parent, tokens, corrected, name)
    assert unpack_ap20(image) == (tokens, corrected, name)
    assert repack_ap20(image, tokens, parts, title) == parent
    assert corrected[:-2] == parts and len(corrected) == 272
    assert pc16_displacements(corrected) == pc16_displacements(parts)
    audit = inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    # Every old routine (including private Rbsr targets) selects the same
    # code in both compiler modes. No public token may point into the tail.
    for r in rows:
        assert max(r['function'], r['instruction']) < len(parts)
    for i, part in enumerate(parts):
        if part.startswith(RBSR):
            target = unpack_from('>H', part, 2)[0]
            assert target < len(parts)
        for errors in (False, True):
            assert compiler_source_index(i, len(corrected), errors) == i
            assert corrected[compiler_source_index(i, len(corrected), errors)] == part
    assert len(image) == len(parent)+4
    assert sha256(image).hexdigest() == ALPHA35_SHA
    return image


def verify_pair35(image, good, root=ROOT):
    """Verify active alpha35 and recover its byte-exact alpha34 parent."""
    assert len(image) == 216308 and sha256(image).hexdigest() == ALPHA35_SHA
    tokens, parts, title = unpack_ap20(image)
    assert len(parts) == 272 and parts[-2:] == [b'', b'']
    assert title.count(b'alpha.35') == 2
    parent = repack_ap20(image, tokens, parts[:-2], title.replace(b'alpha.35', b'alpha.34'))
    verify_pair(parent, good, root)
    return parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--vasm', required=True, type=Path)
    args = parser.parse_args()
    image = build(args.vasm.resolve())
    assert build(args.vasm.resolve()) == image
    assert alpha35_reference() == image
    verify_pair35(image, active())
    print('ALPHA35 AP20 ERROR TAIL PASS', len(image), sha256(image).hexdigest())


if __name__ == '__main__':
    main()
