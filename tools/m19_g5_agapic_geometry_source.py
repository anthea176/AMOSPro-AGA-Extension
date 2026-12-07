# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P2 AGAPIC geometry, re-emitted from authenticated production sources.

Loaded AGAPIC v1/v2 images use their complete nonzero UWORD axes. Captures
use the established signed-WORD logical screen geometry. Area/payload,
palette, mode, Safe, AMOS bank and Batch contracts are unchanged.

Each complete old emission must equal the corresponding G5-P1 AP20 span.
Only recorded source CMP operands can differ; all labels and lengths stay
identical. Historical files/modules and the installed Lib are never edited.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import unpack_from

from audit_ap20 import walk_tokens
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import RBSR
from m68k_emit import Code

ROOT = Path(__file__).resolve().parents[1]
IMAGE_AXIS = 65535
SCREEN_AXIS = 32767
PINS = {
    'm16_capture_r47_core_emit': '5892982aebef533d2db68cfac752392a43fef4aea257033cd4e7a043bbbe96b7',
    'm16_capture_emit': 'a35c4e95d870a071f212a24e64cda6bd29f1db8d6ea21d9737757394912390a6',
    'm16_agapic_capture_v2_emit': 'c9ac490eaa4bc8e4ce66d21c8755295a920901971c755d7ca38006a684ef2a1e',
    'm16_agapic_info_emit': '4615f742cbd788ce152f9ad6f3f1b69718af6e3cb2a9f9c86d18115f9d4b2c76',
    'm16_agapic_v2_draw_emit': 'd23d9d5dd158b717add6af8d55021bef8a11f623f6948301f773db0d0d1050a5',
    'm18_image_region_v2_emit': 'bc7450ca366bd0374be51e85c9ef5a174b843d60f6c596cc615f8496ee29070b',
    'm19_bob_batch_emit': '3f076cd4966d16c74831e230b59ea67d92a078f04ec8d56739770ecd59f4d095',
    'm16_agapic_v2_palette_emit': '05186098550ed264184cb872f450192012fc40396698fed639799ea067fa7e60',
    'm16_bank_api_r54_emit': 'be22f3b0710c52c841957be3eb074e293c6598411c10797eb3c36aa258b59451',
    'opt020_p1e_painter_emit': '817a102aa461098c3fef987b205abbf6d1860f8e791bdd33e15c333268f98246',
    'opt020_p1b_multiplane_emit': '172268480dd7e13948e09e17c7a8304b06174eb049594df8ab2304712047e948',
    'opt020_p1c_rle_clip_emit': '1d52b37cf7cea67b2ec0803e70080e44d975e05d8694e457f4807da0163fa0f2',
    'opt020_p1d_fragment_emit': '3c3ec8659d4987f550743c92b4fd9efc04aea6457c750fcce3ec39baabc46870',
    'm68k_emit': '8bcdd182d808f40e1b376e0c65f3f76a8ebb0b63b12aa036e7cd38f53705ddcc',
}

# Actual G5-P1 public AP20 routes; offsets include the 34-byte dispatcher.
ROUTES = {
    'aga image draw': (101, 145, 26232),
    'aga image capture': (103, 145, 28682),
    'aga bank image draw': (105, 145, 30684),
    'aga image region': (109, 145, 31574),
    'aga bank palette apply': (138, 145, 50114),
    'aga bank palette fade': (140, 145, 51416),
    'aga bob batch': (206, 248, 34),
    'aga bank image info': (251, 249, 38),
    'aga bank image capture': (253, 249, 1130),
}


def once(source, old, new, count=1):
    assert source.count(old) == count, ('G5-P2 source anchor changed', old)
    return source.replace(old, new)


def variant(name, source):
    if name == 'm16_capture_r47_core_emit':
        return once(source, 'c.imm("cmp", 4096, D(1))',
                    'c.imm("cmp", 32767, D(1))', 4)
    if name in ('m16_capture_emit', 'm16_agapic_capture_v2_emit'):
        source = once(source, '8 if field=="depth" else 4096',
                      '8 if field=="depth" else 32767')
        return once(source, 'c.imm("cmp",4096,D(0))',
                    'c.imm("cmp",32767,D(0))')
    if name == 'm16_agapic_info_emit':
        return once(source, "8 if name=='depth' else 4096",
                    "8 if name=='depth' else 65535")
    if name in ('m16_agapic_v2_draw_emit', 'm18_image_region_v2_emit'):
        return once(source, 'c.imm("cmp",4096,D(0))',
                    'c.imm("cmp",65535,D(0))', 2)
    if name == 'm16_agapic_v2_palette_emit':
        return once(source, "c.imm('cmp',4096,D(0))",
                    "c.imm('cmp',65535,D(0))")
    assert name == 'm19_bob_batch_emit', name
    return source  # Its bound-checked private IMAGE dependency is replaced.


