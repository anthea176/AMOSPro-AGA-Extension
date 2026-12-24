; AGA_NATIVE_MIN_CPU: MC68020
; Quiet witness after accepted CSB; no writes to copper or OS structures.
; 1 = complete group matches, 0 = observed pointer/modulo mismatch,
; -1 = invalid chain / unobservable list: retain, no refresh.
m21p4r4_reset:
    clr.l m21p4r4_where
    clr.l m21p4r4_guard
    clr.l m21p4r4_actual
    clr.l m21p4r4_expected
    clr.l m21p4r4_osrc
    clr.l m21p4r4_skip
    clr.l m21p4r4_refresh
    rts
m21p4r4_probe:
    movem.l d2-d7/a2-a6,-(sp)
    movea.l 4.w,a6
    jsr -132(a6)
    moveq #-1,d6
    bsr.w m21p4r4_chain
    tst.l d0
    beq.s m21p4r4_unlock
    moveq #1,d7
    bsr.w m21p4r2_read
    tst.l d0
    beq.s m21p4r4_mismatch
    addq.l #1,m21p4r4_skip
    moveq #1,d6
    bra.s m21p4r4_unlock
m21p4r4_mismatch:
    cmpi.l #4,m21p4r2_stage
    blo.s m21p4r4_unlock
    addq.l #1,m21p4r4_refresh
    moveq #0,d6
m21p4r4_unlock:
    movea.l 4.w,a6
    jsr -138(a6)
    move.l d6,d0
    movem.l (sp)+,d2-d7/a2-a6
    rts
m21p4r4_counts:
    movem.l d0-d7/a0-a6,-(sp)
    move.l m21p4r4_skip,d0
    lea m21p4r4_skiphex,a1
    bsr.w m21d_hex8
    move.l m21p4r4_refresh,d0
    lea m21p4r4_refreshhex,a1
    bsr.w m21d_hex8
    lea m21p4r4_countmsg,a0
    move.l #m21p4r4_countend-m21p4r4_countmsg,d0
    bsr.w m21d_write
    movem.l (sp)+,d0-d7/a0-a6
    rts
m21p4r4_failure:
    movem.l d0-d7/a0-a6,-(sp)
    move.l m21g_cycle,d0
    lea m21p4r4_phasehex,a1
    bsr.w m21d_hex8
    move.l d5,d0
    lea m21p4r4_iterhex,a1
    bsr.w m21d_hex8
    move.l m21p4r4_where,d0
    lea m21p4r4_wherehex,a1
    bsr.w m21d_hex8
    move.l m21p4r4_guard,d0
    lea m21p4r4_guardhex,a1
    bsr.w m21d_hex8
    move.l m21p4r4_osrc,d0
    lea m21p4r4_osrchex,a1
    bsr.w m21d_hex8
    lea m21p4r4_failmsg,a0
    move.l #m21p4r4_failend-m21p4r4_failmsg,d0
    bsr.w m21d_write
    move.l m21p4r4_expected,d0
    lea m21p4r4_exphex,a1
    bsr.w m21d_hex8
    move.l m21p4r4_actual,d0
    lea m21p4r4_acthex,a1
    bsr.w m21d_hex8
    move.l m21p4r2_stage,d0
    lea m21p4r4_copperhex,a1
    bsr.w m21d_hex8
    lea m21p4r4_ptrmsg,a0
    move.l #m21p4r4_ptrend-m21p4r4_ptrmsg,d0
    bsr.w m21d_write
    movem.l (sp)+,d0-d7/a0-a6
    rts
