#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 source-verified B7 clipping scope for the original P1d painter.

Reuse the exact P0d Safe/Blitter frame and native P1d intersection
helper AFTER screen clipping and hotspot resolution. No Chip copy,
new image/cache, OS call, Bob table or new Limit settings table.

One temporary 20-byte source-owned B7 record (magic, owner, Limit table,
ID, destination-plane mask) borrows the canonical 129-slot G5 Limit
table and 128 Planes settings from the one source P5d/B8 owner.
Only the synchronous ordered P5i PAINT caller may arm it, after
native live-context authentication, and MUST clear it after every
return, including refusal. Owner is written last and cleared first.
Table=0 denotes verified current-epoch absence of limits.

When unarmed, replay the exact displaced P1d head and follow the old
route unchanged. No writes to executable memory at runtime.
The RAM builder may link ONLY the source-verified ten-byte window
plus the suffix, preserving all existing source labels and stubs.
No public AP20 token or true Runtime/Compiler/DMA claim.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from m68k_emit import A,Code,D,I,M,POST,PRE
from m19_p0d_private_blit_emit import emit_private_bob_blit
from m19_p2c_bob_planes_emit import RP_MASK
from m19_g5_bob_geometry_source import PINS
from m19_p0j_swap_barrier_emit import G as B5,DIRTY

SCOPE="g5_015_b7_limit_scope"
HOOK="g5_015_b7_limit_clip"
PLANES_HOOK="g5_015_b7_planes_apply"
MAGIC=0x47354c21 # G5L!
SCOPE_BYTES=20
WINDOW=10
REQUIRED=("p1d_clip_painter","p1d_drawing_id","p1d_continue",
          "p1d_intersect","private_blit_build_bitmap",
          "private_blit_clipped_ok","private_bob_blit_entry",
          "frame_guard_state","p5i_b7_callback_entry",
          "p2c_apply_planes")

