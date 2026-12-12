; AGA_NATIVE_MIN_CPU: MC68020
; Private MC68020 harness adapter, assembled immediately before the exact
; source-emitted G6 routine. G6_COUNT mirrors registry count in this VM.
; No registry reads or mutation from AmigaOS. Caller serializes the two VMs.
    tst.l G6_COUNT
    bne.s g6_busy
    clr.l G6_PIN
    ifne G6_ON
    bsr.w g6_original
    cmpi.l #1,d3
    bne.s g6_done
    move.l #G6_VP,G6_PIN
g6_done:
    rts
    else
    bra.w g6_original
    endc
g6_busy:
    moveq #0,d3
    moveq #0,d2
    rts
g6_original:
