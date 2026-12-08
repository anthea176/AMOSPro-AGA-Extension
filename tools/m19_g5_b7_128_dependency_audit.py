#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5e: source-pinned audit of still-64 public Bob/B7/B8 consumers.

The expected outcome is BLOCKED_PUBLIC_128, not a successful 128-Bob
engine. This regression sentinel prevents the P5d/P5e private routines
from being conflated with an installable public AP20 candidate.

Keep this audit aligned with each family when the listed native sources
are legitimately generalized and qualified. Never modify frozen emitters
only to satisfy the audit, and never write .Lib / ASC / ABK.
"""
from __future__ import annotations

from hashlib import sha1
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Exact current active source blobs as read on main, 8 December 2026.
SOURCES = {
    "tools/m19_p0h_frame_preflight_emit.py": (
        "1c69607e3296401bdbf19262d69641eaa9c9bcf6",
        ("MAX_BOBS = 64", "cmp', MAX_BOBS", "relay_checked_read_entry"),
    ),
    "tools/m19_p0i_multibank_draw_emit.py": (
        "ba0331f389f54c6a395ad83344c337946bc0f0c9",
        ("from m19_p0h_frame_preflight_emit import emit_frame_preflight,MAX_BOBS",
         "c.imm('cmp',MAX_BOBS", "routed_paint_all_entry"),
    ),
    "tools/m19_p0j_frame_image_preflight_emit.py": (
        "a24c54b82ef90abd442a421f83778d7a6aa740a0",
        ("from m19_p0i_multibank_draw_emit import emit_multibank_paint,MAX_BOBS",
         "c.imm('cmp',MAX_BOBS", "image_frame_preflight_entry"),
    ),
    "tools/m19_p0j_explicit_safe_draw_emit.py": (
        "3dcbc6b115d3143f9b4fda4af99dc2f25efa2a7b",
        ("MAX_BOBS=64", "c.imm('cmp',MAX_BOBS", "explicit_frame_draw_entry"),
    ),
    "tools/m19_p1e_bank_edit_emit.py": (
        "b9c0758cb06d6115afe7b59089ed81e3e8e63017",
        ("('objects', OBJECT, 64*24)",
         "('stamps', STAMP, 64*STAMP_BYTES)",
         "c.move(I(64), D(7))", "edit_preflight_slot", "edit_commit_slot"),
    ),
    "tools/m19_p2d_bob_auto_update_emit.py": (
        "5aeecb093a2aba4ec0d725aa39a530292debdfa8",
        ("from m19_p0e_object_table_emit import MAX_OBJECTS, SLOT_BYTES",
         "from m19_p1e_bank_edit_emit import OBJECT",
         "c.imm('add', OBJECT, D(4))",
         "c.move(I(MAX_OBJECTS), D(0))"),
    ),
    "tools/m19_b7m2_close_reset_emit.py": (
        "dc0c36b234579b290eea64da49da1d1ce1b575e7",
        ("B(1, 'relay_reset_entry')", "Clear ALL 64"),
    ),
    "tools/m19_b8_clear_update_tx_emit.py": (
        "3dce3a3dc07caf87fc6de7aa4fa4db074a82d451",
        ("b7['image_frame_preflight_entry']", "Reuse B7's exact 64-source/image native preflight",
         "b8_service_update_prepare_entry"),
    ),
    "tools/m19_b8_atomic_registered_update_emit.py": (
        "a6f5705b352d62f7e380228af2c8255aebf46207",
        ("preflights all 64 actual AGBO sources", "b8_service_update_prepare_entry",
         "b8_service_update_finish_entry"),
    ),
    "tools/m19_b8_b7_hook_emit.py": (
        "f35068696f231b46cfb8e48b7a8ae7e46b880197",
        ("B(1,'b7m2_close_reset_entry')", "B(1,'b7_multiframe_draw_entry')",
         "b8_b7_end_trampoline_entry"),
    ),
}

def audit():
    report = []
    for path, (pin, exact_spans) in SOURCES.items():
        raw = (ROOT / path).read_bytes()
        digest = sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        assert digest == pin, ("source changed; re-audit instead of silently passing",
                               path, digest, pin)
        source = raw.decode("utf-8")
        for marker in exact_spans:
            assert marker in source, ("expected public 64-slot dependency changed",
                                     path, marker)
        report.append({"source": path, "git_blob": digest,
                       "capacity_status": "HISTORICAL_64_OR_DEPENDENT",
                       "inspected_markers": len(exact_spans)})
    assert len(report) == 10
    return dict(blockers=report, blocker_count=len(report),
                decision="BLOCKED_PUBLIC_128",
                reason="P0h/P0i/P0j/B7/B8/P1e/P2d/Close still route 64-slot paths",
                private_p5e="CPU PRE-FLIGHT ONLY, NEVER A COMPLETE PUBLIC BOB PATH",
                qualifying_next="Rewire all consumer families and B8 two-page lifecycle",
                ap20="NOT LINKED; B/C/D NOT EXECUTED")

if __name__ == "__main__":
    print("G5_P5E_PUBLIC_128_DEPENDENCY_AUDIT_EXPECTED_BLOCKED", audit(),
          flush=True)
