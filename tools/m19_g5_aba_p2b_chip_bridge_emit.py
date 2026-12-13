#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-ABA P2b: private source-linked MC68020 bank/Chip epoch fence.

Append to the source-qualified, G5 257-bank-fixed P0j explicit stage, then
append the byte-identical P2a BankChange epoch callback in the SAME unit.
Never patch a binary dump, alter the historical emitters or write a .Lib.

P0c metadata node is exactly 32 bytes: next+0, number+4, Chip context
+8..+27, RESERVED +28..31. Reuse reserved LONG +28 as stage_epoch;
the P0j descriptor's context pointer is node+8, so seal is ctx+20.
Free and Close already free that metadata. No extra per-bank allocation.

All PRIVATE entrypoints use A5=AMOS current owner and preserve registers
except D2=0, D3=0/1:
  p2b_lookup_entry : D3=bank, A1=trusted 28-byte descriptor.
                      READ ONLY; stale cache never exported.
  p2b_resolve_entry: D3=bank, A1=trusted 28-byte descriptor,
                      A4=valid GfxBase. If stale, use the *full* P0c
                      validator and transactionally restage the actual AGBO,
                      then seal the node with the stable P2a epoch.
  p2b_bob_guard_entry: D0=Bob 1..64, A4=GfxBase. Uses historical
                      identity_check + p2b_resolve of the bound bank.
                      No drawing, does NOT replace image preflight.
  p2b_close_entry : A4=GfxBase. First registry_close/WaitBlit/FreeVec,
                      then disarm BankChange if currently installed.

