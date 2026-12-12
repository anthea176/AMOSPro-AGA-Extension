#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Bounded MC68020 CPU probes for private G6 Copper-On pointer boundaries.

Use the same pinned source/OS fixtures as the working G6 staging.
No installable binary or actual OS/DMA/Amiga execution is produced.
"""
import argparse
import gc
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from audit_ap20 import inspect, parse, token_role_issues
from compiler_relocation import unpack_ap20
from ap20_v2_island_dispatch import pc16_displacements
from test_m19_g4_sprite_bob_active_cpu import STATE, SCREEN, GFX, INTUI, AMOS
from test_m19_s3a2_public_pointer_gate_a import VIEW
from test_m19_g6_rgb4_relative_cpu import Relative, PIN, PIN_BYTES, copper_bob_cycle
import test_m19_g6_rgb4_shared_cpu as shared
import m19_g6_alpha21_on_span_source as guarded
from m19_g6_rgb4_relative_source import PIN_AT, SHA20, CORE, SPRITE

BAD = 0x03DEADBE  # even nonzero address outside all modeled OS allocations
EXPECTED_GROUPS = {36, 38, 40, CORE, SPRITE}


class OnFault(Relative):
    def on_code(self, uc, address, size, user):
        # The genuine private On wrapper resumes only AFTER RethinkDisplay.
        # This is a synthetic mutation of a modeled OS field at that boundary.
        if address == INTUI - 390 and getattr(self, "kind", None):
            result = super().on_code(uc, address, size, user)
            assert self.merge is not None
            addresses = {
                "state": AMOS + 456,
                "screen": self.get(AMOS + 456),
                "view": GFX + 34,
                "user": SCREEN + 64,
                "ucl": self.ucl + 4,
                "copins": self.coplist + 12,
                "cpr": VIEW + 4,
                "stream": self.merge[0] + 4,
                "lof": GFX + 50,
            }
            fault = self.kind
            where = addresses[fault.removesuffix("_odd")]
            assert where not in self.saved
            self.saved[where] = self.get(where)
            value = (self.saved[where] | 1) if fault.endswith("_odd") else BAD
            self.put32(where, value)
            print("G6_ON_SPAN_INJECT",fault,"at",hex(where),
                  "old",hex(self.saved[where]),"new",hex(self.get(where)),flush=True)
            self.kind = None
            return result
        return super().on_code(uc, address, size, user)


def on_fault(image, info, kind):
    with patch.object(shared, "PIN", PIN):
        m = OnFault(image, info, "runtime", 320, 256, 0x0C40)
        base = dict(m.allocations)
        original_pointer = m.os_pointer()
        m.prepare_list()
        m.saved = {}
        m.kind = kind
        m.copper_call("on")
        assert len(m.saved) == 1
        print("G6_ON_SPAN_OBSERVE",kind,"PIN",hex(m.get(PIN)),
              "altered",[(hex(p),hex(m.get(p))) for p in m.saved],flush=True)
        # CprList+4 points to the merged stream, but On does not
        # dereference that field. Its authenticity is checked by the
        # source-linked Sprite guard BEFORE any OS Sprite mutation.
        deferred = kind == "stream"
        if deferred:
            assert m.get(PIN) != 0, "On should publish the descriptors it actually reads"
            before = len(m.ext_events)
            rc = m.sprite(n=17, image=1, x=30, y=60)
            assert rc != 1 and not m.get(PIN) and len(m.ext_events) == before
            print("G6_ON_LINK_DEFERRED_REFUSAL_PASS",kind,"no OS Sprite activity",flush=True)
        else:
            # Every field directly dereferenced in On must be rejected
            # BEFORE publishing PIN, including mapped-but-odd pointers.
            assert not m.get(PIN) and m.read(PIN, 4) == bytes(4)
        for where, old in m.saved.items():
            m.put32(where, old)
        m.saved.clear()
        before = len(m.ext_events)
        rc = m.sprite(n=17, image=1, x=30, y=60)
        assert rc != 1 and not m.get(PIN) and len(m.ext_events) == before
        # On returned success and attached OS Copper. Explicit Off owns
        # its lifecycle; no private free or host-side PIN repair.
        m.copper_call("off")
        m.detached()
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.copper_blocks
        m.empty_wide()
        assert m.allocations == base and m.os_pointer() == original_pointer
        print("G6_ON_SPAN_FAIL_CLOSED_PASS", kind, "no PIN, no Sprite move,"
              " explicit OS Off/Close", flush=True)
        del m
        gc.collect()


def prefix_drift(image, info):
    with patch.object(shared, "PIN", PIN):
        m = OnFault(image, info, "runtime", 320, 256, 0x0C40)
        base = dict(m.allocations)
        m.prepare_list()
        m.copper_call("on")
        m.receipt()
        stream = m.merge[1]
        old = m.read(stream + 4 * 558, 4 * 9)
        # Reconstruct a different but bounded OS fusion: one extra
        # intermediary word immediately before the user Copper sequence,
        # with all old user words still present, now shifted by one.
        m.uc.mem_write(stream + 4 * 559, old)
        m.put32(stream + 4 * 558, 0x01000000)
        before = len(m.ext_events)
        rc = m.sprite(n=17, image=1, x=30, y=60)
        assert rc != 1 and not m.get(PIN) and len(m.ext_events) == before
        m.uc.mem_write(stream + 4 * 558, old)
        # A restored word sequence cannot resurrect a revoked receipt.
        assert m.sprite(n=17, image=1, x=30, y=60) != 1
        m.copper_call("off")
        m.detached()
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.copper_blocks
        m.empty_wide()
        assert m.allocations == base
        print("G6_PREFIX_SHIFT_FAIL_CLOSED_PASS shifted OS merge,"
              " no Sprite activity; general merge NOT supported", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", type=Path, required=True)
    parser.add_argument("--reference-alpha14", type=Path, required=True)
    parser.add_argument("--candidate-alpha20", type=Path, required=True)
    args = parser.parse_args()
    alpha20 = args.candidate_alpha20.read_bytes()
    assert sha256(alpha20).hexdigest() == SHA20
    with TemporaryDirectory(prefix="g6_on_span_") as folder:
        image, info, _ = guarded.build(args.vasm.resolve(),
                                       args.reference_alpha14.resolve(),
                                       alpha20, Path(folder))
        tokens, groups, title = unpack_ap20(image)
        old_tokens, old_groups, _ = unpack_ap20(alpha20)
        assert tokens == old_tokens and len(groups) == 257
        changed = {i for i, (x, y) in enumerate(zip(groups, old_groups)) if x != y}
        assert changed == EXPECTED_GROUPS, changed
        assert len(groups[CORE]) - PIN_AT + info["g6_delta"] <= 2048
        assert pc16_displacements(groups) == pc16_displacements(old_groups)
        audit = inspect(parse(image))
        assert not audit["issues"] and not token_role_issues(audit["tokens"])
        print("G6_ON_SPAN_PRIVATE_SOURCE", len(image),
              sha256(image).hexdigest(), "native budget",
              len(groups[CORE]) - PIN_AT + info["g6_delta"],
              "AP20 groups", sorted(changed), flush=True)
        with patch.object(shared, "PIN", PIN):
            copper_bob_cycle(image, info, "runtime", 320, 256, 0x0C40)
        for kind in ("state", "screen", "view", "user", "ucl",
                     "copins", "cpr", "stream", "lof", "state_odd", "screen_odd"):
            on_fault(image, info, kind)
        prefix_drift(image, info)
    print("G6_ON_SPAN_CPU_PASS 1 Copper+Bob baseline, 11 pointer/link fault probes,"
          " 1 shifted-prefix refusal; OS/DMA races and Gates B/C/D NOT RUN;"
          " no installable artifact", flush=True)


if __name__ == "__main__":
    main()
