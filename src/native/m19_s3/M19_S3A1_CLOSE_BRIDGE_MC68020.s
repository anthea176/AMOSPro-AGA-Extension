; AGA_NATIVE_MIN_CPU: MC68020
; S3a.1 P1b - private boundary of the qualified compact Close slice.
; A0 receipt, A6 graphics.library; original D0/D1 result and saved registers.
; The unique six-byte placeholders become Rbsr/group/offset. No raw address
; or new OS call. Never execute these unresolved placeholders.
AGSP_S2D_EXT_RETIRE:
    dc.w $a55a,$53b1,$0001
    rts
AGSP_S2D_EXT_RECLAIM:
    dc.w $a55a,$53b1,$0002
    rts
