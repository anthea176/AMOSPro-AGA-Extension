#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P17: append a private CORE -> LIFE borrow-consistency guard after P16.

Authenticated v14 checkpoint -> exact P16 private AP20 -> P17 in-memory AP20.
Do not alter P14/P15/P16 builders, historical source or the public API.
No installable library, P5 invocation, Copper/DMA retirement or Gate B/C/D.
"""
import argparse
import json
import shutil
import tempfile
from hashlib import sha256
from pathlib import Path
from struct import pack
from subprocess import run

from compiler_relocation import RBSR, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
import build_m19_s3a3_v15_ap20_in_memory as p14
import build_m19_s3a3_p15_private_ap20_in_memory as p15
import build_m19_s3a3_p16_private_entry_ap20_in_memory as p16

SOURCE = "M19_S3A3_P17_PRIVATE_BORROW_GUARD_MC68020.s"
SOURCE_BLOB = "eba9dd73701fe2e7b2dd195a2e734c329587c6f3"
P16_SHA256 = "4f926a6d787d375f5ffa540f6ce4f6c0dc506407655c51510ceb115ca8320a47"
P16_BYTES = 219332
CORE_LABEL = "s3x_p17_private_borrow_entry"
LIFE_LABEL = "P17_BORROW_GUARD"
CORE_MARKER = bytes.fromhex("a55a53b300084e75")
RTS = bytes.fromhex("4e75")


def verified_source(folder):
    raw = (Path(folder) / SOURCE).read_bytes()
    assert p15.git_blob(raw) == SOURCE_BLOB, "P17 source provenance mismatch"
    assert b"AGA_NATIVE_MIN_CPU: MC68020" in raw
    assert raw.count(b"P17_BORROW_GUARD:") == 1
    body = raw.split(b"P17_BORROW_GUARD:", 1)[1]
    for needle in (b"cmpi.l #$41475350,-8(a0)", b"cmpi.l #$000f0858,-4(a0)",
                   b"cmpi.w #1,-42(a0)", b"tst.w -12(a0)",
                   b"cmpa.l 16(a0),a1", b"cmpa.l -16(a0),a1",
                   b"moveq #1,d0", b"moveq #0,d0"):
        assert body.count(needle) == 1, ("missing private check", needle)
    for forbidden in (b"jsr ", b"bsr.", b"jmp ", b"trap ", b"movec ",
                      b"move.l d0,(a0)", b"move.l d0,(a1)", b"clr.l "):
        assert forbidden not in body, ("forbidden P17 operation", forbidden)
    return raw


class PrivateBorrow(p16.PrivateEntry):
    STAGE = "M19_P17_V15_INERT_SAME_TASK_BORROW_GUARD"
    CORE_LABELS = p16.PrivateEntry.CORE_LABELS + (CORE_LABEL,)
    LIFE_LABELS = p16.PrivateEntry.LIFE_LABELS + (LIFE_LABEL,)

    def prepare(self, work, source, glue):
        verified_source(source)
        super().prepare(work, source, glue)
        shutil.copyfile(Path(source) / SOURCE, Path(work) / SOURCE)
        gluefile = Path(work) / glue
        prior = gluefile.read_text(encoding="ascii")
        assert prior.rstrip().endswith("rts")
        assert prior.count(p16.CORE_LABEL + ":") == 1
        assert CORE_LABEL + ":" not in prior
        gluefile.write_text(
            prior + "\n; P17 private / no legacy or public caller\n" +
            CORE_LABEL + ":\n    dc.w $a55a,$53b3,$0008\n    rts\n",
            encoding="ascii",
        )

    def life_source(self, source):
        verified_source(source)
        return super().life_source(source) + '\n    include "' + SOURCE + '"\n'

    def relocate(self, core, child, labels, life_index, dispatcher_size):
        assert len(core) >= 16
        assert core[-8:] == CORE_MARKER and core.count(CORE_MARKER) == 1
        assert labels[CORE_LABEL] == len(core)-8
        # The P16 parent requires its marker to be the FINAL CORE eight
        # bytes. Temporarily exclude only P17's own new 8-byte suffix,
        # let the exact P16 parent relocate its unchanged prior marker,
        # and append P17 using the same AP20 RBSR ABI contract.
        prior_core, info = super().relocate(
            core[:-8], child, labels, life_index, dispatcher_size
        )
        assert len(prior_core) == len(core)-8
        assert info["p16_private_core_entry"] == len(prior_core)-8
        assert prior_core[-8:-6] == RBSR
        assert prior_core[-2:] == RTS
        assert life_index == 143 and dispatcher_size == len(DISPATCH_V2)
        offset = labels[LIFE_LABEL]
        assert offset & 1 == 0 and 0 <= offset < 65536
        assert dispatcher_size + offset < len(child)
        entry = RBSR + pack(">HH", life_index, offset) + RTS
        assert len(entry) == len(CORE_MARKER) == 8
        linked = prior_core + entry
        assert len(linked) <= MAX_UNIT_BYTES
        assert info["private_helper_referenced_by_core"] is False
        assert info["public_p5_integrated"] is False
        info.update(
            p17_private_core_entry=labels[CORE_LABEL],
            p17_private_life_borrow_offset=offset,
            p17_private_no_p5_calls=True,
            p17_requires_verified_task_and_borrow=True,
            p17_public_unchanged=True,
            installable=False,
        )
        return linked, info


def standalone(vasm, source_dir):
    verified_source(source_dir)
    with tempfile.TemporaryDirectory(prefix="m19_p17_standalone_") as folder:
        output = []
        for i in range(2):
            dest = Path(folder) / ("guard_%d.bin" % i)
            run([str(vasm), "-I", str(source_dir), "-m68020", "-Fbin",
                 "-no-opt", "-quiet", "-o", str(dest),
                 str(source_dir / SOURCE)], check=True)
            output.append(dest.read_bytes())
        assert len(output[0]) > 50 and output[0] == output[1]
        assert len(output[0]) % 2 == 0
        return output[0]


def build(vasm, alpha10, exact, source_root, cache):
    import build_m19_s3a2_in_memory as parent
    vasm, alpha10, exact, source_root, cache = map(
        lambda p: Path(p).resolve(),
        (vasm, alpha10, exact, source_root, cache),
    )
    verified_source(source_root / "src/native/m19_s3")
    old, old_meta = p14._baseline(
        vasm, alpha10, exact.read_bytes(), source_root, cache, parent
    )
    prior = p14.EXT
    try:
        p14.EXT = p16.PrivateEntry()
        previous, prev_meta = p14._v15(
            vasm, alpha10, exact.read_bytes(), source_root, parent
        )
        p14.EXT = PrivateBorrow()
        image, meta = p14._v15(
            vasm, alpha10, exact.read_bytes(), source_root, parent
        )
    finally:
        p14.EXT = prior
    assert len(previous) == P16_BYTES
    assert sha256(previous).hexdigest() == P16_SHA256
    assert p14.audit(old, old_meta, previous, prev_meta)["installable"] is False
    report = p14.audit(old, old_meta, image, meta)
    tokens_p, parts_p, title_p = unpack_ap20(previous)
    tokens_n, parts_n, title_n = unpack_ap20(image)
    assert tokens_n == tokens_p and title_n == title_p
    assert len(parts_p) == len(parts_n) == 249
    assert all(parts_p[i] == parts_n[i] for i in range(249) if i not in (142,143))
    old_core, old_life = parts_p[142], parts_p[143]
    core, life = parts_n[142], parts_n[143]
    guard = standalone(vasm, source_root / "src/native/m19_s3")
    assert core[:len(old_core)] == old_core, "P16 CORE prefix changed"
    assert old_core[-2:] == RTS
    assert len(core) == len(old_core) + 8
    site = meta["p17_private_core_entry"]
    offset = meta["p17_private_life_borrow_offset"]
    assert site == len(old_core)
    assert core[site:] == RBSR + pack(">HH",143,offset) + RTS
    assert life[:len(old_life)] == old_life, "P16 LIFE prefix changed"
    assert len(life) == len(old_life) + len(guard)
    assert life.endswith(guard)
    assert len(DISPATCH_V2) + offset == len(old_life)
    assert report["changed_ap20_units"] == [142,143,194]
    assert report["installable"] is False and report["gate_A_complete"] is False
    assert report["safe_to_free_any_stream"] is False
    assert meta["private_helper_referenced_by_core"] is False
    assert meta["public_p5_integrated"] is False
    report.update(
        stage="M19_S3A3_P17_PRIVATE_BORROW_GUARD_LINKED_MEMORY",
        p16_parent_sha256=P16_SHA256,
        p17_source_blob=SOURCE_BLOB,
        p17_guard_bytes=len(guard),
        p17_guard_sha256=sha256(guard).hexdigest(),
        p17_core_private_entry=site,
        p17_life_private_offset=offset,
        p17_p16_prefixes_unchanged=True,
        p17_guard_matches_twice_assembled_standalone=True,
        p17_no_public_entry=True,
        p17_no_helper_invocation=True,
        p17_requires_actual_held_semaphore_borrow=True,
        p17_task_parameter_is_not_independent_os_proof=True,
        safe_to_link_public_ap20=False,
        safe_to_free_any_stream=False,
        installable=False,
        gate_A_complete=False,
    )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", required=True, type=Path)
    parser.add_argument("--historical-alpha10", required=True, type=Path)
    parser.add_argument("--exact-alpha14", required=True, type=Path)
    parser.add_argument("--source-root", required=True, type=Path)
    parser.add_argument("--cache", required=True, type=Path)
    a = parser.parse_args()
    print(json.dumps(build(a.vasm, a.historical_alpha10,
                           a.exact_alpha14, a.source_root, a.cache),
                     indent=2, sort_keys=True))
    print("M19_P17_PRIVATE_BORROW_CORE_LIFE_ONLY_NOT_INSTALLABLE_OR_DMA")


if __name__ == "__main__":
    main()
