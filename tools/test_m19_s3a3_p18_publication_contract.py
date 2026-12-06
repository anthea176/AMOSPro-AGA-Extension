#!/usr/bin/env python3
"""P18 host safety gate for prospective deferred Copper publication.

NOT an Amiga/AMOS timing test; do not activate any native candidate. Real
Copper-consumption and owner/detach proofs are deliberately external.
"""
from dataclasses import dataclass
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SWAP = ROOT / "src/native/m19_s3/M19_S3A3_EXCLUSIVE_SWAP_MC68020.s"
RETRY = ROOT / "src/native/m19_s3/M19_S3A3_RASTER_RETRY_MC68020.s"

# Exact alpha.17 natural-Copper waits: $0e41 and $2201 = 14 and 34.
COPPER_WAIT_LINE = 14
FOLLOWING_WAIT_LINE = 34
EARLY_PRE_MAX = 6
EARLY_POST_EXCLUSIVE = 10

@dataclass(frozen=True)
class Evidence:
    beam_before: int
    beam_after: int
    same_field: bool
    validated_root_borrow: bool
    exact_selected_lof: bool
    no_other_copper_producer: bool
    copper_wait_consumed: bool = False  # Independent hardware proof REQUIRED
    no_copper_reentry: bool = False      # Independent hardware proof REQUIRED
    both_stream_banks_pinned: bool = True
    old_stream_still_retained: bool = True

def classify(e):
    """Candidate classification only: never grants a LOF edit or DMA free."""
    if not (e.validated_root_borrow and e.exact_selected_lof and
            e.no_other_copper_producer and e.both_stream_banks_pinned and
            e.old_stream_still_retained and e.same_field):
        return "refuse"
    if e.beam_before < 0 or e.beam_after < e.beam_before:
        return "refuse"
    if e.beam_before <= EARLY_PRE_MAX and e.beam_after < EARLY_POST_EXCLUSIVE:
        return "early_candidate"
    if (e.beam_before >= COPPER_WAIT_LINE and
            e.beam_after < FOLLOWING_WAIT_LINE and
            e.copper_wait_consumed and e.no_copper_reentry):
        return "defer_candidate"
    return "refuse"

def retirement_permitted(*, observed_new_frame=False, os_detached=False,
                         dma_reference_proved_absent=False):
    # WaitTOF and a generation counter ALONE never permit DMA retirement.
    return bool(observed_new_frame and os_detached and dma_reference_proved_absent)

class SourceContract(unittest.TestCase):
    def e(self,before,after,**kw):
        fields=dict(beam_before=before,beam_after=after,same_field=True,
                    validated_root_borrow=True,exact_selected_lof=True,
                    no_other_copper_producer=True)
        fields.update(kw)
        return Evidence(**fields)

    def test_existing_native_guard_is_not_a_corrected_publication(self):
        swap=SWAP.read_text(encoding="ascii")
        retry=RETRY.read_text(encoding="ascii")
        for needle in ("    moveq #6,d1", "    moveq #10,d1",
                       "    cmp.l d1,d0\n    bhi.w i2h_irq_late",
                       "    cmp.l d1,d0\n    bcc.w i2h_irq_lost",
                       "    cmpi.l #$0e41fffe,(a0)",
                       "    cmpi.l #$2201fffe,(a0)"):
            self.assertIn(needle,swap)
        self.assertIn("i2h_irq_late:\n    bsr.w i2h_enable\n    bra.w i2h_unlock_no",swap)
        self.assertIn("cmpi.w #3,TR_ACT(a2)",retry)
        # Native alpha.17 beam18 is already later than its early deadline.
        self.assertEqual(classify(self.e(18,19)),"refuse")

    def test_boundaries(self):
        for before,after in ((0,1),(6,9)):
            self.assertEqual(classify(self.e(before,after)),"early_candidate")
        for before,after in ((6,10),(7,8),(18,19),(14,34),(34,35),
                             (310,0),(-1,0)):
            self.assertEqual(classify(self.e(before,after)),"refuse")

    def test_deferred_candidate_requires_independent_copper_proof(self):
        proof=dict(copper_wait_consumed=True,no_copper_reentry=True)
        for before,after in ((14,15),(18,19),(22,28),(33,33)):
            self.assertEqual(classify(self.e(before,after,**proof)),"defer_candidate")
        for key in ("copper_wait_consumed","no_copper_reentry"):
            self.assertEqual(classify(self.e(18,19,**{**proof,key:False})),"refuse")

    def test_incomplete_ownership_never_grants_candidate(self):
        proof=dict(copper_wait_consumed=True,no_copper_reentry=True)
        for key in ("same_field","validated_root_borrow","exact_selected_lof",
                    "no_other_copper_producer","both_stream_banks_pinned",
                    "old_stream_still_retained"):
            self.assertEqual(classify(self.e(18,19,**{**proof,key:False})),"refuse")

    def test_dma_free_is_never_inferred_from_vblank(self):
        self.assertFalse(retirement_permitted())
        self.assertFalse(retirement_permitted(observed_new_frame=True))
        self.assertFalse(retirement_permitted(observed_new_frame=True,
                                              os_detached=True))
        self.assertTrue(retirement_permitted(observed_new_frame=True,
                                             os_detached=True,
                                             dma_reference_proved_absent=True))

if __name__=="__main__":
    unittest.main(verbosity=2)
