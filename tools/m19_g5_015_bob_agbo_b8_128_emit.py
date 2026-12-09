#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""0.15: guard B7 Get/Make/No Mask against ONE P5d/B8 128 Bob owner.

Append-only to the SINGLE 0.15 RAM native group. It has NO second Bob
table, registry or painting engine. Strictly verify source P5lc guard
(P5d live, B5 IDLE, B8 coherent), AMOS bank selection, ORIGINAL B7 source
entry and B7 registry_free. Retire only that bank's checked Chip cache
using ORIGINAL WaitBlit / FreeVec before source B7 bank replacement.

Original B7 operations retain their exact 5/2/1 numeric arguments and
AMOS DATA transaction. Their generation change invalidates prior P0f
stamps: Bob users must rebind via Aga Bob after a successful operation.
Refusals before dispatch consume exactly the historical A3 parameters.

This is SOURCE/CPU/AP20 staging ONLY. Make/No Mask may use the exact B7
AGBO transaction before Open ONLY with zero screen/P5d/P5k/B5/B7 cache
state and an authenticated, non-executed P5ah AP20 relocation witness.
Get still refuses without a screen. Unpatched/foreign witness refuses.
A post-cache-release B7 refusal cannot restore the reconstructible
cache. Never claim real Runtime/Compiler/DMA or installable Lib.
"""
from __future__ import annotations

from hashlib import sha256
from struct import pack

from amos_main_abi import main_index,rjsr
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_p5k_public_compat_128_emit import R as P5K
from m19_g5_p5ah_rjsr_witness_b7_getter_emit import RJSR
from m19_p0a_amos_bank_transaction_emit import CUR_BANKS_A5
from m19_p0j_swap_barrier_emit import STATE_A5
from m68k_emit import A,Code,D,I,M

FRAME=128
F=dict(arg=0,args=4,bank=8,selected=12,selected_ptr=16,head=20,
       callback=24,registry=28,free=32,operation=36,state=40,gfx=44,
       result=48,group=52,guard=56)
API=(
    ("get aga bob","g5_015_get_bob_b8_128_entry","I0,0,0,0,0","get_entry",16),
    ("make aga bob mask","g5_015_make_mask_b8_128_entry","I0,0","mask_make_entry",4),
    ("no aga bob mask","g5_015_no_mask_b8_128_entry","I0","mask_no_entry",0),
)
P5LC="p5lc_consumer_guard"
P5ROOT="p5k_registration_state"
GETADR=rjsr(main_index("Bnk.GetAdr"))
assert (FRAME,STATE_A5,P5K["callback"],P5K["bank_ptr"])==(128,0x1c8,4,8)
assert max(F.values())+4<=FRAME and len(GETADR)==6


def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         b7_labels:dict[str,int],rjsr_at:int,with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    required=(P5LC,P5ROOT,"object_root","object_lifecycle_state")
    # The marker is source data behind P5ah's RTS, never an executable JSR.
    # AMOS Loader/Compiler must rewrite FE11F70D00F9 to JSR.L(group249).
    if (rjsr_at&1 or rjsr_at<0 or rjsr_at+6>len(base) or
            base[rjsr_at:rjsr_at+6]!=RJSR):
        raise ValueError("G5-015 pinned P5ah Rjsr marker unavailable")
    names=("p5i_b7_callback_entry","bank_active_state",
           "registry_state","registry_free_entry",*(route[3] for route in API))
    if (not base.startswith(dispatch+source_prefix) or len(base)>65000
        or len(base)&1 or any(n not in source_labels for n in required)
        or any(n not in b7_labels for n in names)
        or any(not 0<=source_labels[n]<len(source_prefix) for n in required)):
        raise ValueError("G5-015 Get/Mask source P5s or B7 provenance missing")
    cb=b7_labels["p5i_b7_callback_entry"]
    delta={name:cb-b7_labels[name] for name in names if name!="p5i_b7_callback_entry"}
    if (not 0<cb<65534 or any(d<=8 or d>=65534 or d&1 for d in delta.values())):
        raise ValueError("G5-015 B7 target is not before the registered callback")
    c=Code();c.raw(base.hex())
    c.labels["g5_015_preopen_p5ah_rjsr_marker"]=rjsr_at
    B,L=c.branch,c.label
    def S(src,key):c.move(src,M(2,F[key]))
    def G(key,dst):c.move(M(2,F[key]),dst)
    def same_source(name,*,reg=0,jsr=False):
        at=len(c.b)
        distance=len(dispatch)+source_labels[name]-(at+2)
        assert -(1<<31)<=distance<(1<<31)
        if jsr:c.raw("4ebb0170"+pack(">i",distance).hex())
        else:c.raw(pack(">HHl",0x41fb+(reg<<9),0x0170,distance).hex())
    def mapped(key,last,fail):
        G(key,D(0))
        c.tst(D(0));B(7,fail)
        c.move(D(0),D(1));c.imm("and",1,D(1));B(6,fail)
        c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,fail)
        if last:
            G(key,D(0));c.imm("add",last,D(0));B(5,fail)
            c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
            c.tst(D(0));B(7,fail)

    for name,label,signature,b7entry,consumed in API:
        reject=label+"_refuse"
        success=label+"_complete"
        L(label)
        c.raw("48e7efee")
        c.word(0x4fef);c.word(-FRAME)
        c.move(A(7),A(2))
        S(D(3),"arg");S(A(3),"args");S(I(0),"result")
        # No bank or source side effect until P5d/B5/B8 ALL agree.
        same_source(P5LC,jsr=True)
        c.move(A(7),A(2))
        c.tst(D(0))
        if b7entry=="get_entry":
            B(7,reject)
        else:
            B(7,label+"_preopen")

        # Authenticate the original registered B7 callback and all
        # source-relative target entries, not a Runtime absolute offset.
        same_source(P5ROOT)
        c.move(M(0,P5K["callback"]),D(0));S(D(0),"callback")
        mapped("callback",7,reject)
        for key,b7name,span in (
             ("selected","bank_active_state",11),
             ("registry","registry_state",7),
             ("free","registry_free_entry",7),
             ("operation",b7entry,7)):
            G("callback",D(0))
            c.imm("sub",delta[b7name],D(0));B(5,reject)
            S(D(0),key)
            mapped(key,span,reject)
        same_source(P5ROOT)
        c.move(M(0,P5K["bank_ptr"]),D(0))
        G("selected",D(1));c.alu("cmp",D(1),0)
        B(6,reject)
        for key,second in (("free",0x4fefffa0),("operation",None)):
            G(key,A(0))
            c.imm("cmp",0x48e7efee,M(0,0));B(6,reject)
            if second is not None:
                c.imm("cmp",second,M(0,4));B(6,reject)
        # Bank selector is authentic and still matches current AMOS bank
        # chain. Never retire stale memory or a bank owned by another A5.
        G("selected",A(0));c.move(M(0,0),D(0));S(D(0),"bank")
        c.imm("cmp",5,D(0));B(5,reject)
        c.imm("cmp",65535,D(0));B(2,reject)
        c.move(M(0,4),D(0));S(D(0),"selected_ptr")
        c.move(M(0,8),D(0));S(D(0),"head")
        c.move(M(5,CUR_BANKS_A5),D(0))
        G("head",D(1));c.alu("cmp",D(1),0);B(6,reject)
        G("bank",D(0));c.raw(GETADR.hex())
        c.move(A(7),A(2))
        c.move(A(0),D(0))
        G("selected_ptr",D(1));c.alu("cmp",D(1),0);B(6,reject)
        # B7 registry ownership check is prior to freeing live Chip data.
        G("registry",A(0));c.move(M(0,0),D(0));c.tst(D(0))
        B(7,label+"_reg_unowned")
        c.move(A(5),D(1));c.alu("cmp",D(1),0);B(6,reject)
        B(0,label+"_reg_ok")
        L(label+"_reg_unowned")
        c.tst(M(0,4));B(6,reject)
        L(label+"_reg_ok")
        c.move(M(5,STATE_A5),D(0));S(D(0),"state")
        mapped("state",11,reject)
        G("state",A(0));c.move(M(0,8),D(0));S(D(0),"gfx")
        mapped("gfx",3,reject)

        # ORIGINAL B7 checked_release/WaitBlit, exact one bank only.
        G("bank",D(3));G("gfx",A(4));G("free",A(0))
        c.raw("4e90")
        c.move(A(7),A(2))
        c.tst(D(3));B(7,reject)
        # Exact source original: it independently validates and performs
        # the AGBO DATA bank replacement, and consumes the arguments.
        G("arg",D(3));G("args",A(3));G("operation",A(0))
        c.raw("4e90")
        c.move(A(7),A(2))
        S(D(3),"result")
        B(0,success)


        if b7entry!="get_entry":
            L(label+"_preopen")
            # No screen and no object engine: never treat B5 READY, failed
            # Close or a foreign A5 owner as permission for bank mutation.
            c.move(A(5),D(0));c.tst(D(0));B(7,reject)
            c.move(D(0),D(1));c.imm("and",1,D(1));B(6,reject)
            S(D(0),"state")
            mapped("state",STATE_A5+3,reject)
            G("state",A(0))
            c.move(M(0,STATE_A5),D(0));c.tst(D(0));B(7,reject)
            c.move(D(0),D(1));c.imm("and",1,D(1));B(6,reject)
            S(D(0),"state")
            mapped("state",35,reject)
            G("state",A(0))
            c.tst(M(0,0));B(6,reject)   # Screen* must be NULL
            c.tst(M(0,32));B(6,reject)  # DBState* must be NULL
            same_source("object_root")
            c.tst(M(0,0));B(6,reject)
            c.tst(M(0,4));B(6,reject)
            same_source("object_lifecycle_state")
            c.tst(M(0,0));B(6,reject)
            c.tst(M(0,4));B(6,reject)
            same_source(P5ROOT)
            for off in P5K.values():
                c.tst(M(0,off));B(6,reject)

            # The real AP20 group B7 is identified by the relocator's
            # already-patched private Rjsr DATA marker; it is NEVER JSR'ed.
            c.lea(4,"g5_015_preopen_p5ah_rjsr_marker")
            c.imm("cmp",0x4eb9,M(4,0),size="w");B(6,reject)
            c.move(M(4,2),D(0));c.tst(D(0));B(7,reject)
            c.move(D(0),D(1));c.imm("and",1,D(1));B(6,reject)
            S(D(0),"group")
            mapped("group",7,reject)
            # P5I! signature pins the exact B7 native source, independent
            # of Runtime-contiguous versus Compiler-separated sections.
            G("group",D(0))
            c.imm("add",b7_labels["p5i_b7_callback_entry"]-4,D(0))
            B(5,reject);S(D(0),"callback")
            mapped("callback",11,reject)
            G("callback",A(0))
            c.imm("cmp",0x50354921,M(0,0));B(6,reject)
            c.imm("cmp",0x48e7efee,M(0,4));B(6,reject)
            for key,source_name,span in (
                    ("selected","bank_active_state",11),
                    ("registry","registry_state",7),
                    ("guard","frame_guard_state",7),
                    ("operation",b7entry,7)):
                G("group",D(0))
                c.imm("add",b7_labels[source_name],D(0))
                B(5,reject);S(D(0),key)
                mapped(key,span,reject)
            G("registry",A(0))
            c.tst(M(0,0));B(6,reject)
            c.tst(M(0,4));B(6,reject)  # no B7 Chip-owned cache
            G("guard",A(0))
            c.tst(M(0,0));B(6,reject)
            c.tst(M(0,4));B(6,reject)
            G("operation",A(0))
            c.imm("cmp",0x48e7efee,M(0,0));B(6,reject)
            G("selected",A(0))
            c.move(M(0,0),D(0));S(D(0),"bank")
            c.imm("cmp",5,D(0));B(5,reject)
            c.imm("cmp",65535,D(0));B(2,reject)
            c.move(M(0,4),D(0));S(D(0),"selected_ptr")
            c.move(M(0,8),D(0));S(D(0),"head")
            c.move(M(5,CUR_BANKS_A5),D(0))
            G("head",D(1));c.alu("cmp",D(1),0);B(6,reject)
            G("bank",D(0));c.raw(GETADR.hex())
            c.move(A(7),A(2))
            c.move(A(0),D(0))
            G("selected_ptr",D(1));c.alu("cmp",D(1),0);B(6,reject)
            # Empty B7 registry: no WaitBlit/FreeVec is needed. The
            # authentic P0b command performs the entire AGBO transaction.
            G("arg",D(3));G("args",A(3));G("operation",A(0))
            c.raw("4e90")
            c.move(A(7),A(2))
            S(D(3),"result")
            B(0,success)

        L(reject)
        # Recover exact original A3 even if a nested native service clobbered it.
        G("args",A(3))
        # A3 consumption is mandatory even on a guard refusal: the
        # original B7 op would have popped exactly these parameters.
        if consumed:
            c.raw("d7fc"+pack(">I",consumed).hex())
        L(success)
        G("result",D(3))
        c.word(0x4fef);c.word(FRAME)
        c.raw("4cdf77f7")
        c.raw("74004e75")
    raw=c.out()
    if (not raw.startswith(base) or len(raw)>65534 or len(raw)&1
        or any(c.labels[label]!=len(base) and c.labels[label]<len(base)
               for _,label,_,_,_ in API)):
        raise ValueError("G5-015 Get/Mask append-only or AP20 range overflow")
    entries={name:c.labels[label]-len(dispatch)
             for name,label,_,_,_ in API}
    return raw,c.labels,dict(
        source_sha256=sha256(source_prefix).hexdigest(),
        source_b7_deltas=delta,
        sha256=sha256(raw).hexdigest(),
        bytes=len(raw),added_bytes=len(raw)-len(base),
        entries=entries,
        signatures={name:signature for name,_label,signature,_,_ in API},
        A3_consumption={name:num for name,_label,_,_,num in API},
        capacity=128,source_B7_unmodified=True,
        owner="ONE P5d/P0f/P5k/B8, original B7 AGBO and Chip cache",
        cache="Retire B7 cache by WaitBlit before source bank mutation",
        preopen_mask_only="Requires null screen/DB, zero P5d/P5k/B7 cache/guard and authentic P5ah relocation",
        relocation_witness_at=rjsr_at,
        limitation="Pre-Open mask source-only CPU model; real AMOS patching still untested; P0f stamps stale until Bob rebind",
        gates="RAM/MC68020 modeled only; true AMOS Runtime B/Compiler C/DMA untested",
    )
