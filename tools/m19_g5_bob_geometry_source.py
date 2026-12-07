# AGA_NATIVE_MIN_CPU: MC68020
"""G5 Bob geometry variants emitted from authenticated Python source.

Historical emitters are read-only source providers. Each variant is evaluated
in its own namespace, emits the entire original routine, and must preserve
all labels and lengths. Only source-recorded CMP instructions and one equal
length painter guard window are linked into the source-proven P11 group.
No disassembly, opcode search, historical module mutation, or Lib write.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path

from m68k_emit import Code

ROOT = Path(__file__).resolve().parents[1]
MAX_SIDE = 32767
MAX_COMPACT_STRIDE = 4096
# V40 bltcopy.asm uses signed MULS.W and signed Blitter modulos. A logical
# row <=32767 pixels needs <=4096 bytes; its overlap path can add one word.
# 32768-(4096+2) covers the worst negative -(pitch+transfer_bytes) modulo.
# This is conservative, not the maximum possible pitch for every rectangle.
MAX_DEST_STRIDE = 28670
P2D_NATIVE_SHA = 'b1b36ed6d5ad04d3129ca0947636b5dfa8529800f397b4bc9de01c1393018c1b'
PINS = {
    'm19_p0b_masks_emit': '718c684830333a0a18a2f7ef3e3bb11da299a9e20fe0223d70a34af1c0670bd0',
    'm19_p0b_mask020_emit': 'd4c20dce5c1e4b874ee208bf74c8a02d67e626084b2149a212c59d7833cfe732',
    'm19_p0c_checked_bank_stage_emit': 'aa77d3d7794130c52f8d3a8c4465fc40e1d1212bf812fc0c707969359d2438ac',
    'm19_p0d_bank_image_resolve_emit': 'aed1159083b423a3edec404c64f646dca2a6e4acb6dba5821340e7f149419f24',
    'm19_p0j_frame_image_preflight_emit': 'd61e4492fd8873b6c84cd960ec12d760076459135fce41ab9e6542b232e1e858',
    'm19_p0d_safe_bank_blit_emit': '42be8508d9a835c29c58797f3f4c5a2f48a5992397ed9d0fc2498c52ca02acbe',
    'm19_p0j_explicit_safe_draw_emit': '13a9b912b194e964a0d390058c916f1e551005fb2989eaaba98108a60aec882b',
    'm19_p0d_private_blit_emit': 'efb4abe90a2fbf62a2f91e373301c4d19d336247f0d7839349d1aa9c6907f204',
    'm19_p1b_hotspot_origin_emit': '99d6d19b4ac33d769e7100f74b6f45f0daee9f41542ddec699ac72b8635fd874',
    'm19_p2b_planar_orientation020_emit': 'eb5de2773d3a36fe0b0b8aa4ec42bca6ece9e9d7452df8ec222b2dcfe4b1df33',
    'm19_p2a_pair_geometry020_emit': '210a4becb0b3e0ef11eabd0ae2233c1dcd6c8553085748e7a706048cd62eb530',
    'm19_p2a_collision020_emit': 'b55eaec79fe033b9b372603c175391d956ba71d4ff44723c2490effe7f52bd3a',
    'm19_p1e_bank_repack_emit': 'a93dbc35be4293a9b9b07b05c12bdeed651517333f14ac51815c7f3df2b8eacb',
}


def once(source, old, new, count=1):
    assert source.count(old) == count, ('G5 source anchor changed', old)
    return source.replace(old, new)


def variant(name, source):
    """Change geometry only; ID/count 4096 and memory budgets stay intact."""
    if name == 'm19_p0b_masks_emit':
        return once(source, "((2,'width',4096),(4,'height',4096),(6,'depth',8))",
                    "((2,'width',32767),(4,'height',32767),(6,'depth',8))")
    if name == 'm19_p0b_mask020_emit':
        return once(source, "(('width',4096),('height',4096),('depth',8))",
                    "(('width',32767),('height',32767),('depth',8))")
    if name == 'm19_p0c_checked_bank_stage_emit':
        return once(source, "((2, 'width', 4096), (4, 'height', 4096),",
                    "((2, 'width', 32767), (4, 'height', 32767),")
    if name == 'm19_p0d_bank_image_resolve_emit':
        source = once(source, "(('width',2,4096), ('height',4,4096),",
                      "(('width',2,32767), ('height',4,32767),")
        return once(source, "('stride',8,512)", "('stride',8,4096)")
    if name == 'm19_p0j_frame_image_preflight_emit':
        source = once(source, "(('width',2,4096),('height',4,4096),",
                      "(('width',2,32767),('height',4,32767),")
        source = once(source, "('stride',8,512)", "('stride',8,4096)")
        # This historical emitter authenticates its full output internally.
        # Keep that guard with the independently emitted G5 source digest;
        # the historical digest is still required by the original emission.
        return once(source,
            "P0J_NATIVE_SHA256='a91a0b99a05811a7f333738e1327b90a90dfe1aa947ec712d4290f568b88f618'",
            "P0J_NATIVE_SHA256='3ad7937800b3bc56939e6ac5cd3eac29525951e2707aa86a825a054d5d2ed9c4'")
    if name in ('m19_p0d_safe_bank_blit_emit', 'm19_p0j_explicit_safe_draw_emit'):
        return once(source, "((12,'screen_w',4096),(16,'screen_h',4096),",
                    "((12,'screen_w',32767),(16,'screen_h',32767),")
    if name in ('m19_p1b_hotspot_origin_emit', 'm19_p2a_collision020_emit'):
        return once(source, 'MAX_SIDE = 4096', 'MAX_SIDE = 32767')
    if name in ('m19_p2b_planar_orientation020_emit', 'm19_p1e_bank_repack_emit'):
        line, = [line for line in source.splitlines()
                 if line.startswith('from m19_p0a_multi_bob_abk import ')
                 and 'MAX_SIDE' in line]
        return once(source, line, line + '\nMAX_SIDE = 32767  # isolated G5 source')
    if name == 'm19_p2a_pair_geometry020_emit':
        return once(source, "c.imm('cmp',4096,D(4));B(2,'p2a_geo_reject')",
                    "c.imm('cmp',32767,D(4));B(2,'p2a_geo_reject')", 2)
    assert name == 'm19_p0d_private_blit_emit', name
    source = once(source,
        "        c.imm('cmp', 4096, D(0)); B(2, 'reject')\n        S(D(0), name)",
        "        c.imm('cmp', 32767, D(0)); B(2, 'reject')\n        S(D(0), name)")
    source = once(source, "c.imm('cmp', 4096, D(0)); B(14, 'reject')",
                  "c.imm('cmp', 32767, D(0)); B(14, 'reject')")
    source = once(source, "c.imm('cmp', 512, D(0)); B(2, 'reject')",
        "c.imm('cmp', 28670, D(0)); B(2, 'reject')\n"
        "    c.word(0x0800); c.word(0)  # BTST #0,D0: even physical pitch\n"
        "    B(6, 'reject')")
    # Rows is read with zero extension from UWORD. Its old upper comparison
    # is redundant at 65535. Reuse its ten bytes for the eight-byte parity
    # guard above plus one NOP, preserving every external/internal label.
    return once(source, "c.imm('cmp', 4096, D(0)); B(2, 'reject')",
                "c.word(0x4e71)  # Rows already UWORD 1..65535")


def painter_marks(source):
    source = once(source, "    c.imm('cmp', 512, D(0)); B(2, 'reject')",
        "    L('_g5_pitch_window_start')\n"
        "    c.imm('cmp', 512, D(0)); B(2, 'reject')")
    return once(source, "    G('logical_h', D(1)); c.alu('cmp', D(1), 0); B(13, 'reject')",
        "    L('_g5_pitch_window_end')\n"
        "    G('logical_h', D(1)); c.alu('cmp', D(1), 0); B(13, 'reject')")


def emit_source(name, source, function):
    instances = []

    class RecordedCode(Code):
        def __init__(self):
            super().__init__()
            self.immediates = []
            instances.append(self)

        def imm(self, op, n, dst, size='l'):
            at = len(self.b)
            super().imm(op, n, dst, size)
            self.immediates.append((at, len(self.b), op, n, dst, size))

    namespace = {'__name__': '_g5_source_' + name,
                 '__file__': str(ROOT/'tools'/(name+'.py'))}
    # Execute only a SHA-pinned, repository-owned complete emitter source.
    # Imported historical modules retain their original globals and Code.
    exec(compile(source, namespace['__file__'], 'exec'), namespace)
    namespace['Code'] = RecordedCode
    raw, labels = namespace[function]()
    assert len(instances) == 1, (name, len(instances))
    assert instances[0].out() == raw
    return raw, labels, instances[0].immediates


# module, function, source entry, P2d entry, expected CMP changes outside window
SPECS = (
    ('m19_p0b_masks_emit', 'emit_mask_commands', 'mask_make_entry', 'mask_make_entry', 2),
    ('m19_p0b_mask020_emit', 'emit_mask020', 'mask_kernel', 'mask_kernel', 2),
    ('m19_p0c_checked_bank_stage_emit', 'emit_checked_bank_stage', 'checked_stage_entry', 'checked_stage_entry', 2),
    ('m19_p0d_bank_image_resolve_emit', 'emit_bank_image_resolve', 'bank_image_resolve_entry', 'bank_image_resolve_entry', 3),
    ('m19_p0j_frame_image_preflight_emit', 'emit_image_preflight', 'image_frame_preflight_entry', 'image_frame_preflight_entry', 3),
    ('m19_p0d_safe_bank_blit_emit', 'emit_safe_bank_blit', 'safe_bank_blit_entry', 'safe_bank_blit_entry', 2),
    ('m19_p0j_explicit_safe_draw_emit', 'emit_explicit_bob_draw', 'explicit_safe_blit_entry', 'explicit_safe_blit_entry', 2),
    ('m19_p0d_private_blit_emit', 'emit_private_bob_blit', 'private_bob_blit_entry', 'private_bob_blit_entry', 4),
    ('m19_p1b_hotspot_origin_emit', 'emit_hotspot_origin', 'p1b_hotspot_origin_entry', 'p1b_hotspot_origin_entry', 2),
    ('m19_p2b_planar_orientation020_emit', 'emit_planar_orientation020', 'p2b_planar_chip_prepare_entry', 'p2b_materialize_chip', 2),
    ('m19_p2a_pair_geometry020_emit', 'emit_p2a_pair_geometry020', 'p2a_pair_geometry_entry', 'p2a_pair_geometry_entry', 6),
    ('m19_p2a_collision020_emit', 'emit_collision020', 'p2a_pair_entry', 'p2a_pair_entry', 4),
    ('m19_p1e_bank_repack_emit', 'emit_bank_repack', 'bank_repack', 'edit_repack', 2),
)


def apply_geometry(bob):
    """Link source-derived geometry differences into the exact P11 Bob group."""
    from build_m19_p1e_bank_edit_in_memory import build_p1e
    from m19_p2d_bob_auto_update_emit import emit_bob_auto_update

    _, p1e = build_p1e()
    native, labels, _ = emit_bob_auto_update(p1e['context_delta'])
    assert p1e['context_delta'] == 61192 and len(native) == 53890
    assert sha256(native).hexdigest() == P2D_NATIVE_SHA
    assert len(bob) == 63342
    prefix = 60928-len(native)
    assert prefix == 7038
    output = bytearray(bob)
    occupied = set()
    edits, components = [], []
    symbols = {key: prefix+offset for key, offset in labels.items()}
    for name, function, entry, root_entry, expected in SPECS:
        original = (ROOT/'tools'/(name+'.py')).read_bytes()
        assert sha256(original).hexdigest() == PINS[name], name
        source = original.decode('utf-8')
        if name == 'm19_p0d_private_blit_emit':
            source = painter_marks(source)
        changed = variant(name, source)
        old, old_labels, old_cmp = emit_source(name, source, function)
        new, new_labels, new_cmp = emit_source(name, changed, function)
        assert len(new) == len(old) and new_labels == old_labels, name
        base = prefix+labels[root_entry]-old_labels[entry]
        symbols[entry] = base+old_labels[entry]
        if name == 'm19_p2b_planar_orientation020_emit':
            symbols['p2b_planar_orientation_entry'] = base+old_labels['p2b_planar_orientation_entry']
        ranges = []
        window = None
        if name == 'm19_p0d_private_blit_emit':
            window = (old_labels['_g5_pitch_window_start'], old_labels['_g5_pitch_window_end'])
            ranges.append((*window, 'physical pitch/parity; Rows UWORD'))
        recorded = {at: (end, op, value, dst, size)
                    for at, end, op, value, dst, size in new_cmp}
        comparisons = 0
        for at, end, op, value, dst, size in old_cmp:
            if window and window[0] <= at < window[1]:
                continue
            if old[at:end] == new[at:end]:
                continue
            assert recorded.get(at) == (end, 'cmp',
                    32767 if value == 4096 else 4096, dst, size), (name, at)
            assert op == 'cmp' and value in (4096, 512) and size == 'l'
            ranges.append((at, end, f'geometry CMP {value}->{recorded[at][2]}'))
            comparisons += 1
        assert comparisons == expected, (name, comparisons, expected)
        allowed = {i for start, stop, _ in ranges for i in range(start, stop)}
        assert all(a == b or i in allowed for i, (a, b) in enumerate(zip(old, new))), name
        assert old != new
        for start, stop, purpose in ranges:
            at, end = base+start, base+stop
            assert prefix <= at < end <= 60928
            slots = set(range(at, end))
            assert not (slots & occupied), ('overlapping G5 sources', name, at)
            occupied.update(slots)
            # Exact source instruction/window identity against BOTH the
            # complete historical source chain and the P11 candidate.
            assert native[at-prefix:end-prefix] == old[start:stop], (name, at, 'P2d')
            assert bob[at:end] == old[start:stop], (name, at, 'P11')
            output[at:end] = new[start:stop]
            edits.append(dict(source=name+'.py', offset=at, bytes=end-at,
                              purpose=purpose, old_sha256=sha256(old[start:stop]).hexdigest(),
                              new_sha256=sha256(new[start:stop]).hexdigest()))
        components.append(dict(source=name+'.py', source_sha256=PINS[name],
            variant_source_sha256=sha256(changed.encode()).hexdigest(),
            native_bytes=len(old), old_native_sha256=sha256(old).hexdigest(),
            new_native_sha256=sha256(new).hexdigest(), labels_unchanged=len(old_labels),
            group_base=base, comparisons=comparisons))
    result = bytes(output)
    assert len(result) == len(bob)
    assert all(a == b or i in occupied for i, (a, b) in enumerate(zip(bob, result)))
    assert result[60928:] == bob[60928:]  # L2 repair and the complete P11 tail
    return result, dict(
        historical_source='BYTE EXACT', native_source_sha256=P2D_NATIVE_SHA,
        source_components=components, edits=edits, symbols=symbols,
        comparisons=sum(item['comparisons'] for item in components),
        changed_bytes=sum(a != b for a, b in zip(bob, result)),
        old_bob_sha256=sha256(bob).hexdigest(), bob_sha256=sha256(result).hexdigest(),
        max_axis=MAX_SIDE, compact_stride=MAX_COMPACT_STRIDE,
        destination_stride=MAX_DEST_STRIDE, destination_stride_even=True,
        physical_rows=65535, memory_budgets_unchanged=True,
        public_labels_unchanged=True, p11_tail_unchanged=True)