def emit_recorded(name, source, function, args=(), bindings=None):
    instances = []

    class RecordedCode(Code):
        def __init__(self):
            super().__init__()
            self.immediates = []
            instances.append(self)

        def imm(self, op, value, dst, size='l'):
            start = len(self.b)
            super().imm(op, value, dst, size)
            self.immediates.append((start, len(self.b), op, value, dst, size))

    namespace = {'__name__': '_g5p2_source_' + name,
                 '__file__': str(ROOT / 'tools' / (name + '.py'))}
    exec(compile(source, namespace['__file__'], 'exec'), namespace)
    namespace['Code'] = RecordedCode
    namespace.update(bindings or {})
    raw, labels = namespace[function](*args)
    assert len(instances) == 1, (name, len(instances))
    # Palette emitters resolve a source-declared BSR.L after Code.out().
    # Apart from that exact declared relocation their recording is identical.
    recorded = instances[0].out()
    if name == 'm16_agapic_v2_palette_emit':
        at = labels['delegate']
        assert recorded[:at+2] == raw[:at+2] and recorded[at+6:] == raw[at+6:]
        assert recorded[at:at+6] == bytes.fromhex('61ff00000000')
        assert labels['native_start'] + at + 2 + unpack_from('>i', raw, at+2)[0] == labels['native_target']
    else:
        assert recorded == raw, name
    return raw, labels, instances[0].immediates


def pair(name, source, function, args=(), children=()):
    old_bindings = {key: (lambda child=child: child['old_pair'])
                    for key, _label, child in children}
    new_bindings = {key: (lambda child=child: child['new_pair'])
                    for key, _label, child in children}
    changed_source = variant(name, source)
    old, old_labels, old_cmp = emit_recorded(name, source, function, args, old_bindings)
    new, new_labels, new_cmp = emit_recorded(name, changed_source, function, args, new_bindings)
    assert len(old) == len(new) and old_labels == new_labels, name
    assert len(old_cmp) == len(new_cmp), name
    edits = []
    for before, after in zip(old_cmp, new_cmp):
        start, end, op, value, dst, size = before
        if old[start:end] == new[start:end]:
            assert before == after
            continue
        assert (after[0], after[1], after[2], after[4], after[5]) == (start, end, op, dst, size)
        assert op == 'cmp' and value == 4096 and size == 'l'
        expected = SCREEN_AXIS if 'capture' in name else IMAGE_AXIS
        assert after[3] == expected, (name, before, after)
        edits.append(dict(offset=start, end=end, source=name+'.py',
                          previous_limit=value, new_limit=expected))
    for _binding, label, child in children:
        base = old_labels[label]
        assert old[base:base+len(child['old'])] == child['old']
        assert new[base:base+len(child['new'])] == child['new']
        for edit in child['edits']:
            edits.append(dict(edit, offset=base+edit['offset'], end=base+edit['end']))
    allowed = {i for edit in edits for i in range(edit['offset'], edit['end'])}
    assert all(a == b or i in allowed for i, (a, b) in enumerate(zip(old, new))), name
    return dict(name=name, old=old, new=new, labels=old_labels, edits=edits,
                old_pair=(old, old_labels), new_pair=(new, new_labels),
                variant_source_sha256=sha256(changed_source.encode()).hexdigest())


