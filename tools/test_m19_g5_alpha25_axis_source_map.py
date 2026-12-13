#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Read-only inventory of legacy AGBO/Bob axis guards in active G6 alpha.25.

The active AP20 library is AUTHENTICATED, not disassembled. The G5-P1
source-derived edits are replayed in memory and required to find their
exact historical source bytes in the original Bob 248 group. A PASS proves
those 13 source-identified routes still carry the OLD guards, not that any
particular screen/AMOS runtime behaviour has been exercised.

No output .Lib, no binary writes, no new AMOS token or capacity increase.
"""
from __future__ import annotations

from collections import Counter
from hashlib import sha256

from compiler_relocation import unpack_ap20
from m19_g5_bob_geometry_source import apply_geometry, SPECS, MAX_SIDE
from m19_p0a_multi_bob_abk import (
    MAX_SIDE as HOST_MAX_SIDE, MAX_IMAGE_ID, MAX_PIXELS, MAX_BANK_BYTES,
)
from m19_g5_agbo_registry_full_source import (
    ALPHA25_SHA, LAST_GOOD_SHA, P2D_BASE, ROOT,
)

BOB_GROUP = 248
EXPECTED_CHANGED = 117
EXPECTED_EDITS = 37
EXPECTED_CMPS = 36


def main() -> None:
    parent = (ROOT / "dist/AMOSPro_AGA.Lib").read_bytes()
    protected = (ROOT / "dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    assert len(parent) == 199216 and sha256(parent).hexdigest() == ALPHA25_SHA
    assert len(protected) == 136708 and sha256(protected).hexdigest() == LAST_GOOD_SHA

    tokens, groups, title = unpack_ap20(parent)
    assert len(groups) == 260 and len(groups[BOB_GROUP]) == 63342
    assert P2D_BASE == 7038
    assert MAX_SIDE == 32767 and HOST_MAX_SIDE == 4096
    assert (MAX_IMAGE_ID, MAX_PIXELS, MAX_BANK_BYTES) == (
        4096, 4194304, 16777216)

    # apply_geometry re-emits from the complete SHA-pinned P0c/P0j/other
    # source chain; all 37 old windows MUST match the alpha.25 active Bob.
    # This is intentionally NOT saved to disk or declared as an alpha build.
    active_bob = groups[BOB_GROUP]
    g5_bob, report = apply_geometry(active_bob)
    assert len(g5_bob) == len(active_bob) == 63342
    assert report["comparisons"] == EXPECTED_CMPS
    assert report["changed_bytes"] == EXPECTED_CHANGED
    assert len(report["edits"]) == EXPECTED_EDITS
    assert len(report["source_components"]) == len(SPECS) == 13
    assert all(src["labels_unchanged"] for src in report["source_components"])
    assert report["memory_budgets_unchanged"]
    assert report["max_axis"] == 32767
    assert report["public_labels_unchanged"]
    assert report["p11_tail_unchanged"]

    source_counts = Counter(e["source"] for e in report["edits"])
    assert set(source_counts) == {s[0] + ".py" for s in SPECS}
    for name, function, entry, root, expected in SPECS:
        path = name + ".py"
        count = source_counts[path]
        assert count == expected + (1 if name == "m19_p0d_private_blit_emit" else 0)
        print("G5_ALPHA25_LEGACY_SOURCE_ROUTE", path, "edit_windows", count,
              "native_group", BOB_GROUP, flush=True)

    # The model accepts ID=4096 but still rejects 4097-width 1-pixel-high
    # even though its pixel and compact-stride budgets would permit it.
    # Do NOT modify the model; document the remaining discrepancy instead.
    from m19_p0a_multi_bob_abk import _geometry
    assert _geometry(4096, 1, 1) == (512, 512)
    try:
        _geometry(4097, 1, 1)
    except ValueError:
        pass
    else:
        raise AssertionError("host model unexpectedly broadened")

    # A 4097x1x1 image would need only 514 planar bytes and 4097 pixels.
    # The prospective 32767 maximum still meets UWORD width/height and
    # a compact stride <=4096, but actual native consumers must be gated.
    assert 2 * ((4097 + 15) // 16) == 514
    assert 4097 < MAX_PIXELS
    assert 2 * ((32767 + 15) // 16) == 4096

    assert parent == (ROOT / "dist/AMOSPro_AGA.Lib").read_bytes()
    assert protected == (ROOT / "dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    print("G5_ALPHA25_AXIS_SOURCE_MAP_PASS", len(SPECS),
          "unchanged legacy source routes,", EXPECTED_CMPS,
          "CMP windows and 1 painter window,", EXPECTED_CHANGED,
          "candidate byte differences if opted in;",
          "host MAX_SIDE 4096 vs G5 32767;",
          "alpha25 and LAST_GOOD unchanged; NO native/runtime/Compiler gates",
          flush=True)


if __name__ == "__main__":
    main()
