#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5i-a: source-pinned ORIGINAL B7 Safe painter behind a 128-Bob callback.

Append-only to original B7-m2 P0j/P0c Native; never rewrite/clone Blitter,
staging or original public 64 slot paths. The new private B7 entry receives:
 D5=0: begin a guarded 128-Bob frame, set DIRTY before any DMA;
 D5=1: paint ONE prevalidated (D3=bank,D0=image,D1=x,D4=y) using actual
       explicit_registry_prepare -> program_end_arm -> explicit_safe_blit;
 D5=2: finish a fully successful frame, set guard READY for native Swap.
 A5=AMOS owner, D2=0,D3=1/0 numeric status, other AMOS regs preserved.

Caller must first pass P5h 128-Bob full AGBO preflight and must use the
source-pinned P5i dispatcher. The callback is not a public AMOS command.
It never uses selected-bank shadow, never does implicit Swap, and leaves
DIRTY on any paint/commit failure (guarded Swap refuses presentation).
End/Close 128-object ownership is NOT yet connected, and Compiler cross-
unit relocation has NOT been qualified. DO NOT install or expose publicly.
"""
from __future__ import annotations

from hashlib import sha256
from m68k_emit import A, Code, D, I, M
from m19_b7m2_close_reset_emit import emit_close_reset
from m19_p0j_swap_barrier_emit import F as GF, G as GG, DIRTY, READY

FRAME=80
F=dict(mode=32,bank=36,image=40,x=44,y=48,result=52,gfx=56)
assert max(F.values())+4<=FRAME and all(k in GF for k in ("state","db","front","screen"))

def emit() -> tuple[bytes,dict[str,int],dict]:
    old, labels=emit_close_reset()
    c=Code()
    c.raw(old.hex())
    c.labels.update(labels)
    B,L=c.branch,c.label

    def S(src,field):c.move(src,M(2,F[field]))
    def G(field,dst):c.move(M(2,F[field]),dst)
    def matched(reject):
        c.lea(0,"frame_guard_state")
        for field,reg in (("owner",A(5)),("state",M(2,GF["state"])),
                          ("db",M(2,GF["db"])),("front",M(2,GF["front"])),
                          ("screen",M(2,GF["screen"]))):
            c.move(M(0,GG[field]),D(0))
            c.move(reg,D(1))
            c.alu("cmp",D(1),0)
            B(6,reject)

    L("p5i_b7_callback_magic")
    c.raw("50354921")                  # 'P5I!' source-specific entry marker
    L("p5i_b7_callback_entry")
    c.raw("48e7efee")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(2))
    S(D(5),"mode")
    S(D(3),"bank");S(D(0),"image")
    S(D(1),"x");S(D(4),"y")
    S(I(0),"result")
    # Same exact source-pinned B7 live state and Safe/Disp check.
    B(1,"frame_guard_context_entry")
    c.tst(D(3));B(7,"p5i_b7_return")
    G("mode",D(0))
    c.imm("cmp",2,D(0));B(2,"p5i_b7_return")
    c.tst(D(0));B(7,"p5i_b7_begin")
    c.imm("cmp",1,D(0));B(7,"p5i_b7_paint")
    B(0,"p5i_b7_finish")

    L("p5i_b7_begin")
    c.lea(0,"frame_guard_state")
    c.move(M(0,GG["status"]),D(0))
    c.imm("cmp",DIRTY,D(0))
    B(7,"p5i_b7_return")  # unresolved prior frame, never unlock
    c.tst(D(0));B(7,"p5i_b7_begin_commit")
    c.imm("cmp",READY,D(0))
    B(6,"p5i_b7_return")
    matched("p5i_b7_return")
    L("p5i_b7_begin_commit")
    c.lea(0,"frame_guard_state")
    c.move(I(DIRTY),M(0,GG["status"]))
    c.move(A(5),M(0,GG["owner"]))
    for field in ("state","db","front","screen"):
        c.move(M(2,GF[field]),D(0))
        c.move(D(0),M(0,GG[field]))
    S(I(1),"result")
    B(0,"p5i_b7_return")

    L("p5i_b7_paint")
    c.lea(0,"frame_guard_state")
    c.imm("cmp",DIRTY,M(0,GG["status"]))
    B(6,"p5i_b7_return")
    matched("p5i_b7_return")
    c.move(M(2,GF["state"]),A(0))
    c.move(M(0,8),D(0))
    c.tst(D(0));B(7,"p5i_b7_return")
    c.move(D(0),D(1));c.imm("and",1,D(1))
    B(6,"p5i_b7_return")
    S(D(0),"gfx")
    G("bank",D(3));G("gfx",A(4))
    B(1,"explicit_registry_prepare_entry") # original P0c Chip cache
    c.tst(D(3));B(7,"p5i_b7_return")
    B(1,"program_end_arm_entry")          # original End owner
    c.tst(D(3));B(7,"p5i_b7_unwind")
    G("bank",D(3));G("image",D(0))
    G("x",D(1));G("y",D(4))
    B(1,"explicit_safe_blit_entry")       # original P0d Safe painter
    c.tst(D(3));B(7,"p5i_b7_return")
    S(I(1),"result")
    B(0,"p5i_b7_return")
    L("p5i_b7_unwind")
    G("bank",D(3));G("gfx",A(4))
    B(1,"registry_free_entry")
    B(0,"p5i_b7_return")

    L("p5i_b7_finish")
    c.lea(0,"frame_guard_state")
    c.imm("cmp",DIRTY,M(0,GG["status"]))
    B(6,"p5i_b7_return")
    matched("p5i_b7_return")
    c.lea(0,"frame_guard_state")
    c.move(I(READY),M(0,GG["status"]))
    S(I(1),"result")
    L("p5i_b7_return")
    G("result",D(3))
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf77f774004e75")

    raw=c.out()
    assert raw.startswith(old)
    assert c.labels["p5i_b7_callback_magic"]==len(old)
    assert c.labels["p5i_b7_callback_entry"]==len(old)+4
    assert 0<len(raw)-len(old)<1800
    assert len(raw)%2==0 and len(raw)<32766
    return raw,c.labels,dict(
        native_bytes=len(raw),native_sha256=sha256(raw).hexdigest(),
        source_b7m2_sha256=sha256(old).hexdigest(),
        added_bytes=len(raw)-len(old),
        painter="REAL P0c explicit_registry_prepare, P0d Safe Blitter",
        guard="B5 DIRTY/READY + original guarded_swap",
        selected_bank="UNCHANGED",public="NOT LINKED; B/C/D NOT RUN",
    )

if __name__=="__main__":
    print("G5_P5I_B7_REAL_SAFE_PAINTER_BRIDGE_SOURCE_ONLY",emit()[2],flush=True)
