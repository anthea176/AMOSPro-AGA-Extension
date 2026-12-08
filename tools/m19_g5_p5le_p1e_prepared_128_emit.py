#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-c2b1: private atomic AMOS bank-node publish with 128 P5d/P0f stamps.

A source-verified DETACHED AMOS AGBO node is supplied already allocated and
repacked. All checks (old bank/owner/generation, new complete P5h bank,
128 active Bob image IDs, cache inactivity, list links, B5/B8) precede ANY
visible write. Then the existing AMOS bank list is relinked, all 128 shared
P0f stamps/active flags are updated, Bnk.Change notified, and old node
deleted through the original AMOS Lst.Del. No allocation or fallible preflight
after first publication. Not a complete public Insert/Delete: the safe
detached-node allocator, native repack, Chip-release, Close/End are separate.

Inputs: D1=bank, D4=OLD payload, D5=old generation, D6=AMOS list head,
D7=old payload length, A0=DETACHED new AMOS list node (payload at +24),
D2=first deletion ID (0 means no deletion), D3=last deletion ID (same rule).
Owner A5. Returns D2=0, D3=1 success / 0 refused. All other regs kept.
No hardcoded graphics geometry, read-only on any refusal.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import A,Code,D,I,M
from amos_main_abi import main_index,rjsr
from m19_p0a_amos_bank_transaction_emit import CUR_BANKS_A5
from m19_g5_p5ld_back_update_128_emit import emit as emit_p5ld
from m19_g5_p5k_public_compat_128_emit import R as P5K
from m19_g5_agbo_full_128_emit import FRAME as P5H_FRAME
from m19_p0e_object_table_emit import SLOT_BYTES

P5LD_GIT_BLOB="da9b814bcdaa43f7864bc591ca0c9208233e7fa3"
COUNT=128
FRAME=352
BANK_NAME0=0x41474142 # AGAB
BANK_NAME1=0x4f425320 # OBS(space)
MAX_FORMAT_BYTES=0x01000000 # existing AGBO v1 format capacity, NOT screen cap.
KEYS=("bank","old","generation","head","old_size","new_node","new",
      "new_size","new_generation","first","last","old_node","link",
      "selected","registry","detached","table","stamps","current",
      "loop","image","directory","dir_count","found")
F={key:4*i for i,key in enumerate(KEYS)}
assert max(F.values())+4<=128 and P5H_FRAME<=FRAME-128
assert SLOT_BYTES==24 and COUNT==128
GETADR=rjsr(main_index("Bnk.GetAdr"))
CHANGE=rjsr(main_index("Bnk.Change"))
DELETE=rjsr(main_index("Lst.Del"))

