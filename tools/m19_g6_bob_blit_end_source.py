#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G6 alpha.19 ERR262: source-proven one-shot Bob End handoff.

P0d Blit still arms only the original/P0c End callback. B7/B8 SET/Update
legitimately supersede it, and Close leaves the B7 callback installed.
Use the already checked B7/B8 no-draw armer at this ONE source call site.
All staging, rollback, painting, Safe/WaitBlit and foreign-hook guards
remain. No new state, allocation, AP20 entry or native unit. RAM only.
"""
from hashlib import sha256
from struct import pack, unpack_from

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import RBSR, repack_ap20, unpack_ap20
from m19_g5_bob_geometry_source import P2D_NATIVE_SHA
from m19_p0d_public_blit_emit import emit_public_blit
from m19_p2d_bob_auto_update_emit import emit_bob_auto_update

ALPHA19_SHA = "e447ba6dc039d7405eed1b7ba4f71a059214c832fc5eeeaf50db817d249fc3b7"
BOB_GROUP = 248
PREFIX = 7038
CONTEXT_DELTA = 61192
VERSION = "0.15.0-alpha.20"


def branch(site, target):
    delta = target - site - 2
    assert -32768 <= delta <= 32767 and delta % 2 == 0 and delta != 0
    return pack(">Hh", 0x6100, delta)


def link(parent, geometry):
    assert len(parent) == 194888 and sha256(parent).hexdigest() == ALPHA19_SHA
    tokens, groups, old_title = unpack_ap20(parent)
    assert b"0.15.0-alpha.19" in old_title
    assert len(groups) == 257 and len(groups[BOB_GROUP]) == 63342
    group = groups[BOB_GROUP]
    assert sha256(group).hexdigest() == geometry["bob_sha256"]
    native, labels, _ = emit_bob_auto_update(CONTEXT_DELTA)
    assert len(native) == 53890 and sha256(native).hexdigest() == P2D_NATIVE_SHA
    early, early_labels = emit_public_blit()
    symbols = geometry["symbols"]
    for key in ("public_bob_blit_entry", "public_blit_arm", "public_blit_unwind",
                "program_end_arm_entry", "b7_end_entry",
                "b8_b7_end_trampoline_entry", "b8_b7_arm_end_nodraw_entry",
                "b8_b7_bob_set_bootstrap_entry"):
        assert symbols[key] == PREFIX + labels[key], key
    row, = [r for r in walk_tokens(tokens)
            if r["name"] == "aga bob blit" and r["signature"]]
    stub = groups[row["function"]]
    assert row["signature"] == "00,0,0" and stub[:2] == RBSR
    assert unpack_from(">H", stub, 2)[0] == BOB_GROUP
    assert len(DISPATCH_V2) + unpack_from(">H", stub, 4)[0] == symbols["public_bob_blit_entry"]
    at = symbols["public_blit_arm"]
    old_target = symbols["program_end_arm_entry"]
    new_target = symbols["b8_b7_arm_end_nodraw_entry"]
    old = branch(at, old_target)
    new = branch(at, new_target)
    old_at = early_labels["public_blit_arm"]
    assert early[old_at:old_at+4] == branch(old_at, early_labels["program_end_arm_entry"]) == old
    assert native[at-PREFIX:at-PREFIX+4] == old == group[at:at+4]
    # The complete existing no-draw armer, not merely its first word,
    # must match the authenticated source in the delivered Bob group.
    end = symbols["b8_b7_bob_set_bootstrap_entry"]
    assert group[new_target:end] == native[new_target-PREFIX:end-PREFIX]
    updated = list(groups)
    updated[BOB_GROUP] = group[:at] + new + group[at+4:]
    assert old != new and old[:2] == new[:2]
    assert all(a == b or at+2 <= i < at+4
               for i, (a, b) in enumerate(zip(group, updated[BOB_GROUP])))
    assert [len(g) for g in groups] == [len(g) for g in updated]
    title = old_title.replace(b"0.15.0-alpha.19", VERSION.encode("ascii"))
    assert old_title.count(b"0.15.0-alpha.19") == 2 and len(title) == len(old_title)
    candidate = repack_ap20(parent, tokens, updated, title)
    assert len(candidate) == len(parent)
    assert unpack_ap20(candidate) == (tokens, updated, title)
    audit = inspect(parse(candidate))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    assert pc16_displacements(updated) == pc16_displacements(groups)
    print("G6_ERR262_SOURCE_LINK", "site", at, "old", old_target,
          "new", new_target, "changed native bytes",
          sum(a != b for a, b in zip(group, updated[BOB_GROUP])),
          "sha256", sha256(candidate).hexdigest(), flush=True)
    return candidate