def emit(base:bytes,labels:dict[str,int]):
    if (not base.startswith(DISPATCH_V2) or len(base)&1
        or any(k not in labels or not 0<=labels[k]<len(base) or labels[k]&1
               for k in REQUIRED)):
        raise ValueError("G5 Limit scope needs the original linked B7 source symbols")
    at=labels["p1d_clip_painter"]
    old_continue=labels["p1d_continue"]
    old_id=labels["p1d_drawing_id"]
    # Re-encode the exact P1d source: LEA drawing_id(PC),A0;
    # TST.L (A0); BEQ.W p1d_continue. No instruction search.
    head=pack(">HhHHh",0x41fa,old_id-(at+2),0x4a90,
              0x6700,old_continue-(at+8))
    if len(head)!=WINDOW or base[at:at+WINDOW]!=head:
        raise ValueError("G5 Limit original P1d clip head drift")
    site=labels["private_blit_build_bitmap"]
    if base[site:site+4]!=pack(">Hh",0x6000,at-(site+2)):
        raise ValueError("G5 Limit original P0d->P1d hook drift")
    # Exact original P2c apply helper begins with LEA 64(A4),A1,
    # after the source-verified InitRastPort. Its existing BSR caller
    # supplies the return PC, which the new scoped helper must respect.
    plane_site=labels["p2c_apply_planes"]
    if (plane_site<at+WINDOW or base[plane_site:plane_site+4]
            !=bytes.fromhex("43ec0040")):
        raise ValueError("G5 Planes original P2c RastPort helper drift")
    cb=labels["p5i_b7_callback_entry"]
    if base[cb-4:cb+4]!=bytes.fromhex("5035492148e7efee"):
        raise ValueError("G5 Limit original P5I! callback drift")

    # G5 geometry preserves original P0d source labels/lengths.
    # Prove the exact refusal epilogue before linking an error branch.
    path=Path(__file__).with_name("m19_p0d_private_blit_emit.py")
    if sha256(path.read_bytes()).hexdigest()!=PINS["m19_p0d_private_blit_emit"]:
        raise ValueError("G5 Limit original P0d source SHA drift")
    painter,pl=emit_private_bob_blit()
    reject=labels["private_bob_blit_entry"]+pl["reject"]
    tail=painter[pl["reject"]:]
    if base[reject:reject+len(tail)]!=tail:
        raise ValueError("G5 Limit original P0d refusal epilogue drift")

    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def distant(op,target):
        delta=target-(len(c.b)+2)
        c.raw(op+pack(">i",delta).hex())
    def jump(target):distant("4efb0170",target)
    def call(target):distant("4ebb0170",target)
    def lea0(target):distant("41fb0170",target)
    def exit_to(target):
        c.move(POST(7),A(1));jump(target)

    L(HOOK)
    c.move(A(1),PRE(7))
    c.lea(1,SCOPE)
    c.tst(M(1,4));B(7,"limit_scope_legacy")
    c.move(A(5),D(0));c.alu("cmp",M(1,4),0)
    B(6,"limit_scope_bad")
    c.move(M(1,12),D(0))
    c.imm("cmp",1,D(0));B(5,"limit_scope_bad")
    c.imm("cmp",128,D(0));B(2,"limit_scope_bad")
    lea0(labels["frame_guard_state"])
    c.imm("cmp",DIRTY,M(0,B5["status"]));B(6,"limit_scope_bad")
    c.move(A(5),D(0));c.alu("cmp",M(0,B5["owner"]),0)
    B(6,"limit_scope_bad")
    # Never enter the old 64-ID Flip/Planes/Limit scope for a new Bob.
    lea0(old_id);c.tst(M(0));B(6,"limit_scope_bad")
    c.move(M(1,8),D(0));c.tst(D(0));B(7,"limit_scope_visible")
    c.imm("and",1,D(0));B(6,"limit_scope_bad")
    c.move(M(1,8),A(0))
    call(labels["p1d_intersect"]) # actual P1d global slot -> local painter frame
    c.tst(D(0));B(7,"limit_scope_empty")
    c.move(M(1,12),D(0));c.shift(0,4,left=True)
    c.move(M(1,8),A(0));c.raw("d1c0") # ADDA.L BobID*16,A0
    call(labels["p1d_intersect"]) # actual P1d local slot -> same frame
    c.tst(D(0));B(7,"limit_scope_empty")
    L("limit_scope_visible");exit_to(old_continue)
    L("limit_scope_empty");exit_to(labels["private_blit_clipped_ok"])
    L("limit_scope_bad");exit_to(reject)

    L("limit_scope_legacy")
    # Reproduce precisely the old head when no new frame is armed.
    c.move(POST(7),A(1))
    lea0(old_id);c.tst(M(0))
    B(7,"limit_scope_legacy_continue")
    jump(at+WINDOW)
    L("limit_scope_legacy_continue");jump(old_continue)

    # Reuse the exact original B7 P2c RastPort.Mask call site.
    # An unarmed scope runs the original P2c helper starting after its
    # displaced LEA. Armed: the private 128 selector owns RP.Mask.
    L(PLANES_HOOK)
    c.lea(1,SCOPE)
    c.tst(M(1,4));B(7,"planes_scope_legacy")
    c.imm("cmp",MAGIC,M(1,0));B(6,"planes_scope_bad")
    c.move(A(5),D(0));c.alu("cmp",M(1,4),0)
    B(6,"planes_scope_bad")
    c.move(M(1,12),D(0));c.imm("cmp",1,D(0))
    B(5,"planes_scope_bad")
    c.imm("cmp",128,D(0));B(2,"planes_scope_bad")
    lea0(labels["frame_guard_state"])
    c.imm("cmp",DIRTY,M(0,B5["status"]));B(6,"planes_scope_bad")
    c.move(A(5),D(0));c.alu("cmp",M(0,B5["owner"]),0)
    B(6,"planes_scope_bad")
    c.move(M(1,16),D(0));c.imm("cmp",255,D(0))
    B(2,"planes_scope_bad")
    c.raw("43ec0040") # original RastPort at 64(A4), including padding
    c.move(D(0),M(1,RP_MASK),"b") # only destination bitplanes
    c.raw("4e75") # returns to the ORIGINAL P0d painter
    L("planes_scope_legacy")
    c.raw("43ec0040")
    jump(plane_site+4) # P2c original code, no changed 64 legacy path
    L("planes_scope_bad")
    c.quick(4,A(7)) # drop P2c BSR return before P0d reject epilogue
    jump(reject)
    L(SCOPE);c.raw(pack(">5I",MAGIC,0,0,0,0).hex())
    linked=bytearray(c.out())
    linked[at:at+WINDOW]=bytes.fromhex("4efb0170")+pack(
        ">i",c.labels[HOOK]-(at+2))+bytes.fromhex("4e71")
    delta=c.labels[PLANES_HOOK]-(plane_site+2)
    if not -32768<=delta<=32767:
        raise ValueError("G5 P2c Planes hook PC16 displacement out of range")
    linked[plane_site:plane_site+4]=pack(">Hh",0x6000,delta)
    native=bytes(linked)
    allowed=set(range(at,at+WINDOW))|set(range(plane_site,plane_site+4))
    if (len(native)>MAX_UNIT_BYTES or len(native)&1
        or any(base[i]!=native[i] for i in range(len(base)) if i not in allowed)
        or c.labels[SCOPE]+SCOPE_BYTES!=len(native)):
        raise ValueError("G5 Limit source hook exceeds native unit or changed protected bytes")
    delta=c.labels[SCOPE]-cb
    if not 4<=delta<65535 or delta&1:
        raise ValueError("G5 Limit scope is not source-relative to P5I!")
    return native,dict(
        capacity=128,scope_bytes=SCOPE_BYTES,scope_offset=c.labels[SCOPE],
        scope_delta=delta,callback_offset=cb,hook_offset=c.labels[HOOK],
        patch_offset=at,patch_bytes=WINDOW,added_bytes=len(native)-len(base),
        plane_patch_offset=plane_site,plane_patch_bytes=4,
        plane_hook_offset=c.labels[PLANES_HOOK],plane_mask_field=16,
        real_rastport_mask=True,
        original_sha256=sha256(base).hexdigest(),
        native_sha256=sha256(native).hexdigest(),
        original_p1d=True,original_p2c=True,original_blitter=True,
        legacy_unarmed=True,
        no_new_cache=True,installable=False)
