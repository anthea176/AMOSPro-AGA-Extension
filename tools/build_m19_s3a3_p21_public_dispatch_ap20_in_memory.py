#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P21: source-reassemble the REAL AMOS Sprite public unit against P20 OS LIFE.

The P20 image is rebuilt from the authentic v14 checkpoint, not a binary
extraction. The existing public typed-query/mutation emitter and AP20
source label relocation are re-used. A new 12-byte CORE stamp/trampoline
points at the *already source-linked* P20 s3xp_low entry. The 249-entry
public token table and legacy code stay byte-exact except the seven
source-witnessed Sprite command trampolines. No explicit exclusive Open
selector token has been added; no public publication RC1 or safe DMA free.
"""
from pathlib import Path
from hashlib import sha1,sha256
from struct import pack,unpack_from
import argparse,json

from compiler_relocation import unpack_ap20,repack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import parse,inspect,token_role_issues,walk_tokens
import build_m19_s3a2_in_memory as parent
import build_m19_s3a3_v15_ap20_in_memory as p14
import build_m19_s3a3_p20_os_logical_ap20_in_memory as p20
import m19_s3a3_dispatch_source as dispatch

# All code comes from checked current repository sources, never from .Lib.
PUBLIC_EMITTER="14a13ddae303600529671e5dc5e8c9917f017059"
PUBLIC_QUERY="e65a5c51e28a51eb2dc15f71d97c623c4dbf81d2"
PUBLIC_NATIVE="8abff5e045ce4bedc06383190f6b9f685b52354e"
SPRITE=194
CORE=142
LIFE=143
P20_SHA="a173e854f1d4e4919e61354dd473f5af62d578a863ebf9dd94aa8fb92209c6d2"
MOVE_SITES=(("bank_edit_at",3),("geometry_at",2),
            ("sprite_collision_at",1),("sprite_mixed_at",1))


def blob(path):
    raw=Path(path).read_bytes()
    return sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()


def verified_sources(source_root):
    root=Path(source_root)
    checks={
        root/"tools/m19_s3a3_dispatch_source.py":PUBLIC_EMITTER,
        root/"tools/m19_s3a3_query_source.py":PUBLIC_QUERY,
        root/"src/native/m19_s3/M19_S3A3_PUBLIC_MUTATION_MC68020.s":PUBLIC_NATIVE,
    }
    for p,want in checks.items():
        assert blob(p)==want,("source drift",str(p),blob(p))
        assert b"AGA_NATIVE_MIN_CPU: MC68020" in p.read_bytes()
    return sorted(str(p.relative_to(root)) for p in checks)


def route_existing_sprite(vasm,source_root,cache,image,meta,*,include_image=False):
    """Emit the actual Sprite unit and relocate only source-labelled entries."""
    tok,parts,title=unpack_ap20(image)
    assert len(parts)==249 and meta["sprite_group"]==SPRITE
    assert meta["p20_public_low_code_linked"]
    assert meta["p20_public_amos_token_routed"] is False
    assert meta["root_bytes"]==2080 and meta["registry_version"]==15
    core=parts[CORE]
    beforelen=len(core)
    state=meta["session_labels"]["L_UNIT142_001C2"]
    l=meta["session_labels"]
    source_root=Path(source_root).resolve()
    verified_sources(source_root)
    info=dict(meta,public_low_offset=meta["p20_low_life_offset"])
    # The validated P20 CORE already exposes backend, checked, cache
    # and logical entries. This 12-byte stamp matches the old qualified
    # public mutation code's sole dynamic callable address.
    stamp,extra=dispatch.core_tail(vasm,source_root,info,core)
    assert len(stamp)==12 and stamp[:4]==b"S3Q1"
    assert stamp[4:]==RBSR+pack(">HH",LIFE,info["public_low_offset"])+b"\x4e\x75"
    eq={
        "XP_STAMP_DELTA":beforelen-state,
        "XP_CACHE_DELTA":l["L_UNIT142_0666C"]-state,
        "XP_CHECK_DELTA":meta["p20_checked_core_site"]-state,
        **extra,
    }
    assert len(eq)==6 and "XP_LOW_DELTA" in eq and "XP_PLAN_DELTA" in eq
    eqtext="\n".join(f"{k} equ {v}" for k,v in eq.items())
    # The historical v14 emitter's schema context would overwrite P20's
    # 2136-byte v15 owner. Temporarily call precisely the v15 source
    # schema used by P20, while preserving the original public emitter.
    old_schema=dispatch.with_schema
    assert old_schema is not p14._with_v15_schema
    try:
        dispatch.with_schema=p14._with_v15_schema
        raw,offsets=dispatch.revise_sprite(
            vasm,source_root,cache,parts,meta,eqtext,
            mixed=True,upper_frame=True,upper_retire=True,
            upper_acquire=True,public_rearm=True,
            retired_upper=True,upper_attached=True,
            retired_db=True,focus=True,
        )
    finally:
        dispatch.with_schema=old_schema
    assert raw.endswith(parent.SLOT) and raw.count(parent.SLOT)==1
    assert set(k for k,_ in MOVE_SITES).issubset(offsets)
    oldsite=meta["mixed_site"]
    old_tail=parts[SPRITE][oldsite:oldsite+8]
    assert len(old_tail)==8 and old_tail[:2]==RBSR
    assert old_tail==RBSR+pack(">HH",meta["bob_group"],meta["bob_at"])+b"\x4e\x75"
    assert len(raw) >= 8 and raw[-8:]==parent.SLOT
    out=list(parts)
    out[CORE]=core+stamp
    out[SPRITE]=raw[:-8]+old_tail
    assert len(out[CORE])<=MAX_UNIT_BYTES
    assert all(len(p)<=MAX_UNIT_BYTES for p in out)
    assert out[CORE][:beforelen]==core
    assert out[LIFE]==parts[LIFE]
    moved={}
    for key,count in MOVE_SITES:
        for i in range(count):
            old_off=meta[key]+4*i
            new_off=offsets[key]+4*i
            assert old_off not in moved
            moved[old_off]=new_off
    changed={}
    for i,part in enumerate(parts):
        if not part.startswith(RBSR):
            continue
        grp,off=unpack_from(">HH",part,2)
        if grp!=SPRITE:
            continue
        if off in moved:
            new_off=moved[off]
            out[i]=RBSR+pack(">HH",SPRITE,new_off)+part[6:]
            changed[i]=(off,new_off)
        else:
            assert off<meta["sprite_at"]+36,(i,off)
    assert sorted({off for off,_ in changed.values()})==sorted(moved)
    assert len(changed)==7
    assert out[SPRITE][-8:]==old_tail
    assert all(out[i]==parts[i] for i in range(len(parts))
               if i not in (CORE,SPRITE,*changed))
    pc16=pc16_displacements(out)
    # No unsupported assertion that the full historic 16-KiB reserve
    # still fits in the final public Sprite unit. Check real capacity
    # and a separate 8-KiB LIFE future margin.
    assert MAX_UNIT_BYTES-len(out[LIFE])>=8192
    assert MAX_UNIT_BYTES-len(out[SPRITE])>=0
    trial=list(out)
    trial[LIFE]+=bytes(8192)
    assert len(trial[LIFE])<=MAX_UNIT_BYTES
    pc16_displacements(trial)
    result=repack_ap20(image,tok,out,title)
    assert unpack_ap20(result)==(tok,out,title)
    audit=inspect(parse(result))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    names=[r["name"] for r in walk_tokens(tok)
           if "sprite" in r["name"]]
    report=dict(
        stage="M19_P21_V15_EXISTING_PUBLIC_SPRITE_OS_FRAME_DISPATCH",
        p20_parent_sha256=sha256(image).hexdigest(),
        p21_image_sha256=sha256(result).hexdigest(),
        p21_image_bytes=len(result),
        p21_core_free=MAX_UNIT_BYTES-len(out[CORE]),
        p21_life_free=MAX_UNIT_BYTES-len(out[LIFE]),
        p21_sprite_free=MAX_UNIT_BYTES-len(out[SPRITE]),
        p21_reassembled_public_sprite_source=True,
        p21_original_p20_life_byte_identical=True,
        p21_existing_token_stubs_redirected=sorted(changed),
        p21_existing_token_offsets_witnessed=len(changed),
        p21_core_stamp_bytes=len(stamp),
        p21_public_native_flags=dict(
            mixed=True,upper_frame=True,upper_retire=True,
            upper_acquire=True,public_rearm=True,
            retired_upper=True,upper_attached=True,
            retired_db=True,focus=True),
        p21_owner_low_entry=meta["p20_low_life_offset"],
        p21_pc16_max=max(map(abs,pc16.values())),
        p21_public_sprite_token_names=names,
        p21_public_exclusive_open_selector_token=False,
        p21_public_rc1_after_os_witness=False,
        p21_hardware_dma_retirement_proven=False,
        safe_to_free_any_stream=False,
        public_tokens_unchanged=True,public_sprite_dispatch=True,
        installable=False,gate_A_complete=False,
    )
    return (report,result) if include_image else report


def build(vasm,alpha10,exact,source_root,cache,*,include_image=False):
    report,image,meta=p20.build(
        vasm,alpha10,exact,source_root,cache,include_image=True
    )
    assert report["p20_image_sha256"]==sha256(image).hexdigest()==P20_SHA
    linked=route_existing_sprite(
        Path(vasm).resolve(),Path(source_root).resolve(),
        Path(cache).resolve(),image,meta,include_image=include_image)
    result, output=(linked if include_image else (linked,None))
    assert result["p20_parent_sha256"]==report["p20_image_sha256"]
    assert not result["installable"]
    return (result,output,meta) if include_image else result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--historical-alpha10",type=Path,required=True)
    parser.add_argument("--exact-alpha14",type=Path,required=True)
    parser.add_argument("--source-root",type=Path,required=True)
    parser.add_argument("--cache",type=Path,required=True)
    a=parser.parse_args()
    print(json.dumps(build(a.vasm,a.historical_alpha10,a.exact_alpha14,
                           a.source_root,a.cache),indent=2,sort_keys=True))
    print("M19_P21_EXISTING_AMOS_SPRITE_DISPATCH_LINKED_NO_RC1_NOT_INSTALLABLE")


if __name__=="__main__":
    main()
