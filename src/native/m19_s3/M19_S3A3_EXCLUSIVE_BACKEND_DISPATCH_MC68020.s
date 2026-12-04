; AGA_NATIVE_MIN_CPU: MC68020
; I3c.1 private runtime dispatch, inside adjacent Lifecycle AP20 unit.
; D7 width 16/32/64; D6 private entry index 0..7.
; D0/D1/D2 and A0..A4 retain the original I2g/I2h call contracts.
; All except D0 preserved. Width must come from the owned lifetime receipt
; at the eventual AMOS call sites, not from an unverified caller value.
; No registry acquisition, proof manufacture, public token or activation.
; Each width shares the structural simple/ATTACH validator. Logical mode
; and front/back ownership must be matched by the eventual record adapter.
s3x_backend_dispatch:
    movem.l d6/a6,-(sp)
    cmpi.l #7,d6
    bhi.s s3x_bd_no
    cmpi.l #16,d7
    beq.s s3x_bd_16
    cmpi.l #32,d7
    beq.s s3x_bd_32
    cmpi.l #64,d7
    bne.s s3x_bd_no
    lea (s3x_backend64.l,pc),a6
    bra.s s3x_bd_call
s3x_bd_32:
    lea (s3x_backend32.l,pc),a6
    bra.s s3x_bd_call
s3x_bd_16:
    lea (s3x_backend16.l,pc),a6
s3x_bd_call:
    lsl.w #2,d6
    jsr (a6,d6.w)
    bra.s s3x_bd_done
s3x_bd_no:
    moveq #0,d0
s3x_bd_done:
    movem.l (sp)+,d6/a6
    rts
