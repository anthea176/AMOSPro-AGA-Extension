#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c1: private 128-object P1e/P2d guards on the SAME P5lb AP20 state.

Append-only to exact P5lb native, with no second P5d allocation, no
duplicate 128-slot stamp table, no AMOS token or legacy source rewrite.
P2d scan returns D3=0 refused, 1 empty, 2 at least one active Bob.
P1e guard inputs D1=bank, D4=source, D5=generation, D6=bank head,
D7=source bytes: all active objects in this bank must carry exact P0f
stamps. A PASS is PRE-FLIGHT ONLY, not authorization to commit an edit.
P2d capture_once handles only the FIRST background capture for the
currently nonfront physical B8 page; it will never recapture an already
valid page, Draw, Swap or silently suppress an unsafe frame.

Caller must serialize ownership and OS screen lifetime. No claim of
DMA quiescence beyond B8's modelled SafePort/WaitBlit primitives.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5lb_two_page_bridge_emit import emit as emit_p5lb,R as P5LB
from m19_b8_page_manager_emit import R as B8

P5LB_BLOB="89f331ff531474864617c79572cf6783521ee779"
P5E_BLOB="3adf98e09e5d58e23ca35978e161e216258d7a8d"
COUNT=128
SLOT_BYTES=24
STAMP_BYTES=16
assert COUNT*SLOT_BYTES==3072

def _pin(name,expected):
    raw=Path(__file__).with_name(name).read_bytes()
    actual=sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if actual!=expected:
        raise ValueError(f"G5-P5lc source drift: {name} {actual}")

