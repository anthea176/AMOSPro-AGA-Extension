#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-ABA P2c: PRIVATE pre-draw frame validation and Chip epoch reconciliation.

Source-appended after exact P2b, still in a SINGLE hypothetical MC68020
BOBS code unit. Does not paint, touch the Blitter or present a Swap. A true
public Draw must call this gate FIRST, then the preserved P0j image/frame
checks and protected B7 painter/Swap WITHOUT further mutation.

Entry: p2c_frame_guard_entry: A5=AMOS owner, A4=valid GfxBase,
D2=0, D3=1 only if all 64 entries either inactive or their original
bank has been checked and lazily staged against the SAME global epoch.
All other D/A registers and stack preserved. No public AP20 token.

This experiment is intentionally NOT an installer. Exact P2d/G6 layout
is not linked here. See test_m19_g5_aba_p2c_ap20_budget.py.
"""
from __future__ import annotations

from hashlib import sha256
from m68k_emit import A, Code, D, I, M
from m19_g5_aba_p2b_chip_bridge_emit import emit_aba_chip_bridge

FRAME=192
IDX=0
GFX=4
OLD_EPOCH=8
RESULT=12
BOB_DESC=64
EPOCH_REC=96
CHIP_DESC=112
MAX_BOBS=64
assert BOB_DESC+24<=EPOCH_REC and CHIP_DESC+28<=FRAME


def emit_aba_frame_gate() -> tuple[bytes,dict[str,int]]:
    prefix,labels=emit_aba_chip_bridge()
    assert len(prefix)==21128
    required=('image_frame_preflight_entry','relay_read_entry',
              'relay_checked_read_entry','p2b_resolve_entry','read_entry')
    assert all(x in labels for x in required), 'P2c source provenance drift'
    c=Code()
    c.raw(prefix.hex());c.labels.update(labels)
    B,L=c.branch,c.label

    def put(src,off):c.move(src,M(2,off))
    def get(off,dst):c.move(M(2,off),dst)
    def scratch(off,reg=1):
        c.move(A(2),D(0));c.imm('add',off,D(0));c.move(D(0),A(reg))

    L('p2c_frame_guard_entry')
    c.raw('48e7efee4fefff40')  # exact AMOS MOVEM; 192 bytes stack
    c.move(A(7),A(2))
    put(I(0),RESULT)
    put(I(1),IDX)
    put(A(4),GFX)

    # Capture stable owner epoch before reading or staging ANY Bob.
    scratch(EPOCH_REC)
    B(1,'read_entry')
    c.tst(D(3));B(7,'p2c_frame_return')
    c.tst(M(2,EPOCH_REC+4));B(6,'p2c_frame_return')
    c.move(M(2,EPOCH_REC),D(0))
    c.tst(D(0));B(7,'p2c_frame_return')
    put(D(0),OLD_EPOCH)

    # Whole-frame original bank/image validation BEFORE any Chip write.
    B(1,'image_frame_preflight_entry')
    c.tst(D(3));B(7,'p2c_frame_return')

    L('p2c_frame_next')
    get(IDX,D(0))
    c.imm('cmp',MAX_BOBS,D(0));B(2,'p2c_frame_done')

    # Source P0e/P0g 64 Bob table; inactive slots are skipped.
    scratch(BOB_DESC)
    get(IDX,D(0))
    B(1,'relay_read_entry')
    c.tst(D(3));B(7,'p2c_frame_advance')

    # Active slot: recheck original bank and ID, not selected shadow.
    scratch(BOB_DESC)
    get(IDX,D(0))
    B(1,'relay_checked_read_entry')
    c.tst(D(3));B(7,'p2c_frame_return')

    # Full AGBO/Chip stage on a NOTIFIED cache change; no drawing.
    scratch(CHIP_DESC)
    c.move(M(2,BOB_DESC),D(3))
    get(GFX,A(4))
    B(1,'p2b_resolve_entry')
    c.tst(D(3));B(7,'p2c_frame_return')

    L('p2c_frame_advance')
    get(IDX,D(0));c.quick(1,D(0));put(D(0),IDX)
    B(0,'p2c_frame_next')

    L('p2c_frame_done')
    # A notification in the middle invalidates earlier validated Bobs.
    scratch(EPOCH_REC)
    B(1,'read_entry')
    c.tst(D(3));B(7,'p2c_frame_return')
    c.tst(M(2,EPOCH_REC+4));B(6,'p2c_frame_return')
    c.move(M(2,EPOCH_REC),D(0))
    get(OLD_EPOCH,D(1));c.alu('cmp',D(1),0)
    B(6,'p2c_frame_return')
    put(I(1),RESULT)

    L('p2c_frame_return')
    get(RESULT,D(3))
    c.raw('4fef00c04cdf77f774004e75') # unframe, AMOS ABI, D2=0
    data=c.out()
    assert data.startswith(prefix)
    assert c.labels['p2c_frame_guard_entry']==len(prefix)
    assert len(data)%2==0 and len(data)<32766
    return data,c.labels


if __name__=='__main__':
    data,labels=emit_aba_frame_gate()
    print('G5_P2C_PRIVATE_FRAME_GATE_SOURCE_ONLY',len(data),
          'suffix',len(data)-21128,'sha256',sha256(data).hexdigest(),
          'entry',labels['p2c_frame_guard_entry'])
