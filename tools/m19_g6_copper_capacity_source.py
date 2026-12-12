#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Fixed 1024-entry Copper lists on the exact G6 Wait RAM parent."""
from hashlib import sha1, sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from struct import pack, unpack_from

import build_m7_copper_clear_r16 as r16
import m19_g6_copper_wait_source as wait
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import RBSR, repack_ap20, unpack_ap20

PARENT = "78179fc46c6dd2efecdedeab7e4adf1bcb512c1edc27304227627d5ce6f056da"
R16_BLOB = "6b783cac82be8464fb172b24ed98075dd11efd28"
CAPACITY = 1024
USEFUL = CAPACITY - 2  # CEND plus one spare, as in R18


def pairs():
    old = wait.r18
    raw = Path(r16.__file__).read_bytes()
    assert sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == R16_BLOB
    original, dynamic = wait.wait_pair()  # authenticates R18 and the G6 prefix
    assert old.COUNT_MAX == 64
    spec = spec_from_file_location('_g6_capacity', old.__file__)
    large = module_from_spec(spec)
    spec.loader.exec_module(large)
    large.COUNT_MAX = CAPACITY  # isolated emitter, no global change to R18
    clear, _ = r16.emit_clear()
    assert clear.count(old.CINIT_2) == 1
    init = pack(">HIHh", 0x203c, CAPACITY, 0x4eae, r16.GFX_CINIT)
    result = {"clear": (clear.replace(old.CINIT_2, old.CINIT_64),
                        clear.replace(old.CINIT_2, init))}
    for key in ("wait", "move", "end"):
        def emit(module):
            return module.emit_end() if key == "end" else module.emit_append(key)
        before, labels = emit(old)
        after, revised = emit(large)
        assert labels == revised
        # The ONLY allowed changes are the two word-sized capacity operands.
        limit = int(key != "end")
        expected = before
        for opcode, adjustment in ((0x0c40, 0), (0x0c47, limit)):
            marker = pack(">HH", opcode, 64-adjustment)
            assert expected.count(marker) == 1
            expected = expected.replace(marker, pack(">HH", opcode, CAPACITY-adjustment))
        assert after == expected
        if key == "wait":
            assert before == original
            # Reuse the complete G6 viewport prefix. Only the common suffix changes.
            boundary = next(i for i, (x, y) in enumerate(zip(before, after)) if x != y)
            assert dynamic[boundary:] == original[boundary:]
            before, after = dynamic, dynamic[:boundary] + after[boundary:]
        result[key] = before, after
    for key in ("on", "off"):
        body = getattr(old, "emit_" + key)()[0]
        result[key] = body, body
    return result


def route(tokens, parts, key):
    row, = [r for r in walk_tokens(tokens)
            if r["name"] == "aga copper " + key and r["signature"]]
    assert row["signature"] == ("00,0" if key in ("wait", "move") else "0")
    stub = parts[row["function"]]
    assert stub[:2] == RBSR and stub[6:8] == b'\x4e\x75'
    group, offset = unpack_from(">HH", stub, 2)
    assert parts[group].startswith(DISPATCH_V2)
    return group, offset + len(DISPATCH_V2)


def relink(parent):
    tokens, parts, title = unpack_ap20(parent)
    updated = list(parts)
    for key, (old, new) in pairs().items():
        group, pos = route(tokens, parts, key)
        end = pos + len(old)
        body = updated[group]
        assert body[pos:end] == old and len(new) == len(old), key
        updated[group] = body[:pos] + new + body[end:]
    assert sum(x != y for x, y in zip(parts, updated)) == 1
    assert pc16_displacements(updated) == pc16_displacements(parts)
    result = repack_ap20(parent, tokens, updated, title)
    assert len(result) == len(parent)
    assert sum(x != y for x, y in zip(parent, result)) == 14
    assert unpack_ap20(result) == (tokens, updated, title)
    audit = inspect(parse(result))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    return result


def build(vasm, reference):
    parent = wait.build(vasm, reference)
    assert len(parent) == 194956 and sha256(parent).hexdigest() == PARENT
    assert len(unpack_ap20(parent)[1]) == 257
    result = relink(parent)
    print("G6 CAPACITY RAM", len(result), sha256(result).hexdigest(), flush=True)
    return result

# Internal title and $VER identify a distinct candidate. This is a packaging
# operation on the exact source-built G6 base, not an activation.
TEST_VERSION = "0.15.0-alpha.19"
BASE_G6_SHA = "0b8a317b148ac190b17474dcc9f2be72d60802ae7abcdfaf04eee19830de30dc"


def version_test_candidate(image):
    """Retitle the authenticated grouped base without changing native bytes.

    The private RGB4/Sprite two-VM prototype is deliberately NOT linked.
    Keep the existing public UCopIns guards. No file is written by this
    function and no Gate A/B/C/D or delivery is implied.
    """
    assert len(image) == 194956 and sha256(image).hexdigest() == BASE_G6_SHA
    tokens, groups, old_title = unpack_ap20(image)
    assert b"alpha.14-G2384-bob" in old_title
    title = (f"AMOSPro AGA {TEST_VERSION} MC68020\0"
             f"$VER: AMOSPro_AGA {TEST_VERSION}\0").encode("ascii")
    title += bytes(len(title) % 2)
    result = repack_ap20(image, tokens, groups, title)
    assert unpack_ap20(result) == (tokens, groups, title)
    assert pc16_displacements(unpack_ap20(result)[1]) == pc16_displacements(groups)
    audit = inspect(parse(result))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    return result
