#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2b2: private native P1e alloc/repack + P5le 128-stamp commit.

The OLD AGBO must contain at least one valid image; a future bounded
empty-bank variant and last-image delete require a separately qualified
transaction. The new detached AMOS node is allocated through the verified
Lst.Cree ABI, repacked by the EXACT P1e native repacker, then committed by
the already-tested private P5le P1e transaction on ONE P5d/P0f 128 table.
On any refusal before publication, Lst.Del frees precisely the detached
allocation. No Chip cache may be live. No public AP20 token or Lib changed.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from amos_main_abi import main_index,rjsr
from m19_p0a_amos_bank_transaction_emit import CUR_BANKS_A5
from m19_p1e_bank_repack_emit import emit_bank_repack,ARGUMENTS
from m19_g5_p5le_p1e_prepared_128_emit import (
    emit as emit_p5le,BANK_NAME0,BANK_NAME1,MAX_FORMAT_BYTES,
)

P5LE_GIT_BLOB="d368509b6c76bc4b9b36464ebbe67bc3a77dc9b8"
P1E_REPACK_GIT_BLOB="5b63555536c66a978b48da6164b79a69cd93178b"
FRAME=384
SCRATCH=160
MEMF_PUBLIC_CLEAR=0x10001
DESC={key:i*4 for i,key in enumerate(ARGUMENTS)}
R={key:64+4*i for i,key in enumerate((
    "bank","first","last","width","height","depth",
    "old","old_size","old_gen","old_node","head",
    "new_size","new_node","detached","dest","result"
))}
assert max(R.values())+4<=SCRATCH and SCRATCH+160<=FRAME
GETADR=rjsr(main_index("Bnk.GetAdr"))
CREATE=rjsr(main_index("Lst.Cree"))
DELETE=rjsr(main_index("Lst.Del"))