def apply_agapic(tokens, groups):
    sources = {}
    for name, digest in PINS.items():
        raw = (ROOT / 'tools' / (name + '.py')).read_bytes()
        assert sha256(raw).hexdigest() == digest, name
        sources[name] = raw.decode('utf-8')
    rows = {row['name']: row for row in walk_tokens(tokens) if row['signature']}

    def route(name):
        row = rows[name]
        index = row['function']
        assert row['instruction'] == 1
        stub = groups[index]
        assert stub[:2] == RBSR and stub[6:8] == b'\x4e\x75'
        group, offset = unpack_from('>HH', stub, 2)
        return index, group, offset + len(DISPATCH_V2)

    assert {name: route(name) for name in ROUTES} == ROUTES
    core = pair('m16_capture_r47_core_emit', sources['m16_capture_r47_core_emit'], 'emit_scanline_rle')
    draw = pair('m16_agapic_v2_draw_emit', sources['m16_agapic_v2_draw_emit'], 'emit_image_draw_v2')
    specs = [
        ('aga image draw', draw, 2),
        ('aga image capture', pair('m16_capture_emit', sources['m16_capture_emit'], 'emit_capture',
             children=(('emit_scanline_rle', 'core', core),)), 8),
        ('aga image region', pair('m18_image_region_v2_emit', sources['m18_image_region_v2_emit'], 'emit_image_region_v2'), 2),
        ('aga bank image info', pair('m16_agapic_info_emit', sources['m16_agapic_info_emit'], 'emit_bank_image_info'), 2),
        ('aga bank image capture', pair('m16_agapic_capture_v2_emit', sources['m16_agapic_capture_v2_emit'], 'emit_capture_versioned',
             children=(('emit_scanline_rle', 'core', core),)), 8),
        ('aga bob batch', pair('m19_bob_batch_emit', sources['m19_bob_batch_emit'], 'emit_bob_batch',
             children=(('emit_image_draw_v2', 'backend_image', draw),)), 2),
    ]
    for name, function, legacy in (
            ('aga bank palette apply', 'emit_bank_palette_apply', 'aga palette bank apply'),
            ('aga bank palette fade', 'emit_bank_palette_fade', 'aga fade to bank')):
        _index, group, base = route(name)
        _old_index, old_group, old_base = route(legacy)
        assert group == old_group == 145
        specs.append((name, pair('m16_agapic_v2_palette_emit', sources['m16_agapic_v2_palette_emit'],
                                 function, (base, old_base)), 2))

    # Reconstruct the public Bank Draw delegate using the already qualified
    # extension-word PC rule in native_relative_links.py; no new native delta.
    from m16_bank_api_r54_emit import emit_bank_image_draw
    from native_relative_links import LINKS
    from struct import pack_into
    _index, group, base = route('aga bank image draw')
    draw_base = route('aga image draw')[2]
    wrapper, labels = emit_bank_image_draw(base, draw_base)
    edge, = [edge for edge in LINKS if edge.name == 'Bank Image Draw -> Image Draw']
    assert labels['delegate'] == edge.source_offset == 122
    wrapper = bytearray(wrapper)
    pack_into('>h', wrapper, edge.source_offset+2, draw_base-(base+edge.source_offset+2))
    assert bytes(wrapper) == groups[group][base:base+len(wrapper)]

    updated = [bytearray(group) for group in groups]
    occupied, edits, components = set(), [], []
    for public, component, expected in specs:
        index, group, base = route(public)
        old, new = component['old'], component['new']
        assert len(component['edits']) == expected, (public, len(component['edits']))
        assert groups[group][base:base+len(old)] == old, (public, 'source provenance')
        for edit in component['edits']:
            start, end = base+edit['offset'], base+edit['end']
            slots = {(group, i) for i in range(start, end)}
            assert not (slots & occupied), ('overlap', public, start)
            occupied.update(slots)
            updated[group][start:end] = new[edit['offset']:edit['end']]
            edits.append(dict(edit, offset=start, end=end, group=group, public=public))
        assert updated[group][base:base+len(new)] == new
        components.append(dict(public=public, index=index, group=group, base=base,
            source=component['name']+'.py', source_sha256=PINS[component['name']],
            variant_source_sha256=component['variant_source_sha256'],
            native_bytes=len(old), old_native_sha256=sha256(old).hexdigest(),
            new_native_sha256=sha256(new).hexdigest(), labels_unchanged=len(component['labels']),
            comparisons=expected))
    result = [bytes(group) for group in updated]
    assert len(edits) == 28 and sum(edit['new_limit'] == SCREEN_AXIS for edit in edits) == 16
    assert [len(g) for g in result] == [len(g) for g in groups]
    assert [i for i, (a, b) in enumerate(zip(groups, result)) if a != b] == [145, 248, 249]
    assert all(a == b or (gi, i) in occupied for gi, (before, after) in enumerate(zip(groups, result))
               for i, (a, b) in enumerate(zip(before, after)))
    assert result[248][34+5186:] == groups[248][34+5186:]  # all G5-P1 Bob services/tail
    changed = sum(a != b for before, after in zip(groups, result) for a, b in zip(before, after))
    assert changed == 56
    return result, dict(source_pins=PINS, routes=ROUTES, source_components=components,
        edits=edits, comparisons=len(edits), changed_bytes=changed,
        changed_groups=[145, 248, 249], loaded_image_axis=IMAGE_AXIS,
        capture_screen_axis=SCREEN_AXIS, budgets_unchanged=True,
        batch_count=256, batch_late_failure='earlier inactive BACK writes retained; no swap',
        cpu_painter=True, hardware_dma_qualified=False,
        g5p1_bob_services_unchanged=True, bank_draw_delegate_verified=True,
        group_sha256={i: sha256(result[i]).hexdigest() for i in (145, 248, 249)})
