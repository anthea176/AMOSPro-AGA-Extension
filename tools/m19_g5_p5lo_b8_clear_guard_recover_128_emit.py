#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2c8 private 128 B8 Clear recovery of B5 DIRTY/READY.

Append-only EXACT P5ln. Intended for ONE serialized AMOS task with
original B7/P5k/P5lb/B8 in one lifetime; NO public Clear/End/Open.
Before temporarily clearing B5 latch, authenticate exact source callback
and frame guard, live B7 Screen/DB/front, P5d owner, P5lb/B8 owner,
epoch and physical page identity. The actual B8 restore is still
P5ln -> P5lb original SafePort + WaitBlit; no artificial DMA promise.
Successful restore zeroes all B5 guard fields only AFTER Safe completion.
Failure conservatively leaves/sets DIRTY with original identity.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5ln_b8_clear_back_128_emit import emit as emit_p5ln
from m19_g5_p5k_public_compat_128_emit import R as P5K
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8
from m19_p0j_swap_barrier_emit import G as B5,DIRTY,READY

P5LN_GIT_BLOB="63b2a0a100cf2301164891efca0105541da3d7a5"
ENTRY="p5lo_clear_recover_back_128_entry"
FRAME=80
F=dict(state=0,db=4,front=8,screen=12,status=16)
MATCH=(("owner",None),("state","state"),("db","db"),
       ("front","front"),("screen","screen"))
assert max(B5.values())+4==24

def emit(bank_delta:int,guard_delta:int,registry_delta:int,
         registry_close_delta:int,swap_delta:int,close_delta:int):
    src=Path(__file__).with_name(
        "m19_g5_p5ln_b8_clear_back_128_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(src)).encode()+b"\0"+src).hexdigest()
    if blob!=P5LN_GIT_BLOB:
        raise ValueError(f"G5-P5lo source P5ln drift {blob}")
    previous,labels,_=emit_p5ln(bank_delta,guard_delta,
        registry_delta,registry_close_delta,swap_delta,close_delta)
    required=("frame_guard_context_entry","frame_guard_state",
              "p5i_b7_callback_entry","p5k_registration_state",
              "life_preflight","p5lb_state","b8_service_root",
              "p5ln_clear_safe_back_128_entry")
    missing=[x for x in required if x not in labels]
    if missing:
        raise ValueError(f"G5-P5lo source prefix missing labels: {missing}")
    c=Code();c.raw(previous.hex());c.labels.update(labels)
    B,L=c.branch,c.label
    L(ENTRY)
    c.raw("48e7fffe")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(4))
    c.move(A(7),A(2))
    B(1,"frame_guard_context_entry")
    c.move(A(7),A(4))
    c.tst(D(3));B(7,"p5lo_refuse")
    B(1,"life_preflight")
    c.tst(D(0));B(7,"p5lo_refuse")

    # Registered callback and guard must be EXACT source labels, not just
    # a plausible aligned foreign pointer or owned-but-stale B8 root.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,P5K["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5lo_refuse");c.tst(D(0));B(7,"p5lo_refuse")
    c.move(M(0,P5K["callback"]),D(0))
    c.lea(1,"p5i_b7_callback_entry")
    c.move(A(1),D(1));c.alu("cmp",D(1),0);B(6,"p5lo_refuse")
    c.move(M(0,P5K["guard_ptr"]),D(0))
    c.lea(1,"frame_guard_state")
    c.move(A(1),D(1));c.alu("cmp",D(1),0);B(6,"p5lo_refuse")

    # Same 128 P5d owner and physical B8 generation, before unarming.
    c.lea(0,"p5lb_state")
    c.lea(1,"b8_service_root")
    for key in ("owner","epoch","screen","db","bitmap0","bitmap1"):
        c.move(M(0,P5LB[key]),D(0))
        c.alu("cmp",M(1,B8[key]),0);B(6,"p5lo_refuse")
    c.move(M(1,B8["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5lo_refuse");c.tst(D(0));B(7,"p5lo_refuse")
    c.move(M(1,B8["epoch"]),D(0))
    c.tst(D(0));B(7,"p5lo_refuse")
    c.move(M(1,B8["screen"]),D(0))
    c.alu("cmp",M(4,F["screen"]),0);B(6,"p5lo_refuse")
    c.move(M(1,B8["db"]),D(0))
    c.alu("cmp",M(4,F["db"]),0);B(6,"p5lo_refuse")
    c.move(M(1,B8["valid"]),D(0))
    c.imm("cmp",3,D(0));B(2,"p5lo_refuse")
    # Require existing physical BACK snapshot to be valid before B5 reset.
    c.move(M(4,F["front"]),D(1));c.tst(D(1))
    B(7,"p5lo_back_one")
    c.move(I(1),D(1));B(0,"p5lo_back_selected")
    L("p5lo_back_one")
    c.move(I(2),D(1))
    L("p5lo_back_selected")
    c.alu("and",D(1),0)
    c.tst(D(0));B(7,"p5lo_refuse")

    # Source B7 six-long guard identity must match the SAME live context
    # before any byte is changed. IDLE goes through plain P5ln only.
    c.lea(0,"frame_guard_state")
    c.move(M(0,B5["status"]),D(0))
    c.move(D(0),M(4,F["status"]))
    c.tst(D(0));B(7,"p5lo_idle")
    c.imm("cmp",READY,D(0));B(2,"p5lo_refuse")
    for key,field in MATCH:
        c.move(M(0,B5[key]),D(0))
        source=A(5) if field is None else M(4,F[field])
        c.move(source,D(1));c.alu("cmp",D(1),0)
        B(6,"p5lo_refuse")
    # This one-task transaction is not public; do not interleave user AMOS
    # or Swap between temporary latch clearing and SafePort/WaitBlit.
    c.move(I(0),M(0,B5["status"]))
    B(1,"p5ln_clear_safe_back_128_entry")
    c.move(A(7),A(4))
    c.tst(D(3));B(7,"p5lo_dirty")
    c.lea(0,"frame_guard_state")
    for off in range(0,24,4):
        c.move(I(0),M(0,off))
    B(0,"p5lo_success")

    L("p5lo_dirty")
    c.lea(0,"frame_guard_state")
    c.move(I(DIRTY),M(0,B5["status"]))
    B(0,"p5lo_refuse")

    L("p5lo_idle")
    B(1,"p5ln_clear_safe_back_128_entry")
    c.tst(D(3));B(7,"p5lo_refuse")
    B(0,"p5lo_success")
    L("p5lo_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")
    L("p5lo_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")
    native=c.out()
    assert native.startswith(previous)
    assert c.labels[ENTRY]==len(previous)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        p5ln_git_blob=blob,native_bytes=len(native),
        added_bytes=len(native)-len(previous),
        sha256=sha256(native).hexdigest(),slots=128,
        clear="PRIVATE authenticated B5 DIRTY/READY -> B8 BACK restore",
        success="full B5 identity reset only AFTER SafePort/WaitBlit success",
        failure="DIRTY retained; no implicit Swap; no forced memory release",
        public="UNBOUND; 10 historical 64 blockers remain",
        dma="MODELED ONLY",Gates_B_C_D="NOT EXECUTED")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7();cb=b7["p5i_b7_callback_entry"]
    print("G5_P5LO_PRIVATE_128_B8_CLEAR_GUARD_RECOVERY_MC68020_SOURCE",
          emit(cb-b7["bank_active_state"],cb-b7["frame_guard_state"],
               cb-b7["registry_state"],cb-b7["registry_close_entry"],
               cb-b7["guarded_swap_entry"],cb-b7["guarded_close_entry"])[2],
          flush=True)
