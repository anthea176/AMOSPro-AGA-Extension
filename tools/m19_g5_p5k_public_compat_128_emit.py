#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5k-a: ONE 128-object owner for public-ABI-shaped Bob/Off/Draw.

Append-only to exact G5-P5i, using P5d/P0f external object records and
identity stamps, and its real B7 Safe painter. The private boot binds the
source-proven B7 callback and derives the current selected-bank and B5
guard records by source-relative offsets. No absolute address or duplicate
object state. The AMOS-shaped Bob entry consumes D3=image and 3 longs
(Y,X,N) from (A3)+, like the actual P0e public wrapper; Off takes D3=N.
All three mutations/Draw refuse if B5 DIRTY/READY or owner changes.

The private boot MUST run only as part of a future successfully opened
screen with a verified P5i B7 callback, before first Bob. No public AP20
token/stub is rebound; public Open/Close/B8/P1e/P2d still route 64.
The unbind entry requires P5d allocation ALREADY closed, but DOES NOT
retire B8 or Blitter and is NOT a public Close. This is a staged ABI
contract, not a feature announcement. CPU minimum MC68020.
"""
from __future__ import annotations

from hashlib import sha256
from m68k_emit import A,Code,D,I,M,POST
from amos_main_abi import main_index,rjsr
from m19_p0a_amos_bank_transaction_emit import CUR_BANKS_A5
from m19_p0j_swap_barrier_emit import G as B5
from m19_g5_frame_paint_128_emit import emit as emit_p5i

P5I_BYTES=8216
P5I_SHA="7d621e5dd139e8d0ec81925d273477f60b76d32e311f336fb196f167afc57e7a"
FRAME=96
F=dict(callback=0,bank_ptr=4,guard_ptr=8,owner=12,bank=16,
       image=20,x=24,y=28,ident=32,result=36,selected_ptr=40,
       selected_head=44)
R=dict(owner=0,callback=4,bank_ptr=8,guard_ptr=12)
GETADR=rjsr(main_index("Bnk.GetAdr"))
MARKER=0x50354921 # 'P5I!' at B7 callback minus 4
PROLOGUE=0x48e7efee
assert max(F.values())+4<=FRAME and len(GETADR)==6
assert B5["status"]==0


def emit(bank_delta:int,guard_delta:int)->tuple[bytes,dict[str,int],dict]:
    # Deltas are verified by the P5k AP20 linker against the full P4b
    # Bob248 source label receipt, not supplied by an AMOS user.
    if not (8<=bank_delta<=65534 and 8<=guard_delta<=65534
            and not (bank_delta&1 or guard_delta&1)):
        raise ValueError("invalid source-proven B7 callback/data offsets")
    old,labels,meta=emit_p5i()
    if len(old)!=P5I_BYTES or sha256(old).hexdigest()!=P5I_SHA:
        raise ValueError("G5 P5i source changed; refuse to rebind public ABI")
    c=Code();c.raw(old.hex());c.labels.update(labels)
    B,L=c.branch,c.label

    def S(src,key):c.move(src,M(2,F[key]))
    def G(key,dst):c.move(M(2,F[key]),dst)
    def state():c.lea(0,"p5k_registration_state")
    def start(name,kind="general"):
        L(name)
        c.raw("48e7efee" if kind=="public" else "48e7fffe")
        c.word(0x4fef);c.word(-FRAME)
        c.move(A(7),A(2))
        S(I(0),"result")
    def finish(tag,kind="general"):
        # Restore register file BEFORE reporting numeric result, else the
        # preserved D3 overwrites the result. AMOS public Bob A3 is not in
        # the historical preserved mask: its 3 argument pops must survive.
        L(tag+"_return")
        G("result",D(0));c.tst(D(0))
        B(6,tag+"_success")
        c.word(0x4fef);c.word(FRAME)
        c.raw("4cdf77f7" if kind=="public" else "4cdf7fff")
        c.raw("760074004e75") # D3=0, D2=0, RTS
        L(tag+"_success")
        c.word(0x4fef);c.word(FRAME)
        c.raw("4cdf77f7" if kind=="public" else "4cdf7fff")
        c.raw("760174004e75") # D3=1, D2=0, RTS

    def span(field,extra,fail):
        G(field,D(0))
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,fail)
        if extra:
            G(field,D(0));c.imm("add",extra,D(0));B(5,fail)
            c.move(D(0),A(1))
            c.raw("2c780004");c.call_os(-534)
            c.tst(D(0));B(7,fail)

    # Live registration + P5d owner; no public state or DMA is written.
    # Returns D0=1/0, A4=registration root on success.
    L("p5k_owner_idle")
    B(1,"life_preflight")
    c.tst(D(0));B(7,"p5k_owner_bad")
    state()
    c.move(A(0),A(4))
    c.move(M(4,R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5k_owner_bad")
    c.move(M(4,R["callback"]),D(0));c.tst(D(0))
    B(7,"p5k_owner_bad")
    # Original B7 code and its B5 guard may disappear after Close/End.
    # Revalidate mapped endpoints EVERY time before dereference.
    c.imm("sub",4,D(0));B(5,"p5k_owner_bad")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5k_owner_bad")
    c.move(M(4,R["callback"]),D(0))
    c.imm("add",3,D(0));B(5,"p5k_owner_bad")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5k_owner_bad")
    c.move(M(4,R["callback"]),A(0))
    c.move(M(0,-4),D(0));c.imm("cmp",MARKER,D(0))
    B(6,"p5k_owner_bad")
    c.move(M(0,0),D(0));c.imm("cmp",PROLOGUE,D(0))
    B(6,"p5k_owner_bad")
    c.move(M(4,R["guard_ptr"]),D(0))
    c.tst(D(0));B(7,"p5k_owner_bad")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5k_owner_bad")
    c.move(M(4,R["guard_ptr"]),D(0))
    c.imm("add",23,D(0));B(5,"p5k_owner_bad")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5k_owner_bad")
    c.move(M(4,R["guard_ptr"]),A(0))
    c.tst(M(0,B5["status"]))
    B(6,"p5k_owner_bad")         # NEVER mutate while DIRTY or READY
    c.move(I(1),D(0));c.raw("4e75")
    L("p5k_owner_bad")
    c.move(I(0),D(0));c.raw("4e75")

    # Private screen-Open completion: allocate exactly one P5d island,
    # then authenticate B7 callback and its two private data structures.
    # Full failure rollback via original P5d object_close_entry, once.
    start("p5k_boot_entry")
    S(A(0),"callback")
    B(1,"object_open_entry")
    c.tst(D(3));B(7,"p5k_boot_return")
    B(1,"life_preflight")
    c.tst(D(0));B(7,"p5k_boot_rollback")
    state()
    c.tst(M(0,R["owner"]));B(6,"p5k_boot_rollback")
    c.tst(M(0,R["callback"]));B(6,"p5k_boot_rollback")
    G("callback",D(0))
    c.imm("cmp",8,D(0));B(5,"p5k_boot_rollback")
    c.move(D(0),D(1));c.imm("and",1,D(1))
    B(6,"p5k_boot_rollback")
    c.imm("sub",4,D(0));c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534) # TypeOfMem magic
    c.tst(D(0));B(7,"p5k_boot_rollback")
    G("callback",D(0));c.imm("add",7,D(0))
    B(5,"p5k_boot_rollback")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534) # end prologue
    c.tst(D(0));B(7,"p5k_boot_rollback")
    G("callback",A(0))
    c.move(M(0,-4),D(0));c.imm("cmp",MARKER,D(0))
    B(6,"p5k_boot_rollback")
    c.move(M(0,0),D(0));c.imm("cmp",PROLOGUE,D(0))
    B(6,"p5k_boot_rollback")
    for field,delta,length in (("bank_ptr",bank_delta,11),
                               ("guard_ptr",guard_delta,23)):
        G("callback",D(0));c.imm("sub",delta,D(0))
        B(5,"p5k_boot_rollback")
        c.move(D(0),D(1));c.imm("and",1,D(1))
        B(6,"p5k_boot_rollback")
        S(D(0),field)
        span(field,length,"p5k_boot_rollback")
    G("guard_ptr",A(0))
    c.tst(M(0,B5["status"]));B(6,"p5k_boot_rollback")
    # Publish only when allocation, callback, both spans and B5 idle PASS.
    state()
    c.move(A(5),M(0,R["owner"]))
    G("callback",D(0));c.move(D(0),M(0,R["callback"]))
    G("bank_ptr",D(0));c.move(D(0),M(0,R["bank_ptr"]))
    G("guard_ptr",D(0));c.move(D(0),M(0,R["guard_ptr"]))
    S(I(1),"result")
    B(0,"p5k_boot_return")
    L("p5k_boot_rollback")
    B(1,"object_close_entry")        # no public Close/End involvement
    finish("p5k_boot")

    # Bob public argument shape: D3=image, (A3)+ Y, X, N. The real selected
    # AGBO bank number is from source-verified BOBS bank_active_state, not
    # the caller's D1 or arbitrary bank #. P0f binder rechecks Bnk.GetAdr.
    L("p5k_bob_set_entry")
    c.raw("48e7efee")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2));S(I(0),"result")
    S(D(3),"image")
    S(POST(3),"y");S(POST(3),"x");S(POST(3),"ident")
    B(1,"p5k_owner_idle");c.tst(D(0));B(7,"p5k_set_return")
    state()
    c.move(M(0,R["bank_ptr"]),D(0));S(D(0),"bank_ptr")
    span("bank_ptr",11,"p5k_set_return")
    G("bank_ptr",A(0))
    c.move(M(0,0),D(0));S(D(0),"bank")
    c.imm("cmp",5,D(0));B(5,"p5k_set_return")
    c.imm("cmp",65535,D(0));B(2,"p5k_set_return")
    c.move(M(0,4),D(0));S(D(0),"selected_ptr")
    c.move(M(0,8),D(0));S(D(0),"selected_head")
    c.move(M(5,CUR_BANKS_A5),D(0))
    c.alu("cmp",M(2,F["selected_head"]),0)
    B(6,"p5k_set_return")
    G("bank",D(0));c.raw(GETADR.hex())
    c.move(A(0),D(0))
    c.alu("cmp",M(2,F["selected_ptr"]),0)
    B(6,"p5k_set_return")
    G("ident",D(0));G("bank",D(1))
    G("image",D(4));G("x",D(5));G("y",D(6))
    B(1,"identity_bind_entry")
    c.tst(D(3));B(7,"p5k_set_return")
    S(I(1),"result")
    finish("p5k_set","public")

    # Aga Bob Off uses D3=id; still refuses pending B5 frame.
    start("p5k_bob_off_entry","public")
    S(D(3),"ident")
    B(1,"p5k_owner_idle");c.tst(D(0));B(7,"p5k_off_return")
    G("ident",D(0))
    B(1,"object_off_entry")
    c.tst(D(3));B(7,"p5k_off_return")
    S(I(1),"result")
    finish("p5k_off","public")

    # Aga Bob Draw style (no arguments): check owner/idle first; actual P5i
    # validates all 128 identities, full AGBO and forwards to real B7.
    start("p5k_bob_draw_entry","public")
    B(1,"p5k_owner_idle");c.tst(D(0));B(7,"p5k_draw_return")
    state()
    c.move(M(0,R["callback"]),A(0))
    B(1,"frame_paint_128_entry")
    c.tst(D(3));B(7,"p5k_draw_return")
    S(I(1),"result")
    finish("p5k_draw","public")

    # NOT public Close! Caller must first retire all graphics/B8/DMA,
    # invoke P5d object_close_entry, and only then unbind the callback.
    start("p5k_unbind_after_close_entry")
    state()
    c.move(M(0,R["owner"]),D(0));c.move(A(5),D(1))
    c.alu("cmp",D(1),0);B(6,"p5k_unbind_return")
    c.tst(D(0));B(7,"p5k_unbind_return")
    c.lea(0,"object_root")
    c.tst(M(0,0));B(6,"p5k_unbind_return")
    c.tst(M(0,4));B(6,"p5k_unbind_return")
    c.lea(0,"object_lifecycle_state")
    c.tst(M(0,0));B(6,"p5k_unbind_return")
    c.tst(M(0,4));B(6,"p5k_unbind_return")
    state()
    c.move(M(0,R["guard_ptr"]),A(1))
    c.tst(M(1,B5["status"]));B(6,"p5k_unbind_return")
    c.move(I(0),D(0))
    for k in R.values():
        c.move(D(0),M(0,k))
    S(I(1),"result")
    finish("p5k_unbind")
    L("p5k_registration_state")
    c.raw("00"*16)

    native=c.out()
    assert native.startswith(old)
    assert c.labels["p5k_boot_entry"]>=P5I_BYTES
    assert native[c.labels["p5k_registration_state"]:] == bytes(16)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        native_bytes=len(native),native_sha256=sha256(native).hexdigest(),
        source_p5i_sha256=P5I_SHA,extra_bytes=len(native)-len(old),
        selected_bank_delta=bank_delta,b5_guard_delta=guard_delta,
        shared_table="ONE P5d 128*24 + ONE P0f 128*16 stamp table",
        metadata_mutation="REFUSED B5 DIRTY OR READY",
        entries={name:c.labels[name] for name in (
            "p5k_boot_entry","p5k_bob_set_entry","p5k_bob_off_entry",
            "p5k_bob_draw_entry","p5k_unbind_after_close_entry")},
        public="NOT BOUND TO TOKENS; B8/P1e/P2d/Close STILL 64",
        B_C_D="NOT EXECUTED")


if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as b7_emit
    _,b7,_=b7_emit()
    print("G5_P5K_PUBLIC_ABI_PRIVATE_128_MC68020_SOURCE",
          emit(b7["p5i_b7_callback_entry"]-b7["bank_active_state"],
               b7["p5i_b7_callback_entry"]-b7["frame_guard_state"])[2],
          flush=True)
