#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5y: AMOS-INSTRUCTION-shaped 128 Bob Screen Close adapter, RAM only.

Append to exact source-pinned G5-P5x third AP20 group: no old code edited.
The historic Aga Screen Close is an INSTRUCTION: preserve D0-D7/A0-A6,
including D2/D3, and never pop A3. This adapter invokes the exact
P5t-b authenticated Close (which handles B5 IDLE / valid DIRTY or READY,
source B7 guarded Close, Safe/Disp, B8 two physical pages and P5d/P5k).
Only AFTER that Close returns success, clear the private P5x Auto Update
owner/epoch/mode root to prevent mode persistence on the next Open.

If Close refuses (missing private Open/End ARM, BUSY, foreign End, stale
owner, pending OS Safe/Disp), preserve the entire P5x mode root and all
allocated resources; P5t-b owns any permitted retry. No legacy Close
fallback: RAM-only partial public routing must never be installed.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from m19_g5_p5x_auto_update_swap_128_emit import (
    emit as emit_p5x, ROOT as P5X_ROOT, R as P5X_R,
)
from m19_g5_p5tb_dirty_ready_end_128_emit import CLOSE as SOURCE_CLOSE

P5X_SOURCE_GIT_BLOB="9ed2a615edddbe1c2a2814f80d2f959282863add"
P5X_NATIVE_SHA256="1b02335a9b16dab892047835339bf286a177a9b49e66b71d9c8a7af89f96c36b"
P5X_NATIVE_BYTES=5306
ENTRY="p5y_amos_screen_close_128_instruction_entry"


def emit()->tuple[bytes,dict[str,int],dict]:
    p=Path(__file__).with_name("m19_g5_p5x_auto_update_swap_128_emit.py")
    raw=p.read_bytes()
    blob=sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if blob!=P5X_SOURCE_GIT_BLOB:
        raise ValueError(f"G5-P5y source-pinned P5x changed {blob}")
    old,labels,meta=emit_p5x()
    if (len(old)!=P5X_NATIVE_BYTES or
            sha256(old).hexdigest()!=P5X_NATIVE_SHA256 or
            SOURCE_CLOSE not in labels or P5X_ROOT not in labels):
        raise ValueError("G5-P5y tested native P5x/P5tb source drift")

    c=Code();c.raw(old.hex());c.labels.update(labels)
    B,L=c.branch,c.label
    L(ENTRY)
    c.raw("48e7fffe") # PUBLIC AMOS instruction: preserve ALL data/address regs
    B(1,SOURCE_CLOSE) # exact P5tb, no private pointer or invented OS Close
    c.tst(D(3))
    B(7,"p5y_close_return") # refuse/pending: no changes to P5x Auto mode
    c.lea(0,P5X_ROOT)
    for field in ("owner","epoch","enabled"):
        c.move(I(0),M(0,P5X_R[field]))
    L("p5y_close_return")
    c.raw("4cdf7fff4e75") # instruction ABI: D2/D3 untouched at exit

    native=c.out()
    assert native.startswith(old)
    assert c.labels[ENTRY]==len(old)
    assert c.labels[P5X_ROOT]+12==len(old)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        p5x_source_git_blob=blob,
        p5x_native_sha256=P5X_NATIVE_SHA256,
        sha256=sha256(native).hexdigest(),
        native_bytes=len(native),added_bytes=len(native)-len(old),
        entry_offset=c.labels[ENTRY],objects=128,b8_snapshots=2,
        close="original P5tb End-bridge guarded Close; not direct OS Close",
        auto_reset="P5x root zero ONLY after successful real Close",
        failure="no mode mutation or double free on refused/pending Close",
        abi="AMOS instruction: all D/A regs preserved including D2/D3/A3",
        public="RAM STAGE ONLY; Open NOT yet routed; NOT INSTALLABLE",
        Gates="TARGETED MC68020/AP20 ONLY; B/C/D/DMA NOT EXECUTED")


if __name__=="__main__":
    print("G5_P5Y_128_SCREEN_CLOSE_AMOS_INSTRUCTION_SOURCE",
          emit()[2],flush=True)
