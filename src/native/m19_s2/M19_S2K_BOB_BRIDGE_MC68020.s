; AGA_NATIVE_MIN_CPU: MC68020
; Private BOBS tail. D0=ID, A1=private writable descriptor, A5=owner.
; Source-derived signed PC32 offsets supplied by the exact parent builder.
; Existing P0f identity address is relative to live AGA State, as Bob Col.
; Callback table exists only on this call's stack, never in a registry.
; D0=1/0; other registers and stack preserved. No allocation.

s2k_bob_bridge:
    movem.l d1-d7/a0-a6,-(sp)
    lea -24(sp),sp
    movea.l sp,a4
    dc.w $41FB,$0170
    dc.l S2K_BC_CONTEXT-(*-2-s2k_bob_bridge)
    move.l a0,(a4)
    move.l 456(a5),d1
    beq.w s2k_bob_bridge_fail
    btst #0,d1
    bne.w s2k_bob_bridge_fail
    addi.l #S2K_BC_IDENTITY,d1
    bcs.w s2k_bob_bridge_fail
    move.l d1,4(a4)
    dc.w $41FB,$0170
    dc.l S2K_BC_IMAGE-(*-2-s2k_bob_bridge)
    move.l a0,8(a4)
    dc.w $41FB,$0170
    dc.l S2K_BC_HOT-(*-2-s2k_bob_bridge)
    move.l a0,12(a4)
    dc.w $41FB,$0170
    dc.l S2K_BC_LOOKUP-(*-2-s2k_bob_bridge)
    move.l a0,16(a4)
    dc.w $41FB,$0170
    dc.l S2K_BC_MODE-(*-2-s2k_bob_bridge)
    move.l a0,20(a4)
    bsr.w s2k_bob_resolve
    bra.w s2k_bob_bridge_done
s2k_bob_bridge_fail:
    moveq #0,d0
s2k_bob_bridge_done:
    lea 24(sp),sp
    movem.l (sp)+,d1-d7/a0-a6
    rts
