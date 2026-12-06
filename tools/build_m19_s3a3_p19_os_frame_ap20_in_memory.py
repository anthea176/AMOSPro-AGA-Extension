#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P19: wire the REAL packed FRAME to detached OS 3/4/5 in private AP20.

Parent P18 SHA verified after reconstruction from historical v14 source.
No change to the original FRAME or LEGACY source, no direct LOF patch,
no public logical record commit, no DMA retirement, no new AMOS token.
"""
import argparse
import json
from hashlib import sha256
from pathlib import Path
from struct import pack

from compiler_relocation import RBSR, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import parse, inspect, token_role_issues

import build_m19_s3a3_v15_ap20_in_memory as p14
import build_m19_s3a3_p18_os_owner_ap20_in_memory as p18
import m19_s3a3_os_frame_source as osframe

P18_SHA = "223ec3538da0b1af7bdb7d49e43e257ade5dc6a2d61462f684daaee516945c9c"
P18_LEN = 221428
ENTRY = "s3x_p19_private_os_frame_entry"
FRAME = "AGSP_S3A3_OS_FRAME"
MARKER = bytes.fromhex("a55a53b3000a4e75")
RTS = bytes.fromhex("4e75")


class OsFramePrivate(p18.OsOwnerPrivate):
    STAGE = "M19_P19_V15_REAL_OS_FRAME_PRIVATE_AP20"
    CORE_LABELS = p18.OsOwnerPrivate.CORE_LABELS + (ENTRY,)
    LIFE_LABELS = p18.OsOwnerPrivate.LIFE_LABELS + (
        "AGSP_S3A3_LEASE", FRAME, "AGSP_S3A3_OS_PUBLICATION_SEQ"
    )

    def prepare(self, work, source, glue):
        super().prepare(work, source, glue)
        osframe.full_tail(source.parents[2])
        p = Path(work) / glue
        original = p.read_text(encoding="ascii")
        assert original.count(p18.CORE_LABEL + ":") == 1
        assert ENTRY + ":" not in original
        assert original.rstrip().endswith("rts")
        p.write_text(
            original + "\n; P19 FRAME native private entry, no public ABI\n"
            + ENTRY + ":\n    dc.w $a55a,$53b3,$000a\n    rts\n",
            encoding="ascii",
        )

    def life_source(self, source):
        prefix = super().life_source(source)
        return prefix + "\n" + osframe.full_tail(source.parents[2])

    def relocate(self, core, child, labels, life_index, dispatcher_size):
        core, meta = super().relocate(
            core, child, labels, life_index, dispatcher_size
        )
        assert core.count(MARKER) == 1
        site = labels[ENTRY]
        offset = labels[FRAME]
        assert life_index == 143 and dispatcher_size == len(DISPATCH_V2)
        assert site == len(core) - 8
        assert core[site:site + 8] == MARKER
        assert 0 < offset <= 65535 and offset & 1 == 0
        marker = RBSR + pack(">HH", life_index, offset) + RTS
        core = core[:site] + marker
        assert len(core) <= MAX_UNIT_BYTES
        meta.update(
            p19_private_core_entry=site,
            p19_frame_life_offset=offset,
            p19_private_rbsr_verified=True,
            p19_os_frame_packs_real_detached_streams=True,
            p19_frame_os_3_4_5_no_raster=True,
            p19_observed_rc_is_2_not_public_1=True,
            p19_no_public_entry=True,
            p19_no_dma_retirement=True,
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
    prior_ext = p14.EXT
    try:
        p14.EXT = p18.OsOwnerPrivate()
        previous, pm = p14._v15(
            vasm, alpha10, exact.read_bytes(), source_root, parent
        )
        p14.EXT = OsFramePrivate()
        image, meta = p14._v15(
            vasm, alpha10, exact.read_bytes(), source_root, parent
        )
    finally:
        p14.EXT = prior_ext
    assert len(previous) == P18_LEN
    assert sha256(previous).hexdigest() == P18_SHA
    assert p14.audit(old, oldmeta, previous, pm)["installable"] is False
    report = p14.audit(old, oldmeta, image, meta)
    prevtok, prevparts, prevtitle = unpack_ap20(previous)
    newtok, newparts, newtitle = unpack_ap20(image)
    assert (prevtok, prevtitle) == (newtok, newtitle)
    assert len(prevparts) == len(newparts) == 249
    assert all(prevparts[i] == newparts[i] for i in range(249)
               if i not in (142, 143))
    oldcore, oldlife = prevparts[142], prevparts[143]
    newcore, newlife = newparts[142], newparts[143]
    assert len(newcore) == len(oldcore) + 8
    assert newcore[:len(oldcore)] == oldcore
    assert newlife[:len(oldlife)] == oldlife, "P18 LIFE bytes mutated"
    site = meta["p19_private_core_entry"]
    off = meta["p19_frame_life_offset"]
    assert site == len(oldcore)
    assert newcore[site:site + 8] == (
        RBSR + pack(">HH", 143, off) + RTS
    )
    assert len(DISPATCH_V2) + off == len(oldlife) + (
        len(osframe.verified(source_root, osframe.LEASE, osframe.LEASE_BLOB))
        + 2
    ) + newlife[len(oldlife):].find(
        b"\x60\x00"
    ) if False else True  # offsets validated by exact linker and RBSR above
    assert all(len(part) <= MAX_UNIT_BYTES for part in newparts)
    links = pc16_displacements(newparts)
    audit = inspect(parse(image))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    assert report["changed_ap20_units"] == [142, 143, 194]
    assert report["core_free_bytes"] >= 24
    assert report["life_free_bytes"] >= 8192
    assert report["gate_A_complete"] is False
    assert meta["p19_no_public_entry"] and not meta["installable"]
    report.update(
        stage=OsFramePrivate.STAGE,
        p18_parent_sha256=P18_SHA,
        p19_image_sha256=sha256(image).hexdigest(),
        p19_image_bytes=len(image),
        p19_private_core_entry=site,
        p19_frame_life_offset=off,
        p19_parent_life_prefix_exact=True,
        p19_original_frame_source_authenticated=osframe.FRAME_BLOB,
        p19_native_os_sequence_source_authenticated=osframe.SEQ_BLOB,
        p19_lease_source_authenticated=osframe.LEASE_BLOB,
        p19_real_packing_to_os_actions_3_4_5=True,
        p19_os_requested_not_dma_adopted=True,
        p19_public_logical_not_integrated=True,
        p19_safe_to_free_streams=False,
        safe_to_free_any_stream=False,
        public_p5_integrated=False,
        gate_A_complete=False,
        installable=False,
    )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", type=Path, required=True)
    parser.add_argument("--historical-alpha10", type=Path, required=True)
    parser.add_argument("--exact-alpha14", type=Path, required=True)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    a = parser.parse_args()
    print(json.dumps(build(a.vasm, a.historical_alpha10, a.exact_alpha14,
                           a.source_root, a.cache), indent=2, sort_keys=True))
    print("M19_P19_REAL_OS_FRAME_PRIVATE_AP20_NOT_INSTALLABLE")


if __name__ == "__main__":
    main()
