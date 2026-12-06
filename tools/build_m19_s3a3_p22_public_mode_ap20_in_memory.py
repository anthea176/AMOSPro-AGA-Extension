#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P22: source-link the real public exclusive selector and Screen Open into P21.

Keep v15/P21 CORE+LIFE ownership, every existing Sprite command, and all
historical token signatures. P21 CORE has exactly six spare bytes: one
read-only 6-byte root-cell accessor is assembled there. The already-authored
public mode/Open source is reassembled in the spacious Sprite unit with
source-witnessed local bridge labels to old CORE entry offsets.

Four new *public AP20 entries* (GetP/selector, GetP/Open) are placed adjacent
to Sprite, avoiding unsigned-offset and signed-PC16 overflows. Every RBSR
group operand affected by the new entries is reindexed from source-proven
sites; no native address is guessed from a decompiled Lib. This produces a
noninstallable linker candidate: DMA adoption/retirement and public RC1
are not proved, and AMOS Runtime/Compiler tests have not run.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha1,sha256
from struct import pack,pack_into,unpack_from
import argparse,json

from compiler_relocation import unpack_ap20,repack_ap20,GETP,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import parse,inspect,token_role_issues,walk_tokens,token
from build_m19_s2r_in_memory import assemble_bin
import build_m19_s3a3_p21_public_dispatch_ap20_in_memory as p21
import m19_s3a3_public_mode_source as mode_source

CORE,LIFE,SPRITE=142,143,194
MODE="M19_S3A3_PUBLIC_MODE_MC68020.s"
MODE_SHA="d42b69cfc65ee09bdbab03f8f62b79712361b158"
CELL="M19_S3A3_P22_PUBLIC_CELL_READ_MC68020.s"
CELL_SHA="76ae990088d79028780e39da99652e1d87e8e596"
P21_SHA="5af882c8bcd739e0a09df46089a805ae027c106b23418d79ac8a0e6cf3d1d1e6"
TOKEN="aga sprite exclusive"
RTS=bytes.fromhex("4e75")


def verified(path,expected):
    b=Path(path).read_bytes()
    blob=sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
    assert blob==expected,(str(path),blob)
    assert b"AGA_NATIVE_MIN_CPU: MC68020" in b
    return b.decode("ascii")


def build_mode_source(source, core_group, endpoints):
    """Reuse the actual 68k mode and Open behavior with local RBSR relays."""
    from m19_s2f_clip_source import once
    s=verified(source,MODE_SHA)
    assert s.count("    bsr.w S3XP_OLD_CURSOR\n")==2
    s=once(s,"    bsr.w S3XP_OLD_SELECT\n",
           "    bsr.w s3xp_old_select\n")
    s=s.replace("    bsr.w S3XP_OLD_CURSOR\n",
                "    bsr.w s3xp_old_cursor\n")
    s=once(s,"    bsr.l S3XP_OLD_OPEN\n",
           "    bsr.w s3xp_old_open\n")
    # The original PC-relative read is in CORE, not in Sprite. Re-read
    # it via the exact CORE accessor, preserving the original D0.
    # Preserve the original 'not linked => return' behavior.
    s=once(s,
           "    tst.l S3XP_OLD_CELL(pc)\n    beq.s s3xp_open_return\n",
           "    move.l d0,-(sp)\n"
           "    bsr.w s3xp_old_cell\n"
           "    tst.l d0\n"
           "    bne.s s3xp_open_cell_present\n"
           "    move.l (sp)+,d0\n"
           "    bra.s s3xp_open_return\n"
           "s3xp_open_cell_present:\n"
           "    move.l (sp)+,d0\n")
    assert "    bsr.w S3XP_OLD_" not in s
    assert "    bsr.l S3XP_OLD_" not in s
    assert "    tst.l S3XP_OLD_" not in s
    lines=["; AGA_NATIVE_MIN_CPU: MC68020","s3xp_p22_start:",s]
    for name in ("select","cursor","open","cell"):
        offset=endpoints[name]
        assert isinstance(offset,int) and 0<=offset<65536 and not offset&1
        # These are AP20 RBSR/RTS relay bytes, not arbitrary 68k opcodes.
        lines.extend((
            "s3xp_old_"+name+":",
            "    dc.w $fe31,$"+format(core_group,"04x")+
            ",$"+format(offset,"04x"),
            "    rts",
        ))
    return "\n".join(lines)+"\n"


