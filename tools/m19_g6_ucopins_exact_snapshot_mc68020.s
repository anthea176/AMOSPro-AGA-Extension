; AGA_NATIVE_MIN_CPU: MC68020
; G6 PRIVATE / STANDALONE CPU EXPERIMENT: NOT A PRODUCTION EXTENSION.
; Exact CopIns byte snapshot in caller-owned, disjoint, stable RAM.
; This module DOES NOT allocate, lock, retain or release OS resources.
; CALLER PRECONDITIONS (not proven by this module):
;  - A0 = live CopIns base, A1 = private owned copy >= count*6 bytes
;  - A2 = private owned 12-byte metadata, separate from both buffers
;  - all three addresses valid, long-lived and word aligned
;  - no concurrent OS frees, reallocation, writes or DMA changes
;  - D0 = CopIns instruction Count INCLUDING CEND (2..1023)
; ABI: result D0=1 success or 0 refusal; other D/A registers preserved.
; Metadata +0 WORD live (published LAST), +2 WORD Count,
;          +4 LONG live source ptr, +8 LONG private snapshot ptr.
; On mismatch, revoke live word; a restored source cannot rearm itself.
; Capacity: 6*1023 = 6138 bytes + 12 bytes owner metadata per active list.
; A real CPU equality is NOT an OS/DMA lifetime or TOCTOU guarantee.

g6_snap_entries:
    bra.w g6_snap_capture
    bra.w g6_snap_verify
    bra.w g6_snap_retire

g6_snap_capture:
    movem.l d1-d6/a0-a4,-(sp)
    ; A2 and its allocation MUST be caller-owned and live.
    ; Disallow reusing a published receipt to hide a new On.
    tst.w (a2)
    bne.w g6_snap_fail
    move.l d0,d1
    bsr.w g6_snap_check_args
    tst.l d0
    beq.w g6_snap_fail
    ; Copy the complete payload INCLUDING CEND, no digest or 558 prefix.
    movea.l a0,a3
    movea.l a1,a4
    move.l d1,d4
    mulu.w #3,d4
    subq.w #1,d4
g6_snap_copy_word:
    move.w (a3)+,(a4)+
    dbra d4,g6_snap_copy_word
    ; Check for visible changes during the copy before publishing.
    ; This double read does NOT stop a change immediately afterwards.
    movea.l a0,a3
    movea.l a1,a4
    move.l d1,d4
    mulu.w #3,d4
    subq.w #1,d4
g6_snap_capture_check:
    move.w (a3)+,d2
    cmp.w (a4)+,d2
    bne.w g6_snap_fail
    dbra d4,g6_snap_capture_check
    move.w d1,2(a2)
    move.l a0,4(a2)
    move.l a1,8(a2)
    ; Publication LAST (the private owner is responsible for serializing).
    move.w #1,(a2)
    moveq #1,d0
    bra.w g6_snap_capture_done
g6_snap_fail:
    clr.w (a2)
    moveq #0,d0
g6_snap_capture_done:
    movem.l (sp)+,d1-d6/a0-a4
    rts

g6_snap_verify:
    movem.l d1-d6/a0-a4,-(sp)
    cmpi.w #1,(a2)
    bne.w g6_snap_verify_bad
    move.l d0,d1
    cmp.w 2(a2),d1
    bne.w g6_snap_verify_bad
    cmpa.l 4(a2),a0
    bne.w g6_snap_verify_bad
    cmpa.l 8(a2),a1
    bne.w g6_snap_verify_bad
    bsr.w g6_snap_check_args
    tst.l d0
    beq.w g6_snap_verify_bad
    ; Two exact passes, no sum/hash collision. Still not atomic.
    moveq #1,d6
g6_snap_verify_pass:
    movea.l a0,a3
    movea.l a1,a4
    move.l d1,d4
    mulu.w #3,d4
    subq.w #1,d4
g6_snap_verify_word:
    move.w (a3)+,d2
    cmp.w (a4)+,d2
    bne.w g6_snap_verify_bad
    dbra d4,g6_snap_verify_word
    dbra d6,g6_snap_verify_pass
    ; Parent pointer/count coherence is again the caller's obligation;
    ; passing here cannot stop a later OS change before Sprite service.
    moveq #1,d0
    bra.w g6_snap_verify_done
g6_snap_verify_bad:
    clr.w (a2)
    moveq #0,d0
g6_snap_verify_done:
    movem.l (sp)+,d1-d6/a0-a4
    rts

g6_snap_retire:
    ; The owner calls this on EVERY Off, Clear, Close, End, abort.
    ; Caller supplies valid owner metadata A2. No OS free is performed.
    clr.l (a2)
    clr.l 4(a2)
    clr.l 8(a2)
    moveq #1,d0
    rts

; Internal bound/alias check. Input D1=count, A0/A1/A2 bases.
; Clobbers D0,D2-D5; outer functions restore the clobbered registers.
g6_snap_check_args:
    cmpi.l #2,d1
    bcs.w g6_snap_args_bad
    cmpi.l #1023,d1
    bhi.w g6_snap_args_bad
    move.l a0,d2
    tst.l d2
    beq.w g6_snap_args_bad
    btst #0,d2
    bne.w g6_snap_args_bad
    move.l a1,d3
    tst.l d3
    beq.w g6_snap_args_bad
    btst #0,d3
    bne.w g6_snap_args_bad
    move.l a2,d4
    tst.l d4
    beq.w g6_snap_args_bad
    btst #0,d4
    bne.w g6_snap_args_bad
    move.l d1,d5
    mulu.w #6,d5
    move.l d2,d6
    add.l d5,d6
    bcs.w g6_snap_args_bad
    move.l d3,d0
    add.l d5,d0
    bcs.w g6_snap_args_bad
    ; Require two nonoverlapping spans [source, source+len)
    ; and [snapshot, snapshot+len).
    cmp.l d3,d6
    bls.s g6_snap_args_ok
    cmp.l d2,d0
    bls.s g6_snap_args_ok
    bra.w g6_snap_args_bad
g6_snap_args_ok:
    moveq #1,d0
    rts
g6_snap_args_bad:
    moveq #0,d0
    rts
g6_snap_end:
