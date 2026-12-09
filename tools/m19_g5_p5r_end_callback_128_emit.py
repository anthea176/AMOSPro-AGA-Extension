#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5r: PRIVATE staged AMOS End hook -> original B7 End -> B8/P5d/P5k.

Append-only EXACT P5q. Registration is allowed ONLY with an already
source-authenticated B7 End callback pair, a unique live P5d/B8 owner and
B5 fully IDLE. No callback is installed on a foreign or unarmed pair.
The AMOS callback returns all registers untouched. It temporarily hands
the End slots to the exact original B7 End entry, executes THAT callback,
then retires two B8 pages plus P5d/P5k only if original End actually
closed Screen. On pending OS End, it re-arms only an unchanged B7 pair.
If cleanup fails after a real End, retain ownership for a later PRIVATE
post-End recovery; never double-free or force-close the OS.

This narrow staged hook is NOT a complete public End integration:
registration after private Open is NOT wired; B5 DIRTY/READY is REFUSED
before callback delegation. It requires a serialized single AMOS task;
CPU OS/DMA tests are models, not hardware/Runtime/Compiler qualification.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5q_close_guard_128_emit import emit as emit_p5q
from m19_g5_p5k_public_compat_128_emit import R as P5K
from m19_g5_p5lb_two_page_bridge_emit import R as P5LB
from m19_b8_page_manager_emit import R as B8
from m19_p0c_program_end_bridge_emit import END_SIGNATURE

P5Q_GIT_BLOB="3fab7b69a3429caa7c821f62413ff6b150ce8236"
P0C_END_SOURCE_BLOB="53c0e25a9966344bfd64bf68d3d3b37e7d508b62"
STATE_A5=0x1c8
OLD_END_DELTA=0x168
END1=0x1cc
END2=0x1d0
END_PROLOGUE=0x48e7fffe
END_ARM="p5r_end_hook_arm_128_entry"
END_CALLBACK="p5r_end_callback_128_entry"
POST_RECOVER="p5r_post_end_recover_128_entry"
ROOT=dict(owner=0,endptr=4,epoch=8)
FRAME=32
F=dict(endptr=0)
assert len(ROOT)==3

