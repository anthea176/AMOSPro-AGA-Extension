#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P18: link the dual-UCL OS OWNER into the REAL v15 AP20, privately.

Use the exact P14 authenticated v14 checkpoint and v15 ROOT/REG/CHECK
emitter. Replace the three original backend source variants ONLY via
the verified 84-byte RETIRE overlay. Append the actual owned A/B/C/P2
assembler sources, with an authenticated v15 tag, to the same LIFE.
One private CORE->LIFE RBSR reaches OWNER; zero public command changes.

Not installable: public Logical/Frame and DMA retirement still require
a fully source-backed transaction before any replacement of the Lib.
"""
import argparse
import json
import shutil
from hashlib import sha256
from pathlib import Path
from struct import pack

from compiler_relocation import RBSR, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import parse, inspect, token_role_issues
from m19_s2f_clip_source import once

import build_m19_s3a3_v15_ap20_in_memory as p14
import m19_s3a3_backend_source as backend
import m19_s3a3_os_owner_source as osowner

CORE_LABEL = "s3x_p18_private_os_owner_entry"
CORE_MARKER = bytes.fromhex("a55a53b300094e75")
OWNER_LABEL = "AGSP_S3A3_OWNER"
NEW_LABELS = (
    "AGSP_S3A3_DETACHED_BANKS",
    OWNER_LABEL,
    "AGSP_S3A3_OS_BUILD_DETACHED_UCL",
    "AGSP_S3A3_OS_FIRST_REQUEST",
    "AGSP_S3A3_OS_LOF_CONFIRM",
    "P4_BIND", "P4_REQUEST", "P2_OS", "P2_RETIRE",
)
BANKS = "M19_S3A3_DETACHED_BANKS_MC68020.s"
BANKS_BLOB = "ee732527409b1e926a610503d8344163ce278c19"
P2 = "M19_S3A3_HANDOFF_P2_MC68020.s"
V15_TAG = "$000f0858"
V14_TAG = "$000e0854"


class OsOwnerPrivate(p14.V15Source):
    STAGE = "M19_P18_V15_OS_OWNER_PRIVATE_AP20"
    CORE_LABELS = p14.V15Source.CORE_LABELS + (CORE_LABEL,)
    LIFE_LABELS = p14.V15Source.LIFE_LABELS + NEW_LABELS

    def prepare(self, work, source, glue):
        super().prepare(work, source, glue)
        osowner.read_verified(source.parents[2], P2, osowner.P2_BLOB)
        shutil.copyfile(source / P2, Path(work) / P2)
        old = Path(work) / glue
        s = old.read_text(encoding="ascii")
        assert s.rstrip().endswith("rts")
        assert CORE_LABEL + ":" not in s
        old.write_text(
            s + "\n; P18 private, not referenced by any AMOS command\n"
            + CORE_LABEL + ":\n    dc.w $a55a,$53b3,$0009\n    rts\n",
            encoding="ascii",
        )

    def life_source(self, source):
        root = source.parents[2]
        assert source.name == "m19_s3" and source.parent.name == "native"
        original = super().life_source(source)
        flat_old = backend.flatten(source)
        flat_new = osowner.opt_in_backend_flat(root)
        assert original.count("s3x_backend_dispatch:") == 1
        for width in backend.WIDTHS:
            before = backend.variant(flat_old, width)
            after = backend.variant(flat_new, width)
            assert before != after
            original = once(original, before, after)

        banks = osowner.read_verified(root, BANKS, BANKS_BLOB)
        owner = osowner.read_verified(root, osowner.OWNER, osowner.OWNER_BLOB)
        built = osowner.owner_os_build_overlay(owner)
        # Only the prospective v15 schema tag changes: never route a
        # v15 root through the original 0x000e0854 owner guard.
        built = once(built, "cmpi.l #" + V14_TAG + ",-4(a4)",
                          "cmpi.l #" + V15_TAG + ",-4(a4)")
        stage = osowner.read_verified(root, osowner.STAGE, osowner.STAGE_BLOB)
        request = osowner.read_verified(root, osowner.REQUEST, osowner.REQUEST_BLOB)
        confirm = osowner.read_verified(root, osowner.CONFIRM, osowner.CONFIRM_BLOB)
        bridge = osowner.read_verified(root, osowner.BRIDGE, osowner.BRIDGE_BLOB)
        osowner.read_verified(root, P2, osowner.P2_BLOB)
        assert "S3X_OWNER_PTR equ 2076" in original
        assert original.count("S3X_ROOT_BYTES equ 2080") == 1
        assert original.count("i3c16_s3r_os_sidecar_empty:") == 1
        assert original.count("i3c32_s3r_os_sidecar_empty:") == 1
        assert original.count("i3c64_s3r_os_sidecar_empty:") == 1
        assert built.count("cmpi.l #" + V15_TAG + ",-4(a4)") == 1
        return (original + "\n" + banks + "\n" + built + "\n"
                + stage + "\n" + request + "\n" + confirm
                + "\n" + bridge + "\neven\n")

    def relocate(self, core, child, labels, life_index, dispatcher_size):
        core, meta = super().relocate(
            core, child, labels, life_index, dispatcher_size
        )
        assert core.count(CORE_MARKER) == 1
        site = labels[CORE_LABEL]
        offset = labels[OWNER_LABEL]
        assert core[site:site + 8] == CORE_MARKER
        assert life_index == 143 and dispatcher_size == len(DISPATCH_V2)
        assert 0 <= offset < 65536 and not offset & 1
        assert 0 <= site <= len(core) - 8
        entry = RBSR + pack(">HH", life_index, offset) + b"\x4e\x75"
        assert len(entry) == len(CORE_MARKER)
        core = core[:site] + entry + core[site + 8:]
        assert len(core) <= MAX_UNIT_BYTES
        meta.update(
            p18_private_core_entry=site,
            p18_os_owner_life_offset=offset,
            p18_owner_v15_tag=True,
            p18_dual_ucl_backend_linked=True,
            p18_public_path_changed=False,
            public_p5_integrated=False,
            installable=False,
        )
        return core, meta


def build(vasm, alpha10, exact, source_root, cache):
    import build_m19_s3a2_in_memory as parent
    vasm, alpha10, exact, source_root, cache = map(
        lambda p: Path(p).resolve(),
        (vasm, alpha10, exact, source_root, cache),
    )
    from m19_s3a3_lifetime_source import BASE_SHA
    assert sha256(exact.read_bytes()).hexdigest() == BASE_SHA
    old, oldmeta = p14._baseline(
        vasm, alpha10, exact.read_bytes(), source_root, cache, parent
    )
    previous_ext = p14.EXT
    try:
        p14.EXT = p14.V15Source()
        previous, pm = p14._v15(
            vasm, alpha10, exact.read_bytes(), source_root, parent
        )
        p14.EXT = OsOwnerPrivate()
        image, meta = p14._v15(
            vasm, alpha10, exact.read_bytes(), source_root, parent
        )
    finally:
        p14.EXT = previous_ext

    assert p14.audit(old, oldmeta, previous, pm)["installable"] is False
    report = p14.audit(old, oldmeta, image, meta)
    toks0, parts0, title0 = unpack_ap20(previous)
    toks1, parts1, title1 = unpack_ap20(image)
    assert toks1 == toks0 and title1 == title0
    assert len(parts0) == len(parts1) == 249
    assert all(parts0[i] == parts1[i] for i in range(249)
               if i not in (142, 143))
    assert len(parts1[142]) == len(parts0[142]) + 8
    site = meta["p18_private_core_entry"]
    assert site == len(parts0[142])
    before_core = parts0[142]
    after_prefix = parts1[142][:site]
    # The LIFE body grew: CORE's existing AP20 RBSR destinations for
    # the backend/slot0/plan may move. No other old CORE byte may differ.
    normalized = bytearray(after_prefix)
    reloc_sites = sorted((pm["backend_site"],) + tuple(pm["slot0_sites"]))
    assert reloc_sites == sorted((meta["backend_site"],) + tuple(meta["slot0_sites"]))
    for pos in reloc_sites:
        assert before_core[pos:pos + 4] == after_prefix[pos:pos + 4] == (
            RBSR + pack(">H", 143)
        )
        assert before_core[pos + 6:pos + 8] == after_prefix[pos + 6:pos + 8] == b"\x4e\x75"
        normalized[pos + 4:pos + 6] = before_core[pos + 4:pos + 6]
    differences = [i for i, (x, y) in enumerate(zip(normalized, before_core))
                   if x != y]
    assert not differences, ("unexpected P18 CORE delta", differences[:32])
    assert parts1[142][site + 8:] == before_core[site:]
    off = meta["p18_os_owner_life_offset"]
    assert parts1[142][site:site + 8] == (
        RBSR + pack(">HH", 143, off) + b"\x4e\x75"
    )
    assert all(len(part) <= MAX_UNIT_BYTES for part in parts1)
    pc16_displacements(parts1)
    audit = inspect(parse(image))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    assert report["changed_ap20_units"] == [142, 143, 194]
    assert report["core_free_bytes"] >= 32
    assert report["life_free_bytes"] >= 8192
    assert not meta["public_p5_integrated"] and not meta["installable"]
    report.update(
        stage=OsOwnerPrivate.STAGE,
        p14_parent_sha256=sha256(previous).hexdigest(),
        p18_image_sha256=sha256(image).hexdigest(),
        p18_image_bytes=len(image),
        p18_private_core_entry=site,
        p18_os_owner_life_offset=off,
        p18_owner_v15_tag=True,
        p18_real_os_sources_source_linked=True,
        p18_real_backend_retire_sidecar=True,
        p18_private_entry_reachable_via_rbsr=True,
        p18_old_core_unchanged_except_authenticated_life_rbsr=True,
        p18_public_path_changed=False,
        p18_public_frame_wired=False,
        p18_logical_records_wired=False,
        p18_dma_retirement_proven=False,
        gate_A_complete=False,
        safe_to_free_any_stream=False,
        installable=False,
    )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", required=True, type=Path)
    parser.add_argument("--historical-alpha10", required=True, type=Path)
    parser.add_argument("--exact-alpha14", required=True, type=Path)
    parser.add_argument("--source-root", required=True, type=Path)
    parser.add_argument("--cache", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(
        build(args.vasm, args.historical_alpha10, args.exact_alpha14,
              args.source_root, args.cache),
        indent=2, sort_keys=True,
    ))
    print("M19_P18_OS_OWNER_PRIVATE_AP20_NOT_INSTALLABLE")


if __name__ == "__main__":
    main()
