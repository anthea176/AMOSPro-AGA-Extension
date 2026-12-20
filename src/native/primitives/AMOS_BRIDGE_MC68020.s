; AGA_NATIVE_MIN_CPU: MC68020
; AP20 V2 offsets 0/4. AMOS owns State, DBState and both ScreenBuffers.
; D3 = pen, (A3)+ = Yn,Xn,...,Y1,X1. Return integer D2=0, D3=0/1.
    bra.w bridge_line
    bra.w bridge_quad

; Reject null, low, odd and sentinel pointers before dereferencing.
; As in M12 the owner guarantees lifetime and allocation of OS objects.
bridge_ptr macro
    move.l \1,d0
    cmpi.l #4096,d0
    blo.w bridge_bad
    btst #0,d0
    bne.w bridge_bad
    endm

bridge_line:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #3,d4
    lea -16(sp),a0
    bra.s bridge_args
bridge_quad:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    moveq #7,d4
    movea.l sp,a0
bridge_args:
    lea -32(sp),sp
    move.l d4,d7
    move.l d3,d5
bridge_copy:
    move.l (a3)+,-(a0)
    dbf d4,bridge_copy

    movea.l $4.w,a6
    bridge_ptr a6
    cmpi.w #39,20(a6)
    blo.w bridge_bad
    cmpi.w #534,16(a6)          ; Exec.TypeOfMem
    blo.w bridge_bad
    btst #1,297(a6)             ; Exec.AttnFlags AFF_68020
    beq.w bridge_bad
    movea.l 456(a5),a4
    bridge_ptr a4
    tst.l (a4)                  ; open screen
    beq.w bridge_bad
    movea.l 8(a4),a0
    bridge_ptr a0
    movea.l 32(a4),a2
    bridge_ptr a2
    movea.l (a2),a0
    bridge_ptr a0
    movea.l 4(a2),a1
    bridge_ptr a1
    movea.l (a0),a0
    bridge_ptr a0
    movea.l (a1),a1
    bridge_ptr a1
    cmpa.l a0,a1
    beq.w bridge_bad
    move.l 8(a2),d0             ; front index, draw only on the other page
    beq.s bridge_alt
    cmpi.l #1,d0
    bne.w bridge_bad
    movea.l a0,a1
bridge_alt:
    move.l a1,d6
    moveq #0,d0
    move.b 5(a1),d0
    cmp.l 28(a4),d0
    bne.w bridge_bad

; M12 Safe fence. GetMsg consumes a real notification even if validation
; later rejects the geometry. Never consume Disp or change the front index.
    btst #0,23(a2)
    beq.s bridge_ready
    movea.l 12(a2),a0
    bridge_ptr a0
    jsr -372(a6)
    tst.l d0
    beq.s bridge_bad
    bclr #0,23(a2)
bridge_ready:
    movea.l 8(a4),a6
    movea.l d6,a0
    movea.l sp,a1
    move.l d5,d0
    move.l 12(a4),d1
    move.l 16(a4),d2
    moveq #1,d3
    cmpi.l #3,d7
    bne.s bridge_draw_quad
    bsr.w prim_checked_line
    bra.s bridge_done
bridge_draw_quad:
    ifd PRIM_P3B
    ; DBState owns the zero-capacity fallback or the contiguous Chip mask.
    ; D0 already contains pen, D1/D2 dimensions; Line never reads descriptor.
    move.l 48(a2),d5
    lea 52(a2),a4
    endc
    bsr.w prim_checked_quad
    bra.s bridge_done
bridge_bad:
    moveq #0,d0
bridge_done:
    move.l d0,d3
    lea 32(sp),sp
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts
    include "src/native/primitives/PRIMITIVES_MC68020.s"
