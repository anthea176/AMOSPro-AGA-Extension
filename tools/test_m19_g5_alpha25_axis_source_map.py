#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Read-only, source-authenticated inventory of active alpha.25 Bob axis guards.

Native code is RE-EMITTED from SHA-pinned MC68020 source, never disassembled
from the Lib. For each of the 13 G5 source components, the precisely
source-labelled CMP/paint-window bytes in Bob248 are classified as legacy
or G5-generalized. Any third state is a hard failure. No binary is generated
or written; no AMOS Runtime/Compiler claim.
"""
from __future__ import annotations

from collections import Counter
from hashlib import sha256

from compiler_relocation import unpack_ap20
from m19_p2d_bob_auto_update_emit import emit_bob_auto_update
from m19_g5_bob_geometry_source import (
    ROOT, MAX_SIDE, PINS, P2D_NATIVE_SHA, SPECS, emit_source, painter_marks, variant,
)
from m19_p0a_multi_bob_abk import (
    MAX_SIDE as HOST_MAX_SIDE, MAX_IMAGE_ID, MAX_PIXELS, MAX_BANK_BYTES,
)
from m19_g5_agbo_registry_full_source import (
    ALPHA25_SHA, LAST_GOOD_SHA, P2D_BASE, P2D_CONTEXT_DELTA,
)

BOB_GROUP = 248
EXPECTED_CMPS = 36
EXPECTED_EDITS = 37
EXPECTED_CHANGED = 117


def source_windows(active_bob: bytes) -> list[dict]:
    native, labels, _ = emit_bob_auto_update(P2D_CONTEXT_DELTA)
    assert len(native) == 53890 and sha256(native).hexdigest() == P2D_NATIVE_SHA
    assert P2D_BASE == 7038 and len(active_bob) == 63342
    rows = []
    occupied = set()
    for name, function, entry, root, expected in SPECS:
        path = ROOT / "tools" / (name + ".py")
        raw = path.read_bytes()
        assert sha256(raw).hexdigest() == PINS[name], name
        original = raw.decode("utf-8")
        if name == "m19_p0d_private_blit_emit":
            original = painter_marks(original)
        revised = variant(name, original)
        old, old_labels, old_cmp = emit_source(name, original, function)
        new, new_labels, new_cmp = emit_source(name, revised, function)
        assert len(new) == len(old) and new_labels == old_labels, name
        group_base = P2D_BASE + labels[root] - old_labels[entry]
        window = None
        ranges = []
        if name == "m19_p0d_private_blit_emit":
            window = (old_labels["_g5_pitch_window_start"],
                      old_labels["_g5_pitch_window_end"])
            ranges.append((*window, "painter pitch/parity/Rows"))
        new_imms = {at: (end, op, value, dst, size)
                    for at, end, op, value, dst, size in new_cmp}
        changed_cmp = 0
        for at, end, op, value, dst, size in old_cmp:
            if window and window[0] <= at < window[1]:
                continue
            if old[at:end] == new[at:end]:
                continue
            expected_new = 32767 if value == 4096 else 4096
            assert op == "cmp" and value in (4096, 512) and size == "l"
            assert new_imms.get(at) == (end, "cmp", expected_new, dst, size)
            ranges.append((at, end, f"CMP {value}->{expected_new}"))
            changed_cmp += 1
        assert changed_cmp == expected, (name, changed_cmp, expected)
        allowed = {i for start, stop, _ in ranges for i in range(start, stop)}
        assert all(a == b or i in allowed
                   for i, (a, b) in enumerate(zip(old, new))), name

        for start, stop, why in ranges:
            at, end = group_base + start, group_base + stop
            assert P2D_BASE <= at < end <= 60928
            assert not (set(range(at, end)) & occupied), ("overlap", name, at)
            occupied.update(range(at, end))
            legacy = old[start:stop]
            generalized = new[start:stop]
            assert native[at-P2D_BASE:end-P2D_BASE] == legacy, (name, at)
            active = active_bob[at:end]
            if active == legacy:
                state = "LEGACY_4096"
            elif active == generalized:
                state = "GENERALIZED_G5"
            else:
                raise AssertionError(("unknown native source window", name, at,
                                      active.hex(), legacy.hex(),
                                      generalized.hex()))
            rows.append(dict(source=name+".py",offset=at,length=end-at,
                             why=why,status=state,
                             changed_bytes=sum(a != b for a,b
                                               in zip(legacy, generalized))))
    assert len(rows) == EXPECTED_EDITS and len(occupied) > 0
    assert sum(x["changed_bytes"] for x in rows) == EXPECTED_CHANGED
    return rows


def main() -> None:
    parent = (ROOT / "dist/AMOSPro_AGA.Lib").read_bytes()
    protected = (ROOT / "dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    assert len(parent) == 199216 and sha256(parent).hexdigest() == ALPHA25_SHA
    assert len(protected) == 136708 and sha256(protected).hexdigest() == LAST_GOOD_SHA

    tokens, groups, title = unpack_ap20(parent)
    assert len(groups) == 260 and len(groups[BOB_GROUP]) == 63342
    assert (MAX_SIDE, HOST_MAX_SIDE) == (32767,4096)
    assert (MAX_IMAGE_ID, MAX_PIXELS, MAX_BANK_BYTES) == (
        4096, 4194304, 16777216)

    rows = source_windows(groups[BOB_GROUP])
    statuses = Counter(x["status"] for x in rows)
    per_source = Counter(x["source"] for x in rows)
    assert len(per_source) == len(SPECS) == 13
    assert sum(per_source.values()) == EXPECTED_EDITS
    assert statuses["LEGACY_4096"]+statuses["GENERALIZED_G5"] == EXPECTED_EDITS
    assert sum(x["why"].startswith("CMP ") for x in rows) == EXPECTED_CMPS
    for name, *_ in SPECS:
        source_name = name + ".py"
        kept = sum(r["source"] == source_name and
                   r["status"] == "LEGACY_4096" for r in rows)
        changed = sum(r["source"] == source_name and
                      r["status"] == "GENERALIZED_G5" for r in rows)
        print("G5_ALPHA25_AXIS_ROUTE", source_name,
              "legacy_windows", kept, "g5_windows", changed, flush=True)

    from m19_p0a_multi_bob_abk import _geometry
    assert _geometry(4096,1,1) == (512,512)
    try:
        _geometry(4097,1,1)
    except ValueError:
        pass
    else:
        raise AssertionError("host model unexpectedly broadened")
    assert 2*((4097+15)//16) == 514
    assert 2*((32767+15)//16) == 4096

    assert parent == (ROOT / "dist/AMOSPro_AGA.Lib").read_bytes()
    assert protected == (ROOT / "dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    print("G5_ALPHA25_AXIS_SOURCE_MAP_PASS",
          len(per_source),"SHA-pinned source components,",
          statuses["LEGACY_4096"],"legacy and",
          statuses["GENERALIZED_G5"],"G5-generalized native windows,",
          EXPECTED_CHANGED,"possible changed bytes across",
          EXPECTED_EDITS,"source windows;",
          "host 4096 axis vs G5 32767;",
          "active Lib and LAST_GOOD unchanged; NO B/C/D",flush=True)


if __name__=="__main__":
    main()
