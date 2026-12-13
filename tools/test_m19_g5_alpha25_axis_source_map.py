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
from m19_p0a_get_bob_emit import emit_get_bob
from m19_g4_p0a_get_bob_emit import emit_g4_p0a_get_bob
from m19_g5_bob_geometry_source import (
    ROOT, MAX_SIDE, PINS, P2D_NATIVE_SHA, SPECS, emit_source, painter_marks, variant,
)
from m19_p0a_multi_bob_abk import (
    HOST_MAX_SIDE, MAX_SIDE as LEGACY_MAX_SIDE, MAX_IMAGE_ID,
    MAX_PIXELS, MAX_BANK_BYTES,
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


def capture_get_status(active_bob: bytes) -> str:
    """Verify the 8 G4 high-axis guards from source, not a binary disassembly."""
    original, old_labels = emit_get_bob()
    generalized, new_labels = emit_g4_p0a_get_bob()
    assert len(original) == len(generalized) == 4550
    assert old_labels == new_labels
    diffs = [i for i,(before,after) in enumerate(zip(original,generalized))
             if before != after]
    assert len(diffs) == 16
    assert all(original[i-2:i+2] == bytes.fromhex("00001000") and
               generalized[i-2:i+2] == bytes.fromhex("00007fff")
               for i in diffs[::2])
    assert diffs == sum(([at,at+1] for at in diffs[::2]),[])
    native, labels, _ = emit_bob_auto_update(P2D_CONTEXT_DELTA)
    group_base = P2D_BASE + labels["get_entry"] - old_labels["get_entry"]
    assert native[labels["get_entry"]:labels["get_entry"]+8] == original[
        old_labels["get_entry"]:old_labels["get_entry"]+8]
    results = []
    for pos in diffs[::2]:
        off = group_base + pos
        assert native[off-P2D_BASE:off-P2D_BASE+2] == original[pos:pos+2]
        seen = active_bob[off:off+2]
        if seen == generalized[pos:pos+2]:
            state = "GENERALIZED_G4"
        elif seen == original[pos:pos+2]:
            state = "LEGACY_4096"
        else:
            raise AssertionError(("unknown P0a Get guard", off, seen.hex()))
        results.append(state)
    status = Counter(results)
    assert sum(status.values()) == 8
    print("G5_ALPHA25_GET_P0A_CAPTURE", "g4_32767_guards",
          status["GENERALIZED_G4"], "legacy_4096_guards",
          status["LEGACY_4096"],flush=True)
    return "G4_COMPLETE" if status["GENERALIZED_G4"] == 8 else "INCOMPLETE"


def main() -> None:
    parent = (ROOT / "dist/AMOSPro_AGA.Lib").read_bytes()
    protected = (ROOT / "dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    assert len(parent) == 199216 and sha256(parent).hexdigest() == ALPHA25_SHA
    assert len(protected) == 136708 and sha256(protected).hexdigest() == LAST_GOOD_SHA

    tokens, groups, title = unpack_ap20(parent)
    assert len(groups) == 260 and len(groups[BOB_GROUP]) == 63342
    assert (MAX_SIDE, HOST_MAX_SIDE, LEGACY_MAX_SIDE) == (32767,32767,4096)
    assert (MAX_IMAGE_ID, MAX_PIXELS, MAX_BANK_BYTES) == (
        4096, 4194304, 16777216)

    rows = source_windows(groups[BOB_GROUP])
    get_status = capture_get_status(groups[BOB_GROUP])
    assert get_status == 'G4_COMPLETE', 'active alpha25 capture guard incomplete'
    statuses = Counter(x["status"] for x in rows)
    per_source = Counter(x["source"] for x in rows)
    assert len(per_source) == len(SPECS) == 13
    assert sum(per_source.values()) == EXPECTED_EDITS
    assert statuses["LEGACY_4096"]+statuses["GENERALIZED_G5"] == EXPECTED_EDITS
    assert statuses["LEGACY_4096"] == 0 and statuses["GENERALIZED_G5"] == EXPECTED_EDITS, "active alpha25 G5 geometry regression"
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
    assert _geometry(4097,1,1) == (514,514)
    assert _geometry(32767,1,1) == (4096,4096)
    try:
        _geometry(32768,1,1)
    except ValueError:
        pass
    else:
        raise AssertionError("host model exceeded signed16 axis budget")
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
          "capture Get P0a G4 8/8; HOST 32767, legacy native MAX_SIDE 4096;",
          "active Lib and LAST_GOOD unchanged; NO B/C/D",flush=True)


if __name__=="__main__":
    main()
