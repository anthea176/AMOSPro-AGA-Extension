; AGA_NATIVE_MIN_CPU: MC68020
; M19 S3a.3 P8: CPU-visible Intuition-merged LOF content witness.
; SOURCE ONLY, no AP20 token, not a graphics.library/WinUAE observation.
; Provenance: P7 blob cffe141671baef6ae2ee16d6f959a6061d1eb490,
; P5 17586aad81bbb61469372b53ff2b52c1556165e9, P4 4a7c8d9264ab1951828ac7dde8ed5882324bcc71,
; P2 9f832fdec3d25b79dd1e5baf8c0f9981cdd88ed6.
; NDK39 gfxbase.h: ActiView+34, LOFlist+50, SHFlist+54.
; NDK39 view.h: View.LOFCprList+4, SHFCprList+8.
; NDK39 copper.i: cprlist.Next+0, start+4, MaxCount+8.
;
; Call +0 P8_VERIFY(A0=authenticated v15 root, A1=capture) -> D0:
; 1 CPU-merger witness matches all FOUR effective SPR0/1 register MOVEs;
; 0 no request, old LOF still active, or merged instructions incomplete;
; -211 inconsistent snapshot/post-effect state, sticky P5/P2 quarantine.
; +4 P7_CANCEL, +8 P5_PREPARE, +12 P5_REQUEST, +16 P5_RETIRE.
; All D1-D7/A0-A6 preserved, balanced stack, no OS mutations/FreeVec.
; Caller owns the private P5 root with no foreign writers and supplies
; a stable independently copied raw LOF program. A fake capture can
; imitate a genuine one: neither this code nor a CPU read can prove
; hardware Copper PC, DMA fetch or safe old-stream retirement.
; Does NOT call P2_OBSERVE or set public RC1. Retire still returns 0.
;
; Caller capture layout, big-endian, bytes:
;   0 magic P8LF; +4 epoch; +8 active View; +12 ViewPort;
; +16 new UCL; +20 GfxBase.LOFLIST (UWORD*); +24 SHF (must 0);
; +28 expected back SPR0 pointer; +32 SPR1; +36 pair count;
; +40 actual source LOF address; +44 reserved zero;
; +48 count * 4 bytes copied Copper instructions, incl final FFFF/FFFE.
; Precondition: count in 5..2048, copy contiguous owned memory, caller
; captured without display-concurrent writes. Pointer/length alone are
; insufficient to prove copy provenance. Interlace and cprlist chains
; conservatively return -211 / 0, not treated as proof.
P8_MAGIC equ $50384c46
P8_HEADER equ 48
P8_MAX_PAIRS equ 2048
P8_MIN_PAIRS equ 5
P8_S_EPOCH equ 4
P8_S_VIEW equ 8
P8_S_VP equ 12
P8_S_UCL equ 16
P8_S_LOF equ 20
P8_S_SHF equ 24
P8_S_S0 equ 28
P8_S_S1 equ 32
P8_S_COUNT equ 36
P8_S_START equ 40
P8_S_RESERVED equ 44
P8_S_DATA equ 48

    bra.w P8_VERIFY
    include "M19_S3A3_FIRST_LOW_UCL_CANCEL_MC68020.s"