def emit(bank_delta:int,guard_delta:int,registry_delta:int):
    original=Path(__file__).with_name("m19_g5_p5le_p1e_prepared_128_emit.py").read_bytes()
    blob=sha1(b"blob "+str(len(original)).encode()+b"\0"+original).hexdigest()
    if blob!=P5LE_GIT_BLOB:
        raise ValueError(f"G5-P5lf P5le source drift {blob}")
    repack_source=Path(__file__).with_name("m19_p1e_bank_repack_emit.py").read_bytes()
    repack_blob=sha1(b"blob "+str(len(repack_source)).encode()+b"\0"+repack_source).hexdigest()
    if repack_blob!=P1E_REPACK_GIT_BLOB:
        raise ValueError(f"G5-P5lf P1e native repack source drift {repack_blob}")
    prefix,labels,_=emit_p5le(bank_delta,guard_delta,registry_delta)
    repack,repack_labels=emit_bank_repack()
    c=Code();c.raw(prefix.hex());c.labels.update(labels)
    B,L=c.branch,c.label
    def S(src,key):c.move(src,M(4,R[key]))
    def G(key,dst):c.move(M(4,R[key]),dst)
    def SD(src,key):c.move(src,M(4,DESC[key]))
    def relative(reg,offset):
        c.word(0x41ec|(reg<<9));c.word(offset)
    def mapped(key,last):
        G(key,D(0))
        c.tst(D(0));B(7,"p5lf_abort")
        c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5lf_abort")
        c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"p5lf_abort")
        if last:
            G(key,D(0));c.imm("add",last,D(0));B(5,"p5lf_abort")
            c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
            c.tst(D(0));B(7,"p5lf_abort")
    def repack_call():
        relative(0,0) # LEA 0(A4),A0: descriptor of nine LONGs
        B(1,"p5lf_native_repack")
        c.move(A(7),A(4)) # defensive: helper may use A4
        c.tst(D(3));B(7,"p5lf_abort")

    L("p5lf_p1e_alloc_repack_commit_128_entry")
    c.raw("48e7fffe")
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(4))
    for src,key in ((D(1),"bank"),(D(2),"first"),(D(3),"last"),
                    (D(4),"width"),(D(5),"height"),(D(6),"depth")):S(src,key)
    S(I(0),"new_node");S(I(0),"detached");S(I(0),"result")
    # Never dereference A5 or AMOS bank chain until CPU and owner verified.
    B(1,"p5k_owner_idle")
    c.move(A(7),A(4))
    c.tst(D(0));B(7,"p5lf_abort")
    G("bank",D(0));c.imm("cmp",5,D(0));B(5,"p5lf_abort")
    c.imm("cmp",65535,D(0));B(2,"p5lf_abort")
    G("first",D(0));c.imm("cmp",1,D(0));B(5,"p5lf_abort")
    c.imm("cmp",4096,D(0));B(2,"p5lf_abort")
    G("last",D(1));c.tst(D(1));B(7,"p5lf_id_ok")
    c.alu("cmp",D(1),0);B(2,"p5lf_abort")
    c.imm("cmp",4096,D(1));B(2,"p5lf_abort")
    L("p5lf_id_ok")
    c.move(M(5,CUR_BANKS_A5),D(0));S(D(0),"head")
    mapped("head",3)
    G("bank",D(0));c.raw(GETADR.hex())
    c.move(A(7),A(4))
    c.move(A(0),D(0));S(D(0),"old")
    c.imm("cmp",24,D(0));B(5,"p5lf_abort")
    c.imm("sub",24,D(0));S(D(0),"old_node")
    mapped("old_node",23)
    mapped("old",31)
    G("old_node",A(0))
    G("bank",D(0));c.alu("cmp",M(0,8),0);B(6,"p5lf_abort")
    c.imm("cmp",BANK_NAME0,M(0,16));B(6,"p5lf_abort")
    c.imm("cmp",BANK_NAME1,M(0,20));B(6,"p5lf_abort")
    G("old",A(0))
    c.imm("cmp",0x4147424f,M(0,0));B(6,"p5lf_abort")
    c.move(M(0,20),D(0));S(D(0),"old_size")
    c.imm("cmp",32,D(0));B(5,"p5lf_abort")
    c.imm("cmp",MAX_FORMAT_BYTES,D(0));B(2,"p5lf_abort")
    mapped("old",0)  # two end checks below use actual stored size
    G("old_size",D(0));c.quick(1,D(0),sub=True)
    G("old",D(1));c.alu("add",D(0),1);B(5,"p5lf_abort")
    c.move(D(1),A(1));c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5lf_abort")
    G("old_node",A(0))
    G("old_size",D(0));c.imm("add",16,D(0))
    c.alu("cmp",M(0,4),0);B(6,"p5lf_abort")
    G("old",A(0));c.move(M(0,24),D(0));S(D(0),"old_gen")

    # Verify both shared owner/stamps and entire ORIGINAL payload before
    # native repack. The old bank may be empty: for this stage P5h refuses.
    G("bank",D(1));G("old",D(4));G("old_gen",D(5))
    G("head",D(6));G("old_size",D(7))
    B(1,"p5lc_p1e_preflight_128_entry")
    c.move(A(7),A(4))
    c.tst(D(3));B(7,"p5lf_abort")
    relative(2,SCRATCH)
    G("old",D(0));G("old_size",D(1))
    B(1,"p5h_bank_full")
    c.move(A(7),A(4))
    c.tst(D(0));B(7,"p5lf_abort")

    # Descriptor used by the exact historical P1e AGBO repacker.
    SD(M(4,R["old"]),"source")
    SD(M(4,R["old_size"]),"size")
    SD(I(0),"dest");SD(I(0),"capacity")
    for key in ("first","last","width","height","depth"):
        SD(M(4,R[key]),key)
    repack_call() # size-only, no allocation
    S(D(3),"new_size")
    c.imm("cmp",32,D(3));B(5,"p5lf_abort")
    c.imm("cmp",MAX_FORMAT_BYTES,D(3));B(2,"p5lf_abort")
    # Native AMOS Lst.Cree attaches to our PRIVATE detached link field,
    # NEVER to the live AMOS chain. Equivalent to historical P1e builder.
    relative(0,R["detached"])
    G("new_size",D(0));c.imm("add",16,D(0))
    c.move(I(MEMF_PUBLIC_CLEAR),D(1))
    G("old_node",A(1))
    c.move(M(1,12),D(4),"w")
    c.imm("and",2,D(4),"w")
    B(7,"p5lf_allocate")
    c.quick(2,D(1))
    L("p5lf_allocate")
    c.raw(CREATE.hex())
    c.move(A(7),A(4))
    c.tst(D(0));B(7,"p5lf_abort")
    c.move(A(1),D(0));c.tst(D(0));B(7,"p5lf_abort")
    S(D(0),"new_node")
    G("detached",D(1));c.alu("cmp",D(1),0)
    B(6,"p5lf_abort")
    # Install bank header in the detached node; do not touch live chain.
    G("new_node",A(1))
    G("bank",D(0));c.move(D(0),M(1,8))
    G("old_node",A(0))
    for offset in (12,16,20):c.move(M(0,offset),M(1,offset))
    G("new_node",D(0));c.imm("add",24,D(0));B(5,"p5lf_abort")
    S(D(0),"dest")
    SD(D(0),"dest")
    SD(M(4,R["new_size"]),"capacity")
    repack_call() # actual source-driven AGBO copy into detached node
    G("new_size",D(0));c.alu("cmp",D(3),0);B(6,"p5lf_abort")

    # P5le performs an independent full NEW P5h + shared 128-Bob
    # preflight, checks no registered Chip buffer, then publishes atomically.
    G("bank",D(1))
    G("last",D(3))
    c.tst(D(3));B(7,"p5lf_insert_op")
    G("first",D(2))
    B(0,"p5lf_call_publish")
    L("p5lf_insert_op")
    c.move(I(0),D(2))
    L("p5lf_call_publish")
    G("old",D(4));G("old_gen",D(5))
    G("head",D(6));G("old_size",D(7))
    G("new_node",A(0))
    B(1,"p5le_p1e_commit_prepared_bank_128_entry")
    c.move(A(7),A(4))
    c.tst(D(3));B(7,"p5lf_abort")
    S(I(1),"result")
    B(0,"p5lf_return")

    L("p5lf_abort")
    G("new_node",D(0));c.tst(D(0));B(7,"p5lf_return")
    relative(0,R["detached"])
    G("new_node",A(1))
    c.raw(DELETE.hex()) # original AMOS Lst.Del with correct local link
    c.move(A(7),A(4))
    L("p5lf_return")
    G("result",D(0));c.tst(D(0));B(6,"p5lf_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")
    L("p5lf_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")

    # Preserve the exact historical P1e repack MC68020 bytes intact.
    L("p5lf_native_repack")
    c.b.extend(repack)
    native=c.out()
    assert native.startswith(prefix)
    assert native[c.labels["p5lf_native_repack"]:] == repack
    assert c.labels["p5lf_p1e_alloc_repack_commit_128_entry"]==len(prefix)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        source_p5le_git_blob=P5LE_GIT_BLOB,slots=128,
        native_bytes=len(native),sha256=sha256(native).hexdigest(),
        repack_bytes=len(repack),
        repack_sha256=sha256(repack).hexdigest(),
        p1e_preflight="P5lc 128 + P5h full OLD and NEW",
        allocation="AMOS Lst.Cree local PRIVATE detached node",
        rollback="AMOS Lst.Del on prepublish failure",
        publication="P5le real AMOS list + 128 stamps",
        caveat="OLD/NEW empty bank not supported, active B7 Chip cache refused",
        public="NOT BOUND; no installed Lib; B/C/D NOT RUN")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7()
    cb=b7["p5i_b7_callback_entry"]
    print("G5_P5LF_P1E_ALLOC_REPACK_128_NATIVE",
          emit(cb-b7["bank_active_state"],cb-b7["frame_guard_state"],
               cb-b7["registry_state"])[2],flush=True)