def emit(bank_delta:int,guard_delta:int,registry_delta:int,
         registry_close_delta:int,swap_delta:int,close_delta:int,
         end_delta:int):
    raw=Path(__file__).with_name(
        "m19_g5_p5q_close_guard_128_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if blob!=P5Q_GIT_BLOB:
        raise ValueError(f"G5-P5r P5q source pin drift: {blob}")
    old_end_src=Path(__file__).with_name(
        "m19_p0c_program_end_bridge_emit.py").read_bytes()
    old_end_pin=sha1(
        b"blob "+str(len(old_end_src)).encode()+b"\0"+old_end_src).hexdigest()
    if old_end_pin!=P0C_END_SOURCE_BLOB:
        raise ValueError(f"G5-P5r original B7/P0c End source drift: {old_end_pin}")
    if not (8<=end_delta<=65534 and end_delta%2==0):
        raise ValueError("G5-P5r B7 source End delta is not a proven even UWORD")
    previous,labels,_=emit_p5q(bank_delta,guard_delta,registry_delta,
                                registry_close_delta,swap_delta,close_delta)
    assert all(x in labels for x in (
        "p5lc_consumer_guard","p5k_registration_state",
        "p5lb_state","b8_service_root",
        "p5lb_b8_retire_after_close_entry"))
    c=Code();c.raw(previous.hex());c.labels.update(labels)
    B,L=c.branch,c.label

    def root(reg=0):c.lea(reg,"p5r_end_root")
    def good_b7_end(fail):
        # Source callback already verified by p5lc_consumer_guard, using
        # exact P5k B7 marker/prologue and the P5d ownership contract.
        c.lea(0,"p5k_registration_state")
        c.move(M(0,P5K["callback"]),D(0))
        c.imm("cmp",end_delta,D(0));B(5,fail)
        c.imm("sub",end_delta,D(0));B(5,fail)
        c.move(D(0),D(1));c.imm("and",1,D(1));B(6,fail)
        c.move(D(0),M(7,F["endptr"]))  # on ARM: local stack frame
        for extra in (0,3):
            c.move(M(7,F["endptr"]),D(0))
            if extra:
                c.imm("add",extra,D(0));B(5,fail)
            c.move(D(0),A(1))
            c.raw("2c780004");c.call_os(-534) # TypeOfMem
            c.tst(D(0));B(7,fail)
        c.move(M(7,F["endptr"]),A(0))
        c.imm("cmp",END_PROLOGUE,M(0,0));B(6,fail)

    def numeric_return(ok:bool):
        c.word(0x4fef);c.word(FRAME)
        c.raw("4cdf7fff"+("760174004e75" if ok else "760074004e75"))

    # Arm ONLY when the original B7 End entry is already installed.
    # No public Open mutation or unsafe replacement of original AGA End.
    L(END_ARM)
    c.raw("48e7fffe")
    c.word(0x4fef);c.word(-FRAME)
    c.move(I(0),M(7,F["endptr"]))
    B(1,"p5lc_consumer_guard")
    c.tst(D(0));B(7,"p5r_arm_refuse") # B5 must be IDLE.
    root()
    for off in ROOT.values():
        c.tst(M(0,off));B(6,"p5r_arm_refuse")
    good_b7_end("p5r_arm_refuse")
    c.move(M(5,END1),D(0))
    c.move(M(5,END2),D(1))
    c.alu("cmp",D(1),0);B(6,"p5r_arm_refuse")
    c.move(M(7,F["endptr"]),D(1))
    c.alu("cmp",D(1),0);B(6,"p5r_arm_refuse")
    c.lea(0,"p5lb_state")
    c.move(M(0,P5LB["epoch"]),D(0))
    c.tst(D(0));B(7,"p5r_arm_refuse")
    c.lea(1,"b8_service_root")
    c.alu("cmp",M(1,B8["epoch"]),0);B(6,"p5r_arm_refuse")
    root()
    c.move(A(5),M(0,ROOT["owner"]))
    c.move(M(7,F["endptr"]),D(0))
    c.move(D(0),M(0,ROOT["endptr"]))
    c.lea(1,"p5lb_state")
    c.move(M(1,P5LB["epoch"]),D(0))
    c.move(D(0),M(0,ROOT["epoch"]))
    c.lea(0,END_CALLBACK)
    c.move(A(0),M(5,END1))
    c.move(A(0),M(5,END2))
    numeric_return(True)
    L("p5r_arm_refuse")
    numeric_return(False)

    # Real AMOS End callback: preserve D0-D7/A0-A6 and call original B7.
    L(END_CALLBACK)
    c.raw("48e7fffe")
    B(1,"p5lc_consumer_guard") # refuses BUSY, DIRTY, READY and stale owner
    c.tst(D(0));B(7,"p5r_end_return")
    root()
    c.move(M(0,ROOT["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5r_end_return");c.tst(D(0));B(7,"p5r_end_return")
    c.lea(1,"p5lb_state")
    c.move(M(0,ROOT["epoch"]),D(0))
    c.tst(D(0));B(7,"p5r_end_return")
    c.alu("cmp",M(1,P5LB["epoch"]),0);B(6,"p5r_end_return")
    c.lea(1,"b8_service_root")
    c.alu("cmp",M(1,B8["epoch"]),0);B(6,"p5r_end_return")
    c.lea(0,END_CALLBACK)
    c.move(A(0),D(1))
    for off in (END1,END2):
        c.move(M(5,off),D(0))
        c.alu("cmp",D(1),0);B(6,"p5r_end_return")
    root()
    c.move(M(0,ROOT["endptr"]),A(4))
    c.move(A(4),D(0));c.tst(D(0));B(7,"p5r_end_return")
    c.move(A(4),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5r_end_return")
    c.imm("cmp",END_PROLOGUE,M(4,0));B(6,"p5r_end_return")
    # Call the exact B7 callback after restoring both slots to B7.
    c.move(A(4),M(5,END1))
    c.move(A(4),M(5,END2))
    c.raw("4e94") # JSR (A4), B7 owns OS End/Safe/Disp
    B(1,"p5lb_b8_retire_after_close_entry")
    c.tst(D(3));B(7,"p5r_end_rearm_check")
    # Original End completed; P5lb safely retired both snapshots/P5d.
    B(1,"p5r_end_clear_root")
    B(0,"p5r_end_return")

    # End pending or failed. Re-arm only if B7 owns BOTH callback slots,
    # and never if Screen already closed or foreign hooks appeared.
    L("p5r_end_rearm_check")
    # Only a genuinely STILL LIVE AGA Screen may retain/rearm an End
    # callback. If native End succeeded but P5lb cleanup failed, keep
    # the private root for post-End recovery; do not rearm on a dead
    # Screen or override an original/foreign callback pair.
    c.move(M(5,0x1c8),D(0))
    c.tst(D(0));B(7,"p5r_end_return")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5r_end_return")
    c.move(M(5,0x1c8),A(0))
    c.tst(M(0,0));B(7,"p5r_end_return")
    root()
    c.move(M(0,ROOT["endptr"]),D(1))
    for off in (END1,END2):
        c.move(M(5,off),D(0))
        c.alu("cmp",D(1),0);B(6,"p5r_end_return")
    c.lea(0,END_CALLBACK)
    c.move(A(0),M(5,END1))
    c.move(A(0),M(5,END2))
    L("p5r_end_return")
    c.raw("4cdf7fff4e75") # no registers altered in actual End callback

    # Post-End recovery is private and does not call End again. Only the
    # already existing P5lb postclose Screen* NULL check may free memory.
    L(POST_RECOVER)
    c.raw("48e7fffe")
    root()
    c.move(M(0,ROOT["owner"]),D(0))
    c.move(A(5),D(1));c.alu("cmp",D(1),0)
    B(6,"p5r_recover_refuse");c.tst(D(0));B(7,"p5r_recover_refuse")
    # Original B7/P0c End must already have RESTORED its authentic AGA
    # callback pair. A caller that merely zeroed Screen* while P5r
    # remained armed may NOT free the shared native owner.
    c.move(M(5,STATE_A5),D(0))
    c.imm("cmp",OLD_END_DELTA,D(0));B(5,"p5r_recover_refuse")
    c.imm("sub",OLD_END_DELTA,D(0));B(5,"p5r_recover_refuse")
    c.move(D(0),A(4))
    c.move(D(0),D(1))
    for off in (END1,END2):
        c.move(M(5,off),D(0))
        c.alu("cmp",D(1),0);B(6,"p5r_recover_refuse")
    for extra in (0,11):
        c.move(A(4),D(0))
        if extra:
            c.imm("add",extra,D(0));B(5,"p5r_recover_refuse")
        c.move(D(0),A(1))
        c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"p5r_recover_refuse")
    for at,word in enumerate(END_SIGNATURE):
        c.imm("cmp",word,M(4,4*at));B(6,"p5r_recover_refuse")
    B(1,"p5lb_b8_retire_after_close_entry")
    c.tst(D(3));B(7,"p5r_recover_refuse")
    B(1,"p5r_end_clear_root")
    c.raw("4cdf7fff760174004e75")
    L("p5r_recover_refuse")
    c.raw("4cdf7fff760074004e75")

    L("p5r_end_clear_root")
    root()
    for off in ROOT.values():
        c.move(I(0),M(0,off))
    c.raw("4e75")
    L("p5r_end_root")
    c.raw("00"*12)

    native=c.out()
    assert native.startswith(previous)
    assert c.labels[END_ARM]==len(previous)
    assert c.labels["p5r_end_root"]+12==len(native)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        p5q_source_blob=blob,end_delta=end_delta,slots=128,
        native_bytes=len(native),added_bytes=len(native)-len(previous),
        sha256=sha256(native).hexdigest(),
        End="B7 ORIGINAL CALLBACK, postclose P5lb two pages/P5d/P5k",
        Arm="B7 End pair already live, B5 IDLE and P5d+B8 owner",
        Refuse="BUSY/DIRTY/READY, foreign pair, wrong owner/epoch",
        pending="B7 End remains live; P5r rearm only exact B7 pair",
        public="PRIVATE; NO OPEN/END AP20 TOKEN REBOUND",
        dma="OS MODELED; real hardware unproven",BCD="NOT EXECUTED")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7()
    cb=b7["p5i_b7_callback_entry"]
    print("G5_P5R_STAGED_PRIVATE_END_HOOK_128_SOURCE",
          emit(cb-b7["bank_active_state"],cb-b7["frame_guard_state"],
               cb-b7["registry_state"],cb-b7["registry_close_entry"],
               cb-b7["guarded_swap_entry"],cb-b7["guarded_close_entry"],
               cb-b7["b7_end_entry"])[2],flush=True)