P8_VERIFY:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a5              ; authenticated root
    movea.l a1,a4              ; read-only copy of merged LOF
    bsr.w p5_root
    tst.l d0
    beq.w p8_no
    movea.l P5_SLOT(a5),a2     ; owner
    tst.l a2
    beq.w p8_no
    move.l a2,d0
    moveq #P5_BYTES,d1
    bsr.w p5_span
    tst.l d0
    beq.w p8_no
    cmpi.l #P5_MAGIC,(a2)
    bne.w p8_no
    cmpa.l 8(a2),a5
    bne.w p8_no
    cmpi.l #P5_HELD,4(a2)
    beq.w p8_held
    cmpi.l #P5_SENT,4(a2)
    bne.w p8_no
    cmpi.l #P4_P2_MAGIC,P5_CTX(a2)
    bne.w p8_hold
    cmpi.l #P2_REQUESTED,P5_CTX+4(a2)
    bne.w p8_hold
    cmpi.l #1,P5_CTX+40(a2)
    bne.w p8_hold
    cmpi.l #1,P5_CTX+56(a2)
    bne.w p8_hold
    cmpi.l #44,1720(a5)
    bne.w p8_hold
    ; OS/CPU identity: root's original borrowed viewport and the
    ; new UCL requested through P2 must still be the same.
    movea.l P5_CTX+12(a2),a0
    tst.l a0
    beq.w p8_hold
    cmpa.l P4_PAIR+16(a5),a0
    bne.w p8_hold
    movea.l P5_CTX+20(a2),a1
    cmpa.l 20(a0),a1
    bne.w p8_hold
    cmpa.l P5_UCL(a2),a1
    bne.w p8_hold
    movea.l P4_GFX(a5),a6
    cmpa.l P4_PAIR+4(a5),a6
    bne.w p8_hold
    move.l P5_CTX+44(a2),d2
    cmp.l 34(a6),d2
    bne.w p8_hold
    move.l 50(a6),d3          ; UWORD* raw active LOF program
    tst.l d3
    beq.w p8_no              ; perhaps OS has not rebuilt yet
    cmp.l P5_CTX+48(a2),d3
    beq.w p8_no              ; no observed LOF change since request
    tst.l 54(a6)             ; P8 models single-field only
    bne.w p8_hold
    tst.l P5_CTX+52(a2)
    bne.w p8_hold
    movea.l d2,a1            ; View*
    move.l a1,d0
    moveq #12,d1
    bsr.w p5_span
    tst.l d0
    beq.w p8_hold
    movea.l 4(a1),a0         ; View.LOFCprList
    tst.l a0
    beq.w p8_no
    move.l a0,d0
    moveq #12,d1
    bsr.w p5_span
    tst.l d0
    beq.w p8_hold
    tst.l (a0)               ; no chained hardware list in P8
    bne.w p8_no
    cmp.l 4(a0),d3           ; cprlist.start must be raw Gfx LOF
    bne.w p8_hold
    moveq #0,d1
    move.w 8(a0),d1           ; count capacity, NOT executed count
    cmpi.l #P8_MIN_PAIRS,d1
    bcs.w p8_no
    cmpi.l #P8_MAX_PAIRS,d1
    bhi.w p8_hold
    move.l d1,d7             ; bounded maximum raw instruction pairs
    ; Snapshot cannot manufacture ownership or a new adopted frame.
    move.l a4,d0
    moveq #P8_HEADER,d1
    bsr.w p5_span
    tst.l d0
    beq.w p8_hold
    cmpi.l #P8_MAGIC,(a4)
    bne.w p8_hold
    cmpi.l #1,P8_S_EPOCH(a4)
    bne.w p8_hold
    cmp.l P8_S_VIEW(a4),d2
    bne.w p8_hold
    move.l P5_CTX+12(a2),d0
    cmp.l P8_S_VP(a4),d0
    bne.w p8_hold
    move.l P5_CTX+20(a2),d0
    cmp.l P8_S_UCL(a4),d0
    bne.w p8_hold
    cmp.l P8_S_LOF(a4),d3
    bne.w p8_hold
    cmp.l P8_S_START(a4),d3
    bne.w p8_hold
    tst.l P8_S_SHF(a4)
    bne.w p8_hold
    move.l P5_CTX+32(a2),d0
    cmp.l P8_S_S0(a4),d0
    bne.w p8_hold
    move.l P5_CTX+36(a2),d0
    cmp.l P8_S_S1(a4),d0
    bne.w p8_hold
    tst.l P8_S_RESERVED(a4)
    bne.w p8_hold
    move.l P8_S_COUNT(a4),d4
    cmpi.l #P8_MIN_PAIRS,d4
    bcs.w p8_hold
    cmpi.l #P8_MAX_PAIRS,d4
    bhi.w p8_hold
    cmp.l d7,d4
    bhi.w p8_hold
    move.l d4,d1
    lsl.l #2,d1
    addi.l #P8_HEADER,d1
    move.l a4,d0
    bsr.w p5_span
    tst.l d0
    beq.w p8_hold
    ; The four LAST writes to SPR0/1 PTH/PTL must equal new pair.
    ; System writes before user list are legal; later overrides fail.
    ; Other hardware registers and WAIT/SKIP do not count as evidence.
    movea.l a4,a3
    adda.w #P8_S_DATA,a3
    moveq #0,d5              ; seen bitmask
    moveq #0,d2              ; last SPR0PTH
    moveq #0,d3              ; last SPR0PTL
    moveq #0,d6              ; last SPR1PTH
    moveq #0,d7              ; last SPR1PTL
p8_scan:
    tst.l d4
    beq.w p8_hold            ; no final Copper CEND
    subq.l #1,d4
    moveq #0,d0
    moveq #0,d1
    move.w (a3)+,d0
    move.w (a3)+,d1
    cmpi.w #$ffff,d0
    beq.w p8_cend
    btst #0,d0               ; WAIT or SKIP
    bne.s p8_scan
    cmpi.w #$0120,d0
    beq.s p8_s0h
    cmpi.w #$0122,d0
    beq.s p8_s0l
    cmpi.w #$0124,d0
    beq.s p8_s1h
    cmpi.w #$0126,d0
    beq.s p8_s1l
    bra.s p8_scan
p8_s0h:
    move.w d1,d2
    ori.b #1,d5
    bra.s p8_scan
p8_s0l:
    move.w d1,d3
    ori.b #2,d5
    bra.s p8_scan
p8_s1h:
    move.w d1,d6
    ori.b #4,d5
    bra.s p8_scan
p8_s1l:
    move.w d1,d7
    ori.b #8,d5
    bra.s p8_scan
p8_cend:
    cmpi.w #$fffe,d1
    bne.w p8_hold
    tst.l d4                 ; terminator must be last copied pair
    bne.w p8_hold
    cmpi.b #15,d5
    bne.w p8_no             ; merged program incomplete, not yet proof
    move.l P5_CTX+32(a2),d0
    swap d0
    cmp.w d0,d2
    bne.w p8_no
    swap d0
    cmp.w d0,d3
    bne.w p8_no
    move.l P5_CTX+36(a2),d0
    swap d0
    cmp.w d0,d6
    bne.w p8_no
    swap d0
    cmp.w d0,d7
    bne.w p8_no
    moveq #1,d0
    bra.s p8_out
p8_hold:
    ; Invalid post-request evidence is never a reason to free Copper
    ; storage. Sticky P5/P2 quarantine; keep both generations.
    move.l #P5_HELD,4(a2)
    move.l #P2_QUARANTINE,P5_CTX+4(a2)
p8_held:
    move.l #-211,d0
    bra.s p8_out
p8_no:
    moveq #0,d0
p8_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts
