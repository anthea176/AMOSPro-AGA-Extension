#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P16: a deliberately UNCALLED private CORE -> LIFE root-auth entry.

Use the P14/P15 authenticated source-linked AP20 builder unchanged.
Append one 8-byte private CORE marker and the independently assembled
read-only P16 LIFE discriminator, relocate the marker with the historical
RBSR format, and prove that every pre-existing CORE/LIFE byte is identical.
This is NOT a public AMOS command, P5 activation, Gate A or DMA fence.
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
import m19_s3a3_v14_checkpoint as checkpoint
import build_m19_s3a3_v15_ap20_in_memory as p14
import build_m19_s3a3_p15_private_ap20_in_memory as p15

SOURCE = "M19_S3A3_P16_PRIVATE_ROOT_AUTH_MC68020.s"
SOURCE_BLOB = "4b5eebdec8144ed6d4874f2f515cc712435b35b8"
CORE_MARKER = bytes.fromhex("a55a53b300074e75")
PRIOR_SHA256 = "3547e341491d73139a1936a2895dd606e1291ed2331718075f69c73ad4ba6292"
CORE_LABEL = "s3x_p16_private_entry"
LIFE_LABEL = "P16_AUTH_GUARD"


def verified_source(folder):
    raw = (Path(folder) / SOURCE).read_bytes()
    assert p15.git_blob(raw) == SOURCE_BLOB, "P16 private auth source changed"
    assert b"AGA_NATIVE_MIN_CPU: MC68020" in raw
    assert raw.count(b"P16_AUTH_GUARD:") == 1
    assert b"cmpi.l #$000f0858,-4(a0)" in raw
    assert b"cmpi.l #$41475350,-8(a0)" in raw
    assert b"cmpi.w #1,-42(a0)" in raw
    assert b"moveq #1,d0" in raw and b"moveq #0,d0" in raw
    for forbidden in (b"FreeVec", b"FreeCopList", b"jsr -", b"P5_REQUEST:",
                      b"P5_RETIRE:", b"P8_VERIFY:", b"Disable"):
        assert forbidden not in raw, ("forbidden P16 operation", forbidden)
    return raw


class PrivateEntry(p15.PrivateSource):
    STAGE = "M19_P16_V15_PRIVATE_CORE_LIFE_ROOT_AUTH"
    CORE_LABELS = p15.PrivateSource.CORE_LABELS + (CORE_LABEL,)
    LIFE_LABELS = p15.PrivateSource.LIFE_LABELS + (LIFE_LABEL,)

    def prepare(self, work, source, glue):
        verified_source(source)
        super().prepare(work, source, glue)
        shutil.copyfile(Path(source) / SOURCE, Path(work) / SOURCE)
        path = Path(work) / glue
        prior = path.read_text(encoding="ascii")
        assert prior.rstrip().endswith("rts")
        assert CORE_LABEL + ":" not in prior
        path.write_text(
            prior + "\n; P16 private / NO public dispatch or caller\n" +
            CORE_LABEL + ":\n    dc.w $a55a,$53b3,$0007\n    rts\n",
            encoding="ascii",
        )

    def life_source(self, source):
        verified_source(source)
        return super().life_source(source) + '\n    include "' + SOURCE + '"\n'

    def relocate(self, core, child, labels, life_index, dispatcher_size):
        core, info = super().relocate(core, child, labels, life_index,
                                     dispatcher_size)
        assert CORE_LABEL in labels and LIFE_LABEL in labels
        site, offset = labels[CORE_LABEL], labels[LIFE_LABEL]
        assert life_index == 143
        assert site == len(core) - len(CORE_MARKER)
        assert core[site:] == CORE_MARKER and core.count(CORE_MARKER) == 1
        assert offset % 2 == 0 and 0 <= offset < 65536
        assert dispatcher_size == len(DISPATCH_V2)
        assert dispatcher_size + offset < len(child)
        # Reuse the exact AP20 cross-unit relocation contract already
        # employed by CORE's prior private lifecycle/slot0 bridges.
        bridge = RBSR + pack(">HH", life_index, offset) + b"\x4e\x75"
        assert len(bridge) == len(CORE_MARKER) == 8
        core = core[:site] + bridge
        assert len(core) <= MAX_UNIT_BYTES
        assert info["private_helper_referenced_by_core"] is False
        info.update(
            p16_private_core_entry=site,
            p16_private_life_auth_offset=offset,
            p16_private_auth_referenced_by_core=True,
            p16_existing_p5_p8_referenced_by_core=False,
            public_p5_integrated=False,
            installable=False,
        )
        return core, info


