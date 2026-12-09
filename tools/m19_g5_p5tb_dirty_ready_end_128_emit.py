#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5t-b: RAM-only private B5 DIRTY/READY original B7 End bridge.

Third independent AP20 group: source-identical P5t-a close prefix plus
new ARM, true AMOS callback, Close-adapter and post-End recovery.
Do not change native group263 (near PC16 ceiling) or group287.
No alternate OS Close; real End ALWAYS delegates B7/P0c/AGA End.
B5 BUSY and forged identities refuse without mutation. B7 owns all
Safe/Disp and original End; P5lb frees two snapshots after Screen NULL.
This code is private, not a public token route, hardware or Compiler.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5t_private_close_split_128_emit import (
    emit as emit_p5ta,_source as source_p5ta,ENTRY as CLOSE_OLD,
)
from m19_g5_p5r_end_callback_128_emit import (
    END_CALLBACK,POST_RECOVER,ROOT as P5R,END1,END2,
    STATE_A5,OLD_END_DELTA,END_SIGNATURE,END_PROLOGUE,
)
from m19_g5_p5k_public_compat_128_emit import R as P5K,MARKER,PROLOGUE
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8
from m19_p0j_swap_barrier_emit import G as B5,DIRTY,READY

P5TA_SOURCE_BLOB="f9d8b2687fb86a777a45b3c3331efda2ec291d6b"
ARM="p5tb_arm_dirty_ready_end_128_entry"
CALLBACK="p5tb_dirty_ready_end_callback_128_entry"
CLOSE="p5tb_close_while_end_bridge_128_entry"
RECOVER="p5tb_post_end_recover_128_entry"
ROOT="p5tb_end_root"
R=dict(owner=0,p5r=4,epoch=8)
FRAME=112
F=dict(p5r=0,p5rroot=4,reg=8,lb=12,b8=16,b7cb=20,
       guard=24,state=28,screen=32,db=36,front=40,
       oldend=44,b7end=48,retire=52,recover=56,epoch=60)
assert max(F.values())+4<=FRAME