Integration contract: after initial qualified Chip staging, arm the P2a
callback; all Chip pointer exposure MUST go through p2b_lookup/resolve,
and ALL public Bob rendering must pass p2b_bob_guard PLUS existing
image-frame preflight and Safe/Swap/Blitter guards. Do not expose a bare
P0j lookup or rebind the actual public Draw before those joins are tested.
The epoch tracks only notified changes. Compact/Poke bypass remains
out-of-contract. This source is not an installable library.
"""
from __future__ import annotations

from hashlib import sha256

from m68k_emit import A, Code, D, I, M
from m19_g5_agbo_registry_full_source import extended_p0j_pair
from m19_g5_aba_epoch_emit import emit_aba_epoch, BANK_CALLBACK_A5

FRAME=160
# Caller-saved metadata in private stack frame.
F=dict(bank=0, output=4, gfx=8, epoch=12, ctx=16, bob_id=20, result=24)
EPOCH_REC=64             # 8 bytes
CHIP_DESC=80             # 28 bytes: context pointer is +16
BOB_DESC=120             # 24 bytes, first LONG is persistent bank number
SEAL_CTX=20              # context pointer (node+8) +20 == node+28
CHIP_DESC_SIZE=28
assert BOB_DESC+24<=FRAME and CHIP_DESC+28<=BOB_DESC


def emit_aba_chip_bridge() -> tuple[bytes,dict[str,int]]:
    legacy,corrected,labels=extended_p0j_pair()
    assert len(legacy)==len(corrected) and legacy!=corrected
    required=('explicit_bank_lookup_entry','explicit_checked_stage_entry',
              'explicit_registry_prepare_entry','registry_close_entry',
              'relay_checked_read_entry','registry_free_entry')
    assert all(x in labels for x in required), 'P0j source-label drift'
    assert labels['registry_state']<len(corrected)

    p2a,events=emit_aba_epoch()
    assert len(p2a)==444 and sha256(p2a).hexdigest()==(
        '769803f4a9407f02960fe43dbf49e2760cbfaa75230f9225bc0d9e39bd58b494')
    c=Code()
    c.raw(corrected.hex())
    c.labels.update(labels)
    event_start=len(c.b)
    c.raw(p2a.hex())
    for key,offset in events.items():
        assert key not in c.labels,('duplicate label',key)
        c.labels[key]=event_start+offset
    B,L=c.branch,c.label

    def put(src,key):c.move(src,M(2,F[key]))
    def get(key,dst):c.move(M(2,F[key]),dst)

    def at(offset,reg=1):
        c.move(A(2),D(0))
        c.imm('add',offset,D(0))
        c.move(D(0),A(reg))

    def prologue(*,bob=False):
        c.raw('48e7efee')   # preserve AMOS registers
        c.raw('4fefff60')   # LEA -160(SP),SP
        c.move(A(7),A(2))
        put(D(3),'bank')
        put(A(1),'output')
        put(A(4),'gfx')
        put(I(0),'result')
        if bob:put(D(0),'bob_id')

    def check_output(failure):
        get('output',D(0))
        c.tst(D(0));B(7,failure)
        c.imm('and',1,D(0));B(6,failure)
        get('output',D(0))
        c.imm('add',CHIP_DESC_SIZE-1,D(0));B(5,failure)
        # Trusted private A1: caller owns writable 28-byte mapped region.

    def read_epoch(failure, *, compare=False):
        at(EPOCH_REC)
        B(1,'read_entry')  # P2a refuses unarmed/foreign/other owner
        c.tst(D(3)); B(7,failure)
        c.tst(M(2,EPOCH_REC+4)); B(6,failure)  # sticky poison
        c.move(M(2,EPOCH_REC),D(0))
        c.tst(D(0)); B(7,failure)
        if compare:
            get('epoch',D(1))
            c.alu('cmp',D(1),0)
            B(6,failure)
        else:
            put(D(0),'epoch')

    def lookup_descriptor(failure):
        at(CHIP_DESC)
        get('bank',D(3))
        B(1,'explicit_bank_lookup_entry')  # full live ownership checks
        c.tst(D(3)); B(7,failure)
        c.move(M(2,CHIP_DESC+16),D(0))
        c.tst(D(0)); B(7,failure)
        c.move(D(0),D(1))
        c.imm('and',1,D(1));B(6,failure)
        put(D(0),'ctx')

    def live_size_matches(failure):
        # P0j lookup by itself checks address/generation, not AMOS bank
        # physical size. BANK SHRINK may bypass Bnk.Change. Compare the
        # current real node size with AGBO total length on every cache hit.
        c.move(M(2,CHIP_DESC),D(0))
        c.imm('cmp',24,D(0));B(3,failure)
        c.imm('sub',24,D(0))
        c.move(D(0),A(1))
        c.raw('2c780004');c.call_os(-534)  # Exec TypeOfMem(node)
        c.tst(D(0));B(7,failure)
        c.move(M(2,CHIP_DESC),A(0))
        c.move(M(0,-20),D(1))    # physical AMOS bank size+16
        c.imm('cmp',48,D(1));B(5,failure)
        c.imm('cmp',0x01000010,D(1));B(2,failure)
        c.imm('sub',16,D(1))
        c.move(M(0,20),D(0))    # AGBO payload total length
        c.alu('cmp',D(1),0);B(6,failure)
        # Last byte is still a mapped allocation, even after shrink.
        c.move(M(2,CHIP_DESC),D(0))
        c.alu('add',D(1),0);B(5,failure)
        c.quick(1,D(0),sub=True)
        c.move(D(0),A(1))
        c.raw('2c780004');c.call_os(-534)
        c.tst(D(0));B(7,failure)

    def seal_matches(failure):
        get('ctx',A(0))
        c.move(M(0,SEAL_CTX),D(0))
        get('epoch',D(1))
        c.alu('cmp',D(1),0)
        B(6,failure)

    def copy_output():
        get('output',A(0))
        for off in range(0,CHIP_DESC_SIZE,4):
            c.move(M(2,CHIP_DESC+off),D(0))
            c.move(D(0),M(0,off))
        put(I(1),'result')

    def epilogue():
        get('result',D(3))
        c.raw('4fef00a0')    # frame +160
        c.raw('4cdf77f7')    # preserve all except D2,D3
        c.raw('74004e75')    # D2=0; RTS

    # LOOKUP: O(1) epoch check after existing bounded P0j registry search.
    L('p2b_lookup_entry')
    prologue()
    check_output('p2b_return')
    read_epoch('p2b_return')
    lookup_descriptor('p2b_return')
    live_size_matches('p2b_return')
    seal_matches('p2b_return')
    read_epoch('p2b_return',compare=True)
    copy_output()
    B(0,'p2b_return')

    # RESOLVE: on epoch mismatch do an actual full AGBO->Chip restage.
    L('p2b_resolve_entry')
    prologue()
    check_output('p2b_return')
    read_epoch('p2b_return')
    at(CHIP_DESC)
    get('bank',D(3))
    B(1,'explicit_bank_lookup_entry')
    c.tst(D(3));B(7,'p2b_resolve_initial')
    c.move(M(2,CHIP_DESC+16),D(0))
    c.tst(D(0));B(7,'p2b_return')
    put(D(0),'ctx')
    live_size_matches('p2b_return')
    seal_matches('p2b_resolve_restaging')
    B(0,'p2b_resolve_publish')  # already current: zero new allocations

    L('p2b_resolve_initial')
    # A missing/new/changed cache follows original P0c transaction rules.
    get('bank',D(3));get('gfx',A(4))
    B(1,'explicit_registry_prepare_entry')
    c.tst(D(3));B(7,'p2b_return')
    lookup_descriptor('p2b_return')
    live_size_matches('p2b_return')
    B(0,'p2b_resolve_seal')

    L('p2b_resolve_restaging')
    # Existing node, exact ABA identity but previous Chip pixels stale.
    # This route BYPASSES P0j's identity-based prepare fast path.
    get('ctx',A(1))
    get('bank',D(3));get('gfx',A(4))
    B(1,'explicit_checked_stage_entry')
    c.tst(D(3));B(7,'p2b_return')  # leave old seal; fail-closed
    lookup_descriptor('p2b_return')
    live_size_matches('p2b_return')

    L('p2b_resolve_seal')
    read_epoch('p2b_return',compare=True)
    get('ctx',A(0))
    get('epoch',D(0))
    c.move(D(0),M(0,SEAL_CTX))  # one-LONG publication AFTER restage
    L('p2b_resolve_publish')
    read_epoch('p2b_return',compare=True)
    copy_output()
    B(0,'p2b_return')

    # PERSISTENT BOB: verify original bound-bank identity, then epoch cache.
    # The caller MUST separately run image_frame_preflight and B7 gate
    # before any public Draw. No old pixels are copied by this entry.
    L('p2b_bob_guard_entry')
    prologue(bob=True)
    read_epoch('p2b_return')
    at(BOB_DESC)
    get('bob_id',D(0))
    B(1,'relay_checked_read_entry')
    c.tst(D(3));B(7,'p2b_return')
    c.move(M(2,BOB_DESC),D(0))
    put(D(0),'bank')
    at(CHIP_DESC)
    get('bank',D(3));get('gfx',A(4))
    B(1,'p2b_resolve_entry')
    c.tst(D(3));B(7,'p2b_return')
    read_epoch('p2b_return',compare=True)
    put(I(1),'result')
    B(0,'p2b_return')

    # SAFE private Close: release all Chip and metadata first; then detach
    # notification. A foreign callback cannot be overwritten.
    L('p2b_close_entry')
    prologue()
    get('gfx',A(4))
    B(1,'registry_close_entry')
    c.tst(D(3));B(7,'p2b_return')
    c.move(M(5,BANK_CALLBACK_A5),D(0))
    c.tst(D(0));B(7,'p2b_close_success')  # idempotent second Close
    B(1,'disarm_entry')
    c.tst(D(3));B(7,'p2b_return')
    L('p2b_close_success')
    put(I(1),'result')
    B(0,'p2b_return')

    L('p2b_return')
    epilogue()
    raw=c.out()
    assert raw[:len(corrected)]==corrected
    assert raw[len(corrected):event_start+len(p2a)]==p2a
    assert all(c.labels[k]%2==0 for k in (
        'p2b_lookup_entry','p2b_resolve_entry',
        'p2b_bob_guard_entry','p2b_close_entry'))
    assert len(raw)<32766 and len(raw)%2==0
    return raw,c.labels


if __name__=='__main__':
    data,positions=emit_aba_chip_bridge()
    print('G5_P2B_PRIVATE_CHIP_BRIDGE_SOURCE_ONLY',len(data),
          sha256(data).hexdigest(),{key:positions[key] for key in
          ('p2b_lookup_entry','p2b_resolve_entry',
           'p2b_bob_guard_entry','p2b_close_entry')})
