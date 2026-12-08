#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2b3a: private AGBO empty-edge P1e transaction, 128 P5d/P0f.

The original P5h full image validator intentionally refuses count=0.
This append-only source adds a STRICT canonical 32-byte empty-bank gate
and handles exactly TWO previously refused transitions:
 (1) Insert a blank image into an old canonical EMPTY AGBO.
 (2) Delete the LAST image(s) from a full validated old AGBO.

Both run the original source-pinned P1e native repacker, AMOS Lst.Cree
on a detached local list, P5lc 128 stamp guard, and P5le for nonempty
publication (case 1). Last-image delete uses a separate fully guarded
canonical-empty publisher with 128 target Bob Off and Bnk.Change/Lst.Del.
No public AP20 token/stub changed. A LIVE B7 Chip registry still REFUSES;
no unverified DMA or memory release is attempted in this stage.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from amos_main_abi import main_index,rjsr
from m19_p0a_amos_bank_transaction_emit import CUR_BANKS_A5
from m19_p1e_bank_repack_emit import ARGUMENTS
from m19_g5_p5le_p1e_prepared_128_emit import (
    BANK_NAME0,BANK_NAME1,COUNT,MAX_FORMAT_BYTES,
)
from m19_g5_p5k_public_compat_128_emit import R as P5K
from m19_g5_p5lf_p1e_alloc_repack_128_emit import emit as emit_p5lf

P5LF_GIT_BLOB="0472b795166a0349c9bc8d0b019f1610d66e6a1c"
FRAME=512
SCRATCH=256
MEMF_PUBLIC_CLEAR=0x10001
DESC={name:4*i for i,name in enumerate(ARGUMENTS)}
R={name:64+4*i for i,name in enumerate((
    "bank","first","last","width","height","depth",
    "old","old_node","old_size","old_gen","head",
    "new_size","new_node","detached","dest",
    "new_gen","new","link","current","loop","selected",
    "registry","result","was_empty"
))}
assert max(R.values())+4<=SCRATCH and SCRATCH+160<=FRAME
GETADR=rjsr(main_index("Bnk.GetAdr"))
CREATE=rjsr(main_index("Lst.Cree"))
CHANGE=rjsr(main_index("Bnk.Change"))
DELETE=rjsr(main_index("Lst.Del"))