def emit(bank_delta:int,guard_delta:int,registry_delta:int):
    p=Path(__file__).with_name("m19_g5_p5ld_back_update_128_emit.py")
    raw=p.read_bytes()
    blob=sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if blob!=P5LD_GIT_BLOB:
        raise ValueError(f"G5-P5le P5ld source drift {blob}")
    if not (8<=registry_delta<=65534 and registry_delta%2==0):
        raise ValueError("G5-P5le registry State must be source-proven")
    old,old_labels,old_meta=emit_p5ld(bank_delta,guard_delta)
    for symbol in ("p5lc_p1e_preflight_128_entry","p5k_registration_state",
                   "p5h_bank_full","p5k_owner_idle","object_root",
                   "identity_stamp_table"):
        if symbol not in old_labels:raise ValueError("missing source "+symbol)
    c=Code();c.raw(old.hex());c.labels.update(old_labels)
    B,L=c.branch,c.label
    def S(src,key):c.move(src,M(4,F[key]))
    def G(key,dst):c.move(M(4,F[key]),dst)
    def mapped(key,last):
        G(key,D(0))
        c.tst(D(0));B(7,"p5le_refuse")
        c.move(D(0),D(1));c.imm("and",1,D(1));B(6,"p5le_refuse")
        c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
        c.tst(D(0));B(7,"p5le_refuse")
        if last:
            G(key,D(0));c.imm("add",last,D(0));B(5,"p5le_refuse")
            c.move(D(0),A(1));c.raw("2c780004");c.call_os(-534)
            c.tst(D(0));B(7,"p5le_refuse")

    L("p5le_p1e_commit_prepared_bank_128_entry")
    c.raw("48e7fffe") # preserve all original registers except numeric D2/D3
    c.word(0x4fef);c.word(-FRAME)
    c.move(A(7),A(4))
    for src,key in ((D(1),"bank"),(D(4),"old"),(D(5),"generation"),
                    (D(6),"head"),(D(7),"old_size"),(A(0),"new_node"),
                    (D(2),"first"),(D(3),"last")):S(src,key)
    S(I(0),"selected");S(I(0),"detached");S(I(0),"link")

    # The source-owned 128 P5d/P0f P1e gate fails for any stale stamp,
    # foreign A5 owner, B5 DIRTY/READY, stale B8 epoch or missing island.
    B(1,"p5lc_p1e_preflight_128_entry")
    c.move(A(7),A(4)) # this checked helper uses A4 for registration root.
    c.tst(D(3));B(7,"p5le_refuse")
    G("bank",D(0));c.imm("cmp",5,D(0));B(5,"p5le_refuse")
    c.imm("cmp",65535,D(0));B(2,"p5le_refuse")

    G("first",D(0))
    c.tst(D(0));B(7,"p5le_no_delete")
    c.imm("cmp",4096,D(0));B(2,"p5le_refuse")
    G("last",D(1));c.alu("cmp",D(1),0);B(2,"p5le_refuse")
    c.imm("cmp",4096,D(1));B(2,"p5le_refuse")
    B(0,"p5le_delete_ok")
    L("p5le_no_delete")
    G("last",D(1));c.tst(D(1));B(6,"p5le_refuse")
    L("p5le_delete_ok")
    G("head",D(0));c.move(M(5,CUR_BANKS_A5),D(1))
    c.alu("cmp",D(1),0);B(6,"p5le_refuse")
    mapped("head",3)

    # Old AMOS bank MUST still be live when transaction enters. No
    # replacement/notification is made before all checks have succeeded.
    G("bank",D(0));c.raw(GETADR.hex())
    c.move(A(0),D(0));G("old",D(1));c.alu("cmp",D(1),0)
    B(6,"p5le_refuse")
    G("old",D(0));c.imm("sub",24,D(0));B(5,"p5le_refuse")
    S(D(0),"old_node");mapped("old_node",23)
    G("old_node",A(0));G("bank",D(0))
    c.alu("cmp",M(0,8),0);B(6,"p5le_refuse")
    c.imm("cmp",BANK_NAME0,M(0,16));B(6,"p5le_refuse")
    c.imm("cmp",BANK_NAME1,M(0,20));B(6,"p5le_refuse")
    G("old_size",D(0));c.imm("add",16,D(0));B(5,"p5le_refuse")
    c.alu("cmp",M(0,4),0);B(6,"p5le_refuse")
    G("old",D(0));c.move(D(0),A(0))
    c.imm("cmp",0x4147424f,M(0,0));B(6,"p5le_refuse")
    G("old_size",D(0));c.alu("cmp",M(0,20),0);B(6,"p5le_refuse")
    G("generation",D(0));c.alu("cmp",M(0,24),0);B(6,"p5le_refuse")

    # The new AMOS node is fully detached; its old 'next' pointer is zero.
    mapped("new_node",47)
    G("new_node",A(0));c.tst(M(0,0));B(6,"p5le_refuse")
    G("bank",D(0));c.alu("cmp",M(0,8),0);B(6,"p5le_refuse")
    c.imm("cmp",BANK_NAME0,M(0,16));B(6,"p5le_refuse")
    c.imm("cmp",BANK_NAME1,M(0,20));B(6,"p5le_refuse")
    c.move(M(0,4),D(0));c.imm("cmp",48,D(0));B(5,"p5le_refuse")
    c.imm("sub",16,D(0));S(D(0),"new_size")
    c.imm("cmp",MAX_FORMAT_BYTES,D(0));B(2,"p5le_refuse")
    G("new_node",D(1));c.imm("add",24,D(1));B(5,"p5le_refuse")
    S(D(1),"new")
    # Both ends of the entire allocated payload must remain mapped.
    G("new_size",D(0));c.quick(1,D(0),sub=True)
    G("new",D(1));c.alu("add",D(0),1);B(5,"p5le_refuse")
    c.move(D(1),A(1));c.raw("2c780004");c.call_os(-534)
    c.tst(D(0));B(7,"p5le_refuse")
    G("new",A(0));G("new_size",D(0))
    c.alu("cmp",M(0,20),0);B(6,"p5le_refuse")
    c.move(M(0,24),D(0));S(D(0),"new_generation")
    G("generation",D(1));c.quick(1,D(1))
    c.tst(D(1));B(7,"p5le_refuse")
    c.alu("cmp",D(1),0);B(6,"p5le_refuse")

    # Reuse the exact P5h FULL AGBO validator on the PREPARED payload.
    # This helper expects a 160-byte A2 scratch, not a public AMOS frame.
    c.move(A(4),A(2));c.raw("d5fc00000080") # ADDA.L #128,A2
    G("new",D(0));G("new_size",D(1))
    B(1,"p5h_bank_full")
    c.move(A(7),A(4))
    c.tst(D(0));B(7,"p5le_refuse")

    # Deny any extant B7 Chip-cache node. The staging owner must have
    # explicitly retired that cache before P1e can publish new banks.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,P5K["callback"]),D(0))
    c.imm("sub",registry_delta,D(0));B(5,"p5le_refuse")
    S(D(0),"registry");mapped("registry",7)
    G("registry",A(0));c.move(M(0,0),D(0))
    c.tst(D(0));B(7,"p5le_registry_empty_owner")
    c.move(A(5),D(1));c.alu("cmp",D(1),0);B(6,"p5le_refuse")
    L("p5le_registry_empty_owner")
    c.tst(M(0,4));B(6,"p5le_refuse") # no cache, no DMA, no stale Chip.

    # Check the ENTIRE live AMOS chain BEFORE any mutation and reject
    # duplicate node pointers / repeated bank IDs and broken cycle bounds.
    G("head",A(3));S(I(65535),"loop")
    L("p5le_walk")
    c.move(M(3,0),D(0));c.tst(D(0));B(7,"p5le_walk_done")
    G("loop",D(1));c.tst(D(1));B(7,"p5le_refuse")
    c.quick(1,D(1),sub=True);S(D(1),"loop")
    S(D(0),"current");mapped("current",23)
    G("current",D(0));G("new_node",D(1))
    c.alu("cmp",D(1),0);B(7,"p5le_refuse")
    G("current",A(0))
    G("bank",D(0));c.alu("cmp",M(0,8),0)
    B(6,"p5le_walk_next")
    G("current",D(0));G("old_node",D(1))
    c.alu("cmp",D(1),0);B(6,"p5le_refuse")
    G("link",D(0));c.tst(D(0));B(6,"p5le_refuse")
    S(A(3),"link")
    L("p5le_walk_next")
    G("current",A(3))
    B(0,"p5le_walk")
    L("p5le_walk_done")
    G("link",D(0));c.tst(D(0));B(7,"p5le_refuse")

    # Selected-bank pointer is only updated if current selection is exactly
    # the source-proven bank, old payload and same AMOS list head.
    c.lea(0,"p5k_registration_state")
    c.move(M(0,P5K["bank_ptr"]),D(0))
    S(D(0),"selected")
    c.tst(D(0));B(7,"p5le_refuse")
    G("selected",A(0))
    G("bank",D(0));c.alu("cmp",M(0,0),0)
    B(6,"p5le_image_preflight")
    G("old",D(0));c.alu("cmp",M(0,4),0);B(6,"p5le_refuse")
    G("head",D(0));c.alu("cmp",M(0,8),0);B(6,"p5le_refuse")

    # Validate that all 128 active target Bobs either belong to the deleted
    # range or have the SAME image ID present in the new sorted directory.
    L("p5le_image_preflight")
    c.lea(0,"object_root");c.move(M(0,4),A(3))
    c.move(I(COUNT),D(7))
    L("p5le_pre_slot")
    c.tst(M(3,16));B(7,"p5le_pre_next")
    G("bank",D(0));c.alu("cmp",M(3,0),0)
    B(6,"p5le_pre_next")
    c.move(M(3,4),D(0));S(D(0),"image")
    G("first",D(1));c.tst(D(1));B(7,"p5le_find_image")
    c.alu("cmp",D(1),0);B(5,"p5le_find_image") # below first
    G("last",D(1));c.alu("cmp",D(1),0)
    B(2,"p5le_find_image") # above last
    B(0,"p5le_pre_next")   # deleted image, will Off at publish.
    L("p5le_find_image")
    G("new",A(0))
    c.move(I(0),D(5));c.move(M(0,8),D(5),"w")
    c.raw("d1fc00000020") # ADDA.L #32,A0 directory start
    L("p5le_find_loop")
    c.tst(D(5));B(7,"p5le_refuse")
    c.move(I(0),D(0));c.move(M(0,0),D(0),"w")
    G("image",D(1));c.alu("cmp",D(1),0)
    B(7,"p5le_pre_next")
    B(2,"p5le_refuse") # sorted: new ID passed requested one.
    c.raw("d1fc00000028") # ADDA.L #40,A0
    c.quick(1,D(5),sub=True);B(0,"p5le_find_loop")
    L("p5le_pre_next")
    c.raw("d7fc00000018") # ADDA.L #24,A3
    c.quick(1,D(7),sub=True);B(6,"p5le_pre_slot")

    # NO fallible call remains before publishing the AMOS list and P5d.
    # Lst.Del / Bnk.Change match the original P1e AMOS notification path.
    G("old_node",A(0));c.move(M(0,0),D(0))
    G("new_node",A(1));c.move(D(0),M(1,0))
    G("link",A(1));G("new_node",D(0));c.move(D(0),M(1,0))
    G("old_node",A(0));c.move(I(0),M(0,0))
    G("old_node",D(0));S(D(0),"detached")
    G("selected",A(0));G("bank",D(0))
    c.alu("cmp",M(0,0),0);B(6,"p5le_stamp_commit")
    G("new",D(0));c.move(D(0),M(0,4))

    L("p5le_stamp_commit")
    c.lea(0,"object_root");c.move(M(0,4),A(3))
    c.lea(6,"identity_stamp_table")
    c.move(I(COUNT),D(7))
    L("p5le_commit_slot")
    c.tst(M(3,16));B(7,"p5le_commit_next")
    G("bank",D(0));c.alu("cmp",M(3,0),0);B(6,"p5le_commit_next")
    c.move(M(3,4),D(0))
    G("first",D(1));c.tst(D(1));B(7,"p5le_stamp_refresh")
    c.alu("cmp",D(1),0);B(5,"p5le_stamp_refresh")
    G("last",D(1));c.alu("cmp",D(1),0);B(2,"p5le_stamp_refresh")
    c.move(I(0),M(3,16))
    for i in range(0,16,4):c.move(I(0),M(6,i))
    B(0,"p5le_commit_next")
    L("p5le_stamp_refresh")
    for key,offset in (("new",0),("new_generation",4),
                       ("head",8),("new_size",12)):
        G(key,D(0));c.move(D(0),M(6,offset))
    L("p5le_commit_next")
    c.raw("d7fc00000018") # ADDA.L #24,A3
    c.raw("ddfc00000010") # ADDA.L #16,A6
    c.quick(1,D(7),sub=True);B(6,"p5le_commit_slot")

    c.raw(CHANGE.hex()) # AMOS bank-notification after all stamps publish
    c.move(A(4),A(0))   # A4 is frame; &detached is FRAME+offset
    c.raw("d1fc"+F["detached"].to_bytes(4,"big").hex())
    G("old_node",A(1));c.raw(DELETE.hex())
    B(0,"p5le_success")

    L("p5le_refuse")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760074004e75")
    L("p5le_success")
    c.word(0x4fef);c.word(FRAME)
    c.raw("4cdf7fff760174004e75")

    native=c.out()
    assert native.startswith(old)
    assert c.labels["p5le_p1e_commit_prepared_bank_128_entry"]==len(old)
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        p5ld_git_blob=P5LD_GIT_BLOB,native_bytes=len(native),
        sha256=sha256(native).hexdigest(),slots=COUNT,stamp_bytes=16,
        entry=c.labels["p5le_p1e_commit_prepared_bank_128_entry"],
        stage="EXACT DETACHED NEW AMOS AGBO BANK ALREADY PREPARED",
        transaction="P5h ALL IMAGES + 128 BOBS VALIDATED THEN AMOS LIST LINK, STAMPS, CHANGE, LST.DEL",
        cache="DENY WHEN ANY B7 CHIP REGISTRY EXISTS (until checked release)",
        empty_new_bank="NOT IN THIS STAGE; P5h REQUIRES >=1 IMAGE",
        public="NO PUBLIC TOKENS/BANK EDIT REDIRECTION",
        gates="MC68020 CPU/AP20 ONLY; OS/COMPILER B/C/D NOT RUN")

if __name__=="__main__":
    from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
    _,b7,_=emit_b7()
    cb=b7["p5i_b7_callback_entry"]
    print("G5_P5LE_P1E_PREPARED_128_SOURCE",
          emit(cb-b7["bank_active_state"],cb-b7["frame_guard_state"],
               cb-b7["registry_state"])[2],flush=True)
