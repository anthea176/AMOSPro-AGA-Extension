; AGA_NATIVE_MIN_CPU: MC68020
; Prefix tail replacement for verified V2 dispatcher. Parent native bytes and
; State offsets remain unchanged. D0 unsigned offset, dispatcher stack:
; saved D0, saved A0, target slot, return past inline offset.
; DPF owner anchored in legacy group's own data, never in a new AMOS slot.
; Parent-generated equates: M21_GATE_GROUP, M21_GATE_ANCHOR
; Parent supplies native_base and old native bytes via incbin.
m21_group_gate:
    move.l d0,-(sp)
    lea native_base(pc),a0
    adda.l d0,a0
    move.l a0,12(sp)                 ; default fallback target
    if M21_GATE_GROUP=146
    tst.l d0                         ; initializer must not inspect old A5
    beq.s m21_group_fallback
    endc
    ifd M21_G3A_BANKONLY
    ; Only source-audited screen-independent public routes. Preserve the
    ; native target already placed in the dispatcher stack by this gate.
    if M21_GATE_GROUP=146
    cmpi.l #$15b6,d0             ; Pic Info
    beq.w m21_group_fallback
    cmpi.l #$9406,d0             ; F Icon Bank Create
    beq.w m21_group_fallback
    cmpi.l #$9542,d0             ; F Icon Bank Put
    beq.w m21_group_fallback
    cmpi.l #$990e,d0             ; F Chip Bank Create
    beq.w m21_group_fallback
    cmpi.l #$9a7c,d0             ; F Chip Stage
    beq.w m21_group_fallback
    endc
    if M21_GATE_GROUP=251
    cmpi.l #$0004,d0             ; Bank Image Info
    beq.w m21_group_fallback
    endc
    endc
    movea.l 456(a5),a0
    move.l a0,d0
    cmpi.l #4096,d0
    blo.s m21_group_fallback
    btst #0,d0
    bne.s m21_group_fallback
    movea.l M21_GATE_ANCHOR(a0),a0
    move.l a0,d0
    beq.s m21_group_fallback
    ifd HWARF_DPF2B
    if M21_GATE_GROUP=250
    move.l a0,-(sp)
    lea native_base(pc),a0
    move.l a0,d0
    movea.l (sp)+,a0
    move.l d0,624(a0)
    endc
    endc
    movea.l 540(a0),a0               ; live owner route resolver
    move.l (sp)+,d0
    ori.l #M21_GATE_GROUP*65536,d0
    jmp (a0)
m21_group_fallback:
    addq.l #4,sp
    movem.l (sp)+,d0/a0
    rts
