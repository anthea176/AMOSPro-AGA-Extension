#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G4 P10: public Sprite creation, public Close, native End and LIFE.

Run against the image and authenticated model_info already built by P9.
Close enters the current AP20 token, including the native Bob wrappers;
End enters the original callback authenticated from the CORE initializer.
The Sprite unit is replaced with ILLEGAL before either teardown, proving
that the relocated standalone LIFE group owns retirement and reclamation.
CPU placement and AmigaOS models only; no AMOS B/C/D or installed change.
"""
from __future__ import annotations

import gc
from collections import Counter
from struct import pack, unpack_from

from unicorn import UC_HOOK_CODE

from audit_ap20 import walk_tokens
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import RBSR, unpack_ap20
from m19_p2d_bob_auto_update_emit import emit_bob_auto_update
from m19_p0c_program_end_bridge_emit import AGA_END_OFF, END_SIGNATURE
from m19_p0c_screen_close_bridge_emit import (
    AGA_STATE_OFFSET, AGA_CLOSE_ENTRY_OFFSET, CLOSE_SIGNATURE,
)
from test_m19_g4_sprite_public_api_cpu import G4Public
from test_m19_s1p1c_amos_bank_commit import CODE, EXEC
from test_m19_s1p2i_gate_a import GROUP, STATE, IDLE
from test_m19_s2d_public_display_gate_a import GFX
from test_m19_s3a2_public_pointer_gate_a import CHANNELS


CLOSE_STEPS = (
    'b8_b7_close_trampoline_entry',
    'b7m2_close_reset_entry',
    'relay_reset_entry',
    'guarded_close_entry',
    'screen_close_bridge_entry',
    'screen_preclose_entry',
    'registry_close_entry',
)
CLOSE_EPILOGUES = ('p2b_close_return', 'p2d_close')
PUBLIC_BOB_BASE = 0x43000000


def entry_receipt(image, info):
    """Reject drift before using a legacy offset or a current public token."""
    tokens, parts, _ = unpack_ap20(image)
    core = parts[info['core_group']]
    assert core.startswith(DISPATCH_V2)
    # These source-owned constants are also checked by the historical
    # Close builders. Derive State and End again from the initializer,
    # rather than treating the inherited fixture offsets as provenance.
    assert core[0x2c:0x2e] == bytes.fromhex('41fa')
    assert core[0x30:0x34] == bytes.fromhex('2b4801c8')
    assert 0x2e + unpack_from('>h', core, 0x2e)[0] == AGA_STATE_OFFSET
    assert GROUP + AGA_STATE_OFFSET == STATE
    assert core[0x34:0x40] == bytes.fromhex('41fa00242b4801cc2b4801d0')
    assert 0x36 + unpack_from('>h', core, 0x36)[0] == AGA_END_OFF
    for offset, signature in (
        (AGA_CLOSE_ENTRY_OFFSET, CLOSE_SIGNATURE),
        (AGA_END_OFF, END_SIGNATURE),
    ):
        assert unpack_from('>3I', core, offset) == signature

    rows = list(walk_tokens(tokens))
    sprite, = [r for r in rows if r['name'] == 'aga sprite'
               and r['signature'] == '00,0,0,0']
    sprite_stub = parts[sprite['function']]
    assert sprite_stub[:2] == RBSR
    assert unpack_from('>H', sprite_stub, 2)[0] == info['sprite_group']
    close, = [r for r in rows if r['name'] == 'aga screen close']
    assert close['signature'] == 'I'
    close_index = close['instruction']
    stub = parts[close_index]
    assert len(stub) == 8 and stub[:2] == RBSR and stub[6:] == b'\x4e\x75'
    group, offset = unpack_from('>HH', stub, 2)
    # Resolve this group from the actual public token, independently of
    # Mixed's Sprite-to-Bob collision-tail metadata. A stale embedded
    # relocation must neither select this Close unit nor be hidden by it.
    assert 0 < group < len(parts) and parts[group].startswith(DISPATCH_V2)
    assert not any(parts[group][i:i + 2] == RBSR
                   for i in range(0, len(parts[group]) - 1, 2))

    # Source emission is an entry receipt only, not a reconstruction of
    # the candidate. Execute the candidate bytes, never this receipt.
    # The delivered P2b source redirects B8's original MOVEM epilogue
    # through p2b_close_return; P2d then chains its auto-update teardown.
    # The final emitter preserves that exact source ancestry. Comparing
    # the early B8 emitter would incorrectly reject the qualified bytes.
    source, labels, _ = emit_bob_auto_update(info['bob_context_delta'])
    prefix = info['bob_prefix']
    first = labels['b8_b7_close_trampoline_entry']
    last = labels['b8_b7_end_trampoline_entry']
    assert len(DISPATCH_V2) + offset == prefix + first
    assert parts[group][prefix + first:prefix + last] == source[first:last]
    for label in (*CLOSE_STEPS, *CLOSE_EPILOGUES):
        at = labels[label]
        assert parts[group][prefix + at:prefix + at + 16] == source[at:at + 16], label
    sites = {label: prefix + labels[label]
             for label in (*CLOSE_STEPS, *CLOSE_EPILOGUES)}
    print('G4_LIFECYCLE_ENTRY_RECEIPT_PASS',
          'Sprite4-token', sprite['function'], 'Close-token', close_index,
          'Close-Bob', group, 'collision-metadata-Bob', info['bob_group'],
          'CORE', info['core_group'],
          'LIFE', info['lifecycle_group'], 'End-header', hex(AGA_END_OFF),
          flush=True)
    return parts, close_index, group, offset, sites


class G4Lifecycle(G4Public):
    """Add public Close placement and entry witnesses to the intact OS model."""

    def __init__(self, image, info, placement, width, receipt, chain_len=0):
        layout = 'runtime' if placement == 'runtime' else 'compiled'
        super().__init__(image, info, layout, width, 40, placement,
                         chain_len=chain_len)
        parts, index, bob, offset, sites = receipt
        # The CPU is already UC_CPU_M68K_M68020. Its Exec AttnFlags is
        # needed by the genuine Bob Close wrapper's native CPU guard.
        self.put16(EXEC + 0x128, self.word(EXEC + 0x128) | 2)
        # A separate exact native group prevents the collision fixture's
        # modeled Bob callbacks from intercepting public Screen Close.
        # This unit has no embedded AP20 RBSR sites (receipt above); its
        # internal branches and source-derived CORE calls need no patch.
        self.public_bob_base = PUBLIC_BOB_BASE
        self.uc.mem_map(PUBLIC_BOB_BASE - 0x10000, 0x30000)
        self.uc.mem_write(PUBLIC_BOB_BASE, parts[bob])
        assert self.read(PUBLIC_BOB_BASE, len(parts[bob])) == parts[bob]
        if layout == 'runtime':
            assert index < bob
            pc = PUBLIC_BOB_BASE - sum(map(len, parts[index:bob]))
            displacement = PUBLIC_BOB_BASE - (pc + 2)
            assert -32768 <= displacement <= 32767
            stub = pack('>Hh', 0x6100, displacement) + parts[index][4:]
        else:
            # Private harness slot, outside all existing Sprite stubs.
            pc = CODE - 0x800
            stub = pack('>HIH', 0x4eb9, PUBLIC_BOB_BASE, offset) + b'\x4e\x75'
        assert not CODE <= pc < CODE + len(self.code)
        self.uc.mem_write(pc, stub)
        self.uc.ctl_remove_cache(pc, pc + len(stub))
        self.public_close_pc = pc
        self.close_trace = []
        entries = {
            'public-close-token': pc,
            'core-close': GROUP + AGA_CLOSE_ENTRY_OFFSET,
            'core-end': GROUP + AGA_END_OFF,
            **{name: PUBLIC_BOB_BASE + at for name, at in sites.items()},
        }
        for name, entry in entries.items():
            self.uc.hook_add(UC_HOOK_CODE, self.entry_visit,
                             user_data=name, begin=entry, end=entry)

    def entry_visit(self, _uc, _address, _size, name):
        self.close_trace.append(name)

    def shutdown(self, end=False):
        # No replacement of any native wrapper, reset, preclose or LIFE.
        pc = GROUP + AGA_END_OFF if end else self.public_close_pc
        result = self.invoke_any(pc, legacy=True)
        assert self.read(self.life_start, len(self.life_bytes)) == self.life_bytes
        return result

    def remove_sprite_code(self):
        assert len(self.code) % 2 == 0
        self.uc.mem_write(CODE, b'\x4a\xfc' * (len(self.code) // 2))
        self.uc.ctl_remove_cache(CODE, CODE + len(self.code))


def populate(m, profile):
    """All creation goes through the actual four-argument AP20 function."""
    if profile == 'empty':
        assert not m.named and not m.ext_events
        return 0, set()
    x, y = m.screen_w - 80, m.screen_h - 40
    if profile == 'mixed':
        entries = ((17, 1, 2), (42, 7, 4), (63, 5, 6))
        owned = {2, 4, 5, 6}
    else:
        assert profile == 'all-channels'
        entries = ((17, 7, 2), (42, 7, 4), (63, 7, 6), (1, 11, 1))
        owned = set(CHANNELS)
    pointer = m.os_pointer()
    for n, ident, channel in entries:
        assert m.sprite(n=n, image=ident, x=x + channel, y=y) == 1, (
            m.case_label, 'Sprite4', n, ident, channel)
        m.published(channel, ident, x + channel, y)
        assert m.os_pointer() == pointer
    assert m.get(m.root()) == len(entries)
    assert {c for c in CHANNELS if m.read(GFX + 166, 1)[0] & (1 << c)} == owned
    m.owned()
    return len(entries), owned


def shutdown_case(image, info, receipt, placement, end, width,
                  geometry, colors, profile):
    m = G4Lifecycle(image, info, placement, width, receipt,
                    chain_len=2 if profile == 'all-channels' else 0)
    m.screen_geometry(*geometry, colors=colors)
    m.case_label = ('G4-P10-lifecycle', placement, 'End' if end else 'Close',
                    width, geometry, colors, profile)
    pointer = m.os_pointer()
    original_bank = m.bank(29)
    count, owned = populate(m, profile)
    assert m.bob_visits == 0
    live = set(m.temp_live)
    before_frees = len(m.temp_frees)
    before_ext = len(m.ext_events)
    allocations = (len(m.temp_allocs), m.ext_allocs)
    m.remove_sprite_code()
    m.life_visits.clear()
    m.close_trace.clear()
    m.shutdown(end)
    assert m.bob_visits == 0, (m.case_label, 'modeled Bob collision callback')

    assert m.get(STATE) == 0, (m.case_label, 'screen still open', m.close_trace)
    assert m.life_visits == [0, 4] * count, (m.case_label, m.life_visits)
    if end:
        assert m.close_trace == ['core-end'], (m.case_label, m.close_trace)
    else:
        assert m.close_trace == ['public-close-token', *CLOSE_STEPS,
                                 'core-close', *CLOSE_EPILOGUES], (
            m.case_label, m.close_trace)
    released = [event[1] for event in m.ext_events[before_ext:]
                if event[0] == 'release']
    assert Counter(released) == Counter(owned), (m.case_label, released, owned)
    assert set(m.temp_frees[before_frees:]) == live
    assert len(m.temp_frees) - before_frees == len(live)
    assert m.ext_frees == m.ext_allocs
    assert (len(m.temp_allocs), m.ext_allocs) == allocations
    m.empty_wide()
    assert m.bank(29) == original_bank
    # Channel 0, its soft reservation and the foreign VP chain are the
    # protected OS-pointer witness. CloseScreen legitimately changes the
    # active View and LOF/SHF globals, which are checked separately below.
    assert m.os_pointer() == pointer
    assert (m.get(GFX + 34), m.get(GFX + 50), m.get(GFX + 54)) == (0, IDLE, IDLE)
    assert m.sprite_calls.count('close') == 1

    # The same entry may be invoked again after successful teardown.
    # Public Close's reset guard returns before CORE once Screen is zero.
    # Neither route may re-enter LIFE, free twice or call CloseScreen again.
    closed = (tuple(m.temp_frees), tuple(m.ext_events), m.ext_frees,
              tuple(m.sprite_calls), tuple(m.close_resources), m.os_pointer())
    m.life_visits.clear()
    m.close_trace.clear()
    m.shutdown(end)
    assert m.bob_visits == 0, (m.case_label, 'modeled Bob collision callback')
    assert m.get(STATE) == 0 and not m.life_visits
    assert m.close_trace == (['core-end'] if end else [
        'public-close-token', *CLOSE_STEPS[:3], *CLOSE_EPILOGUES]), (
            m.case_label, m.close_trace)
    assert closed == (tuple(m.temp_frees), tuple(m.ext_events), m.ext_frees,
                       tuple(m.sprite_calls), tuple(m.close_resources), m.os_pointer())
    m.empty_wide()
    assert m.bank(29) == original_bank
    print('G4_PUBLIC_SPRITE_LIFECYCLE_MC68020_CASE_PASS', m.case_label,
          'objects', count, 'LIFE-retire/reclaim', 2 * count,
          'Sprite-unit-unavailable', 'second-close-idempotent', flush=True)
    del m
    gc.collect()
    return 1


def run(image, info):
    """Execute a targeted 18-case matrix without rebuilding the AP20 image."""
    receipt = entry_receipt(image, info)
    G4Lifecycle.SOURCE_SYMBOLS = info['source_symbols']
    count = 0
    # Each placement exercises both geometries and both teardown routes;
    # all-channel cases also prove conditional channel 1 ownership and a
    # preserved foreign ViewPort chain. This is not a full mode product.
    for placement, end, width, geometry, colors in (
        ('runtime', False, 32, (352, 288), 16),
        ('runtime', True, 64, (640, 480), 256),
        ('direct', False, 64, (640, 480), 256),
        ('direct', True, 16, (352, 288), 16),
        ('relay', False, 16, (352, 288), 16),
        ('relay', True, 32, (640, 480), 256),
    ):
        for profile in ('empty', 'mixed', 'all-channels'):
            count += shutdown_case(image, info, receipt, placement, end,
                                   width, geometry, colors, profile)
    assert count == 18
    print('G4_PUBLIC_SPRITE_LIFECYCLE_MC68020_PASS', count,
          'AP20-Close-through-Bob; native-End; CORE-to-LIFE',
          'OS MODELED; AMOS B/C/D NOT RUN', flush=True)
    return count
