#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 Fast Icons. Re-emit seven live routes on P4b in RAM only."""
from hashlib import sha1, sha256
from pathlib import Path
from struct import unpack_from

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import RBSR, repack_ap20, unpack_ap20

PARENT = "f7390a306a685eb0d032ebb345ebeff4aedf6af8680a2d6d49a7cc7f3659ded1"
PINS = {
    'm18_ficon_bank_create_emit': 'eeb628e7e6ad3a39c40e0318fdb75033ce053bb4',
    'm18_ficon_bank_put_emit': '2468f8b9255b961fe89115cc280d37d10bb5bfa1',
    'm18_fichip_dynamic_emit': 'aef5769e4f2695546ef80b1f40a1841ecedf9d2e',
    'm19_g2_ficon_multiplane_ap20_emit': 'a34337b135530e8f6f271150966b0109db6b08dc',
    'm19_g2_ficon_chip_ap20_emit': '402d4e221e8f54fd08d046851a1cfb9fd42bd3c7',
    'm19_g2_ficon_capture_emit': 'd75015f12be1db7f7a38bf66b5081b8bdb1b387a',
}
CREATE, PUT, CHIP, DRAW, BLIT, CAPTURE = PINS
ROUTES = {
    'aga f icon bank create': (CREATE, 'emit_ficon_bank_create', {}),
    'aga f icon bank put': (PUT, 'emit_ficon_bank_put', {}),
    'aga f chip bank create': (CHIP, 'emit_chip_bank_create', {}),
    'aga f chip stage': (CHIP, 'emit_chip_stage', {}),
    'aga f icon': (DRAW, 'emit_g2_ficon_multiplane_ap20', dict(opt020=True)),
    'aga f blit': (BLIT, 'emit_g2_chip_multiplane_ap20', {}),
    'aga f icon capture': (CAPTURE, 'emit_g2_ficon_multiplane_capture', dict(opt020=True)),
}


def emit_pair(name):
    module, entry, options = ROUTES[name]
    path = Path(__file__).with_name(module + '.py')
    raw = path.read_bytes()
    assert sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == PINS[module]
    source = raw.decode()
    marker = ('c.imm("cmp",4,D(0))' if module in (DRAW, BLIT)
              else 'COUNT_MIN,COUNT_MAX=4,4096' if module == PUT
              else 'MIN_COUNT,MAX_COUNT=4,4096')
    assert source.count(marker) == 1

    def emit(text):
        scope = dict(__name__='_g5_ficon', __file__=str(path))
        exec(compile(text, str(path), 'exec'), scope)
        return scope[entry](**options)

    old, labels = emit(source)
    new, after = emit(source.replace(marker, marker.replace('4', '1', 1)))
    assert labels == after and len(old) == len(new)
    delta = [i for i, (a, b) in enumerate(zip(old, new)) if a != b]
    assert len(delta) == (2 if name == 'aga f chip stage' else 1)
    for i in delta:
        assert old[i-5:i+1] == bytes.fromhex('0c8000000004')
        assert new[i-5:i+1] == bytes.fromhex('0c8000000001')
    return old, new


def relink(parent):
    tokens, parts, title = unpack_ap20(parent)
    rows = [r for r in walk_tokens(tokens) if r['signature'] and r['name'] in ROUTES]
    assert len(rows) == len(ROUTES) and {r['name'] for r in rows} == set(ROUTES)
    updated = list(parts)
    for row in rows:
        name = row['name']
        old, new = emit_pair(name)
        stub = parts[row['function']]
        assert stub[:2] == RBSR and stub[6:8] == b'\x4e\x75'
        group, offset = unpack_from('>HH', stub, 2)
        start = offset + len(DISPATCH_V2)
        end = start + len(old)
        body = updated[group]
        assert body.startswith(DISPATCH_V2)
        assert body[start:end] == old, (name, group, start, len(old))
        updated[group] = body[:start] + new + body[end:]
    assert pc16_displacements(parts) == pc16_displacements(updated)
    image = repack_ap20(parent, tokens, updated, title)
    assert unpack_ap20(image) == (tokens, updated, title)
    assert len(image) == len(parent)
    assert sum(a != b for a, b in zip(parent, image)) == 8
    audit = inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    return image


def build(vasm, reference_alpha14):
    from m19_g5_batch_word_capacity_source import build as build_p4b
    parent, report = build_p4b(vasm, reference_alpha14, return_image=True)
    assert len(parent) == 194956 and sha256(parent).hexdigest() == report['sha256'] == PARENT
    assert len(unpack_ap20(parent)[1]) == 257
    image = relink(parent)
    print('G5 FICON 1..4096 RAM', len(image), sha256(image).hexdigest(), flush=True)
    return image
