#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""One complete G6 alpha.21 source-linked MC68020/AP20 integration test.

Uses real native On/Off/Close/End, Sprite, Bob and Swap in one CPU.
Only OS calls and merge are modeled, never hardware or AMOS B/C/D.
An optional test-only image is exported AFTER these tests pass.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from unicorn.m68k_const import UC_M68K_REG_A1, UC_M68K_REG_D0, UC_M68K_REG_D1
from audit_ap20 import parse, inspect, token_role_issues
from compiler_relocation import unpack_ap20
from ap20_v2_island_dispatch import pc16_displacements
from m19_g6_alpha21_integrated_source import build
from m19_g6_rgb4_relative_source import CORE, SPRITE, PIN_AT, SHA20
from test_m19_g6_rgb4_relative_cpu import PIN
from test_m19_g6_alpha21_merge_topology_cpu import AlternativeOSMerge
from test_m19_g4_sprite_bob_active_cpu import STATE
from test_m19_s1p1c_amos_bank_commit import EXEC
import test_m19_g6_rgb4_shared_cpu as shared


class Integrated(AlternativeOSMerge):
    """Model the TWO real Exec services used by the new native snapshot.

    The test never writes PIN or mirror metadata. Native MC68020 executes
    the copy, comparison, pointer lifetime and FreeMem idempotence.
    """
    def __init__(self, image, info, kind, placement):
        self.mirror_allocs = {}
        self.mirror_created = 0
        self.mirror_freed = 0
        self.mirror_fail = False
        super().__init__(image, info, kind, placement)

    def on_code(self, uc, address, size, user):
        if getattr(self, "shared_ready", False):
            if address == EXEC-198 and self.in_copper:
                amount = uc.reg_read(UC_M68K_REG_D0)
                flags = uc.reg_read(UC_M68K_REG_D1)
                if flags == 0 and 12 <= amount <= 6138:
                    ptr = 0
                    if not self.mirror_fail:
                        ptr = self.allocate_copper(amount, "G6Mirror")
                        self.mirror_allocs[ptr] = amount
                        self.mirror_created += 1
                    self.volatile(uc, ptr)
                    return
            if address == EXEC-210:
                addr = uc.reg_read(UC_M68K_REG_A1)
                if addr in self.mirror_allocs:
                    amount = uc.reg_read(UC_M68K_REG_D0)
                    assert amount == self.mirror_allocs.pop(addr), (
                        "native FreeMem size mismatch", amount)
                    self.release_copper(addr, "G6Mirror")
                    self.mirror_freed += 1
                    self.volatile(uc, 0)
                    return
        return super().on_code(uc, address, size, user)

    def mirror_verified(self):
        self.receipt()  # exact original 32-byte PIN contract unchanged
        ptr = self.get(PIN+32)
        count = self.word(self.coplist+28)
        assert count >= 2 and count <= 1023
        assert ptr and self.mirror_allocs[ptr] == count*6
        assert self.get(PIN+36) == count*6
        assert self.read(ptr, count*6) == self.read(self.data, count*6)
        assert self.mirror_created == self.mirror_freed+1
        return ptr

    def cleared(self):
        assert self.get(PIN) == self.get(PIN+32) == self.get(PIN+36) == 0
        assert not self.mirror_allocs
        assert self.mirror_created == self.mirror_freed


def full_lifecycle(image, info, kind, placement):
    with patch.object(shared, "PIN", PIN):
        m = Integrated(image, info, kind, placement)
        base = dict(m.allocations)
        pointer = m.os_pointer()
        m.prepare_list()
        m.copper_call("on")
        m.mirror_verified()
        before = m.read(PIN, 32)
        assert m.sprite(n=17, image=1, x=30, y=60) == 1
        m.published(2, 1, 30, 60)
        # Multiple calls on same resource, not a single-byte entrance probe.
        for x in (31, 32, 33):
            assert m.sprite(n=17, image=1, x=x, y=60+x-30) == 1
            m.published(2, 1, x, 60+x-30)
        assert m.read(PIN, 32) == before
        # The Bobs/Swap path remains executable on the same AP20 image.
        if kind == "baseline":
            assert m.bob_token("aga swap") == 1
            assert m.sprite(n=17, image=1, x=34, y=65) == 1
            m.published(2, 1, 34, 65)
        assert m.off(17) == 1
        # The original OS Off and native snapshot release operate together.
        m.copper_call("off")
        m.detached()
        m.cleared()
        assert m.sprite(n=17, image=1, x=30, y=60) == 1
        m.published(2, 1, 30, 60)
        assert m.off(17) == 1
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.ext and not m.copper_blocks
        m.empty_wide()
        assert m.allocations == base and m.os_pointer() == pointer
        print("G6_ALPHA21_INTEGRATED_LIFECYCLE_PASS", placement, kind,
              "native On/Sprite/Swap/Off/Close + owned heap cleaned", flush=True)


def valid_drift(image, info, placement):
    with patch.object(shared, "PIN", PIN):
        m = Integrated(image, info, "baseline", placement)
        base = dict(m.allocations)
        m.prepare_list()
        m.copper_call("on")
        ptr = m.mirror_verified()
        loc = m.data+10
        original = m.word(loc)
        assert original == 0xF00
        m.put16(loc, 0xF01)
        before = len(m.ext_events)
        assert m.sprite(n=17, image=1, x=30, y=60) != 1
        assert not m.get(PIN) and len(m.ext_events) == before
        # Snapshot is not prematurely released on a Sprite rejection.
        assert m.get(PIN+32) == ptr and ptr in m.mirror_allocs
        m.put16(loc, original)
        assert m.sprite(n=17, image=1, x=30, y=60) != 1
        assert not m.get(PIN) and len(m.ext_events) == before
        m.copper_call("off")
        m.detached()
        m.cleared()
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.copper_blocks and not m.ext
        m.empty_wide()
        assert m.allocations == base
        print("G6_ALPHA21_INTEGRATED_VALID_RGB4_DRIFT_REFUSED_PASS",
              placement, "F00->F01 sticky, zero OS Sprite writes", flush=True)


def allocation_failure(image, info, placement):
    with patch.object(shared, "PIN", PIN):
        m = Integrated(image, info, "baseline", placement)
        base = dict(m.allocations)
        m.prepare_list()
        m.mirror_fail = True
        m.copper_call("on")
        assert not m.get(PIN) and not m.mirror_allocs
        before = len(m.ext_events)
        assert m.sprite(n=17, image=1, x=30, y=60) != 1
        assert len(m.ext_events) == before
        m.mirror_fail = False
        m.copper_call("off")
        m.detached()
        m.cleared()
        # Successful retry with real On, after cleanup.
        m.prepare_list()
        m.copper_call("on")
        m.mirror_verified()
        assert m.sprite(n=17, image=1, x=30, y=60) == 1
        m.published(2, 1, 30, 60)
        assert m.off(17) == 1
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.copper_blocks and not m.ext
        m.cleared()
        m.empty_wide()
        assert m.allocations == base
        print("G6_ALPHA21_INTEGRATED_ALLOC_FAIL_RECOVERY_PASS", placement,
              "no published PIN, Close frees private snapshot", flush=True)


def close_abort(image, info, placement):
    with patch.object(shared, "PIN", PIN):
        m = Integrated(image, info, "baseline", placement)
        base = dict(m.allocations)
        m.prepare_list()
        m.copper_call("on")
        m.mirror_verified()
        m.close_ok = False
        m.bob_token("aga screen close")
        assert m.get(STATE) and not m.get(PIN)
        assert not m.mirror_allocs and m.mirror_freed == 1
        assert m.sprite(n=17, image=1, x=30, y=60) != 1
        m.close_ok = True
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.copper_blocks
        m.cleared()
        m.empty_wide()
        assert m.allocations == base
        print("G6_ALPHA21_INTEGRATED_CLOSE_ABORT_RECOVERY_PASS", placement,
              "failed Close cannot reuse old publication", flush=True)


def check_binary(image, info, alpha20):
    assert sha256(alpha20).hexdigest() == SHA20
    toks, parts, _ = unpack_ap20(image)
    original, old_parts, _ = unpack_ap20(alpha20)
    assert toks == original and len(parts) == len(old_parts) == 257
    changed = {i for i, (new, old) in enumerate(zip(parts, old_parts))
               if new != old}
    assert changed == {36, 38, 40, CORE, SPRITE}, changed
    growth = len(parts[CORE]) - PIN_AT + info["g6_delta"]
    assert growth == info["g6_total_growth"] and growth <= 2048
    assert pc16_displacements(parts) == pc16_displacements(old_parts)
    assert len(parts[CORE]) <= 65534
    audit = inspect(parse(image))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    print("G6_ALPHA21_INTEGRATED_AP20_PASS", len(image),
          sha256(image).hexdigest(), "growth", growth, "reserve", 2048-growth,
          "groups", sorted(changed), "PC16/ABI PASS", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", type=Path, required=True)
    parser.add_argument("--reference-alpha14", type=Path, required=True)
    parser.add_argument("--candidate-alpha20", type=Path, required=True)
    parser.add_argument("--export-preview", type=Path)
    args = parser.parse_args()
    alpha20 = args.candidate_alpha20.read_bytes()
    with TemporaryDirectory(prefix="g6_alpha21_integrated_") as folder:
        image, info, _ = build(args.vasm.resolve(),
                               args.reference_alpha14.resolve(), alpha20,
                               Path(folder))
        check_binary(image, info, alpha20)
        for placement in ("runtime", "direct"):
            for kind in ("baseline", "repeat_bplcon3",
                         "repeat_user_wait", "interleave_user_move"):
                full_lifecycle(image, info, kind, placement)
            valid_drift(image, info, placement)
            allocation_failure(image, info, placement)
            close_abort(image, info, placement)
        print("G6_ALPHA21_INTEGRATED_CPU_DONE 14 complete scenarios,"
              " real MC68020 code, OS only modeled; Gates B/C/D NOT RUN",
              flush=True)
        if args.export_preview:
            args.export_preview.parent.mkdir(parents=True, exist_ok=True)
            args.export_preview.write_bytes(image)
            receipt = (str(len(image)) + " bytes; sha256 "
                       + sha256(image).hexdigest() + "\n"
                       + "TEST ONLY; source-linked G6 alpha.21; OS/DMA B/C/D not qualified\n")
            args.export_preview.with_suffix(".sha256.txt").write_text(receipt)
            print("G6_ALPHA21_PREVIEW_WRITTEN", args.export_preview, flush=True)


if __name__ == "__main__":
    main()
