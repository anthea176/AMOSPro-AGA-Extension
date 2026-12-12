#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Private G6 source link: one relocated CORE/Sprite image, no installation.

The exact alpha.20 parent and the mono-VM source link are authenticated
before changing anything. Append 32 bytes to CORE, never move its original
State, registry cell, legacy entrypoints or embedded LIFE stubs.
The old prototype's absolute PIN/COUNT and external Copper code mappings
are not executed. Variable RGB4 suffix on the captured progressive prefix only;
this is not a general Copper decoder or a production safety proof.

Public Sprite has I_STATE in its pinned frame; the three private-context
call sites are source-labelled by the earlier link. The private ExtSprite
receipt is a record of the borrowed v12 root (52+228*slot). Channel 1 is
slot 6. Recover the owner State through that record, not A5 (GfxBase).
The caller pins the registry. TypeOfMem endpoints corroborate pointers,
but are not allocation or async lifetime guarantees.
"""
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from
from unittest.mock import patch

from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from compiler_relocation import RBSR, unpack_ap20, repack_ap20
from build_m19_s2b_close_in_memory import PATCHES
from build_m19_s2r_in_memory import branch_target, START, END
from m19_g6_copper_capacity_source import route, pairs
from m19_p0c_screen_close_bridge_emit import AGA_STATE_OFFSET
from m19_s3a2_registry_source import RECORD_BYTES
from test_m19_g6_rgb4_shared_cpu import SHA20
import test_m19_g6_rgb4_shared_cpu as shared
import test_m19_g6_rgb4_sprite_cpu as old
import build_m19_g4_sprite_public_link as g

CORE, LIFE, SPRITE = 145, 146, 202
PIN_AT = 64042
PIN_BYTES = 32
ROOT_AT = 63334
PIN_DELTA = PIN_AT - AGA_STATE_OFFSET
INIT_TAIL = 0x4c
INIT_BYTES = bytes.fromhex("700d323c02004e75")
assert RECORD_BYTES == 228

# Same Z/ABI contract as the replaced TST.L, including the absent-list
# path. Keep the 52-byte register save and source-labelled scope depth.
RELATIVE_GUARD = r"""
g6_check:
    movem.l d0-d5/a0-a6,-(sp)
    movea.l a0,a4
    lea g6_context_return(pc),a6
    cmpa.l 52(sp),a6
    beq.s g6_private_owner
    movea.l I_STATE(a2),a1
    bra.s g6_owner
g6_private_owner:
    move.l 20(a3),d0
    cmpi.l #1,d0
    bcs.w g6_no
    cmpi.l #7,d0
    bhi.w g6_no
    subq.l #2,d0
    bcc.s g6_slot
    moveq #6,d0
g6_slot:
    mulu.w #228,d0
    movea.l a3,a0
    suba.l d0,a0
    lea -52(a0),a0
    moveq #51,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w g6_no
    movea.l 8(a0),a1
g6_owner:
    movea.l a1,a0
    moveq #39,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w g6_no
    move.l (a0),d0
    addi.l #44,d0
    cmpa.l d0,a4
    bne.w g6_no
    movea.l a0,a6
    adda.l #G6_PIN_DELTA,a6
    movea.l a6,a0
    moveq #31,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w g6_no
    ; The original context checked only the first 40 VP bytes.
    ; UserData is Screen+342: corroborate that extent on BOTH paths.
    ; Off clears UserData after detachment and retirement; a nonzero
    ; value with no UCopIns is not a Copper-free screen. Revoke the
    ; corroborated receipt, and reject again even after it is zero.
    lea -44(a4),a0
    move.l #345,d0
    bsr.w s2d_c_span
    tst.l d0
    beq.w g6_revoke
    movea.l a4,a0
    tst.l 20(a0)
    bne.s g6_attached
    tst.l 298(a0)
    bne.w g6_revoke
    cmpa.l (a6),a0
    beq.w g6_revoke
    moveq #0,d0
    bra.w g6_return
g6_attached:
    bsr.w g6_scope
