#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P20: assemble real LOGICAL+CHECKED+low native behind P19 OS FRAME.

The public parser is NOT redirected yet. The safe CPU LOF witness returns
sticky -211 rather than pretending DMA has retired or reporting success.
Real v15 AP20, inherited P18/P19 source-linked owner/frame, no binary
patches; 249 AMOS tokens unchanged. No dist export or installable claims.
"""
import argparse
import json
from hashlib import sha256
from pathlib import Path
from struct import pack

from compiler_relocation import unpack_ap20, RBSR
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import parse, inspect, token_role_issues

import build_m19_s3a3_v15_ap20_in_memory as p14
import build_m19_s3a3_p19_os_frame_ap20_in_memory as p19
import build_m19_s3a3_p18_os_owner_ap20_in_memory as p18
import m19_s3a3_p20_public_source as p20

CHK = "s3x_p20_checked_entry"
LOW = "s3x_p20_low_entry"
CHK_MARKER = bytes.fromhex("a55a53b3000b4e75")
LOW_MARKER = bytes.fromhex("a55a53b3000c4e75")
RTS = bytes.fromhex("4e75")


class OsLogicalLinked(p19.OsFramePrivate):
    STAGE = "M19_P20_OS_FRAME_CHECKED_LOGICAL_PUBLIC_LOW_AP20"
    CORE_LABELS = p19.OsFramePrivate.CORE_LABELS + (CHK, LOW)
    LIFE_LABELS = p19.OsFramePrivate.LIFE_LABELS + (
        "AGSP_S3A3_CHECKED", "AGSP_S3A3_LOGICAL", "s3xp_low"
    )

    def prepare(self, work, source, glue):
        super().prepare(work, source, glue)
        orig = Path(work) / glue
        s = orig.read_text(encoding="ascii")
        assert CHK + ":" not in s and LOW + ":" not in s
        assert s.rstrip().endswith("rts")
        s += (
            "\n; P20 sourced checked/logical and low adapter (AMOS token unchanged)\n"
            + CHK + ":\n    dc.w $a55a,$53b3,$000b\n    rts\n"
            + LOW + ":\n    dc.w $a55a,$53b3,$000c\n    rts\n"
        )
        orig.write_text(s, encoding="ascii")

    def life_source(self, source):
        prefix = super().life_source(source)
        return p20.full_life_with_low(source, prefix)

    def relocate(self, core, child, labels, life_index, dispatcher_size):
        # P19's standalone adapter requires its marker to be the FINAL
        # 8 CORE bytes. P20 adds two real stubs after it; source-link
        # P18 first, then relocate P19 at its exact authenticated site.
        # Do not relax P19's production identity assertion.
        core, meta = p18.OsOwnerPrivate.relocate(
            self,core,child,labels,life_index,dispatcher_size
        )
        assert life_index == 143 and dispatcher_size == len(DISPATCH_V2)
        p19_site=labels[p19.ENTRY]
        p19_target=labels[p19.FRAME]
        assert p19_site==labels[p18.CORE_LABEL]+8
        assert p19_site+24==len(core)
        assert core[p19_site:p19_site+8]==p19.MARKER
        assert 0<p19_target<65536 and not p19_target&1
        core=(core[:p19_site]+RBSR+pack(">HH",143,p19_target)
              +RTS+core[p19_site+8:])
        meta.update(p19_private_core_entry=p19_site,
                    p19_frame_life_offset=p19_target,
                    p19_private_rbsr_verified=True,
                    p19_os_frame_packs_real_detached_streams=True,
                    p19_frame_os_3_4_5_no_raster=True,
                    p19_observed_rc_is_2_not_public_1=True,
                    p19_no_public_entry=True,
                    p19_no_dma_retirement=True,installable=False)
        assert core.count(CHK_MARKER) == core.count(LOW_MARKER) == 1
        sites=(labels[CHK], labels[LOW])
        targets=(labels["AGSP_S3A3_CHECKED"], labels["s3xp_low"])
        assert sites[0] == meta["p19_private_core_entry"] + 8
        assert sites[1] == sites[0] + 8 == len(core)-8
        for site, target, marker in zip(sites, targets,
                                        (CHK_MARKER, LOW_MARKER)):
            assert core[site:site+8] == marker
            assert 0 < target < 65536 and not target&1
            core = core[:site] + RBSR + pack(">HH",143,target) + RTS + core[site+8:]
        assert len(core)<=MAX_UNIT_BYTES
        meta.update(p20_checked_core_site=sites[0],
                    p20_low_core_site=sites[1],
                    p20_checked_life_offset=targets[0],
                    p20_low_life_offset=targets[1],
                    p20_public_low_code_linked=True,
                    p20_public_amos_token_routed=False,
                    p20_dma_retirement_proven=False,
                    installable=False)
        return core, meta


def build(vasm, alpha10, exact, source_root, cache, *, include_image=False):
    import build_m19_s3a2_in_memory as parent
    vasm, alpha10, exact, source_root, cache = map(
        lambda p: Path(p).resolve(),
        (vasm,alpha10,exact,source_root,cache)
    )
    from m19_s3a3_lifetime_source import BASE_SHA
    assert sha256(exact.read_bytes()).hexdigest()==BASE_SHA
    old, oldmeta = p14._baseline(
        vasm,alpha10,exact.read_bytes(),source_root,cache,parent
    )
    # The historical v14 builder reserves 16 KiB for FUTURE growth
    # after already checking actual AP20 size and PC16. P20 adds real
    # CHECKED/LOGICAL code and needs a smaller explicit 8 KiB future
    # margin. This is P20 private only: never relax default parent CI.
    prior=p14.EXT
    link_original=p14.pack_linked_revision
    original_reserve=parent.RESERVE
    assert original_reserve==16384
    def p20_link(parent_module, *args, **kwargs):
        assert parent_module is parent
        assert parent_module.RESERVE==original_reserve
        parent_module.RESERVE=8192
        try:
            return link_original(parent_module,*args,**kwargs)
        finally:
            parent_module.RESERVE=original_reserve
    try:
        p14.EXT=OsLogicalLinked()
        p14.pack_linked_revision=p20_link
        image, meta=p14._v15(vasm,alpha10,exact.read_bytes(),source_root,parent)
    finally:
        p14.pack_linked_revision=link_original
        p14.EXT=prior
        assert parent.RESERVE==original_reserve
    report=p14.audit(old,oldmeta,image,meta)
    tok,parts,title=unpack_ap20(image)
    assert len(parts)==249
    core,life=parts[142],parts[143]
    assert len(core)<=MAX_UNIT_BYTES
    assert len(life)<=MAX_UNIT_BYTES
    assert report["changed_ap20_units"]==[142,143,194]
    assert report["core_free_bytes"]>=12
    assert report["life_free_bytes"]>=4096
    assert meta["p20_public_low_code_linked"]
    assert meta["p20_public_amos_token_routed"] is False
    assert meta["public_p5_integrated"] is False
    assert meta["installable"] is False
    links=pc16_displacements(parts)
    a=inspect(parse(image))
    assert not a["issues"] and not token_role_issues(a["tokens"])
    for label,site,key in (
        ("checked",meta["p20_checked_core_site"],"p20_checked_life_offset"),
        ("low",meta["p20_low_core_site"],"p20_low_life_offset")
    ):
        assert core[site:site+8]==(
            RBSR + pack(">HH",143,meta[key]) + RTS
        ),label
    report.update(
        stage=OsLogicalLinked.STAGE,
        p20_image_sha256=sha256(image).hexdigest(),
        p20_image_bytes=len(image),
        p20_checked_life_offset=meta["p20_checked_life_offset"],
        p20_low_life_offset=meta["p20_low_life_offset"],
        p20_public_parser_routed=False,
        p20_frame_still_holds_both_dma_generations=True,
        p20_public_success_after_os_witness=False,
        p20_source_assembled_in_one_real_life=True,
        p20_future_growth_reserve_bytes=8192,
        p20_reserve_is_private_only=True,
        gate_A_complete=False,installable=False,
        safe_to_free_any_stream=False,
    )
    return (report, image, meta) if include_image else report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", type=Path, required=True)
    parser.add_argument("--historical-alpha10", type=Path, required=True)
    parser.add_argument("--exact-alpha14", type=Path, required=True)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    a=parser.parse_args()
    print(json.dumps(build(a.vasm,a.historical_alpha10,a.exact_alpha14,
                           a.source_root,a.cache),indent=2,sort_keys=True))
    print("M19_P20_OS_LOGICAL_PUBLIC_LOW_SOURCE_LINKED_NOT_INSTALLABLE")


if __name__=="__main__":
    main()
