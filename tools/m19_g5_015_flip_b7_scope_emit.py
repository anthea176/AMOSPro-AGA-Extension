#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 0.15 source-pinned PRIVATE B7/P0d Flip descriptor borrowing.

Append to the one already Limit/Planes-scoped P5i/B7 native group249.
Patch ONLY the exact ten bytes at original draw_live_image_resolved:
two 4-byte MOVE.L instructions and their 2-byte CMP.L depth check. A private 104B source-owned scope
is normally unarmed, so the exact historical P0d path is replayed.

Private ARM accepts A0=the trusted 116B result of the SAME G5 P0f/
P0j/AGBO->P2b native chain, D3=its 1..128 Bob ID, A5=current AMOS
owner. It must be called only after the actual source chain has
produced a new MEMF_CHIP mirror, from serialized foreground code.
It snapshots the original P0j descriptor and mirrored P2b descriptor,
the new signed top-left origin, Bob ID, bank/image and current State;
owner is written LAST. ARM requires B5 IDLE and an unarmed scope.
CLEAR removes owner FIRST and zeroes the private ticket, permitting
an independent WaitBlit/FreeMem retirement of the caller-owned P2b
allocation. No Chip allocation, Bob cache or second Bob table here.

When armed, the exact P0d join requires B5 DIRTY for the matching
source owner/State, exact bank/image and ALL NINE original P0j fields
before substituting the 36B P2b descriptor and signed X/Y origin.
A mismatch jumps to the ORIGINAL P0d draw_reject epilogue before DMA.
The unarmed path is unchanged, including actual P1d clipping,
P2c plane masks, SafePort, Blitter, WaitBlit and screen ownership.

The private caller MUST CLEAR the scope and retire the P2b allocation
using existing WaitBlit -> FreeMem on success AND paint refusal. This
file alone does NOT connect the 128-ordered public painter, Col,
AutoUpdate or Close/End; it is RAM-only/Unicorn, never installed.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from compiler_bridge_v2_probe import DISPATCH_V2,MAX_UNIT_BYTES
from m68k_emit import A,Code,D,I,M,POST
from m19_p0d_safe_bank_blit_emit import F as P0D
from m19_p0j_swap_barrier_emit import G as B5,DIRTY,STATE_A5
from m19_g5_015_limit_b7_scope_emit import SCOPE_BYTES as LIMIT_SCOPE_BYTES

HOOK="g5_015_flip_b7_p0d_descriptor_hook_private"
ARM="g5_015_flip_b7_scope_arm_private"
CLEAR="g5_015_flip_b7_scope_clear_private"
SCOPE="g5_015_flip_b7_variant_scope_private"
MAGIC=0x47354621  # G5F!
SOURCE_BYTES=116
DESCRIPTOR_BYTES=36
SCOPE_BYTES=104
JOIN_BYTES=10
F=dict(src=0,ident=4,state=8,result=12)
FRAME=32
S=dict(magic=0,owner=4,state=8,ident=12,bank=16,image=20,
       original=24,mirror=60,x=96,y=100)
assert S["mirror"]+DESCRIPTOR_BYTES==S["x"]
assert S["y"]+4==SCOPE_BYTES