"""

# The tail is self-relative. Long PC-relative calls use the source-pinned
# original label positions in the SAME unit. No address from a CPU model
# is encoded, no new AP20 unit, and no new OS service in the wrappers.
CORE_TAIL = r"""
; AGA_NATIVE_MIN_CPU: MC68020
g6_tail:
g6_pin:
    dc.l 0,0,0,0,0,0,0,0
g6_on:
    movem.l d0-d1/a0-a2/a6,-(sp)
    lea g6_pin(pc),a2
    tst.l G6_ROOT_FROM_PIN(a2)
    bne.w g6_busy
    clr.l (a2)
    movem.l (sp)+,d0-d1/a0-a2/a6
    ; BSR.L to the authenticated original On body.
    dc.w $61ff
    dc.l G6_ORIGINAL_ON-(*-g6_tail)
    cmpi.l #1,d3
    bne.s g6_on_return
    movem.l d0-d1/a0-a2/a6,-(sp)
    movea.l 456(a5),a0
    movea.l (a0),a1
    lea 44(a1),a1
    movea.l 8(a0),a6
    lea g6_pin(pc),a2
    move.l 20(a1),d0
    beq.s g6_no_pin
    move.l d0,4(a2)
    movea.l d0,a0
    move.l 4(a0),d0
    beq.s g6_no_pin
    move.l d0,8(a2)
    movea.l d0,a0
    move.l 12(a0),d0
    beq.s g6_no_pin
    move.l d0,12(a2)
    move.l a6,16(a2)
    move.l 34(a6),d0
    beq.s g6_no_pin
    move.l d0,20(a2)
    movea.l d0,a0
    move.l 4(a0),d0
    beq.s g6_no_pin
    move.l d0,24(a2)
    move.l 50(a6),d0
    beq.s g6_no_pin
    move.l d0,28(a2)
    move.l a1,(a2)
g6_no_pin:
    movem.l (sp)+,d0-d1/a0-a2/a6
g6_on_return:
    rts
g6_clear:
    movem.l d0-d1/a0-a2/a6,-(sp)
    lea g6_pin(pc),a2
    tst.l G6_ROOT_FROM_PIN(a2)
    bne.s g6_busy
    clr.l (a2)
    movem.l (sp)+,d0-d1/a0-a2/a6
    dc.w $60ff
    dc.l G6_ORIGINAL_CLEAR-(*-g6_tail)
g6_off:
    movem.l d0-d1/a0-a2/a6,-(sp)
    lea g6_pin(pc),a2
    tst.l G6_ROOT_FROM_PIN(a2)
    bne.s g6_busy
    clr.l (a2)
    movem.l (sp)+,d0-d1/a0-a2/a6
    ; BRA.L to the authenticated original Off body.
    dc.w $60ff
    dc.l G6_ORIGINAL_OFF-(*-g6_tail)
g6_busy:
    movem.l (sp)+,d0-d1/a0-a2/a6
    moveq #0,d3
    moveq #0,d2
    rts
; Invalidate BEFORE the existing close gate. The original gate still
; owns every retirement, abort and reclaim. A failed Close may leave
; resources live, but never a reusable publication capability.
g6_close:
    move.l a0,-(sp)
    lea g6_pin(pc),a0
    clr.l (a0)
    movea.l (sp)+,a0
    dc.w $60ff
    dc.l G6_ORIGINAL_CLOSE-(*-g6_tail)
g6_end:
    move.l a0,-(sp)
    lea g6_pin(pc),a0
    clr.l (a0)
    movea.l (sp)+,a0
    dc.w $60ff
    dc.l G6_ORIGINAL_END-(*-g6_tail)
