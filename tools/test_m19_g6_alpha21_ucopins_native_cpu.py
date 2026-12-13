#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Bounded G6 UCopIns VASM CPU experiment, with documented negative witnesses.

Rebuilds pinned sources twice in PRIVATE RAM. The "known palette" build is
a TEST FIXTURE ASSUMPTION, not an actual AmigaOS state acquisition. The
unknown-context build must reject even a valid Copper list. No installable
Lib, no OS/DMA ownership proof, no historical G4 regression rerun.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from m19_g6_alpha21_ucopins_native_source import build
from m19_g6_rgb4_relative_source import CORE, SPRITE, PIN_AT, SHA20
from test_m19_g6_rgb4_relative_cpu import PIN
from test_m19_g6_alpha21_merge_topology_cpu import AlternativeOSMerge
from test_m19_g4_sprite_bob_active_cpu import STATE
from audit_ap20 import parse, inspect, token_role_issues
from compiler_relocation import unpack_ap20
from ap20_v2_island_dispatch import pc16_displacements
import test_m19_g6_rgb4_shared_cpu as shared


def scenario(image, info, assumed_profile, kind, placement):
    with patch.object(shared, "PIN", PIN):
        m = AlternativeOSMerge(image, info, kind, placement)
        base = dict(m.allocations)
        pointer = m.os_pointer()
        m.prepare_list()
        m.copper_call("on")
        m.receipt()
        before = len(m.ext_events)
        rc = m.sprite(n=17, image=1, x=30, y=60)
        if assumed_profile:
            assert rc == 1, (kind, placement, rc, m.get(PIN))
            m.published(2, 1, 30, 60)
            assert m.off(17) == 1
        else:
            assert rc != 1 and not m.get(PIN) and len(m.ext_events) == before, (
                kind, placement, rc, m.get(PIN))
            assert m.sprite(n=17, image=1, x=31, y=61) != 1
            assert not m.get(PIN) and len(m.ext_events) == before
        m.copper_call("off")
        m.detached()
        # The original no-Copper Sprite path must remain functional,
        # including after a denied G6 Copper transaction.
        assert m.sprite(n=17, image=1, x=30, y=60) == 1
        m.published(2, 1, 30, 60)
        assert m.off(17) == 1
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.copper_blocks and not m.ext
        m.empty_wide()
        assert m.allocations == base and m.os_pointer() == pointer
        print("G6_UCOPINS_NATIVE_TOPOLOGY_PASS", placement, kind,
              "fixture profile" if assumed_profile else "unknown profile denied",
              "OS model clean", flush=True)


def invalid_source(image, info, kind):
    with patch.object(shared, "PIN", PIN):
        m = AlternativeOSMerge(image, info, "baseline", "runtime")
        base = dict(m.allocations)
        m.prepare_list()
        m.copper_call("on")
        m.receipt()
        if kind == "color21":
            ptr, value = m.data + 8, 0x1AA
        elif kind == "bad_wait":
            ptr, value = m.data + 2, 256
        elif kind == "broken_cend":
            ptr, value = m.data + 6 * (m.word(m.coplist + 28) - 1), 2
        elif kind == "short_count":
            ptr, value = m.coplist + 28, 1
        else:
            raise AssertionError(kind)
        orig = m.word(ptr)
        m.put16(ptr, value)
        before = len(m.ext_events)
        rc = m.sprite(n=17, image=1, x=30, y=60)
        assert rc != 1 and not m.get(PIN) and len(m.ext_events) == before, kind
        m.put16(ptr, orig)
        assert m.sprite(n=17, image=1, x=30, y=60) != 1
        assert not m.get(PIN)
        m.copper_call("off")
        m.detached()
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.copper_blocks and not m.ext
        m.empty_wide()
        assert m.allocations == base
        print("G6_UCOPINS_NATIVE_INVALID_REFUSAL_PASS", kind, flush=True)