def emit(bank_delta:int,guard_delta:int):
    _pin("m19_g5_p5lb_two_page_bridge_emit.py",P5LB_BLOB)
    _pin("m19_g5_object_consumers_128_emit.py",P5E_BLOB)
    old,old_labels,old_meta=emit_p5lb(bank_delta,guard_delta)
    c=Code()
    c.raw(old.hex())
    c.labels.update(old_labels)
    B,L=c.branch,c.label

    # These are guarded real P5d allocation/stamp labels from P5k prefix.
    for name in ("p5k_owner_idle","life_preflight","object_root",
                 "identity_stamp_table","p5lb_state","b8_service_root"):
        if name not in old_labels:
            raise ValueError("P5lb native label receipt missing "+name)

    # Real P2d capacity-independent tri-state scan, 128 x 24B, private.
    L("p5lc_p2d_scan_128_entry")
    c.raw("48e7fffe") # Full AMOS register save, D2/D3 numeric returns.
    B(1,"p5lc_consumer_guard")
    c.tst(D(0));B(7,"p5lc_refuse")
    c.lea(0,"object_root")
    c.move(M(0,4),A(4))
    c.move(I(COUNT),D(7))
    c.move(I(0),D(6))
    L("p5lc_scan_loop")
    c.move(M(4,16),D(0))
    c.imm("cmp",1,D(0));B(2,"p5lc_refuse") # BHI: invalid active flag.
    c.tst(D(0));B(7,"p5lc_scan_next")
    c.move(I(1),D(6))
    L("p5lc_scan_next")
    c.raw("d9fc00000018") # ADDA.L #24,A4
    c.quick(1,D(7),sub=True)
    B(6,"p5lc_scan_loop")
    c.tst(D(6));B(6,"p5lc_scan_active")
    B(0,"p5lc_success")
    L("p5lc_scan_active")
    B(0,"p5lc_active")

    # Read-only P1e gate. Requires the source bank metadata to be pinned
    # by its eventual transactional caller; no mutation follows this gate.
    L("p5lc_p1e_preflight_128_entry")
    c.raw("48e7fffe")
    B(1,"p5lc_consumer_guard")
    c.tst(D(0));B(7,"p5lc_refuse")
    c.move(M(7,4),D(0)) # original D1 bank
    c.imm("cmp",5,D(0));B(5,"p5lc_refuse")
    c.imm("cmp",65535,D(0));B(2,"p5lc_refuse")
    c.lea(0,"object_root")
    c.move(M(0,4),A(4))
    c.lea(6,"identity_stamp_table")
    c.move(I(COUNT),D(7))
    L("p5lc_p1e_loop")
    c.move(M(4,16),D(0))
    c.imm("cmp",1,D(0));B(2,"p5lc_refuse")
    c.tst(D(0));B(7,"p5lc_p1e_next")
    c.move(M(4,0),D(0))
    c.alu("cmp",M(7,4),0)
    B(6,"p5lc_p1e_next")
    for saved,offset in ((16,0),(20,4),(24,8),(28,12)):
        c.move(M(7,saved),D(0))
        c.alu("cmp",M(6,offset),0)
        B(6,"p5lc_refuse")
    L("p5lc_p1e_next")
    c.raw("d9fc00000018") # ADDA.L #24,A4
    c.raw("ddfc00000010") # ADDA.L #16,A6
    c.quick(1,D(7),sub=True)
    B(6,"p5lc_p1e_loop")
    B(0,"p5lc_success")

    # Source B8 Safe/WaitBlit capture, but ONLY for a never-snapshotted
    # physical back page. A second capture would overwrite the background
    # with a formerly drawn frame; future full Update must first restore.
    L("p5lc_p2d_capture_once_128_entry")
    c.raw("48e7fffe")
    B(1,"p5lc_p2d_scan_128_entry")
    c.tst(D(3));B(7,"p5lc_refuse")
    c.imm("cmp",1,D(3));B(7,"p5lc_success") # no active Bobs, no B8 writes
    c.lea(0,"p5lb_state")
    c.tst(M(0,P5LB["owner"]));B(7,"p5lc_refuse")
    c.lea(1,"b8_service_root")
    c.move(M(1,B8["db"]),D(4))
    c.tst(D(4));B(7,"p5lc_refuse")
    c.move(D(4),D(0));c.imm("and",1,D(0))
    B(6,"p5lc_refuse")
    c.move(D(4),A(1))
    c.raw("2c780004");c.call_os(-534) # TypeOfMem DB start.
    c.tst(D(0));B(7,"p5lc_refuse")
    c.move(D(4),D(0));c.imm("add",11,D(0))
    B(5,"p5lc_refuse")
    c.move(D(0),A(1))
    c.raw("2c780004");c.call_os(-534) # TypeOfMem DB front index end.
    c.tst(D(0));B(7,"p5lc_refuse")
    c.move(D(4),A(0))
    c.move(M(0,8),D(0)) # actual B8 DBState front index 0 / 1.
    c.tst(D(0));B(7,"p5lc_front_zero")
    c.imm("cmp",1,D(0));B(6,"p5lc_refuse")
    c.lea(1,"b8_service_root")
    c.move(M(1,B8["valid"]),D(0))
    c.imm("and",1,D(0));B(6,"p5lc_refuse")
    B(0,"p5lc_capture_new")
    L("p5lc_front_zero")
    c.lea(1,"b8_service_root")
    c.move(M(1,B8["valid"]),D(0))
    c.imm("and",2,D(0));B(6,"p5lc_refuse")
    L("p5lc_capture_new")
    B(1,"p5lb_b8_capture_entry")
    c.tst(D(3));B(7,"p5lc_refuse")
    B(0,"p5lc_success")

    L("p5lc_refuse")
    c.raw("4cdf7fff760074004e75") # D2=0, D3=0, RTS
    L("p5lc_success")
    c.raw("4cdf7fff760174004e75") # D2=0, D3=1, RTS
    L("p5lc_active")
    c.raw("4cdf7fff760274004e75") # D2=0, D3=2, RTS

    # Strict source-owned P5d/P0f and B8 guard. B8 may be wholly absent,
    # but half-bound or stale B8 state must fail closed even for P1e.
    L("p5lc_consumer_guard")
    B(1,"p5k_owner_idle")
    c.tst(D(0));B(7,"p5lc_guard_fail")
    B(1,"life_preflight")
    c.tst(D(0));B(7,"p5lc_guard_fail")
    c.lea(0,"p5lb_state")
    c.lea(1,"b8_service_root")
    c.move(M(0,P5LB["owner"]),D(0))
    c.alu("cmp",M(1,B8["owner"]),0)
    B(6,"p5lc_guard_fail")
    c.tst(D(0));B(7,"p5lc_guard_good")
    c.move(A(5),D(1))
    c.alu("cmp",D(1),0)
    B(6,"p5lc_guard_fail")
    for key in ("epoch","screen","db","bitmap0","bitmap1"):
        c.move(M(0,P5LB[key]),D(0))
        c.alu("cmp",M(1,B8[key]),0)
        B(6,"p5lc_guard_fail")
    L("p5lc_guard_good")
    c.move(I(1),D(0))
    c.raw("4e75")
    L("p5lc_guard_fail")
    c.move(I(0),D(0))
    c.raw("4e75")

    raw=c.out()
    assert raw.startswith(old)
    assert c.labels["p5lc_p2d_scan_128_entry"]==len(old)
    assert len(raw)%2==0 and len(raw)<32766
    return raw,c.labels,dict(
        source_p5lb_sha=sha256(old).hexdigest(),
        source_p5e_pin=P5E_BLOB,
        bytes=len(raw),sha256=sha256(raw).hexdigest(),
        object_slots=COUNT,stamp_slots=COUNT,
        entries={k:c.labels[k] for k in (
            "p5lc_p2d_scan_128_entry","p5lc_p1e_preflight_128_entry",
            "p5lc_p2d_capture_once_128_entry")},
        p1e="READ ONLY; NO BANK COMMIT OR IMAGE MUTATION",
        p2d="SCAN/CAPTURE FIRST NEW BACK ONLY; NO DRAW OR SWAP",
        public="NO TOKENS REBOUND; 64 REMAINS",
        gates="TARGETED MC68020 CPU ONLY; B/C/D NOT RUN")


if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7()
    blob,labels,meta=emit(
        b7["p5i_b7_callback_entry"]-b7["bank_active_state"],
        b7["p5i_b7_callback_entry"]-b7["frame_guard_state"])
    print("G5_P5LC_PRIVATE_128_CONSUMERS",meta,flush=True)