def emit(bank_delta:int,guard_delta:int,registry_delta:int):
    predecessor=Path(__file__).with_name("m19_g5_p5lf_p1e_alloc_repack_128_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(predecessor)).encode()+b"\0"+predecessor).hexdigest()
    if blob!=P5LF_GIT_BLOB:
        raise ValueError(f"G5-P5lg exact P5lf source drift {blob}")
    previous,labels,_=emit_p5lf(bank_delta,guard_delta,registry_delta)
    assert 8<=registry_delta<=65534 and registry_delta%2==0
    for name in ("p5k_owner_idle","p5lc_p1e_preflight_128_entry",
                 "p5h_bank_full","p5lf_native_repack",
                 "p5le_p1e_commit_prepared_bank_128_entry",
                 "object_root","identity_stamp_table",
                 "p5k_registration_state"):
        if name not in labels:
            raise ValueError("G5-P5lg missing pinned source label "+name)
    c=Code();c.raw(previous.hex());c.labels.update(labels)
    B,L=c.branch,c.label
    def S(src,key):c.move(src,M(4,R[key]))
    def G(key,dst):c.move(M(4,R[key]),dst)
    def SD(src,key):c.move(src,M(4,DESC[key]))
    def at(reg,offset):
        c.word(0x41ec|(reg<<9));c.word(offset)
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
    def do_repack():
        at(0,0)
        B(1,"p5lf_native_repack")
        c.move(A(7),A(4))
        c.tst(D(3));B(7,"p5lg_abort")
    def source_p1e_guard(fail,*,nested=False):
        G("bank",D(1));G("old",D(4));G("old_gen",D(5))
        G("head",D(6));G("old_size",D(7))
        B(1,"p5lc_p1e_preflight_128_entry")
        # A BSR into our OWN helper already pushed an extra return PC.
        # A7 is frame-4 during the nested call, not the frame base.
        if nested:
            c.raw("49ef0004") # LEA 4(A7),A4
        else:
            c.move(A(7),A(4))
        c.tst(D(3));B(7,fail)
    def validate_empty(fail):
        G("old",D(0));G("old_size",D(1))
        B(1,"p5lg_canonical_empty")
        c.tst(D(0));B(7,fail)

    L("p5lg_p1e_empty_edge_128_entry")
    c.raw("48e7fffe")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(4))
    for src,key in ((D(1),"bank"),(D(2),"first"),(D(3),"last"),
                    (D(4),"width"),(D(5),"height"),(D(6),"depth")):S(src,key)
    S(I(0),"new_node");S(I(0),"detached");S(I(0),"result")
    S(I(0),"was_empty");S(I(0),"link")
    B(1,"p5k_owner_idle")
    c.move(A(7),A(4))
    c.tst(D(0));B(7,"p5lg_abort")
    G("bank",D(0));c.imm("cmp",5,D(0));B(5,"p5lg_abort")
    c.imm("cmp",65535,D(0));B(2,"p5lg_abort")
    G("first",D(0));c.imm("cmp",1,D(0));B(5,"p5lg_abort")
    c.imm("cmp",4096,D(0));B(2,"p5lg_abort")
    G("last",D(1));c.tst(D(1));B(7,"p5lg_id_ok")
    c.alu("cmp",D(1),0);B(2,"p5lg_abort")
    c.imm("cmp",4096,D(1));B(2,"p5lg_abort")
    L("p5lg_id_ok")
    c.move(M(5,CUR_BANKS_A5),D(0));S(D(0),"head")
    mapped("head",3,"p5lg_abort")
    G("bank",D(0));c.raw(GETADR.hex())
    c.move(A(7),A(4))
    c.move(A(0),D(0));S(D(0),"old")
    c.imm("cmp",24,D(0));B(5,"p5lg_abort")
    c.imm("sub",24,D(0));S(D(0),"old_node")
    mapped("old_node",23,"p5lg_abort")
    G("old_node",A(0))
    G("bank",D(0));c.alu("cmp",M(0,8),0);B(6,"p5lg_abort")
    c.imm("cmp",BANK_NAME0,M(0,16));B(6,"p5lg_abort")
    c.imm("cmp",BANK_NAME1,M(0,20));B(6,"p5lg_abort")
    G("old",A(0))
    c.imm("cmp",0x4147424f,M(0,0));B(6,"p5lg_abort")
    c.move(M(0,20),D(0));S(D(0),"old_size")
    c.imm("cmp",32,D(0));B(5,"p5lg_abort")
    c.imm("cmp",MAX_FORMAT_BYTES,D(0));B(2,"p5lg_abort")
    G("old_size",D(0));c.quick(1,D(0),sub=True)
    G("old",D(1));c.alu("add",D(0),1);B(5,"p5lg_abort")
    c.move(D(1),A(1));c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5lg_abort")
    G("old_node",A(0))
    G("old_size",D(0));c.imm("add",16,D(0))
    c.alu("cmp",M(0,4),0);B(6,"p5lg_abort")
    G("old",A(0));S(M(0,24),"old_gen")
    source_p1e_guard("p5lg_abort")

    # Old canonical empty is a VALID AGBO bank, but it MUST have zero
    # active references for its own bank; cannot revive a stale Bob.
    G("old",A(0));c.tst(M(0,8),"w")
    B(6,"p5lg_old_nonempty")
    S(I(1),"was_empty")
    G("last",D(0));c.tst(D(0));B(6,"p5lg_abort")
    validate_empty("p5lg_abort")
    c.lea(0,"object_root");c.move(M(0,4),A(3))
    c.move(I(COUNT),D(7))
    L("p5lg_old_empty_slots")
    c.tst(M(3,16));B(7,"p5lg_old_empty_next")
    G("bank",D(0));c.alu("cmp",M(3,0),0)
    B(7,"p5lg_abort")
    L("p5lg_old_empty_next")
    c.raw("d7fc00000018")
    c.quick(1,D(7),sub=True);B(6,"p5lg_old_empty_slots")
    B(0,"p5lg_old_valid")
    L("p5lg_old_nonempty")
    # For this dedicated branch only a deletion to EXACTLY zero survives.
    G("last",D(0));c.tst(D(0));B(7,"p5lg_abort")
    at(2,SCRATCH)
    G("old",D(0));G("old_size",D(1))
    B(1,"p5h_bank_full")
    c.move(A(7),A(4))
    c.tst(D(0));B(7,"p5lg_abort")
    L("p5lg_old_valid")

    # Sizing, Lst.Cree, full native P1e repack (same original source as P5lf).
    SD(M(4,R["old"]),"source")
    SD(M(4,R["old_size"]),"size")
    SD(I(0),"dest");SD(I(0),"capacity")
    for key in ("first","last","width","height","depth"):
        SD(M(4,R[key]),key)
    do_repack()
    S(D(3),"new_size")
    G("was_empty",D(0));c.tst(D(0));B(7,"p5lg_check_new_empty")
    G("new_size",D(0));c.imm("cmp",32,D(0))
    B(3,"p5lg_abort") # INSERT must contain at least one valid image.
    B(0,"p5lg_size_valid")
    L("p5lg_check_new_empty")
    G("new_size",D(0));c.imm("cmp",32,D(0));B(6,"p5lg_abort")
    L("p5lg_size_valid")
    G("new_size",D(0));c.imm("cmp",MAX_FORMAT_BYTES,D(0));B(2,"p5lg_abort")
    at(0,R["detached"])
    G("new_size",D(0));c.imm("add",16,D(0))
    c.move(I(MEMF_PUBLIC_CLEAR),D(1))
    G("old_node",A(1))
    c.move(M(1,12),D(4),"w")
    c.imm("and",2,D(4),"w")
    B(7,"p5lg_allocate")
    c.quick(2,D(1))
    L("p5lg_allocate")
    c.raw(CREATE.hex())
    c.move(A(7),A(4))
    c.tst(D(0));B(7,"p5lg_abort")
    c.move(A(1),D(0));c.tst(D(0));B(7,"p5lg_abort")
    S(D(0),"new_node")
    G("detached",D(1));c.alu("cmp",D(1),0);B(6,"p5lg_abort")
    G("new_node",A(1))
    G("bank",D(0));c.move(D(0),M(1,8))
    G("old_node",A(0))
    for off in (12,16,20):c.move(M(0,off),M(1,off))
    G("new_node",D(0));c.imm("add",24,D(0));B(5,"p5lg_abort")
    S(D(0),"dest")
    SD(D(0),"dest");SD(M(4,R["new_size"]),"capacity")
    do_repack()
    G("new_size",D(0));c.alu("cmp",D(3),0);B(6,"p5lg_abort")
    G("was_empty",D(0));c.tst(D(0));B(7,"p5lg_publish_empty")
    # Old empty -> newly inserted image: use P5le complete P5h publisher.
    G("bank",D(1));c.move(I(0),D(2));c.move(I(0),D(3))
    G("old",D(4));G("old_gen",D(5))
    G("head",D(6));G("old_size",D(7));G("new_node",A(0))
    B(1,"p5le_p1e_commit_prepared_bank_128_entry")
    c.move(A(7),A(4))
    c.tst(D(3));B(7,"p5lg_abort")
    S(I(1),"result");B(0,"p5lg_return")
    L("p5lg_publish_empty")
    B(1,"p5lg_commit_canonical_empty")
    c.move(A(7),A(4))
    c.tst(D(3));B(7,"p5lg_abort")
    S(I(1),"result");B(0,"p5lg_return")

    L("p5lg_abort")
    G("new_node",D(0));c.tst(D(0));B(7,"p5lg_return")
    at(0,R["detached"]);G("new_node",A(1))
    c.raw(DELETE.hex())
    c.move(A(7),A(4))
    L("p5lg_return")
    G("result",D(0));c.tst(D(0));B(6,"p5lg_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")
    L("p5lg_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")

    # Complete NEW=canonical-empty commit; always on the current stack
    # frame A4, with no external caller-visible mutation until all gates.
    L("p5lg_commit_canonical_empty")
    source_p1e_guard("p5lg_commit_refuse",nested=True)
    G("was_empty",D(0));c.tst(D(0));B(6,"p5lg_commit_refuse")
    G("new_size",D(0));c.imm("cmp",32,D(0));B(6,"p5lg_commit_refuse")
    G("new_node",D(0));S(D(0),"current")
    mapped("current",55,"p5lg_commit_refuse")
    G("new_node",A(0));c.tst(M(0,0));B(6,"p5lg_commit_refuse")
    G("bank",D(0));c.alu("cmp",M(0,8),0);B(6,"p5lg_commit_refuse")
    c.imm("cmp",BANK_NAME0,M(0,16));B(6,"p5lg_commit_refuse")
    c.imm("cmp",BANK_NAME1,M(0,20));B(6,"p5lg_commit_refuse")
    c.imm("cmp",48,M(0,4));B(6,"p5lg_commit_refuse")
    G("new_node",D(0));c.imm("add",24,D(0));B(5,"p5lg_commit_refuse")
    S(D(0),"new")
    G("new",D(0));c.move(I(32),D(1))
    B(1,"p5lg_canonical_empty")
    c.tst(D(0));B(7,"p5lg_commit_refuse")
    G("new",A(0));S(M(0,24),"new_gen")
    G("old_gen",D(0));c.quick(1,D(0))
    c.tst(D(0));B(7,"p5lg_commit_refuse")
    G("new_gen",D(1));c.alu("cmp",D(1),0);B(6,"p5lg_commit_refuse")

    # Ensure no live B7 Chip cache; otherwise native Safe/WaitBlit is
    # mandatory and deferred to the dedicated cache-retire stage.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,P5K["callback"]),D(0))
    c.imm("sub",registry_delta,D(0));B(5,"p5lg_commit_refuse")
    S(D(0),"registry")
    mapped("registry",7,"p5lg_commit_refuse")
    G("registry",A(0));c.move(M(0,0),D(0))
    c.tst(D(0));B(7,"p5lg_registry_unbound")
    c.move(A(5),D(1));c.alu("cmp",D(1),0);B(6,"p5lg_commit_refuse")
    L("p5lg_registry_unbound")
    c.tst(M(0,4));B(6,"p5lg_commit_refuse")

    # Walk original AMOS list, reject cloned node and repeated bank.
    G("head",D(0));c.move(M(5,CUR_BANKS_A5),D(1))
    c.alu("cmp",D(1),0);B(6,"p5lg_commit_refuse")
    mapped("head",3,"p5lg_commit_refuse")
    G("bank",D(0));c.raw(GETADR.hex())
    c.raw("49ef0004") # nested BSR: A7=original frame-4
    c.move(A(0),D(0));G("old",D(1))
    c.alu("cmp",D(1),0);B(6,"p5lg_commit_refuse")
    G("old_node",A(0))
    G("old_size",D(0));c.imm("add",16,D(0))
    c.alu("cmp",M(0,4),0);B(6,"p5lg_commit_refuse")
    G("old",A(0));G("old_gen",D(0))
    c.alu("cmp",M(0,24),0);B(6,"p5lg_commit_refuse")
    G("head",A(3));S(I(65535),"loop");S(I(0),"link")
    L("p5lg_commit_walk")
    c.move(M(3),D(0));c.tst(D(0));B(7,"p5lg_commit_walk_end")
    G("loop",D(1));c.tst(D(1));B(7,"p5lg_commit_refuse")
    c.quick(1,D(1),sub=True);S(D(1),"loop")
    S(D(0),"current")
    mapped("current",23,"p5lg_commit_refuse")
    G("current",D(0));G("new_node",D(1))
    c.alu("cmp",D(1),0);B(7,"p5lg_commit_refuse")
    G("current",A(0));G("bank",D(0))
    c.alu("cmp",M(0,8),0);B(6,"p5lg_commit_walk_next")
    G("current",D(0));G("old_node",D(1))
    c.alu("cmp",D(1),0);B(6,"p5lg_commit_refuse")
    G("link",D(0));c.tst(D(0));B(6,"p5lg_commit_refuse")
    S(A(3),"link")
    L("p5lg_commit_walk_next")
    G("current",A(3));B(0,"p5lg_commit_walk")
    L("p5lg_commit_walk_end")
    G("link",D(0));c.tst(D(0));B(7,"p5lg_commit_refuse")

    # Verify original selection if it targets the edited bank.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,P5K["bank_ptr"]),D(0))
    S(D(0),"selected")
    mapped("selected",11,"p5lg_commit_refuse")
    G("selected",A(0));G("bank",D(0))
    c.alu("cmp",M(0,0),0);B(6,"p5lg_commit_objs")
    G("old",D(0));c.alu("cmp",M(0,4),0);B(6,"p5lg_commit_refuse")
    G("head",D(0));c.alu("cmp",M(0,8),0);B(6,"p5lg_commit_refuse")

    # Every active target Bob MUST be deleted by the requested range.
    L("p5lg_commit_objs")
    c.lea(0,"object_root");c.move(M(0,4),A(3))
    c.move(I(COUNT),D(7))
    L("p5lg_commit_scan")
    c.tst(M(3,16));B(7,"p5lg_commit_next")
    G("bank",D(0));c.alu("cmp",M(3,0),0)
    B(6,"p5lg_commit_next")
    c.move(M(3,4),D(0))
    G("first",D(1));c.alu("cmp",D(1),0)
    B(5,"p5lg_commit_refuse")
    G("last",D(1));c.alu("cmp",D(1),0)
    B(2,"p5lg_commit_refuse")
    L("p5lg_commit_next")
    c.raw("d7fc00000018")
    c.quick(1,D(7),sub=True);B(6,"p5lg_commit_scan")

    # Invariant: the only live AMOS mutation starts BELOW.
    G("old_node",A(0));c.move(M(0),D(0))
    G("new_node",A(1));c.move(D(0),M(1))
    G("link",A(1));G("new_node",D(0));c.move(D(0),M(1))
    G("old_node",A(0));c.move(I(0),M(0))
    G("old_node",D(0));S(D(0),"detached")
    G("selected",A(0));G("bank",D(0))
    c.alu("cmp",M(0,0),0);B(6,"p5lg_commit_off")
    G("new",D(0));c.move(D(0),M(0,4))
    # No image survives: deactivate all bank Bobs and zero stamps.
    L("p5lg_commit_off")
    c.lea(0,"object_root");c.move(M(0,4),A(3))
    c.lea(6,"identity_stamp_table")
    c.move(I(COUNT),D(7))
    L("p5lg_commit_off_loop")
    c.tst(M(3,16));B(7,"p5lg_commit_off_next")
    G("bank",D(0));c.alu("cmp",M(3,0),0)
    B(6,"p5lg_commit_off_next")
    c.move(I(0),M(3,16))
    for off in (0,4,8,12):c.move(I(0),M(6,off))
    L("p5lg_commit_off_next")
    c.raw("d7fc00000018");c.raw("ddfc00000010")
    c.quick(1,D(7),sub=True);B(6,"p5lg_commit_off_loop")
    c.raw(CHANGE.hex())
    at(0,R["detached"]);G("old_node",A(1));c.raw(DELETE.hex())
    c.raw("49ef0004") # nested BSR frame restoration
    c.move(I(1),D(3));c.raw("4e75")

    L("p5lg_commit_refuse")
    c.move(I(0),D(3));c.raw("4e75")

    # True canonical 32-byte AGBO v1 EMPTY validator.
    # D0=payload, D1=length, result D0=1/0; no A4/A2/owner mutation.
    L("p5lg_canonical_empty")
    c.imm("cmp",32,D(1));B(6,"p5lg_empty_bad")
    c.move(D(0),A(0))
    c.imm("cmp",0x4147424f,M(0,0));B(6,"p5lg_empty_bad")
    c.imm("cmp",1,M(0,4),"w");B(6,"p5lg_empty_bad")
    c.tst(M(0,6),"w");B(6,"p5lg_empty_bad")
    c.tst(M(0,8),"w");B(6,"p5lg_empty_bad")
    c.imm("cmp",40,M(0,10),"w");B(6,"p5lg_empty_bad")
    for off in (12,16,20):
        c.imm("cmp",32,M(0,off));B(6,"p5lg_empty_bad")
    c.tst(M(0,24));B(7,"p5lg_empty_bad")
    c.tst(M(0,28));B(6,"p5lg_empty_bad")
    c.move(I(1),D(0));c.raw("4e75")
    L("p5lg_empty_bad")
    c.move(I(0),D(0));c.raw("4e75")

    native=c.out()
    assert native.startswith(previous)
    assert c.labels["p5lg_p1e_empty_edge_128_entry"]==len(previous)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        p5lf_git_blob=P5LF_GIT_BLOB,slots=COUNT,sha256=sha256(native).hexdigest(),
        native_bytes=len(native),added_bytes=len(native)-len(previous),
        transitions="OLD_CANONICAL_EMPTY_INSERT + DELETE_LAST_IMAGE_TO_CANONICAL_EMPTY",
        repacker="EXACT SOURCE P5lf P1e native",
        publish="P5le for INSERT / strict private empty publisher for DELETE",
        cache="B7 CHIP CACHE ACTIVE REFUSED, not retired",
        public="NO PUBLIC TOKENS, NO LIB WRITES",
        gate="MODELED MC68020/AP20 REQUIRED; B/C/D NOT RUN")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7()
    cb=b7["p5i_b7_callback_entry"]
    print("G5_P5LG_P1E_CANONICAL_EMPTY_128_SOURCE",
          emit(cb-b7["bank_active_state"],cb-b7["frame_guard_state"],
               cb-b7["registry_state"])[2],flush=True)
