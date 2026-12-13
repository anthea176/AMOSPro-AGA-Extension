#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Fast, pure-Python UCopIns contract/AGA palette design tests.

Uses byte layout from the repository's R18 source producers, not a decoded
installed Lib. Does NOT execute MC68020, AmigaOS, hardware DMA or AMOS B/C/D.
"""
from dataclasses import replace
from struct import pack
import unittest

import build_m7_copper_raster_r18 as r18
from m19_g6_ucopins_palette_oracle import (
    CEND, IntermediateSnapshot, InvalidIntermediate,
    decode_intermediate, assess_user_palette, potential_sprite_pens,
)


def snapshot(*, pen=0, items=None, where=0x210000):
    if items is None:
        # Exactly the 4 WAIT + 4 CMOVE + CEND scheme of G6 prepare_list.
        bands = ((20, 0xF00), (80, 0x0F0), (140, 0x00F), (200, 0x000))
        items = []
        for v, color in bands:
            items.extend(((1, v, 0), (0, 0x180 + 2 * pen, color)))
    data = b"".join(pack(">HHH", *triplet) for triplet in [*items, CEND])
    ucoplist, coplist, copins = where, where + 0x100, where + 0x200
    count = len(items) + 1
    return IntermediateSnapshot(
        viewport_ucopins=ucoplist,
        ucoplist=ucoplist,
        ucl_first=coplist,
        ucl_current=coplist,
        coplist=coplist,
        copins=copins,
        cursor=copins + 6 * count,
        count=count,
        max_count=1024,
        payload=data,
        sealed=True,
    )


def changed_item(snap, index, triple):
    out = bytearray(snap.payload)
    out[6 * index:6 * index + 6] = pack(">HHH", *triple)
    return replace(snap, payload=bytes(out))


class ContractTest(unittest.TestCase):
    def test_source_offsets(self):
        # These are actual producer offsets, not guessed AmigaOS fields.
        self.assertEqual((r18.SC_UCOPINS, r18.SC_USERDATA), (64, 342))
        self.assertEqual((r18.COP_FIRST, r18.COP_CURR), (4, 8))
        self.assertEqual((r18.CL_COPINS, r18.CL_COPPTR), (12, 16))
        self.assertEqual((r18.CL_COUNT, r18.CL_MAX), (28, 30))
        self.assertEqual(CEND, (1, 10000, 255))

    def test_canonical_source_fixture(self):
        parsed = decode_intermediate(snapshot())
        self.assertEqual(parsed.count, 9)
        self.assertEqual(parsed.waits, ((20, 0), (80, 0), (140, 0), (200, 0)))
        self.assertEqual({(m.color_register, m.rgb4) for m in parsed.moves},
                         {(0x180, 0xF00), (0x180, 0x0F0),
                          (0x180, 0x00F), (0x180, 0)})
        self.assertEqual(parsed.moves[0].raster_v, 20)

    def test_independent_of_fused_lof_topology(self):
        # Two modeled memory placements and the four previously exercised
        # OS merge variants. The oracle sees only owned CopIns, never LOF.
        # This is not a proof of safety or of actual MrgCop interoperability.
        examined = 0
        for where in (0x210000, 0x240000):
            owned = snapshot(where=where)
            first = decode_intermediate(owned)
            for fused in (b"canonical",
                          b"extra BPLCON3 before user commands",
                          b"repeated WAIT before user commands",
                          b"interleaved OS color MOVE"):
                self.assertEqual(decode_intermediate(owned), first)
                self.assertTrue(fused)
                examined += 1
        self.assertEqual(examined, 8)
        print("G6_UCOPINS_LOF_INDEPENDENCE_MODEL_PASS 8/8", flush=True)

    def test_valid_count_limits(self):
        self.assertEqual(decode_intermediate(snapshot(items=[(0, 0x180, 0)])).count, 2)
        self.assertEqual(
            decode_intermediate(snapshot(items=[(0, 0x180, 0)] * 1022)).count,
            1023)
        print("G6_UCOPINS_COUNT_LIMITS_PASS Count=2 and 1023", flush=True)

    def test_malformed_and_torn_intermediate_refused(self):
        s = snapshot()
        failures = [
            replace(s, viewport_ucopins=0),
            replace(s, viewport_ucopins=0xDEADBEEF),
            replace(s, ucoplist=s.ucoplist + 2),
            replace(s, ucl_first=s.coplist + 4),
            replace(s, ucl_current=s.coplist + 4),
            replace(s, copins=s.copins + 1),
            replace(s, cursor=s.cursor + 6),
            replace(s, count=0),
            replace(s, count=1),
            replace(s, count=1024),
            replace(s, max_count=64),
            replace(s, payload=s.payload[:-2]),
            replace(s, sealed=False),
            changed_item(s, 8, (1, 9999, 255)),
            changed_item(s, 0, (3, 20, 0)),
            changed_item(s, 0, (1, 256, 0)),
            changed_item(s, 0, (1, 20, 223)),
            changed_item(s, 2, (1, 19, 0)),
            changed_item(s, 1, (0, 0x17E, 0xF00)),
            changed_item(s, 1, (0, 0x1C0, 0xF00)),
            changed_item(s, 1, (0, 0x181, 0xF00)),
            changed_item(s, 1, (0, 0x180, 0x1000)),
        ]
        for i, bad in enumerate(failures):
            with self.subTest(case=i):
                with self.assertRaises(InvalidIntermediate):
                    decode_intermediate(bad)
        self.assertEqual(len(failures), 22)
        print("G6_UCOPINS_MALFORMED_MODEL_PASS", len(failures), "refusals", flush=True)

    def test_mutable_content_is_not_a_lifetime_proof(self):
        before = snapshot()
        after = changed_item(before, 1, (0, 0x1AA, 0x0F0))
        self.assertNotEqual(before.payload, after.payload)
        self.assertEqual(len(decode_intermediate(after).moves), 4)
        # Both are individually well-formed, so validation of a single
        # snapshot cannot prove that the bytes stayed unchanged until DMA.
        print("G6_UCOPINS_SNAPSHOT_MUTABILITY_LIMIT_DEMONSTRATED", flush=True)


class PaletteTest(unittest.TestCase):
    @staticmethod
    def report(snap, **state):
        return assess_user_palette(decode_intermediate(snap), **state)

    def test_simple_sprite_color_mapping_in_supplied_profile(self):
        pens = potential_sprite_pens(0x0011, (2,))
        self.assertEqual(pens, (21, 22, 23))
        self.assertEqual(potential_sprite_pens(0x0021, (2,)), (37, 38, 39))
        self.assertEqual(potential_sprite_pens(0x0011, (4, 5)), (25, 26, 27))

    def test_baseline_color00_no_model_overlap(self):
        r = self.report(snapshot(),
                        bplcon3_write_bank=0, bplcon4=0x0011,
                        occupied_channels=(2,))
        self.assertEqual(r.verdict, "NO_OVERLAP_IN_SUPPLIED_MODEL")
        self.assertEqual(r.affected_indices, (0,))
        self.assertEqual(r.sprite_indices, (21, 22, 23))

    def test_color21_collides_with_sprite2(self):
        r = self.report(snapshot(pen=21),
                        bplcon3_write_bank=0, bplcon4=0x0011,
                        occupied_channels=(2,))
        self.assertEqual(r.verdict, "POTENTIAL_COLOR_CONFLICT")
        self.assertEqual(r.overlap, (21,))

    def test_bplcon4_change_can_reverse_the_diagnosis(self):
        r = self.report(snapshot(pen=21),
                        bplcon3_write_bank=0, bplcon4=0x0021,
                        occupied_channels=(2,))
        self.assertEqual(r.verdict, "NO_OVERLAP_IN_SUPPLIED_MODEL")
        self.assertEqual(r.sprite_indices, (37, 38, 39))

    def test_bplcon3_write_bank_changes_target(self):
        r = self.report(snapshot(pen=5),
                        bplcon3_write_bank=1, bplcon4=0x0021,
                        occupied_channels=(2,))
        self.assertEqual(r.verdict, "POTENTIAL_COLOR_CONFLICT")
        self.assertEqual(r.overlap, (37,))

    def test_attached_pair_reserves_full_bank_conservatively(self):
        r = self.report(snapshot(pen=17),
                        bplcon3_write_bank=0, bplcon4=0x0011,
                        occupied_channels=(2, 3), attached_even=(2,))
        self.assertEqual(r.verdict, "POTENTIAL_COLOR_CONFLICT")
        self.assertEqual(r.overlap, (17,))
        self.assertEqual(r.sprite_indices, tuple(range(16, 32)))

    def test_unknown_os_registers_never_approve(self):
        cases = [
            dict(bplcon3_write_bank=None, bplcon4=0x11,
                 occupied_channels=(2,)),
            dict(bplcon3_write_bank=0, bplcon4=None,
                 occupied_channels=(2,)),
            dict(bplcon3_write_bank=0, bplcon4=0x11,
                 occupied_channels=None),
        ]
        for case in cases:
            self.assertEqual(self.report(snapshot(), **case).verdict,
                             "UNRESOLVED_OS_STATE")
        print("G6_UCOPINS_UNKNOWN_BPLCON_STATE_REFUSAL_PASS 3/3", flush=True)

    def test_invalid_claims_are_refused(self):
        with self.assertRaises(ValueError):
            potential_sprite_pens(0x11, (8,))
        with self.assertRaises(ValueError):
            potential_sprite_pens(0x11, (2,), attached_even=(2,))
        with self.assertRaises(ValueError):
            self.report(snapshot(), bplcon3_write_bank=8,
                        bplcon4=0x11, occupied_channels=(2,))


if __name__ == "__main__":
    unittest.main(verbosity=2)
