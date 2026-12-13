#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-ABA P2a: isolated MC68020 AMOS bank-notification epoch source.

PRIVATE SOURCE ONLY; no modification to an installed AP20 library.
AMOS 365 fourth extension slot: A5+468 (ExtAdr+13*16+12).
arm_entry: A5=current AMOS owner; D3=1/0, D2=0.
  Arm only if the slot is empty; reject a foreign callback. A repeated arm
  with the same owner is idempotent and NEVER resets the epoch.
notify_entry: Bnk.Change callback, A5=current owner, A0=list head.
  Preserve every D/A register and stack; never dereference the bank list,
  allocate, free, blit, or call Bnk.Change. Increment a private epoch.
  Epoch wrap sets a sticky poison bit until the owner disarms.
read_entry: A5=owner, A1=valid aligned writable 8-byte private descriptor.
  Write [epoch, poison] ONLY if armed and owned. D3=1/0, D2=0.
disarm_entry: A5=owner; clear callback slot only if still ours.
  Never overwrite a foreign callback or clear the retained owner on failure.

The 12-byte state is STATIC in the SAME hypothetical BOBS native unit as
these private entries; it has no dependency on CORE PC16 cross-unit calls.
Integration must arm only after successful Chip staging, then incorporate
bank-specific lazy reconciliation and a matching Close/End disarm. The
notification alone DOES NOT fix P0f/P0c/P0j ABA and third-party extensions
may bypass Bnk.Change. This prototype is NOT an installable patch.
"""
from __future__ import annotations

from hashlib import sha256
from m68k_emit import A, Code, D, I, M

BANK_CALLBACK_A5 = 468  # AGA Extension #13, slot +12, AMOS 365 layout
OWNER, EPOCH, POISON = 0, 4, 8
STATE_BYTES = 12


def emit_aba_epoch() -> tuple[bytes, dict[str, int]]:
    c = Code()
    B, L = c.branch, c.label

    def save_public():
        c.raw('48e7efee')  # exact P0f-compatible saved set

    def return_public():
        c.raw('4cdf77f7')  # preserve AMOS registers except D2,D3
        c.raw('74004e75')  # MOVEQ #0,D2; RTS

    def valid_owner(exit_label):
        c.move(A(5),D(0)); c.tst(D(0)); B(7,exit_label)
        c.imm('and',1,D(0)); B(6,exit_label)

    def own_slot(exit_label):
        c.lea(1,'notify_entry')
        c.move(M(5,BANK_CALLBACK_A5),D(0))
        c.move(A(1),D(1))
        c.alu('cmp',D(1),0); B(6,exit_label)

    L('arm_entry')
    save_public()
    c.move(I(0),D(3))
    c.raw('20780004')  # ExecBase from 4.W
    c.move(A(0),D(0)); c.tst(D(0)); B(7,'arm_return')
    c.move(M(0,0x128),D(0),'w')
    c.word(0x0800); c.word(1)  # BTST #AFF_68020,D0
    B(7,'arm_return')
    valid_owner('arm_return')
    c.lea(0,'event_state')
    c.move(M(0,OWNER),D(0)); c.tst(D(0)); B(7,'arm_unowned')
    c.move(A(5),D(1)); c.alu('cmp',D(1),0); B(6,'arm_return')
    own_slot('arm_return')
    c.move(I(1),D(3)); B(0,'arm_return')
    L('arm_unowned')
    c.move(M(5,BANK_CALLBACK_A5),D(0))
    c.tst(D(0)); B(6,'arm_return')  # never steal a foreign hook
    c.lea(1,'notify_entry')
    c.move(A(5),M(0,OWNER))
    c.move(I(1),M(0,EPOCH))
    c.move(I(0),M(0,POISON))
    c.move(A(1),M(5,BANK_CALLBACK_A5))  # publish hook LAST
    c.move(I(1),D(3))
    L('arm_return')
    return_public()

    L('notify_entry')
    c.raw('48e7fffe')  # preserve ALL D0-D7/A0-A6
    valid_owner('notify_return')
    c.lea(0,'event_state')
    c.move(M(0,OWNER),D(0))
    c.move(A(5),D(1))
    c.alu('cmp',D(1),0); B(6,'notify_return')
    c.move(M(0,EPOCH),D(0))
    c.quick(1,D(0))
    B(6,'notify_publish')  # nonzero: no overflow
    c.move(I(0xffffffff),M(0,POISON))  # sticky overflow
    L('notify_publish')
    c.move(D(0),M(0,EPOCH))
    L('notify_return')
    c.raw('4cdf7fff')
    c.raw('4e75')

    L('read_entry')
    save_public()
    c.move(I(0),D(3))
    valid_owner('read_return')
    c.move(A(1),D(0)); c.tst(D(0)); B(7,'read_return')
    c.imm('and',1,D(0)); B(6,'read_return')
    c.move(A(1),D(0)); c.imm('add',7,D(0)); B(5,'read_return')
    c.move(A(1),A(2))  # own_slot clobbers A1, preserve the output
    c.lea(0,'event_state')
    c.move(M(0,OWNER),D(0))
    c.move(A(5),D(1))
    c.alu('cmp',D(1),0); B(6,'read_return')
    own_slot('read_return')
    c.move(M(0,EPOCH),D(0))
    c.move(D(0),M(2,0))
    c.move(M(0,POISON),D(0))
    c.move(D(0),M(2,4))
    c.move(I(1),D(3))
    L('read_return')
    return_public()

    L('disarm_entry')
    save_public()
    c.move(I(0),D(3))
    valid_owner('disarm_return')
    c.lea(0,'event_state')
    c.move(M(0,OWNER),D(0))
    c.move(A(5),D(1))
    c.alu('cmp',D(1),0); B(6,'disarm_return')
    own_slot('disarm_return')
    c.move(I(0),M(5,BANK_CALLBACK_A5))  # detach before clearing state
    c.move(I(0),M(0,OWNER))
    c.move(I(0),M(0,EPOCH))
    c.move(I(0),M(0,POISON))
    c.move(I(1),D(3))
    L('disarm_return')
    return_public()

    L('event_state')
    c.raw('000000000000000000000000')
    code=c.out()
    assert len(code)%2 == 0
    assert c.labels['event_state']+STATE_BYTES == len(code)
    assert code[c.labels['event_state']:] == bytes(STATE_BYTES)
    assert len(code) < 32766
    assert c.labels['arm_entry'] == 0
    return code, c.labels


if __name__ == '__main__':
    code, symbols=emit_aba_epoch()
    print('G5_P2A_ABA_EPOCH_SOURCE_ONLY', len(code), sha256(code).hexdigest(),
          {k: v for k,v in symbols.items() if k.endswith('_entry') or k=='event_state'})
