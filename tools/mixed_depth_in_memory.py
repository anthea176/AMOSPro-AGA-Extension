#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-only mixed-depth AGAPIC candidate, based on verified alpha.30.

No installed library or LAST_GOOD is written by this module.
"""
from build_primitives_in_memory import alpha30_reference
from hashlib import sha256
from struct import pack, pack_into, unpack_from

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from build_primitives_in_memory import ALPHA30_SHA
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import RBSR, repack_ap20, unpack_ap20
from m19_g5_agapic_geometry_source import ROOT, PINS, variant, once
from m16_bank_api_r54_emit import emit_bank_image_draw


def source(name):
    path = ROOT / 'tools' / (name + '.py')
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == PINS[name], name
    return raw.decode()


def load_emitter(name, content, **bindings):
    scope = {'__name__': '_mixed_' + name,
             '__file__': str(ROOT / 'tools' / (name + '.py'))}
    exec(compile(content, scope['__file__'], 'exec'), scope)
    scope.update(bindings)
    return scope


def painter():
    name = 'opt020_p1e_painter_emit'
    s = source(name)
    s = once(s, 'ld("depth", D(7))\n    l("p1e_plane_ptr_loop")',
             'c.move(M(2,192), D(7))\n    l("p1e_plane_ptr_loop")')
    # Preserve A1 (mask), D2 (effective mask), and the source group.
    # A4 is scratch, as it is in the existing fragment kernel.
    s = once(s, '    ld("srcbit", D(4))',
             '''    ld("depth", D(7))
    c.move(M(2,192), D(1))
    c.alu("sub", D(7), 1)
    b(7, "mixed_source_ready")  # equal: original source and kernels
    c.raw("49ea00c4")           # LEA 196(A2),A4; 8 local WORDs
    l("mixed_copy")
    c.move(POST(0), POST(4), "w")
    c.quick(1, D(7), sub=True)
    b(6, "mixed_copy")
    l("mixed_zero")
    c.move(I(0,"w"), POST(4), "w")
    c.quick(1, D(1), sub=True)
    b(6, "mixed_zero")
    c.raw("41ea00c4")           # LEA 196(A2),A0
    l("mixed_source_ready")
    ld("srcbit", D(4))''')
    s = once(s, 'ld("depth", D(7))\n    c.tst(D(4))',
             'c.move(M(2,192), D(7))\n    c.tst(D(4))')
    return load_emitter(name, s)['emit_paint_group_020']


def emit(name, function, mixed=False):
    s = variant(name, source(name))
    bindings = {}
    if mixed:
        s = once(s, '4fefff40', '4fefff2c')  # LEA -212(SP),SP
        s = once(s, '4fef00c0', '4fef00d4')
        s = once(s, 'c.alu("cmp",M(2,F["depth"]),0); B(6,"reject")',
                 '''c.alu("cmp",M(2,F["depth"]),0); B(5,"reject")
    c.imm("cmp",8,D(0)); B(2,"reject")
    c.move(D(0),M(2,192))''')
        s = once(s, 'c.alu("cmp",M(2,F["depth"]),1); B(6,"reject")',
                 'c.alu("cmp",M(2,192),1); B(6,"reject")')
        s = once(s, 'from opt020_p1e_painter_emit import emit_paint_group_020',
                 '# mixed painter bound from authenticated source')
        bindings['emit_paint_group_020'] = painter()
    return load_emitter(name, s, **bindings)[function]()


def bank_wrapper(base, target):
    raw, labels = emit_bank_image_draw(base, target)
    raw = bytearray(raw)
    at = labels['delegate'] + 2
    pack_into('>h', raw, at, target - (base + at))
    return bytes(raw)


def batch(mixed=False):
    name = 'm19_bob_batch_emit'
    s = once(source(name), 'MAX_BOBS = 256', 'MAX_BOBS = 65535')
    return load_emitter(name, s, emit_image_draw_v2=lambda: emit(
        'm16_agapic_v2_draw_emit', 'emit_image_draw_v2', mixed=mixed))['emit_bob_batch']()


def build(parent):
    assert __debug__ and sha256(parent).hexdigest() == ALPHA30_SHA
    tokens, groups, title = unpack_ap20(parent)
    old_group = 145
    g = groups[old_group]
    new_group = bytearray(DISPATCH_V2)
    offsets = {}
    for entry, base, name, fn in (
        (101, 26232, 'm16_agapic_v2_draw_emit', 'emit_image_draw_v2'),
        (109, 31574, 'm18_image_region_v2_emit', 'emit_image_region_v2'),
    ):
        old, _ = emit(name, fn)
        assert old == g[base:base+len(old)], (name, 'parent emission mismatch')
        new, _ = emit(name, fn, mixed=True)
        offsets[entry] = len(new_group) - len(DISPATCH_V2)
        new_group.extend(new)
    source('m16_bank_api_r54_emit')
    old = bank_wrapper(30684, 26232)
    assert old == g[30684:30684+len(old)]
    offsets[105] = len(new_group) - len(DISPATCH_V2)
    new_group.extend(bank_wrapper(len(new_group), offsets[101] + len(DISPATCH_V2)))

    # Insert a local island before the original group so all PC16 branches
    # remain in reach. No existing native body is changed.
    old_batch, _ = batch()
    assert old_batch == groups[248][34:34+len(old_batch)], 'Batch source provenance'
    new_batch, _ = batch(mixed=True)
    parts = groups.copy()
    parts.insert(old_group, bytes(new_group))
    parts.insert(249, DISPATCH_V2 + new_batch)
    def remap(index):
        return index + (index >= old_group) + (index >= 248)
    for i, part in enumerate(groups):
        j = remap(i)
        if part.startswith(RBSR):
            target, off = unpack_from('>HH', part, 2)
            if i in offsets:
                target, off = old_group, offsets[i]
            elif i == 206:
                target, off = 249, 0
            else:
                target = remap(target)
            parts[j] = RBSR + pack('>HH', target, off) + part[6:]
    # Existing source-proven lifecycle and Sprite->Bob inline stubs.
    # Their group indices must move with the corresponding islands.
    for index, at, target, off in ((145,63350,146,0),
                                   (145,63358,146,4),
                                   (202,34590,248,62942)):
        old = groups[index]
        assert old[at:at+8] == RBSR + pack('>HH', target, off) + b"\x4e\x75"
        moved = bytearray(parts[remap(index)])
        pack_into('>H', moved, at+2, remap(target))
        parts[remap(index)] = bytes(moved)
    new_tokens = bytearray(tokens)
    for row in walk_tokens(tokens):
        for j, field in enumerate(('instruction', 'function')):
            idx = row[field]
            if idx >= old_group:
                pack_into('>H', new_tokens, row['offset'] + j*2, remap(idx))
    links = pc16_displacements(parts)
    assert all(len(p) <= 65534 and len(p) % 2 == 0 for p in parts)
    image = repack_ap20(parent, bytes(new_tokens), parts, title)
    audit = inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    assert [(r['name'],r['signature']) for r in walk_tokens(tokens)] == [
        (r['name'],r['signature']) for r in walk_tokens(bytes(new_tokens))]
    return image, dict(bytes=len(image), native_bytes=len(new_group)+len(DISPATCH_V2)+len(new_batch), max_pc16=max(map(abs,links.values())),
                       sha256=sha256(image).hexdigest(), source_only=True)


if __name__ == '__main__':
    parent = alpha30_reference()
    print('MIXED_DEPTH_SOURCE', build(parent)[1])
