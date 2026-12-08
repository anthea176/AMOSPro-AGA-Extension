#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5j-a: ONE full G5-P4b source-built AP20 RAM candidate, private 128 relay.

Connect an *entire* source-pinned P5i 128-object/AGBO preflight/draw unit to
an actual G5-P4b Bob native group 248, whose source-label receipt provides
the exact relocated B7/P0c/P0d/B5 helpers. The B7 callback suffix uses
MC68020 long PC-relative indirect calls to reach >32766-byte-old helpers.

Existing 119 public AP20 token signatures and every original public stub
are BYTE EXACT. New private stub index 257 -> NEW V2 group 258, pointing
to frame_paint_128_entry; it is NOT bound to an AMOS command. Caller A0
must be the authentic checked B7 callback from native group 248. We do
NOT claim public Bob/Off/Draw 128 until P1e/P2d/B8/Close/End are wired.
All images/binaries are assembled and packed in memory only, never dist/.

The original group 145 is ~64042/65534; never concatenate the 8216-byte
P5i unit into it. P5i private state must be unified with public Open/Bob
before the public Draw route can be enabled. Gates B/C/D NOT RUN.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack,unpack_from

from audit_ap20 import inspect,parse,token_role_issues,walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from compiler_relocation import RBSR,repack_ap20,unpack_ap20
from m19_g5_batch_word_capacity_source import build as build_p4b
from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
from m19_g5_frame_paint_128_emit import emit as emit_p5i

PARENT_SHA="f7390a306a685eb0d032ebb345ebeff4aedf6af8680a2d6d49a7cc7f3659ded1"
PARENT_BYTES=194956
BOBS_GROUP=248
AGA_GROUP=145
OLD_PARTS=257
PRIVATE_STUB=257
PRIVATE_GROUP=258
PRIV_RESULT_NAME="frame_paint_128_entry"
B7_NAME="p5i_b7_callback_entry"
BOB_BASE_BYTES=63342
CORE_BYTES=64042
P5I_BYTES=8216
P5I_SHA="7d621e5dd139e8d0ec81925d273477f60b76d32e311f336fb196f167afc57e7a"
B7_P5I_SHA="7db546cdd6fa2146f9b2cfd49922aa87246506518a842b42bbd05db9a53db46a"
CALLBACK_PROLOGUE=b"\x48\xe7\xef\xee"  # B7-m2 native numeric ABI
MARKER=b"P5I!"
REQUIRED_B7=("frame_guard_context_entry","frame_guard_state",
             "explicit_registry_prepare_entry","program_end_arm_entry",
             "explicit_safe_blit_entry","registry_free_entry",
             "guarded_swap_entry","guarded_close_entry")
TITLE=(b"AMOSPro AGA G5-P5j-a private 128 Bob AP20 source-only RAM\0"
       b"$VER: G5 P5j-a private B7 128 NOT INSTALLED\0")
TITLE+=bytes(len(TITLE)&1)