def emit(base:bytes,source_labels:dict[str,int],*,limit_scope_meta:dict):
    required=("draw_live_image_resolved","draw_reject",
              "frame_guard_state","p5i_b7_callback_entry")
    if (not base.startswith(DISPATCH_V2) or len(base)&1
            or any(k not in source_labels or not 0<=source_labels[k]<len(base)
                   or source_labels[k]&1 for k in required)
            or limit_scope_meta["scope_bytes"]!=LIMIT_SCOPE_BYTES
            or limit_scope_meta["scope_offset"]+LIMIT_SCOPE_BYTES!=len(base)
            or limit_scope_meta["callback_offset"]!=source_labels["p5i_b7_callback_entry"]
            or sha256(base).hexdigest()!=limit_scope_meta["native_sha256"]):
        raise ValueError("G5 B7 Flip needs the exact one Limit-scoped P0d source")
    at=source_labels["draw_live_image_resolved"]
    # Re-encode the authentic unmodified P0d source instructions at
    # the zero-byte join, not a disassembly-based patch guess.
    witness=Code()
    witness.move(M(4,P0D["depth"]),D(0))
    witness.move(M(4,20),D(1))
    witness.alu("cmp",D(1),0)
    original=witness.out()
    if (len(original)!=JOIN_BYTES or base[at:at+JOIN_BYTES]!=original
            or at+JOIN_BYTES>=source_labels["draw_reject"]):
        raise ValueError("G5 Flip join is NOT the original P0d depth check")

    c=Code();c.raw(base.hex());B,L=c.branch,c.label
    def jmp(at_dst):
        here=len(c.b)
        c.raw("4efb0170"+pack(">i",at_dst-(here+2)).hex())
    def lea0(at_dst):
        here=len(c.b)
        c.raw("41fb0170"+pack(">i",at_dst-(here+2)).hex())
    def fs(src,key):c.move(src,M(2,F[key]))
    def fg(key,dst):c.move(M(2,F[key]),dst)
    def mem_input(off,dst=D(0)):
        fg("src",A(0));c.move(M(0,off),dst)

    # A4 is the ORIGINAL P0d frame, A5 is the live AMOS owner.
    # Preserve the entire register file while inspecting and patching
    # the private P0d frame. Never alter A3 or caller A7.
    L(HOOK)
    c.raw("48e7fffe") # MOVEM.L all D0-D7/A0-A6,-(SP)
    c.lea(1,SCOPE)
    c.move(M(1,S["owner"]),D(0))
    c.tst(D(0));B(7,"flip_b7_legacy")
    c.imm("cmp",MAGIC,M(1,S["magic"]));B(6,"flip_b7_bad")
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_b7_bad")
    lea0(source_labels["frame_guard_state"])
    c.imm("cmp",DIRTY,M(0,B5["status"]));B(6,"flip_b7_bad")
    c.move(M(0,B5["owner"]),D(0));c.alu("cmp",D(1),0)
    B(6,"flip_b7_bad")
    c.move(M(0,B5["state"]),D(0))
    c.alu("cmp",M(1,S["state"]),0);B(6,"flip_b7_bad")
    c.move(M(5,STATE_A5),D(0))
    c.alu("cmp",M(1,S["state"]),0);B(6,"flip_b7_bad")
    c.move(M(1,S["ident"]),D(0))
    c.imm("cmp",1,D(0));B(5,"flip_b7_bad")
    c.imm("cmp",128,D(0));B(2,"flip_b7_bad")
    for scope_field,frame_field in (("bank","bank"),("image","image")):
        c.move(M(1,S[scope_field]),D(0))
        c.alu("cmp",M(4,P0D[frame_field]),0)
        B(6,"flip_b7_bad")
    # The original resolver has already authenticated the live AGBO
    # bank and exact Chip source. Require its entire nine-LONG result
    # to equal the source P0f/P0j record saved by the private chain.
    # MC68020 indexed long comparisons, not nine unrolled CMPs.
    c.raw("41e90018") # LEA 24(A1),A0 -> saved original P0j
    c.move(A(4),A(6))
    c.move(I(9),D(7))
    L("flip_b7_orig_compare")
    c.move(POST(0),D(0));c.alu("cmp",POST(6),0)
    B(6,"flip_b7_bad")
    c.quick(1,D(7),sub=True);B(6,"flip_b7_orig_compare")
    # Geometry/depth must stay identical; only color/mask pointers
    # may change. The *original* P0d painter revalidates Chip bounds.
    c.lea(1,SCOPE)
    c.raw("41e90044") # LEA mirror+8=68(A1),A0
    c.raw("4de90020") # LEA original+8=32(A1),A6
    c.move(I(5),D(7))
    L("flip_b7_geometry_compare")
    c.move(POST(0),D(0));c.alu("cmp",POST(6),0)
    B(6,"flip_b7_bad")
    c.quick(1,D(7),sub=True);B(6,"flip_b7_geometry_compare")
    c.move(M(1,S["mirror"]+28),D(0))
    c.alu("cmp",M(1,S["mirror"]),0);B(6,"flip_b7_bad")
    # Copy the private P2b descriptor and the authentic mirrored origin
    # into the SAME original P0d stack frame, before its Safe checks.
    c.lea(1,SCOPE)
    c.raw("41e9003c") # LEA mirror=60(A1),A0
    c.move(A(4),A(6))
    c.move(I(9),D(7))
    L("flip_b7_copy_mirror")
    c.move(POST(0),POST(6))
    c.quick(1,D(7),sub=True);B(6,"flip_b7_copy_mirror")
    c.move(M(1,S["x"]),D(0));c.move(D(0),M(4,P0D["x"]))
    c.move(M(1,S["y"]),D(0));c.move(D(0),M(4,P0D["y"]))
    L("flip_b7_legacy")
    c.raw("4cdf7fff") # restore all original regs, including A4/A5
    c.raw(original.hex())
    jmp(at+JOIN_BYTES)
    L("flip_b7_bad")
    c.raw("4cdf7fff")
    jmp(source_labels["draw_reject"])

    # ARM uses exactly one trusted engine-owned 116B P0f/P0j+P2b
    # receipt. It never writes original B7 banks, P5d objects or cache.
    L(ARM)
    c.raw("48e7efee") # preserve AMOS other than numeric D2/D3
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    fs(A(0),"src");fs(D(3),"ident");fs(I(0),"result")
    fg("ident",D(0));c.imm("cmp",1,D(0));B(5,"flip_b7_arm_return")
    c.imm("cmp",128,D(0));B(2,"flip_b7_arm_return")
    fg("src",D(0));c.tst(D(0));B(7,"flip_b7_arm_return")
    c.imm("and",3,D(0));B(6,"flip_b7_arm_return")
    for extra in (0,SOURCE_BYTES-1):
        fg("src",D(0))
        if extra:c.imm("add",extra,D(0));B(5,"flip_b7_arm_return")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534) # TypeOfMem
        c.tst(D(0));B(7,"flip_b7_arm_return")
    c.move(M(5,STATE_A5),D(0))
    c.tst(D(0));B(7,"flip_b7_arm_return")
    c.imm("and",1,D(0));B(6,"flip_b7_arm_return")
    # Alignment tested in D0: reload the POINTER, not its masked bit.
    c.move(M(5,STATE_A5),D(0))
    fs(D(0),"state")
    lea0(source_labels["frame_guard_state"])
    # The scoped painter already called the authentic P5I! BEGIN.
    # Accept IDLE for existing private preparation and DIRTY for
    # serialized in-frame painting, NEVER READY or a foreign screen.
    c.move(M(0,B5["status"]),D(0))
    c.tst(D(0));B(7,"flip_b7_arm_b5_allowed")
    c.imm("cmp",DIRTY,D(0));B(6,"flip_b7_arm_return")
    c.move(M(0,B5["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_b7_arm_return")
    c.move(M(0,B5["state"]),D(0))
    c.alu("cmp",M(2,F["state"]),0);B(6,"flip_b7_arm_return")
    L("flip_b7_arm_b5_allowed")
    c.lea(1,SCOPE)
    c.imm("cmp",MAGIC,M(1,S["magic"]));B(6,"flip_b7_arm_return")
    c.tst(M(1,S["owner"]));B(6,"flip_b7_arm_return")
    # Active source image, same trusted private Bob and current mode.
    mem_input(16);c.imm("cmp",1,D(0));B(6,"flip_b7_arm_return")
    mem_input(0);c.tst(D(0));B(7,"flip_b7_arm_return")
    mem_input(4);c.tst(D(0));B(7,"flip_b7_arm_return")
    mem_input(76);c.imm("cmp",1,D(0));B(5,"flip_b7_arm_return")
    c.imm("cmp",3,D(0));B(2,"flip_b7_arm_return")
    fg("src",A(0))
    c.raw("43e80058") # LEA +88(A0),A1 -> returned Chip geometry
    c.raw("4de80020") # LEA +32(A0),A6 -> original geometry
    c.move(I(5),D(7))
    L("flip_b7_arm_geometry")
    c.move(POST(1),D(0));c.alu("cmp",POST(6),0)
    B(6,"flip_b7_arm_return")
    c.quick(1,D(7),sub=True);B(6,"flip_b7_arm_geometry")
    mem_input(80);c.tst(D(0));B(7,"flip_b7_arm_return")
    mem_input(80+28)
    fg("src",A(0));c.alu("cmp",M(0,80),0);B(6,"flip_b7_arm_return")
    # Publish 100 payload bytes, and then owner LAST. No OS calls
    # after beginning these writes; no partial successful ticket.
    c.lea(1,SCOPE)
    fg("state",D(0));c.move(D(0),M(1,S["state"]))
    fg("ident",D(0));c.move(D(0),M(1,S["ident"]))
    for src_off,scope_off in ((0,S["bank"]),(4,S["image"]),
                              (60,S["x"]),(64,S["y"])):
        mem_input(src_off);c.move(D(0),M(1,scope_off))
    # One trusted source ticket, two compact nine-long copies.
    for src_start,scope_start,label in (
            (24,S["original"],"flip_b7_arm_copy_original"),
            (80,S["mirror"],"flip_b7_arm_copy_mirror")):
        fg("src",A(0))
        c.raw("d1fc"+pack(">i",src_start).hex()) # ADDA.L offset,A0
        c.raw("43e9"+pack(">h",scope_start).hex()) # LEA offset(A1),A1
        c.move(I(9),D(7))
        L(label)
        c.move(POST(0),POST(1))
        c.quick(1,D(7),sub=True);B(6,label)
        c.lea(1,SCOPE)
    c.move(A(5),M(1,S["owner"]))
    fs(I(1),"result")
    L("flip_b7_arm_return")
    fg("result",D(3))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")

    # CLEAR may run under READY or DIRTY; the Chip ticket is still
    # caller-owned and must independently be retired (WaitBlit first).
    L(CLEAR)
    c.raw("48e7efee")
    c.lea(0,SCOPE)
    c.imm("cmp",MAGIC,M(0,S["magic"]));B(6,"flip_b7_clear_bad")
    c.move(M(0,S["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"flip_b7_clear_bad")
    c.tst(D(0));B(7,"flip_b7_clear_bad")
    c.move(I(0),M(0,S["owner"])) # DISARM FIRST
    for off in range(8,SCOPE_BYTES,4):
        c.move(I(0),M(0,off))
    c.raw("4cdf77f7760174004e75") # D3=1, D2=0, RTS
    L("flip_b7_clear_bad")
    c.raw("4cdf77f7760074004e75")
    L(SCOPE)
    c.raw(pack(">I",MAGIC).hex()+("00"*(SCOPE_BYTES-4)))
    joined=bytearray(c.out())
    linked_jump=bytes.fromhex("4efb0170")+pack(
        ">i",c.labels[HOOK]-(at+2))+bytes.fromhex("4e71")
    assert len(linked_jump)==JOIN_BYTES
    joined[at:at+JOIN_BYTES]=linked_jump
    native=bytes(joined)
    allowed=set(range(at,at+JOIN_BYTES))
    if (len(native)>MAX_UNIT_BYTES or len(native)&1
            or any(base[i]!=native[i] for i in range(len(base))
                   if i not in allowed)
            or c.labels[SCOPE]+SCOPE_BYTES!=len(native)):
        raise ValueError("G5 B7 Flip: base=%d native=%d max=%d modified_prefix=%s scope_tail=%s" %
            (len(base),len(native),MAX_UNIT_BYTES,
             any(base[i]!=native[i] for i in range(len(base))
                 if i not in allowed),
             c.labels[SCOPE]+SCOPE_BYTES==len(native)))
    return native,dict(
        capacity=128,source_p0d_join=at,patch_bytes=JOIN_BYTES,
        hook_offset=c.labels[HOOK],bad_offset=c.labels["flip_b7_bad"],
        legacy_offset=c.labels["flip_b7_legacy"],arm_offset=c.labels[ARM],
        clear_offset=c.labels[CLEAR],scope_offset=c.labels[SCOPE],
        scope_bytes=SCOPE_BYTES,entry_join_p0d=True,
        temporary_owner_last=True,clear_owner_first=True,
        original_36B_rechecked=True,mirror_36B_p0d=True,
        signed_origin_from_agbo=True,variant_cache=False,
        arm_in_frame="B5 DIRTY exact owner/State, or IDLE; READY refuses",
        original_sha256=sha256(base).hexdigest(),
        native_sha256=sha256(native).hexdigest(),
        added_bytes=len(native)-len(base),
        public="PENDING; private source-to-scope CPU caller only",
        installable=False,
        gates="MC68020 CPU modeled; real OS/Compiler/Runtime/DMA NOT EXECUTED")
