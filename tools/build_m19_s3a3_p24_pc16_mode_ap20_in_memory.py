#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P24: fix P22 cross-unit PC16 by putting a dedicated mode group BEFORE CORE.

This is NOT a binary patch. Assemble the established native mode/Open
algorithm from its exact source, and link it to authentic P21 native units.
Unlike P22, none of the mode's four RBSR calls comes from distant Sprite.
The MODE dispatcher is located immediately before CORE's dispatcher, so
AMOS/Compiler's signed PC16 RBSR group jump fits.

The original legacy public Open enters CORE at +$470, which is an exact
source-verified BRA.L to the private s3x_open_hook near CORE end. The
new wrapper calls that same s3x_open_hook via the CORE group's RBSR
dispatcher (not via the far-away first $470 bytes). Its old prologue and
return path are identical. All RBSR sites, including the 4 mode relays,
must pass a signed PC16 group-base displacement audit.

Gate A source/relocation candidate ONLY. OS DSP/DMACON, DMA adoption and
AMOS Runtime/Compiler tests are still unproven. No dist write, no RC1.
"""
import argparse,json
from hashlib import sha256
from pathlib import Path
from struct import pack,pack_into,unpack_from

from compiler_relocation import unpack_ap20,repack_ap20,GETP,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements,MAX_PC16
from audit_ap20 import parse,inspect,token_role_issues,walk_tokens,token
import build_m19_s3a3_p21_public_dispatch_ap20_in_memory as p21
import build_m19_s3a3_p22_public_mode_ap20_in_memory as p22
import m19_s3a3_public_mode_source as mode_source

P21_SHA=p22.P21_SHA
CORE,LIFE,SPRITE=p22.CORE,p22.LIFE,p22.SPRITE
RTS=bytes.fromhex("4e75")
PREFIX_MODE_INDEX=CORE+4


def internal_pc16(parts,group_sites):
    """Check actual Compiler-style BSR.W to RBSR group entry, not fake JSR."""
    begins=[]
    p=0
    for part in parts:
        begins.append(p)
        p+=len(part)
    actual=[]
    for group,sites in group_sites.items():
        assert parts[group].startswith(DISPATCH_V2),(group,"not native")
        assert len(set(sites))==len(sites)
        for site in sites:
            code=parts[group]
            assert code[site:site+2]==RBSR,(group,site)
            target,offset=unpack_from(">HH",code,site+2)
            assert parts[target].startswith(DISPATCH_V2),(target,"target")
            assert not offset&1 and offset<len(parts[target])-len(DISPATCH_V2)
            # The BSR.W goes to the target group's V2 dispatcher; the
            # inline unsigned offset is then consumed by that dispatcher.
            displacement=begins[target]-begins[group]-site-2
            assert not displacement&1
            assert -MAX_PC16<displacement<MAX_PC16,(
                "RBSR internal PC16 overrun",group,site,target,displacement
            )
            actual.append((group,site,target,displacement))
    return actual


def link_mode(vasm,source_root,image,meta,*,include_image=False):
    tok,old,title=unpack_ap20(image)
    assert sha256(image).hexdigest()==P21_SHA and len(old)==249
    assert meta["sprite_group"]==SPRITE
    assert meta["p20_public_low_code_linked"]
    assert meta["p20_public_amos_token_routed"] is False
    source=Path(source_root)/"src/native/m19_s3"
    p22.verified(source/p22.MODE,p22.MODE_SHA)
    p22.verified(source/p22.CELL,p22.CELL_SHA)
    core=old[CORE]
    assert len(core)==MAX_UNIT_BYTES-6
    labels=meta["session_labels"]
    cell_diff=labels["p2f_root"]-len(core)
    assert -32766<cell_diff<0 and not cell_diff&1
    accessor,accessor_labels=mode_source.tail(
        Path(vasm).resolve(),source/p22.CELL,
        {"S3XP_OLD_CELL":cell_diff},("s3xp_p22_cell_read",)
    )
    assert accessor_labels=={"s3xp_p22_cell_read":0}
    assert len(accessor)==6 and accessor[:2]==bytes.fromhex("203a")
    assert accessor[-2:]==RTS
    core_new=core+accessor
    assert len(core_new)==MAX_UNIT_BYTES

    rows=list(walk_tokens(tok))
    assert not any(r["name"]==p22.TOKEN for r in rows)
    opener=next(r for r in rows if r["name"]=="aga screen open")
    assert opener["instruction"]==1
    old_open_stub=old[opener["function"]]
    assert old[opener["function"]-1]==GETP
    assert old_open_stub[:2]==RBSR and old_open_stub[6:8]==RTS
    old_group,old_open_offset=unpack_from(">HH",old_open_stub,2)
    assert old_group==CORE
    d=len(DISPATCH_V2)
    original_open=labels["ENTRY_LEGACY_SCREEN_OPEN_00000"]
    # The historical public Open token may have its own entry thunk;
    # the authoritative legacy Open BRA.L is independently source-labelled
    # at $470. Do not equate two distinct entry coordinates by assumption.
    assert original_open==0x470
    assert not old_open_offset&1 and 0<=old_open_offset<len(core)-d
    assert core[original_open:original_open+2]==bytes.fromhex("60ff")
    branch=unpack_from(">i",core,original_open+2)[0]
    target=original_open+2+branch
    assert target==labels["s3x_open_hook"]
    assert target>labels["s3x_select"]
    assert core[target:target+2]==bytes.fromhex("48e7")  # MOVEM.L prologue
    endpoints={
        "select":labels["s3x_select"]-d,
        "cursor":labels["s3x_cursor_mode"]-d,
        "open":target-d,
        "cell":len(core)-d,
    }
    assert all(0<=v<len(core_new)-d and not v&1 for v in endpoints.values())
    src=p22.build_mode_source(source/p22.MODE,CORE,endpoints)
    mode_body,mode_labels=p22.assemble_mode(vasm,src)
    assert len(mode_body)==100
    for name in ("select","cursor","open","cell"):
        at=mode_labels["s3xp_old_"+name]
        assert mode_body[at:at+8]==(
            RBSR+pack(">HH",CORE,endpoints[name])+RTS
        )
    mode=DISPATCH_V2+mode_body
    assert len(mode)<MAX_UNIT_BYTES

    # Insert four existing-contract public marker/stub entries and one
    # native MODE group directly BEFORE the former CORE142 group.
    order=list(range(CORE))+[-1,-2,-3,-4,-5]+list(range(CORE,len(old)))
    mp={i:(i if i<CORE else i+5) for i in range(len(old))}
    get_select,fun_select,get_open,fun_open,mode_group=range(CORE,CORE+5)
    native_core=mp[CORE]
    assert mode_group==PREFIX_MODE_INDEX and native_core==mode_group+1
    native_life=mp[LIFE]
    native_sprite=mp[SPRITE]
    known=p22.known_internal(old,meta)
    modified=list(old)
    modified[CORE]=core_new
    out=[]
    mode_sites=[d+mode_labels["s3xp_old_"+name]
                for name in ("select","cursor","open","cell")]
    for i in order:
        if i in (-1,-3):
            out.append(GETP)
            continue
        if i==-2:
            out.append(RBSR+pack(">HH",mode_group,mode_labels["s3xp_select"])+RTS)
            continue
        if i==-4:
            out.append(RBSR+pack(">HH",mode_group,mode_labels["s3xp_open"])+RTS)
            continue
        if i==-5:
            b=bytearray(mode)
            for at in mode_sites:
                g,off=unpack_from(">HH",b,at+2)
                assert g==CORE
                pack_into(">HH",b,at+2,native_core,off)
            out.append(bytes(b))
            continue
        part=modified[i]
        if part.startswith(RBSR):
            g,off=unpack_from(">HH",part,2)
            out.append(RBSR+pack(">HH",mp[g],off)+part[6:])
        elif i in known:
            b=bytearray(part)
            for at in known[i]:
                assert b[at:at+2]==RBSR
                g,off=unpack_from(">HH",b,at+2)
                pack_into(">HH",b,at+2,mp[g],off)
            out.append(bytes(b))
        else:
            out.append(part)
    assert len(out)==254 and all(len(p)<=MAX_UNIT_BYTES for p in out)
    assert out[native_core].startswith(DISPATCH_V2)
    assert out[native_life].startswith(DISPATCH_V2)
    assert out[native_sprite].startswith(DISPATCH_V2)
    assert out[mode_group].startswith(DISPATCH_V2)
    assert out[fun_select]==RBSR+pack(">HH",mode_group,0)+RTS
    assert out[fun_open]==RBSR+pack(">HH",mode_group,mode_labels["s3xp_open"])+RTS

    # Verify all 249 original code groups byte-for-byte, with ONLY
    # relocatable RBSR group fields changed and 6-byte new CORE accessor.
    for i,part in enumerate(old):
        got=out[mp[i]]
        if part.startswith(RBSR):
            g,off=unpack_from(">HH",part,2)
            assert got==RBSR+pack(">HH",mp[g],off)+part[6:],i
        elif i in known:
            n=bytearray(got[:len(part)])
            for at in known[i]:
                g,off=unpack_from(">HH",part,at+2)
                n[at+2:at+6]=pack(">HH",g,off)
            assert bytes(n)==part,i
        else:
            assert got==part,i

    newtok=bytearray(tok)
    for r in rows:
        inst=mp[r["instruction"]]
        func=mp[r["function"]]
        if r["name"]=="aga screen open":
            func=fun_open
        pack_into(">HH",newtok,r["offset"],inst,func)
    newtok=bytes(newtok[:-6])+token(p22.TOKEN,1,fun_select,"00")+bytes(newtok[-6:])
    after=list(walk_tokens(newtok))
    assert len(after)==len(rows)+1
    assert [(r["name"],r["signature"]) for r in rows]==[
        (r["name"],r["signature"]) for r in after[:-1]
    ]
    assert (after[-1]["name"],after[-1]["signature"],
            after[-1]["instruction"],after[-1]["function"])==(
        p22.TOKEN,"00",1,fun_select
    )
    op2=next(r for r in after if r["name"]=="aga screen open")
    assert (op2["instruction"],op2["function"])==(1,fun_open)
    assert out[fun_open-1]==GETP and out[fun_select-1]==GETP
    public_pc16=pc16_displacements(out)
    sites={mp[i]:tuple(v) for i,v in known.items()}
    sites[mode_group]=tuple(mode_sites)
    internal=internal_pc16(out,sites)
    assert len(internal)==sum(map(len,known.values()))+4
    # Genuine compiler source-layout check, also under 8KiB LIFE growth.
    trial=list(out)
    trial[native_life]+=bytes(8192)
    assert len(trial[native_life])<=MAX_UNIT_BYTES
    pc16_displacements(trial)
    internal_pc16(trial,sites)
    result=repack_ap20(image,newtok,out,title)
    assert unpack_ap20(result)==(newtok,out,title)
    audit=inspect(parse(result))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    max_internal=max(abs(rec[3]) for rec in internal)
    report=dict(
        stage="M19_P24_COMPILER_PC16_SAFE_PUBLIC_EXCLUSIVE_OPEN_V15",
        p21_parent_sha256=P21_SHA,
        p24_image_sha256=sha256(result).hexdigest(),
        p24_image_bytes=len(result),
        p24_entries=len(out),
        p24_mode_group=mode_group,
        p24_original_core_group=native_core,
        p24_original_life_group=native_life,
        p24_original_sprite_group=native_sprite,
        p24_public_exclusive_entry=fun_select,
        p24_public_open_entry=fun_open,
        p24_source_mode_bytes=len(mode_body),
        p24_core_accessor_bytes=len(accessor),
        p24_mode_labels=mode_labels,
        p24_mode_group_rbsr_to_core_safe=True,
        p24_original_open_bra_to_hook_verified=True,
        p24_original_open_target=original_open,
        p24_hook_target=target,
        p24_internal_pc16_count=len(internal),
        p24_internal_pc16_max=max_internal,
        p24_public_pc16_max=max(map(abs,public_pc16.values())),
        p24_core_free=MAX_UNIT_BYTES-len(out[native_core]),
        p24_life_free=MAX_UNIT_BYTES-len(out[native_life]),
        p24_sprite_free=MAX_UNIT_BYTES-len(out[native_sprite]),
        p24_original_token_signatures_preserved=len(rows),
        p24_public_exclusive_token_routed=True,
        p24_public_screen_open_routed=True,
        p24_diagnostic_CPU_emulation=False,
        p24_amos_runtime_tested=False,
        p24_amos_compiler_tested=False,
        p24_hardware_dma_retirement_proven=False,
        safe_to_free_any_stream=False,
        public_rc1_after_cpu_lof=False,
        installable=False,gate_A_complete=False,
    )
    return (report,result,meta) if include_image else report


def build(vasm,alpha10,exact,source_root,cache,*,include_image=False):
    rep,image,meta=p21.build(vasm,alpha10,exact,source_root,cache,
                              include_image=True)
    assert rep["p21_image_sha256"]==sha256(image).hexdigest()==P21_SHA
    return link_mode(Path(vasm).resolve(),Path(source_root).resolve(),image,meta,
                     include_image=include_image)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("vasm","historical-alpha10","exact-alpha14",
                 "source-root","cache"):
        parser.add_argument("--"+name,type=Path,required=True)
    a=parser.parse_args()
    print(json.dumps(build(a.vasm,a.historical_alpha10,a.exact_alpha14,
                           a.source_root,a.cache),indent=2,sort_keys=True))
    print("M19_P24_COMPILER_PC16_SAFE_MODE_SOURCE_LINKED_NOT_INSTALLABLE")


if __name__=="__main__":
    main()