def emit():
    raw=Path(__file__).with_name(
        "m19_g5_p5t_private_close_split_128_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if blob!=P5TA_SOURCE_BLOB:
        raise ValueError(f"G5-P5t-b pinned P5t-a source drift: {blob}")
    p5ta,prior,meta=emit_p5ta()
    _,p5s,deltas,args=source_p5ta()
    expected=("p5r_end_root","p5k_registration_state","p5lb_state",
              "b8_service_root","p5lb_b8_retire_after_close_entry",
              POST_RECOVER)
    if any(n not in p5s for n in expected):
        raise ValueError("G5-P5t-b source P5s native labels missing")
    offset={name:p5s[name]-p5s[END_CALLBACK] for name in expected}
    if not all(abs(v)<32766 for v in offset.values()):
        raise ValueError("G5-P5t-b source delta outside signed 16-bit")
    assert len(p5ta)==1312 and prior[CLOSE_OLD]==0

    c=Code()
    c.raw(p5ta.hex());c.labels.update(prior)
    B,L=c.branch,c.label

    def root(reg=0):c.lea(reg,ROOT)
    def member(key,dst=0):
        c.move(M(2,F[key]),A(dst))
    def frame():
        c.raw("48e7fffe")
        c.word(0x4fef);c.word(-FRAME)
        c.move(A(7),A(2))
    def ret(ok,callback=False):
        c.word(0x4fef);c.word(FRAME)
        if callback:c.raw("4cdf7fff4e75")
        else:c.raw("4cdf7fff"+("760174004e75" if ok else "760074004e75"))
    def span(field,extra,fail):
        c.move(M(2,F[field]),D(0))
        c.tst(D(0));B(7,fail)
        c.move(D(0),D(1));c.imm("and",1,D(1));B(6,fail)
        for add in (0,extra):
            c.move(M(2,F[field]),D(0))
            if add:
                c.imm("add",add,D(0));B(5,fail)
            c.move(D(0),A(1))
            c.raw("2c780004");c.call_os(-534)
            c.tst(D(0));B(7,fail)
    def anchor(name,field,extra,fail):
        delta=offset[name]
        c.move(M(2,F["p5r"]),D(0))
        if delta<0:
            c.imm("cmp",-delta,D(0));B(5,fail)
            c.imm("sub",-delta,D(0));B(5,fail)
        else:
            c.imm("add",delta,D(0));B(5,fail)
        c.move(D(0),M(2,F[field]))
        span(field,extra,fail)
    def require_pair(ptr_field,fail):
        c.move(M(2,F[ptr_field]),D(1))
        for at in (END1,END2):
            c.move(M(5,at),D(0))
            c.alu("cmp",D(1),0);B(6,fail)
    def clear_roots():
        member("p5rroot")
        for at in P5R.values():
            c.move(I(0),M(0,at))
        root()
        for at in R.values():
            c.move(I(0),M(0,at))

    # Context validator uses A2=caller frame and A0=authenticated installed
    # P5r callback. It performs all live-context and B5 identity tests
    # before any End callback mutation. D0=1 on success; A2 preserved.
    L("p5tb_live_context")
    c.move(A(0),M(2,F["p5r"]))
    c.move(A(5),D(0));c.tst(D(0));B(7,"p5tb_context_no")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5tb_context_no")
    c.imm("add",END2,D(0));B(5,"p5tb_context_no")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5tb_context_no")
    span("p5r",3,"p5tb_context_no")
    member("p5r")
    c.imm("cmp",END_PROLOGUE,M(0,0));B(6,"p5tb_context_no")

    anchor("p5r_end_root","p5rroot",11,"p5tb_context_no")
    member("p5rroot")
    c.move(M(0,P5R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5tb_context_no");c.tst(D(0));B(7,"p5tb_context_no")
    c.move(M(0,P5R["epoch"]),D(0))
    c.tst(D(0));B(7,"p5tb_context_no")
    c.move(D(0),M(2,F["epoch"]))

    anchor("p5k_registration_state","reg",15,"p5tb_context_no")
    member("reg")
    c.move(M(0,P5K["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5tb_context_no");c.tst(D(0));B(7,"p5tb_context_no")

    anchor("p5lb_state","lb",23,"p5tb_context_no")
    member("lb")
    c.move(M(0,P5LB["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5tb_context_no");c.tst(D(0));B(7,"p5tb_context_no")
    c.move(M(0,P5LB["epoch"]),D(0))
    c.alu("cmp",M(2,F["epoch"]),0);B(6,"p5tb_context_no")

    anchor("b8_service_root","b8",max(B8.values())+3,"p5tb_context_no")
    member("b8")
    c.move(M(0,B8["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5tb_context_no");c.tst(D(0));B(7,"p5tb_context_no")
    c.move(M(0,B8["epoch"]),D(0))
    c.alu("cmp",M(2,F["epoch"]),0);B(6,"p5tb_context_no")
    member("lb",1)
    for key in ("screen","db","bitmap0","bitmap1"):
        c.move(M(0,B8[key]),D(0))
        c.alu("cmp",M(1,P5LB[key]),0);B(6,"p5tb_context_no")

    # Exact P5i marker+prologue, true B7 End address and P5k guard
    # pointer. Do not trust a pointer simply because TypeOfMem accepts it.
    member("reg")
    c.move(M(0,P5K["callback"]),D(0))
    c.move(D(0),M(2,F["b7cb"]))
    c.imm("cmp",8,D(0));B(5,"p5tb_context_no")
    c.move(M(0,P5K["guard_ptr"]),D(1))
    c.move(D(1),M(2,F["guard"]))
    c.move(M(2,F["b7cb"]),D(0))
    c.imm("sub",args[1],D(0));B(5,"p5tb_context_no")
    c.alu("cmp",D(1),0);B(6,"p5tb_context_no")
    span("guard",23,"p5tb_context_no")
    c.move(M(2,F["b7cb"]),D(0))
    c.imm("sub",4,D(0));B(5,"p5tb_context_no")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5tb_context_no")
    span("b7cb",3,"p5tb_context_no")
    member("b7cb")
    c.imm("cmp",MARKER,M(0,-4));B(6,"p5tb_context_no")
    c.imm("cmp",PROLOGUE,M(0,0));B(6,"p5tb_context_no")

    member("p5rroot")
    c.move(M(0,P5R["endptr"]),D(0))
    c.move(D(0),M(2,F["b7end"]))
    c.move(M(2,F["b7cb"]),D(1))
    c.imm("sub",args[6],D(1));B(5,"p5tb_context_no")
    c.alu("cmp",D(1),0);B(6,"p5tb_context_no")
    span("b7end",3,"p5tb_context_no")
    member("b7end")
    c.imm("cmp",END_PROLOGUE,M(0,0));B(6,"p5tb_context_no")

    # Source AGA State, Screen, DB/front and original End signature.
    c.move(M(5,STATE_A5),D(0))
    c.move(D(0),M(2,F["state"]))
    span("state",35,"p5tb_context_no")
    member("state")
    c.move(M(0,0),D(0))
    c.tst(D(0));B(7,"p5tb_context_no")
    c.move(D(0),M(2,F["screen"]))
    c.move(M(0,32),D(0))
    c.move(D(0),M(2,F["db"]))
    span("db",11,"p5tb_context_no")
    member("db")
    c.move(M(0,8),D(0))
    c.imm("cmp",1,D(0));B(2,"p5tb_context_no")
    c.move(D(0),M(2,F["front"]))
    member("b8")
    for key,field in (("screen","screen"),("db","db")):
        c.move(M(0,B8[key]),D(0))
        c.alu("cmp",M(2,F[field]),0);B(6,"p5tb_context_no")
    c.move(M(2,F["state"]),D(0))
    c.imm("cmp",OLD_END_DELTA,D(0));B(5,"p5tb_context_no")
    c.imm("sub",OLD_END_DELTA,D(0));B(5,"p5tb_context_no")
    c.move(D(0),M(2,F["oldend"]))
    span("oldend",11,"p5tb_context_no")
    member("oldend")
    for k,word in enumerate(END_SIGNATURE):
        c.imm("cmp",word,M(0,4*k));B(6,"p5tb_context_no")

    # Latch IDLE is valid ONLY if ALL six longwords are zero.
    # DIRTY/READY must match owner/state/db/front/screen exactly.
    member("guard")
    c.move(M(0,B5["status"]),D(0))
    c.imm("cmp",READY,D(0));B(2,"p5tb_context_no")
    c.tst(D(0));B(7,"p5tb_idle")
    for key,field in (("owner",None),("state","state"),("db","db"),
                      ("front","front"),("screen","screen")):
        c.move(M(0,B5[key]),D(0))
        src=A(5) if field is None else M(2,F[field])
        c.move(src,D(1))
        c.alu("cmp",D(1),0);B(6,"p5tb_context_no")
    B(0,"p5tb_context_yes")
    L("p5tb_idle")
    for at in range(4,24,4):
        c.tst(M(0,at));B(6,"p5tb_context_no")
    L("p5tb_context_yes")
    c.move(I(1),D(0));c.raw("4e75")
    L("p5tb_context_no")
    c.move(I(0),D(0));c.raw("4e75")

    # After successful private P5s Open, P5r must ALREADY own End.
    # ARM uses no new allocation and does not alter historical native.
    L(ARM)
    frame()
    root()
    for at in R.values():
        c.tst(M(0,at));B(6,"p5tb_arm_no")
    c.move(A(5),D(0));c.tst(D(0));B(7,"p5tb_arm_no")
    c.imm("add",END2,D(0));B(5,"p5tb_arm_no")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5tb_arm_no")
    c.move(M(5,END1),D(0))
    c.move(M(5,END2),D(1));c.alu("cmp",D(1),0)
    B(6,"p5tb_arm_no")
    c.move(D(0),A(0))
    B(1,"p5tb_live_context")
    c.tst(D(0));B(7,"p5tb_arm_no")
    # ARM after Open, before first Bob frame: require B5 fully IDLE.
    member("guard")
    for at in range(0,24,4):
        c.tst(M(0,at));B(6,"p5tb_arm_no")
    require_pair("p5r","p5tb_arm_no")
    root()
    c.move(A(5),M(0,R["owner"]))
    c.move(M(2,F["p5r"]),D(0))
    c.move(D(0),M(0,R["p5r"]))
    c.move(M(2,F["epoch"]),D(0))
    c.move(D(0),M(0,R["epoch"]))
    c.lea(0,CALLBACK)
    c.move(A(0),M(5,END1))
    c.move(A(0),M(5,END2))
    B(0,"p5tb_arm_yes")
    L("p5tb_arm_no");ret(False)
    L("p5tb_arm_yes");ret(True)

    # Real AMOS End callback: FULL original register preservation.
    # Original B7 owns P0c preclose + native AGA End Safe/Disp.
    L(CALLBACK)
    frame()
    root()
    c.move(M(0,R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5tb_end_done");c.tst(D(0));B(7,"p5tb_end_done")
    c.move(M(0,R["p5r"]),A(0))
    B(1,"p5tb_live_context")
    c.tst(D(0));B(7,"p5tb_end_done")
    c.lea(0,CALLBACK)
    c.move(A(0),D(1))
    for at in (END1,END2):
        c.move(M(5,at),D(0))
        c.alu("cmp",D(1),0);B(6,"p5tb_end_done")
    c.move(M(2,F["epoch"]),D(0))
    root()
    c.alu("cmp",M(0,R["epoch"]),0);B(6,"p5tb_end_done")

    # Stage original B7 callback ONLY once the full B5 identity is valid.
    c.move(M(2,F["b7end"]),D(0))
    c.move(D(0),M(5,END1))
    c.move(D(0),M(5,END2))
    member("b7end",4)
    c.raw("4e94") # true B7 -> P0c -> ORIGINAL AGA End
    c.move(A(7),A(2))

    # If Screen is STILL live, B7 must have rearmed its own exact pair.
    member("state")
    c.tst(M(0,0));B(6,"p5tb_end_pending")
    # B7/P0c restored original AGA callback BEFORE actual successful End.
    require_pair("oldend","p5tb_end_done")
    anchor("p5lb_b8_retire_after_close_entry","retire",3,"p5tb_end_done")
    member("retire",4)
    c.raw("4e94")
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"p5tb_end_done")
    clear_roots()
    B(0,"p5tb_end_done")

    L("p5tb_end_pending")
    require_pair("b7end","p5tb_end_done")
    # Never re-arm after foreign callback changes, unknown B5, or
    # a stale owner while the OS is waiting on Safe/Disp.
    root()
    c.move(M(0,R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5tb_end_done")
    c.lea(0,CALLBACK)
    c.move(A(0),M(5,END1))
    c.move(A(0),M(5,END2))
    L("p5tb_end_done");ret(False,callback=True)

    # Explicit private Close while our callback is registered:
    # transfer End slots to P5r then use byte-identical P5t-a Close
    # located in THIS same independent group (not an OS substitute).
    L(CLOSE)
    frame()
    root()
    c.move(M(0,R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5tb_close_no");c.tst(D(0));B(7,"p5tb_close_no")
    c.move(M(0,R["p5r"]),A(0))
    B(1,"p5tb_live_context")
    c.tst(D(0));B(7,"p5tb_close_no")
    c.lea(0,CALLBACK)
    c.move(A(0),D(1))
    for at in (END1,END2):
        c.move(M(5,at),D(0))
        c.alu("cmp",D(1),0);B(6,"p5tb_close_no")
    c.move(M(2,F["p5r"]),D(0))
    c.move(D(0),M(5,END1))
    c.move(D(0),M(5,END2))
    B(1,CLOSE_OLD)
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"p5tb_close_pending")
    root()
    for at in R.values():
        c.move(I(0),M(0,at))
    B(0,"p5tb_close_yes")
    L("p5tb_close_pending")
    member("state")
    c.tst(M(0,0));B(7,"p5tb_close_no")
    require_pair("p5r","p5tb_close_no")
    c.lea(0,CALLBACK)
    c.move(A(0),M(5,END1))
    c.move(A(0),M(5,END2))
    L("p5tb_close_no");ret(False)
    L("p5tb_close_yes");ret(True)

    # Post-End recovery: only AFTER a genuine original B7/P0c End
    # restored the AGA pair and Screen is NULL. Existing source P5r
    # post-End code owns all B8/P5d/P5k retirement requirements.
    L(RECOVER)
    frame()
    root()
    c.move(M(0,R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5tb_recover_no");c.tst(D(0));B(7,"p5tb_recover_no")
    c.move(M(0,R["p5r"]),D(0))
    c.move(D(0),M(2,F["p5r"]))
    span("p5r",3,"p5tb_recover_no")
    anchor("p5r_end_root","p5rroot",11,"p5tb_recover_no")
    member("p5rroot")
    c.move(M(0,P5R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5tb_recover_no")
    c.move(M(5,STATE_A5),D(0))
    c.move(D(0),M(2,F["state"]))
    span("state",3,"p5tb_recover_no")
    member("state")
    c.tst(M(0,0));B(6,"p5tb_recover_no")
    c.move(M(2,F["state"]),D(0))
    c.imm("cmp",OLD_END_DELTA,D(0));B(5,"p5tb_recover_no")
    c.imm("sub",OLD_END_DELTA,D(0));B(5,"p5tb_recover_no")
    c.move(D(0),M(2,F["oldend"]))
    span("oldend",11,"p5tb_recover_no")
    member("oldend")
    for k,word in enumerate(END_SIGNATURE):
        c.imm("cmp",word,M(0,4*k));B(6,"p5tb_recover_no")
    require_pair("oldend","p5tb_recover_no")
    anchor(POST_RECOVER,"recover",3,"p5tb_recover_no")
    member("recover",4)
    c.raw("4e94")
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"p5tb_recover_no")
    root()
    for at in R.values():
        c.move(I(0),M(0,at))
    B(0,"p5tb_recover_yes")
    L("p5tb_recover_no");ret(False)
    L("p5tb_recover_yes");ret(True)

    L(ROOT);c.raw("00"*12)
    native=c.out()
    assert native.startswith(p5ta) and c.labels["p5tb_live_context"]==len(p5ta) and c.labels[ARM]>len(p5ta)
    assert c.labels[ROOT]+12==len(native)
    assert 0<len(native)<32766 and not len(native)&1
    return native,c.labels,dict(
        p5ta_source_blob=blob,
        native_bytes=len(native),added_bytes=len(native)-len(p5ta),
        sha256=sha256(native).hexdigest(),slots=128,
        prior_close_bytes=len(p5ta),public="PRIVATE ONLY; NO TOKENS",
        End="B5 IDLE/DIRTY/READY AUTHENTICATED -> ORIGINAL B7/P0c/AGA End",
        SafeDisp="B7 timeout pending: preserve guard and rearm only original B7",
        Close="REUSE byte-exact P5t-a Close; one P5d/B8 owner",
        Recovery="source P5r post-End, no second OS End",
        B5="BUSY/unknown/stale IDENTITY REFUSED WITHOUT MUTATION",
        Gates="CPU/AP20 MODELED; B/C/D NOT RUN")

if __name__=="__main__":
    print("G5_P5TB_PRIVATE_128_END_DIRTY_READY_MC68020_SOURCE",emit()[2],flush=True)