def assemble_mode(vasm,text):
    names=("s3xp_select","s3xp_open","s3xp_old_select",
           "s3xp_old_cursor","s3xp_old_open","s3xp_old_cell")
    with TemporaryDirectory(prefix="m19_p22_mode_") as folder:
        folder=Path(folder)
        master=folder/"p22_mode.s"
        trailer="    dc.l "+",".join(n+"-s3xp_p22_start" for n in names)+"\n"
        master.write_text(text+trailer,encoding="ascii")
        raw=assemble_bin(Path(vasm).resolve(),folder,master,"labels.bin")
        count=4*len(names)
        positions=dict(zip(names,unpack_from(">"+str(len(names))+"I",
                                           raw,len(raw)-count)))
        master.write_text(text,encoding="ascii")
        code=assemble_bin(Path(vasm).resolve(),folder,master,"p22.bin")
        assert code==raw[:-count]
        assert code==assemble_bin(Path(vasm).resolve(),folder,master,"repeat.bin")
    assert positions["s3xp_select"]==0
    assert 0<positions["s3xp_open"]<len(code)
    assert len(set(positions.values()))==len(names)
    assert all(0<=v<len(code) and not v&1 for v in positions.values())
    for name in names[2:]:
        assert code[positions[name]:positions[name]+2]==RBSR
        assert code[positions[name]+6:positions[name]+8]==RTS
    return code,positions


def known_internal(parts,meta):
    """No opportunistic scan-and-patch: all sites must be source witnessed."""
    # The v15 P20 ancestry never exported the older public Close
    # geometry_sites field; only links actually present in P21 are
    # authenticated by exact positions and the exhaustive native scan.
    known={CORE:[],LIFE:list(meta.get("geometry_sites",())),
           SPRITE:[len(parts[SPRITE])-8]}
    for key in ("lifecycle_sites","cursor_sites","slot0_sites"):
        known[CORE].extend(meta[key])
    for key in ("session_site","backend_site","owner_site","lease_site",
                "frame_site","checked_site","p18_private_core_entry",
                "p19_private_core_entry","p20_checked_core_site",
                "p20_low_core_site"):
        if key in meta:
            known[CORE].append(meta[key])
    known[CORE].append(len(parts[CORE])-8)  # P21 12-byte stamp+RBSR
    assert all(len(sites)==len(set(sites)) for sites in known.values())
    for grp,sites in known.items():
        for at in sites:
            assert parts[grp][at:at+2]==RBSR,(grp,at)
    # The qualified source linker also checked older mixed/layout sites.
    for i,part in enumerate(parts):
        if not part.startswith(DISPATCH_V2):
            continue
        found=[n for n in range(0,len(part)-1,2)
               if part[n:n+2]==RBSR]
        assert found==sorted(known.get(i,[])),(
            "native unresolved site",i,found,known.get(i,[])
        )
    return known


