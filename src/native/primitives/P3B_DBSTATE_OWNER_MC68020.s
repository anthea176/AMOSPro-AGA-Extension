; AGA_NATIVE_MIN_CPU: MC68020
; P3B, source-backed append-only CORE145 helper.
; Called at old CORE+$0b40 (8 bytes): move.l d0,54(a0) / move.l a4,32(a2).
; A2 = State, A4 = unpublished 52-byte cleared public DBState, both valid
; ScreenBuffers/DBufInfo and ports have already been created. D0 = Disp port,
; A0 = second DBufInfo. Reproduce the original store, then try to replace
; the owner by ONE contiguous Chip AllocVec. No separate lifetime or free.
; Existing owner remains valid on any refusal, capacity (48) stays zero.
; Header 0..47 untouched; new +48 capacity, +52 mask (whole words).
; Return A4 = owner published to State+32; original D3=1 instruction remains.
; All registers except A4 and volatile Exec registers preserved.
    ifd PRIM_P3B_SIZE_PATCH
    org $a9c
    moveq #52,d0
    else
    ifd PRIM_P3B_CALL_PATCH
    org $b40
    bsr.l *+($ff60-$b40)
    nop
    else
    move.l d0,54(a0)
    movem.l d2/a3,-(sp)
    move.l 12(a2),d0         ; logical width
    ble.s p3b_publish
    cmpi.l #1024,d0
    ble.s p3b_width
    move.l #1024,d0          ; BLTSIZE maximum, not a screen limit
p3b_width:
    addi.l #15,d0
    lsr.l #4,d0
    add.l d0,d0              ; 2*ceil(min(width,1024)/16)
    move.l 16(a2),d1         ; logical height
    ble.s p3b_publish
    cmpi.l #1024,d1
    ble.s p3b_height
    move.l #1024,d1
p3b_height:
    mulu.w d1,d0             ; maximum 128*1024 = 131072 bytes
    move.l d0,d2
    addi.l #52,d0
    move.l #$80000003,d1     ; MEMF_NO_EXPUNGE | MEMF_CHIP | MEMF_PUBLIC
    movea.l 4.w,a6
    jsr -684(a6)             ; AllocVec, V39+; no mask content used before clear
    tst.l d0
    beq.s p3b_publish
    movea.l d0,a3
    movea.l a3,a0
    movea.l a4,a1
    moveq #11,d0
p3b_copy:
    move.l (a1)+,(a0)+
    dbf d0,p3b_copy          ; exactly 48 original owner bytes
    move.l d2,(a0)           ; +48 capacity; +52 begins the Chip mask
    movea.l a4,a1
    jsr -690(a6)             ; FreeVec original, never published
    movea.l a3,a4
p3b_publish:
    move.l a4,32(a2)         ; identical original publication
    movem.l (sp)+,d2/a3
    rts
    endc
    endc
