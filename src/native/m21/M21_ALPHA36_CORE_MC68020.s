; AGA_NATIVE_MIN_CPU: MC68020
; Private relocatable AP20 group for alpha.36 integration, not public API.
; Entries at +0 qualify, +4 prepare, +8 attach, +12 detach, +16 close.
; Context and pinned libraries same as P1b/P1c. Public owner must manage
; palette, draw grants, double buffer retirement, and retryable close.
; No absolute data references, no AMOS state/stack ownership in this core.
M21_ALPHA36 equ 1
M21_P1E_AGA44 equ 1
M21_P1F_SCROLL equ 1
    bra.w M21A36_MODE
    bra.w m21a36_prepare
    bra.w M21C_ATTACH
    bra.w M21C_DETACH
    bra.w M21B_CLOSE
m21a36_prepare:
    bsr.w M21A36_MODE
    tst.l d0
    beq.s m21a36_prepare_done
    bra.w M21B_PREPARE
m21a36_prepare_done:
    rts

    include "M21_ALPHA36_MODE_MC68020.s"
    include "M21_P1B_DPF_PREPARE_MC68020.s"
    include "M21_P1C_DPF_ATTACH_MC68020.s"