def standalone(vasm, source_dir):
    verified_source(source_dir)
    with tempfile.TemporaryDirectory(prefix="m19_p16_auth_") as folder:
        result = []
        for i in range(2):
            out = Path(folder) / ("auth%d.bin" % i)
            run([str(vasm), "-I", str(source_dir), "-m68020", "-Fbin",
                 "-no-opt", "-quiet", "-o", str(out), str(source_dir / SOURCE)],
                check=True)
            result.append(out.read_bytes())
        assert len(result[0]) > 30
        assert result[0] == result[1], "P16 double VASM assembly differs"
        return result[0]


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
    saved = p14.EXT
    try:
        p14.EXT = p15.PrivateSource()
        previous, prev_meta = p14._v15(
            vasm, alpha10, exact.read_bytes(), source_root, parent
        )
        p14.EXT = PrivateEntry()
        image, meta = p14._v15(
            vasm, alpha10, exact.read_bytes(), source_root, parent
        )
    finally:
        p14.EXT = saved
    assert sha256(previous).hexdigest() == PRIOR_SHA256
    assert p14.audit(old, old_meta, previous, prev_meta)["installable"] is False
    report = p14.audit(old, old_meta, image, meta)
    _, prev_parts, _ = unpack_ap20(previous)
    _, new_parts, _ = unpack_ap20(image)
    prior_core, prior_life = prev_parts[142], prev_parts[143]
    core, life = new_parts[142], new_parts[143]
    site, offset = meta["p16_private_core_entry"], meta["p16_private_life_auth_offset"]
    guard = standalone(vasm, source_root / "src/native/m19_s3")
    assert len(core) == len(prior_core) + 8
    assert core[:len(prior_core)] == prior_core, "old CORE byte changed"
    assert prior_core[-2:] == b"\x4e\x75", "old CORE does not end in RTS"
    assert site == len(prior_core)
    assert core[site:] == RBSR + pack(">HH", 143, offset) + b"\x4e\x75"
    assert len(life) == len(prior_life) + len(guard)
    assert life[:len(prior_life)] == prior_life, "old LIFE byte changed"
    assert life.endswith(guard), "P16 LIFE guard changed by AP20 assembly"
    assert len(DISPATCH_V2) + offset == len(prior_life)
    assert report["changed_ap20_units"] == [142, 143, 194]
    assert report["public_tokens_unchanged"]
    assert meta["private_helper_referenced_by_core"] is False
    assert meta["public_p5_integrated"] is False
    assert report["safe_to_free_any_stream"] is False
    assert report["installable"] is False
    report.update(
        stage="M19_S3A3_P16_PRIVATE_ROOT_AUTH_LINK_IN_MEMORY",
        p15_parent_sha256=PRIOR_SHA256,
        p16_source_blob=SOURCE_BLOB,
        p16_guard_bytes=len(guard),
        p16_guard_sha256=sha256(guard).hexdigest(),
        guard_matches_standalone=True,
        p16_core_private_entry=site,
        p16_life_private_offset=offset,
        old_core_prefix_identical=True,
        old_life_prefix_identical=True,
        old_core_tail_rts=True,
        core_private_bridge_bytes=8,
        p16_existing_public_call_sites_unchanged=True,
        p16_requires_pre_authenticated_borrow=True,
        p16_return_one_is_not_ownership_or_dma_proof=True,
        private_guard_no_p5_call=True,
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
    args = parser.parse_args()
    print(json.dumps(build(args.vasm, args.historical_alpha10,
                           args.exact_alpha14, args.source_root,
                           args.cache), indent=2, sort_keys=True))
    print("M19_P16_PRIVATE_CORE_LIFE_AUTH_ONLY_NO_PUBLIC_NO_DMA_NO_INSTALL")


if __name__ == "__main__":
    main()