def link(parent: bytes,report: dict) -> tuple[bytes,dict]:
    if len(parent)!=PARENT_BYTES or sha256(parent).hexdigest()!=PARENT_SHA:
        raise ValueError("G5-P4b full RAM candidate source identity mismatch")
    if report["sha256"]!=PARENT_SHA:
        raise ValueError("G5-P4b source report mismatch")
    tokens,parts,_=unpack_ap20(parent)
    if len(parts)!=OLD_PARTS:
        raise ValueError("unexpected AP20 sections; do not guess group indices")
    if (len(parts[BOBS_GROUP])!=BOB_BASE_BYTES or
            len(parts[AGA_GROUP])!=CORE_BYTES or
            not parts[BOBS_GROUP].startswith(DISPATCH_V2)):
        raise ValueError("P4b Bob/AGA unit split has changed")
    old_api=inspect(parse(parent))
    if old_api["issues"] or token_role_issues(old_api["tokens"]):
        raise ValueError("public AP20 token source invalid")
    public_rows=list(walk_tokens(tokens))
    if len([r for r in public_rows if r["signature"]])!=119:
        raise ValueError("public signature count drift")
    geometry=report["bob_geometry_source"]
    symbols=geometry["symbols"]
    if any(n not in symbols for n in REQUIRED_B7):
        raise ValueError("B7 native source symbol not in G5 geometry receipt")
    if any(not isinstance(symbols[n],int) or
           not 0<=symbols[n]<len(parts[BOBS_GROUP]) or symbols[n]&1
           for n in REQUIRED_B7):
        raise ValueError("B7 callback pointers not valid in actual G5 group")
    # Important: this base includes the actual 34-byte V2 dispatcher; all
    # source symbols are group-relative, NOT arbitrary disassembly offsets.
    bob,labels_b7,source_b7=emit_b7(base=(parts[BOBS_GROUP],symbols))
    if (not bob.startswith(parts[BOBS_GROUP])
            or labels_b7["p5i_b7_callback_magic"]!=BOB_BASE_BYTES
            or labels_b7[B7_NAME]!=BOB_BASE_BYTES+4
            or bob[BOB_BASE_BYTES:BOB_BASE_BYTES+4]!=MARKER
            or bob[BOB_BASE_BYTES+4:BOB_BASE_BYTES+8]!=CALLBACK_PROLOGUE
            or len(bob)>MAX_UNIT_BYTES):
        raise ValueError("B7/P5i source append corrupted the compiler native unit")
    p5i,labels_p5i,source_p5i=emit_p5i()
    if len(p5i)!=P5I_BYTES or sha256(p5i).hexdigest()!=P5I_SHA:
        raise ValueError("P5i original 128-object source has drifted")
    if PRIV_RESULT_NAME not in labels_p5i:
        raise ValueError("P5i native frame label lost")
    point=labels_p5i[PRIV_RESULT_NAME]
    assert point%2==0 and point<P5I_BYTES
    # A private AP20 RBSR stub is fully relocation-safe, but has NO token:
    # it exists only for Gate A modeled interpreter/compiler dispatch.
    private_stub=RBSR+pack(">HH",PRIVATE_GROUP,point)+b"\x4e\x75"
    updated=list(parts)
    updated[BOBS_GROUP]=bob
    updated.append(private_stub)
    updated.append(DISPATCH_V2+p5i)
    assert len(updated)==PRIVATE_GROUP+1
    if any(len(part)>MAX_UNIT_BYTES for part in updated
           if part.startswith(DISPATCH_V2)):
        raise ValueError("AMOS Compiler V2 16-bit group capacity exceeded")
    if any(updated[i]!=part for i,part in enumerate(parts)
           if i!=BOBS_GROUP):
        raise ValueError("Old AP20 public section mutated")
    before_pc16=pc16_displacements(parts)
    after_pc16=pc16_displacements(updated)
    if not set(before_pc16).issubset(after_pc16):
        raise ValueError("Lost original interpreter/Compiler dispatcher link")
    if after_pc16[PRIVATE_STUB]!=len(private_stub)-2:
        # Stub -> its immediately following native group; branch is at +2.
        raise ValueError("New RBSR private link is not adjacent to native group")
    result=repack_ap20(parent,tokens,updated,TITLE)
    tk,parsed,_=unpack_ap20(result)
    if tk!=tokens or parsed!=updated:
        raise ValueError("AP20 packing changed original public token table")
    new_api=inspect(parse(result))
    if (new_api["issues"] or token_role_issues(new_api["tokens"])
            or new_api["tokens"]!=old_api["tokens"]):
        raise ValueError("AP20 public names, roles or signatures drifted")
    old_stubs={i:part for i,part in enumerate(parts)
               if part.startswith(RBSR)}
    if any(parsed[i]!=stub for i,stub in old_stubs.items()):
        raise ValueError("Existing RBSR stub has changed")
    return result,dict(
        sha256=sha256(result).hexdigest(), bytes=len(result),
        source_parent_sha=PARENT_SHA,
        ap20_entries=len(updated), public_tokens=119,public_names=118,
        unchanged_public_stub_count=len(old_stubs),
        native_bob_group=BOBS_GROUP,
        bob_native_bytes=len(bob),
        bob_source_prefix_bytes=BOB_BASE_BYTES,
        bob_native_sha256=source_b7["native_sha256"],
        b7_callback_group_offset=labels_b7[B7_NAME],
        b7_callback_local_offset=labels_b7[B7_NAME]-len(DISPATCH_V2),
        b7_callback_magic_offset=labels_b7["p5i_b7_callback_magic"],
        native_aga_group=AGA_GROUP,
        unchanged_aga_bytes=len(parsed[AGA_GROUP]),
        old_native_aga_bytes=CORE_BYTES,
        new_private_stub=PRIVATE_STUB, new_private_group=PRIVATE_GROUP,
        private_stub_target=point,
        private_native_bytes=len(parsed[PRIVATE_GROUP]),
        private_p5i_sha256=source_p5i["native_sha256"],
        private_dispatch_offset=point,
        pc16_max_before=max(abs(x) for x in before_pc16.values()),
        pc16_max_after=max(abs(x) for x in after_pc16.values()),
        pc16_new_stub=after_pc16[PRIVATE_STUB],
        grouping="P4b parent+G5 P5j linked callback in BOBS248+isolated 128 group",
        cpu="MC68020/68EC020 MIN",
        public_128="BLOCKED: old public Bob/Off/Draw/P1e/P2d/B8/Close still 64",
        gates="AP20 RAM BUILD; CPU/OS MODEL PENDING; B/C/D NOT RUN",
        dist="UNCHANGED",
    )


def build(vasm,reference_alpha14=None,*,return_image=False):
    parent,report=build_p4b(vasm,reference_alpha14,return_image=True)
    image,meta=link(parent,report)
    return (image,meta) if return_image else meta


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--reference-alpha14",type=Path,required=True)
    args=parser.parse_args()
    print("G5_P5J_AP20_PRIVATE_RELOCATION_LINK_RAM_ONLY",build(args.vasm,args.reference_alpha14),
          flush=True)