; Replay the exact success tail of the legacy initializer. Preserve A0
; (the original loop's end pointer), D0/D1 results and all other regs.
g6_init:
    move.l a0,-(sp)
    lea g6_pin(pc),a0
    clr.l (a0)
    movea.l (sp)+,a0
    moveq #13,d0
    move.w #$0200,d1
    rts
g6_tail_end:
    dc.l g6_clear-g6_tail,g6_on-g6_tail,g6_off-g6_tail
    dc.l g6_close-g6_tail,g6_end-g6_tail,g6_init-g6_tail
"""


def relative_sprite_link(z, folder, asm, vasm, original_link):
    text = asm.read_text(encoding="ascii")
    assert text.count("g6_check:\n") == 1
    # Keep the source-authenticated S3a.2 allocation plan (palette,
    # ownership, neighbours, width, slot and pair alignment). Replace
    # only G6's extra one-object restriction in this private relink.
    single="""    movea.l I_ROOT(a2),a0
    tst.l (a0)
    bne.s g6_pick_bad
    cmpi.l #2,I_TYPE(a2)
    bne.s g6_pick_bad
"""
    assert text.count(single)==1
    text=text.replace(single,"""    cmpi.l #2,I_TYPE(a2)
    beq.s g6_pick_classic
    cmpi.l #4,I_TYPE(a2)
    bne.s g6_pick_bad
    move.l W_CH(a2),d1
    btst #0,d1
    bne.s g6_pick_bad
g6_pick_classic:
""")
    start = text.index("g6_check:\n")
    end = text.index("    cmpa.l (a6),a0\n    bne.w g6_no",start)
    assert "lea G6_PIN,a6" in text[start:end]
    revised = ("G6_PIN_DELTA equ %d\n" % PIN_DELTA + text[:start] +
               RELATIVE_GUARD.lstrip("\n") + text[end:])
    # After the receipt span has been corroborated, detected drift is
    # sticky: revoke the capability rather than accept restored words.
    # No write is allowed on the earlier, uncorroborated owner paths.
    attached = revised.index("g6_attached:\n")
    reject = revised.index("g6_no:\n", attached)
    revised = (revised[:attached] +
               revised[attached:reject].replace("g6_no", "g6_revoke") +
               "g6_revoke:\n    clr.l (a6)\n" + revised[reject:])
    def after(anchor, extra):
        nonlocal revised
        assert revised.count(anchor)==1, anchor
        revised=revised.replace(anchor,anchor+extra)
    # Each endpoint is corroborated by the existing Exec TypeOfMem
    # helper. This is not a proof of allocation identity or DMA pinning.
    after("    cmp.l 298(a0),d0\n    bne.w g6_revoke\n",
          "    moveq #11,d0\n    bsr.w g6_span_a1\n    beq.w g6_revoke\n")
    after("    cmp.l 8(a1),d0\n    bne.w g6_revoke\n    movea.l d0,a1\n",
          "    moveq #31,d0\n    bsr.w g6_span_a1\n    beq.w g6_revoke\n")
    def section(start, stop, replacement):
        nonlocal revised
        assert revised.count(start)==revised.count(stop)==1, (start,stop)
        i=revised.index(start)
        j=revised.index(stop,i)
        revised=revised[:i]+replacement+revised[j:]

    # Count includes CEND. D2 survives the span helper and its Exec calls.
    section("    cmpi.w #9,28(a1)", "    cmpi.w #1024,30(a1)", """
    moveq #0,d2
    move.w 28(a1),d2
    cmpi.w #2,d2
    bcs.w g6_revoke
    cmpi.w #1023,d2
    bhi.w g6_revoke
""")
    section("    addi.l #54,d0", "    movea.l 16(a6),a3", """
    move.l d2,d0
    mulu.w #6,d0
    add.l a2,d0
    bcs.w g6_revoke
    cmp.l 16(a1),d0
    bne.w g6_revoke
    sub.l a2,d0
    subq.l #1,d0
    movea.l a2,a1
    bsr.w g6_span_a1
    beq.w g6_revoke
""")
    after("    cmpa.l 4(a4),a1\n    bne.w g6_revoke\n",
          "    moveq #9,d0\n    bsr.w g6_span_a1\n    beq.w g6_revoke\n")
    section("    ; The pinned fixture", "    cmpi.w #8192,8(a1)", """
    ; One merged word per CopIns after 558 OS instructions.
    move.l d2,d0
    addi.w #558,d0
    cmp.w 8(a1),d0
    bhi.w g6_revoke
""")
    after("    cmpa.l 4(a1),a5\n    bne.w g6_revoke\n", """
    lsl.l #2,d0
    subq.l #1,d0
    exg a1,a5
    bsr.w g6_span_a1
    exg a1,a5
    btst #1,d0
    beq.w g6_revoke
    movea.l d2,a4
""")
    # Keep full palette checks and the existing repeated-call scope.
    section("g6_colors:", "g6_after_colors:", """
g6_colors:
    ; OR of XORs: no two corrupted destinations can cancel. Only the
    ; low 12 bits of each color may differ. The full span was checked
    ; before this fixed 32-long scan. Restore the full-check flag D5.
    moveq #0,d0
g6_expected set $180
    rept 32
    move.l (a5)+,d5
    eori.l #g6_expected*65536,d5
    or.l d5,d0
g6_expected set g6_expected+2
    endr
    andi.l #$fffff000,d0
    bne.w g6_revoke
    moveq #0,d5
""")
    after("    dbra d1,g6_bank\n","    move.l a4,d2\n")
    section("    moveq #3,d1\n    moveq #-1,d2", "    cmpi.l #$00012710,(a2)+", """
    move.l d2,d1
    subq.w #2,d1
    moveq #-1,d2
    tst.w 26(a0)
    ble.w g6_revoke
    ; After the restored BPLCON3 check D4/D5 are free. Only bits
    ; 1..5 in COLORxx and 0..11 in the RGB4 value can vary.
    move.l #$ffc1f000,d4
    move.l #$01800000,d5
g6_item:
    move.w (a2)+,d0
    bne.s g6_wait_item
    move.l (a2)+,d0
    cmp.l (a5)+,d0
    bne.w g6_revoke
    and.l d4,d0
    cmp.l d5,d0
    ; DBNE loops only on equality and leaves CCR intact. Mismatch,
    ; including the last item, falls through to the rejection branch.
    dbne d1,g6_item
    bne.w g6_revoke
    bra.w g6_items_done
g6_wait_item:
    cmpi.w #1,d0
    bne.w g6_revoke
    ; One aligned-to-word long fetch for (V,H). D2 holds the previous
    ; relative pair. Positive signed DHeight bounds V to 0..32766,
    ; so signed lexicographic comparison with initial -1 is safe.
    move.l (a2)+,d0
    cmp.l d2,d0
    ble.w g6_revoke
    move.l d0,d2
    cmpi.w #222,d0
    bhi.w g6_revoke
    btst #0,d0
    bne.w g6_revoke
    swap d0
    cmp.w 26(a0),d0
    bcc.w g6_revoke
    ; V + 8-bit origin fits a word. Keep H in the upper half.
    add.w d3,d0
    cmpi.w #255,d0
    bhi.w g6_revoke
    swap d0
    lsl.w #8,d0
    lsl.l #8,d0
    ori.l #$0001fffe,d0
    cmp.l (a5)+,d0
    dbne d1,g6_item
    bne.w g6_revoke
g6_items_done:
""")
    after("g6_return:\n    movem.l (sp)+,d0-d5/a0-a6\n    rts\n",
          "g6_span_a1:\n    exg a0,a1\n    bsr.w s2d_c_span\n    exg a0,a1\n    tst.l d0\n    rts\n")
    assert "G6_PIN," not in revised and "G6_PIN\n" not in revised
    target = folder/"g6_relative_guard.s"
    target.write_text(revised,encoding="ascii")
    return original_link(z,folder,target,vasm)


def bra_long(site, target):
    return pack(">Hi",0x60ff,target-site-2)


def append_core(image, info, work, vasm):
    tokens, groups, title = unpack_ap20(image)
    assert info["core_group"]==CORE and info["lifecycle_group"]==LIFE
    assert info["root"]==ROOT_AT and len(groups[CORE])==PIN_AT
    core=groups[CORE]
    assert core[ROOT_AT:ROOT_AT+16]==bytes.fromhex("00000000414753490001001000000000")
    assert core[INIT_TAIL:INIT_TAIL+8]==INIT_BYTES
    # PATCHES are the four-byte/long branch sites identified by the
    # historical source Close builder, not a byte-pattern search.
    assert [site for site,_ in PATCHES]==[0x9d4,0x9dc]
    close,end=(branch_target(core,site) for site,_ in PATCHES)
    assert START<=close<END and START<=end<END and close!=end
    original={}
    for key,(_,body) in pairs().items():
        group,pos=route(tokens,groups,key)
        assert group==CORE and core[pos:pos+len(body)]==body
        original[key]=pos
    asm=work/"g6_relative_core.s"
    definitions={"G6_ROOT_FROM_PIN":ROOT_AT-PIN_AT,
                 "G6_ORIGINAL_CLEAR":original["clear"]-PIN_AT,
                 "G6_ORIGINAL_ON":original["on"]-PIN_AT,
                 "G6_ORIGINAL_OFF":original["off"]-PIN_AT,
                 "G6_ORIGINAL_CLOSE":close-PIN_AT,
                 "G6_ORIGINAL_END":end-PIN_AT}
    asm.write_text("".join("%s equ %d\n"%pair for pair in definitions.items())+
                   CORE_TAIL,encoding="ascii")
    raw=g.assemble_bin(vasm,work,asm,"g6_relative_core.bin")
    offsets=dict(zip(("clear","on","off","close","end","init"),
                     (PIN_AT+x for x in unpack_from(">6I",raw,len(raw)-24))))
    tail=raw[:-24]
    assert tail[:PIN_BYTES]==bytes(PIN_BYTES)
    assert all(PIN_AT+PIN_BYTES<=x<PIN_AT+len(tail) and x%2==0
               for x in offsets.values())
    assert len(tail)<=512 and len(core)+len(tail)<=MAX_UNIT_BYTES
    revised=bytearray(core)
    for (site,_),key in zip(PATCHES,("close","end")):
        assert revised[site:site+2]==b"\x60\xff"
        assert revised[site+6:site+8]==b"\x4e\x71"
        revised[site:site+6]=bra_long(site,offsets[key])
    revised[INIT_TAIL:INIT_TAIL+6]=bra_long(INIT_TAIL,offsets["init"])
    assert revised[INIT_TAIL+6:INIT_TAIL+8]==INIT_BYTES[6:]
    restored=bytearray(revised)
    for site in (INIT_TAIL,*[site for site,_ in PATCHES]):
        restored[site:site+6]=core[site:site+6]
    assert restored==core
    parts=list(groups)
    parts[CORE]=bytes(revised)+tail
    rows=list(walk_tokens(tokens))
    for key in ("clear","on","off"):
        row,=[r for r in rows if r["name"]=="aga copper "+key and r["signature"]]
        index=row["function"]
        assert parts[index][:2]==RBSR
        assert unpack_from(">HH",parts[index],2)==(CORE,original[key]-len(DISPATCH_V2))
        parts[index]=RBSR+pack(">HH",CORE,offsets[key]-len(DISPATCH_V2))+parts[index][6:]
    # Recompute the real embedded CORE->LIFE PC16 after growing CORE.
    info=dict(info)
    info["unit142"]=len(parts[CORE])
    info["lifecycle_pc16"]=[sum(map(len,parts[CORE:LIFE]))-site-2
                             for site in info["lifecycle_sites"]]
    assert all(0<x<32766 and x%2==0 for x in info["lifecycle_pc16"])
    links=pc16_displacements(parts)
    assert links==pc16_displacements(groups)
    assert len(parts[CORE])-PIN_AT+info["g6_delta"]<=2048
    # Distinct internal title, but deliberately no artifact written.
    title=title.replace(b"alpha.20",b"G6-REL-P")
    assert len(title)%2==0
    result=repack_ap20(image,tokens,parts,title)
    audit=inspect(parse(result))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    print("G6_RELATIVE_SOURCE",len(result),sha256(result).hexdigest(),
          "core growth",len(tail),"state bytes",PIN_BYTES,
          "sprite growth",info["g6_delta"],
          "budget used",len(tail)+info["g6_delta"],
          "PC16 max",max(map(abs,links.values())),
          "LIFE PC16",info["lifecycle_pc16"],flush=True)
    return result,info,offsets


def build(vasm, reference, active, work):
    assert sha256(active).hexdigest()==SHA20
    original_link=old.link
    with patch.object(old,"link",lambda z,f,a,v: relative_sprite_link(z,f,a,v,original_link)):
        private,info,_=shared.candidate(vasm,reference,active,work)
    return append_core(private,info,work,vasm)