def valid_content_drift_witness(image, info):
    """Measure an IMPORTANT unresolved safety property; don't hide a gap.

    This probes a valid RGB4 value change AFTER Copper On, without
    reconstructing OS LOF. A pure format check cannot detect that change.
    If accepted, the fixture proves why format validity is not sufficient.
    """
    with patch.object(shared, "PIN", PIN):
        m = AlternativeOSMerge(image, info, "baseline", "runtime")
        base = dict(m.allocations)
        m.prepare_list()
        m.copper_call("on")
        m.receipt()
        ptr = m.data + 10
        original = m.word(ptr)
        assert original == 0xF00
        m.put16(ptr, 0xF01)
        before = len(m.ext_events)
        rc = m.sprite(n=17, image=1, x=30, y=60)
        accepted = rc == 1
        if accepted:
            m.published(2, 1, 30, 60)
            assert m.off(17) == 1
        else:
            assert len(m.ext_events) == before and not m.get(PIN)
        m.put16(ptr, original)
        m.copper_call("off")
        m.detached()
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.copper_blocks and not m.ext
        m.empty_wide()
        assert m.allocations == base
        print("G6_UCOPINS_NATIVE_VALID_RGB4_DRIFT",
              "UNSAFE_ACCEPTED" if accepted else "REJECTED",
              "content-stability OS/DMA NOT QUALIFIED", flush=True)
        return accepted


def verify_image(image, info, alpha20, simulated):
    assert sha256(alpha20).hexdigest() == SHA20
    toks, parts, _ = unpack_ap20(image)
    old_toks, old_parts, _ = unpack_ap20(alpha20)
    assert toks == old_toks and len(parts) == len(old_parts) == 257
    changed = {i for i, (x, y) in enumerate(zip(parts, old_parts)) if x != y}
    assert changed == {36, 38, 40, CORE, SPRITE}, changed
    budget = len(parts[CORE]) - PIN_AT + info["g6_delta"]
    assert budget <= 2048, ("NATIVE_BUDGET_EXCEEDED", budget)
    assert pc16_displacements(parts) == pc16_displacements(old_parts)
    assert len(parts[CORE]) <= 65534
    audit = inspect(parse(image))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    print("G6_UCOPINS_NATIVE_IMAGE", "fixture" if simulated else "unknown",
          len(image), sha256(image).hexdigest(), "budget", budget,
          "reserve", 2048-budget, "AP20 groups", sorted(changed),
          "PC16/ABI PASS", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", type=Path, required=True)
    parser.add_argument("--reference-alpha14", type=Path, required=True)
    parser.add_argument("--candidate-alpha20", type=Path, required=True)
    args = parser.parse_args()
    alpha20 = args.candidate_alpha20.read_bytes()
    assert sha256(alpha20).hexdigest() == SHA20
    gaps = []
    with TemporaryDirectory(prefix="g6_ucopins_native_") as folder:
        root = Path(folder)
        for simulated in (False, True):
            work = root / ("fixture" if simulated else "unknown")
            work.mkdir()
            image, info, _ = build(args.vasm.resolve(),
                                   args.reference_alpha14.resolve(),
                                   alpha20, work,
                                   simulated_palette_profile=simulated)
            verify_image(image, info, alpha20, simulated)
            for placement in ("runtime", "direct"):
                for kind in ("baseline", "repeat_bplcon3",
                             "repeat_user_wait", "interleave_user_move"):
                    scenario(image, info, simulated, kind, placement)
            if simulated:
                for kind in ("color21", "bad_wait", "broken_cend",
                             "short_count"):
                    invalid_source(image, info, kind)
                if valid_content_drift_witness(image, info):
                    gaps.append("valid RGB4 source changed after On was accepted")
    if gaps:
        print("G6_UCOPINS_NATIVE_SAFETY_BLOCKED", gaps,
              "This is a diagnostic CPU witness, NOT Gate A approval",
              flush=True)
    print("G6_UCOPINS_NATIVE_PROTOTYPE_DONE 16 topology cases, 4 corruptions,"
          " 1 valid-value drift witness; OS and DMA unresolved;"
          " no installable artifact, B/C/D NOT RUN", flush=True)


if __name__ == "__main__":
    main()