def link_mode(vasm,source_root,image,meta,*,include_image=False):
    tok,old,title=unpack_ap20(image)
    assert len(old)==249 and sha256(image).hexdigest()==P21_SHA
    assert meta["sprite_group"]==SPRITE
    assert meta["p20_public_low_code_linked"]
    assert meta["p20_public_amos_token_routed"] is False
    source=Path(source_root)/"src/native/m19_s3"
    original_mode=verified(source/MODE,MODE_SHA)
    verified(source/CELL,CELL_SHA)
    assert "s3xp_open:" in original_mode
    core=old[CORE]
    assert MAX_UNIT_BYTES-len(core)==6
    labels=meta["session_labels"]
    cell_diff=labels["p2f_root"]-len(core)
    assert -32766<cell_diff<0 and not cell_diff&1
    accessor,off=mode_source.tail(
        Path(vasm).resolve(),source/CELL,
        {"S3XP_OLD_CELL":cell_diff},("s3xp_p22_cell_read",)
    )
    assert off=={"s3xp_p22_cell_read":0}
    assert len(accessor)==6 and accessor[:2]==bytes.fromhex("203a")
    assert accessor[-2:]==RTS
    newcore=core+accessor
    assert len(newcore)==MAX_UNIT_BYTES
    old_sprite=old[SPRITE]
    assert old_sprite.startswith(DISPATCH_V2)
    assert old_sprite[-2:]==RTS

    rows=list(walk_tokens(tok))
    assert not any(row["name"]==TOKEN for row in rows)
    opener=next(row for row in rows if row["name"]=="aga screen open")
    assert old[opener["instruction"]]==GETP
    assert old[opener["function"]].startswith(RBSR)
    assert old[opener["function"]][6:8]==RTS
    prev_grp,prev_off=unpack_from(">HH",old[opener["function"]],2)
    assert prev_grp==CORE
    # AMOS Open is a function-only signature: instruction index is
    # the fixed no-op sentinel, not the GetP preceding its function.
    assert opener["instruction"]==1
    assert old[opener["function"]-1]==GETP
    d=len(DISPATCH_V2)
    endpoints={
        "select":labels["s3x_select"]-d,
        "cursor":labels["s3x_cursor_mode"]-d,
        "open":prev_off,
        "cell":len(core)-d,
    }
    assert all(0<=v<len(newcore)-d for v in endpoints.values())
    mode_text=build_mode_source(source/MODE,CORE,endpoints)
    mode_body,mode_labels=assemble_mode(vasm,mode_text)
    for name in ("select","cursor","open","cell"):
        at=mode_labels["s3xp_old_"+name]
        assert mode_body[at:at+8]==(
            RBSR+pack(">HH",CORE,endpoints[name])+RTS
        )
    first_mode=len(old_sprite)-d
    nextsprite=old_sprite+mode_body
    assert len(nextsprite)<=MAX_UNIT_BYTES

    # Insert two GetP/function pairs immediately BEFORE the Sprite unit.
    # This avoids long PC16 jumps from legacy Aga Screen Open to Sprite.
    # Every old unit number >= SPRITE shifts by four.
    order=list(range(SPRITE))+[-1,-2,-3,-4]+list(range(SPRITE,len(old)))
    mp={i:(i if i<SPRITE else i+4) for i in range(len(old))}
    get_selector,fun_selector,get_open,fun_open=range(SPRITE,SPRITE+4)
    native_sprite=mp[SPRITE]
    assert (get_selector,fun_selector,get_open,fun_open,native_sprite)==(
        194,195,196,197,198
    )
    known=known_internal(old,meta)
    new=list(old)
    new[CORE]=newcore
    new[SPRITE]=nextsprite
    out=[]
    for i in order:
        if i in (-1,-3):
            out.append(GETP)
            continue
        if i==-2:
            out.append(RBSR+pack(">HH",native_sprite,
                                 first_mode+mode_labels["s3xp_select"])+RTS)
            continue
        if i==-4:
            out.append(RBSR+pack(">HH",native_sprite,
                                 first_mode+mode_labels["s3xp_open"])+RTS)
            continue
        part=new[i]
        if part.startswith(RBSR):
            grp,offset=unpack_from(">HH",part,2)
            out.append(RBSR+pack(">HH",mp[grp],offset)+part[6:])
        elif i in known:
            b=bytearray(part)
            # P22 adds exactly four RBSR/RTS stubs at the mode tail.
            sites=list(known[i])
            if i==SPRITE:
                sites += [len(old_sprite)+mode_labels["s3xp_old_"+name]
                          for name in ("select","cursor","open","cell")]
            for at in sites:
                assert b[at:at+2]==RBSR,(i,at)
                grp,offset=unpack_from(">HH",b,at+2)
                pack_into(">HH",b,at+2,mp[grp],offset)
            out.append(bytes(b))
        else:
            out.append(part)
    assert len(out)==253 and out[mp[CORE]].startswith(DISPATCH_V2)
    assert out[mp[SPRITE]].startswith(DISPATCH_V2)
    assert all(len(p)<=MAX_UNIT_BYTES for p in out)
    assert out[fun_selector]==(
        RBSR+pack(">HH",native_sprite,first_mode+mode_labels["s3xp_select"])+RTS
    )
    assert out[fun_open]==(
        RBSR+pack(">HH",native_sprite,first_mode+mode_labels["s3xp_open"])+RTS
    )
    # Existing public Open stub remains intact, but its original token
    # now points to the fully integrated replacement next to Sprite.
    for i,part in enumerate(old):
        got=out[mp[i]]
        if part.startswith(RBSR):
            grp,offset=unpack_from(">HH",part,2)
            assert got==RBSR+pack(">HH",mp[grp],offset)+part[6:],i
        elif i in known:
            n=bytearray(got[:len(part)])
            for at in known[i]:
                grp,offset=unpack_from(">HH",part,at+2)
                n[at+2:at+6]=pack(">HH",grp,offset)
            assert bytes(n)==part,i
        else:
            assert got==part,i

    # No user-visible syntax change to any historic command.
    newtok=bytearray(tok)
    for row in rows:
        inst=mp[row["instruction"]]
        func=mp[row["function"]]
        if row["name"]=="aga screen open":
            func=fun_open
        pack_into(">HH",newtok,row["offset"],inst,func)
    newtok=bytes(newtok[:-6])+token(TOKEN,1,fun_selector,"00")+bytes(newtok[-6:])
    after=list(walk_tokens(newtok))
    assert len(after)==len(rows)+1
    assert [(r["name"],r["signature"]) for r in rows]==[
        (r["name"],r["signature"]) for r in after[:-1]
    ]
    assert (after[-1]["name"],after[-1]["signature"],
            after[-1]["instruction"],after[-1]["function"])==(
        TOKEN,"00",1,fun_selector
    )
    opener2=next(row for row in after if row["name"]=="aga screen open")
    assert (opener2["instruction"],opener2["function"])==(1,fun_open)
    assert out[fun_open-1]==GETP
    assert out[fun_selector-1]==GETP
    links=pc16_displacements(out)
    # Exact P20 LIFE code is byte-preserved apart from recognized
    # embedded RBSR group operands, and retains 8 KiB growth margin.
    assert len(out[mp[LIFE]])==len(old[LIFE])
    trial=list(out)
    trial[mp[LIFE]]+=bytes(8192)
    assert len(trial[mp[LIFE]])<=MAX_UNIT_BYTES
    pc16_displacements(trial)
    result=repack_ap20(image,newtok,out,title)
    assert unpack_ap20(result)==(newtok,out,title)
    audit=inspect(parse(result))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    assert len(list(walk_tokens(newtok)))==len(rows)+1
    report=dict(
        stage="M19_P22_V15_PUBLIC_EXCLUSIVE_MODE_OPEN_AP20",
        p21_parent_sha256=P21_SHA,
        p22_image_sha256=sha256(result).hexdigest(),
        p22_image_bytes=len(result),
        p22_units=len(out),
        p22_public_exclusive_entry=fun_selector,
        p22_public_open_entry=fun_open,
        p22_public_sprite_unit=native_sprite,
        p22_core_accessor_bytes=len(accessor),
        p22_mode_68k_bytes=len(mode_body),
        p22_mode_offsets=mode_labels,
        p22_core_free=MAX_UNIT_BYTES-len(out[mp[CORE]]),
        p22_life_free=MAX_UNIT_BYTES-len(out[mp[LIFE]]),
        p22_sprite_free=MAX_UNIT_BYTES-len(out[native_sprite]),
        p22_public_tokens_originals_preserved=len(rows),
        p22_existing_public_open_rerouted=True,
        p22_exclusive_public_token_added=True,
        p22_rbsr_proved_sites=sum(map(len,known.values()))+4,
        p22_pc16_max=max(map(abs,links.values())),
        p22_os_dma_adoption_proven=False,
        p22_real_amos_compiler_tested=False,
        p22_real_amos_runtime_tested=False,
        public_rc1_after_cpu_lof=False,
        safe_to_free_any_stream=False,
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
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--historical-alpha10",type=Path,required=True)
    parser.add_argument("--exact-alpha14",type=Path,required=True)
    parser.add_argument("--source-root",type=Path,required=True)
    parser.add_argument("--cache",type=Path,required=True)
    a=parser.parse_args()
    print(json.dumps(build(a.vasm,a.historical_alpha10,a.exact_alpha14,
                           a.source_root,a.cache),indent=2,sort_keys=True))
    print("M19_P22_PUBLIC_EXCLUSIVE_OPEN_SOURCE_LINKED_NOT_INSTALLABLE")


if __name__=="__main__":
    main()
