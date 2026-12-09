#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5t-a: PRIVATE split AP20 unit, P5r-hooked B7 Screen Close.

Do not append to near-PC16-limit P5s native group263. Build a SMALL
separate relocatable MC68020 native unit, using the source-authenticated
installed P5r End callback as an inter-unit owner/entry anchor.
Close flows only through the EXACT original P5q -> B7 Screen Close ->
P5lb B8 two physical snapshots, P5d/P5k retirement. Before Close, and
only while both AMOS End slots equal P5r, restore ORIGINAL AGA End
callbacks. After successful Close clear the retained P5r root. If OS
Close refuses and Screen remains open, re-arm P5r only on still-matching
original AGA callbacks. A dead Screen with incomplete P5lb retirement
keeps root and original callback for P5r post-End recovery.

The source P5q guard is the authority for B5 DIRTY/READY physical
identity. This shim rejects B5 BUSY/unknown before any mutation.
Not public, no true Compiler/Runtime, no actual DMA guarantee.
"""
from __future__ import annotations

from hashlib import sha1, sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5s_open_end_handoff_128_emit import emit as emit_p5s
from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
from m19_g5_p5r_end_callback_128_emit import (
    END_CALLBACK, ROOT as P5R, STATE_A5, OLD_END_DELTA,
    END1, END2, END_PROLOGUE, END_SIGNATURE,
)
from m19_g5_p5q_close_guard_128_emit import ENTRY as P5Q_CLOSE
from m19_g5_p5k_public_compat_128_emit import (
    R as P5K,MARKER,PROLOGUE,
)
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_p0j_swap_barrier_emit import G as B5,READY

P5S_SOURCE_BLOB="09c83271fd16463382beb3107c75d659fa0fd2e7"
ENTRY="p5t_split_checked_close_after_p5r_128_entry"
FRAME=64
F=dict(cb=0,root=4,reg=8,lb=12,guard=16,old_end=20,
       close=24,state=28,result=32,b7callback=36)
assert max(F.values())+4<=FRAME

def _source():
    path=Path(__file__).with_name(
        "m19_g5_p5s_open_end_handoff_128_emit.py")
    raw=path.read_bytes()
    blob=sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if blob!=P5S_SOURCE_BLOB:
        raise ValueError(f"G5-P5t source-pin P5s drift: {blob}")
    _,b7,_=emit_b7()
    cb=b7["p5i_b7_callback_entry"]
    fields=("bank_active_state","frame_guard_state","registry_state",
            "registry_close_entry","guarded_swap_entry",
            "guarded_close_entry","b7_end_entry")
    args=[cb-b7[k] for k in fields]
    native,labels,_=emit_p5s(*args)
    if len(native)>32766 or ENTRY in labels:
        raise ValueError("G5-P5t source P5s group changed")
    deltas={
        "root":labels["p5r_end_root"]-labels[END_CALLBACK],
        "reg":labels["p5k_registration_state"]-labels[END_CALLBACK],
        "lb":labels["p5lb_state"]-labels[END_CALLBACK],
        "close":labels[P5Q_CLOSE]-labels[END_CALLBACK],
    }
    assert deltas["root"]>0 and all(abs(x)<32766 for x in deltas.values())
    return blob,labels,deltas,args

def emit():
    blob,source_labels,deltas,args=_source()
    c=Code()
    B,L=c.branch,c.label

    def span(field,extra,fail):
        c.move(M(2,F[field]),D(0))
        c.tst(D(0));B(7,fail)
        c.move(D(0),D(1));c.imm("and",1,D(1));B(6,fail)
        for add in (0,extra):
            c.move(M(2,F[field]),D(0))
            if add:
                c.imm("add",add,D(0));B(5,fail)
            c.move(D(0),A(1))
            c.raw("2c780004");c.call_os(-534) # EXEC TypeOfMem
            c.tst(D(0));B(7,fail)

    def anchor(label,extra,fail):
        c.move(M(2,F["cb"]),D(0))
        n=deltas[label]
        if n<0:
            c.imm("cmp",-n,D(0));B(5,fail)
            c.imm("sub",-n,D(0));B(5,fail)
        else:
            c.imm("add",n,D(0));B(5,fail)
        c.move(D(0),M(2,F[label]))
        span(label,extra,fail)

    L(ENTRY)
    c.raw("48e7fffe") # Full AMOS preserve, D2/D3 numeric result only.
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    c.move(I(0),M(2,F["result"]))
    # Map complete AMOS callback pair BEFORE dereference.
    c.move(A(5),D(0));c.tst(D(0));B(7,"p5t_refuse")
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5t_refuse")
    c.imm("add",END2,D(0));B(5,"p5t_refuse")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5t_refuse")
    c.move(M(5,END1),D(0))
    c.tst(D(0));B(7,"p5t_refuse")
    c.move(M(5,END2),D(1));c.alu("cmp",D(1),0)
    B(6,"p5t_refuse")
    c.move(D(0),M(2,F["cb"]))
    span("cb",3,"p5t_refuse")
    c.move(M(2,F["cb"]),A(0))
    c.imm("cmp",END_PROLOGUE,M(0,0));B(6,"p5t_refuse")

    # P5r root and 128-source P5k/P5lb owner are in the same source
    # native group as this registered callback. No absolute library
    # address and no cross-AP20 PC16 ever enters this new unit.
    anchor("root",11,"p5t_refuse")
    c.move(M(2,F["root"]),A(0))
    c.move(M(0,P5R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5t_refuse");c.tst(D(0));B(7,"p5t_refuse")
    c.move(M(0,P5R["epoch"]),D(0))
    c.tst(D(0));B(7,"p5t_refuse")
    c.move(D(0),M(2,F["result"])) # hold expected B8 epoch

    anchor("reg",15,"p5t_refuse")
    c.move(M(2,F["reg"]),A(0))
    c.move(M(0,P5K["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5t_refuse");c.tst(D(0));B(7,"p5t_refuse")

    anchor("lb",47,"p5t_refuse")
    c.move(M(2,F["lb"]),A(0))
    c.move(M(0,P5LB["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5t_refuse");c.tst(D(0));B(7,"p5t_refuse")
    c.move(M(0,P5LB["epoch"]),D(0))
    c.alu("cmp",M(2,F["result"]),0);B(6,"p5t_refuse")

    # Validate original B7 callback marker/prologue, B5 guard identity
    # root offset and guard status. P5q handles FULL DIRTY/READY context.
    c.move(M(2,F["reg"]),A(0))
    c.move(M(0,P5K["callback"]),D(0))
    c.move(D(0),M(2,F["b7callback"]))
    c.imm("sub",4,D(0));B(5,"p5t_refuse")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5t_refuse")
    c.move(M(2,F["b7callback"]),D(0))
    c.imm("add",3,D(0));B(5,"p5t_refuse")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5t_refuse")
    c.move(M(2,F["b7callback"]),A(0))
    c.imm("cmp",MARKER,M(0,-4));B(6,"p5t_refuse")
    c.imm("cmp",PROLOGUE,M(0,0));B(6,"p5t_refuse")
    c.move(M(2,F["reg"]),A(0))
    c.move(M(0,P5K["guard_ptr"]),D(0))
    c.move(D(0),M(2,F["guard"]))
    span("guard",23,"p5t_refuse")
    c.move(M(2,F["b7callback"]),D(0))
    c.imm("sub",args[1],D(0));B(5,"p5t_refuse")
    c.alu("cmp",M(2,F["guard"]),0);B(6,"p5t_refuse")
    c.move(M(2,F["guard"]),A(0))
    c.move(M(0,B5["status"]),D(0))
    c.imm("cmp",READY,D(0));B(2,"p5t_refuse") # BHI > 2

    # Authenticated P5r root must point to exact original B7 End.
    c.move(M(2,F["root"]),A(0))
    c.move(M(0,P5R["endptr"]),D(0))
    c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5t_refuse")
    c.move(M(2,F["b7callback"]),D(1))
    c.imm("sub",args[6],D(1));B(5,"p5t_refuse")
    c.alu("cmp",D(1),0);B(6,"p5t_refuse")

    # Source P5q Close is in the SAME unit as installed callback;
    # dynamic, source-pinned delta is resolved only at runtime.
    anchor("close",3,"p5t_refuse")
    c.move(M(2,F["close"]),A(0))
    c.imm("cmp",END_PROLOGUE,M(0,0));B(6,"p5t_refuse")

    # Identify original relocated AGA End by State-$168 and P0c
    # signature, and verify Screen still open.
    c.move(M(5,STATE_A5),D(0))
    c.tst(D(0));B(7,"p5t_refuse")
    c.move(D(0),M(2,F["state"]))
    span("state",3,"p5t_refuse")
    c.move(M(2,F["state"]),A(0))
    c.tst(M(0,0));B(7,"p5t_refuse")
    c.move(M(2,F["state"]),D(0))
    c.imm("cmp",OLD_END_DELTA,D(0));B(5,"p5t_refuse")
    c.imm("sub",OLD_END_DELTA,D(0));B(5,"p5t_refuse")
    c.move(D(0),M(2,F["old_end"]))
    span("old_end",11,"p5t_refuse")
    c.move(M(2,F["old_end"]),A(0))
    for k,word in enumerate(END_SIGNATURE):
        c.imm("cmp",word,M(0,k*4));B(6,"p5t_refuse")

    # Ready to mutate: swap End callbacks to AGA End so that a
    # successful explicit Close never leaves a dangling P5r callback.
    c.move(M(2,F["old_end"]),D(0))
    c.move(D(0),M(5,END1))
    c.move(D(0),M(5,END2))
    c.move(M(2,F["close"]),A(4))
    c.raw("4e94") # JSR (A4) -> ORIGINAL P5q -> B7 Close -> P5lb retire
    c.move(A(7),A(2))
    c.tst(D(3));B(7,"p5t_close_refused")

    # Successful P5lb retirement: release retained P5r End root only
    # AFTER both snapshots and P5d/P5k have been retired.
    c.move(M(2,F["root"]),A(0))
    c.move(M(0,P5R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0);B(6,"p5t_refuse")
    c.move(M(2,F["old_end"]),D(1))
    for off in (END1,END2):
        c.move(M(5,off),D(0))
        c.alu("cmp",D(1),0);B(6,"p5t_refuse")
    for off in P5R.values():
        c.move(I(0),M(0,off))
    B(0,"p5t_success")

    # If original OS Close timed out and Screen is STILL live, retain
    # P5r owner and re-arm only two unchanged original AGA End callbacks.
    # If Screen is dead but P5lb failed, leave original callback/root
    # for the existing verified P5r post-End recovery path.
    L("p5t_close_refused")
    c.move(M(2,F["state"]),A(0))
    c.tst(M(0,0));B(7,"p5t_refuse")
    c.move(M(2,F["root"]),A(0))
    c.move(M(0,P5R["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5t_refuse")
    c.move(M(2,F["old_end"]),D(1))
    for off in (END1,END2):
        c.move(M(5,off),D(0))
        c.alu("cmp",D(1),0);B(6,"p5t_refuse")
    c.move(M(2,F["cb"]),D(0))
    c.move(D(0),M(5,END1))
    c.move(D(0),M(5,END2))
    L("p5t_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")
    L("p5t_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")

    raw=c.out()
    assert c.labels[ENTRY]==0 and len(raw)%2==0 and 0<len(raw)<8192
    return raw,c.labels,dict(
        p5s_source_blob=blob,
        base_p5s_native_bytes=len(emit_p5s(*args)[0]),
        bytes=len(raw),sha256=sha256(raw).hexdigest(),
        source_deltas=deltas,original_b7_guard_delta=args[1],
        original_b7_end_delta=args[6],
        public="PRIVATE CLOSE STAGE, NO TOKEN REBIND",
        os_dma="MODELED; NO Runtime/Compiler/physical validation",
        End="DIRTY/READY END HOOK NOT SOLVED")

if __name__=="__main__":
    print("G5_P5T_SPLIT_PRIVATE_128_CLOSE_MC68020_SOURCE",emit()[2],flush=True)
