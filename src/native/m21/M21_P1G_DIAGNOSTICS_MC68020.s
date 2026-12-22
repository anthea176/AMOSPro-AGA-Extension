; AGA_NATIVE_MIN_CPU: MC68020
; P1g diagnostic-only code: no new allocations, palette readback,
; memory samples in process context. D7 CLI status preserved.
; Exec.AvailMem -216, D1 requirements MEMF_CHIP=2 / MEMF_FAST=4.
; Values are snapshots, not proof of no leak (multitasking).
; VideoControl GET mutates its TagItems, recreate each cycle.

m21g_reset_palette:
    ; Called only in state 0, after full prior close, no live palette.
    move.l #$80000026,m21e_get_tags
    clr.l m21e_get_tags+4
    move.l #$80000027,m21e_get_tags+8
    clr.l m21e_get_tags+12
    move.l #$80000039,m21e_get_tags+16
    clr.l m21e_get_tags+20
    clr.l m21e_set_tags+4
    move.l #16,m21e_set_tags+12
    clr.l m21e_cm
    clr.l m21e_cm_count
    clr.l m21e_old_pf1
    clr.l m21e_old_pf2
    clr.l m21e_old_fulltag
    clr.l m21e_setup_result
    rts

; Read public bases again AFTER rebuild and BEFORE LoadRGB32.
; Refuse mismatched bounds/identity or ignored SET. P1d then restores
; and detaches, never continues animation or frees an attached bitmap.
m21g_verify_palette:
    movem.l d2-d7/a2-a6,-(sp)
    moveq #0,d2
    movea.l m21d_context+12,a0
    movea.l 4(a0),a0
    move.l a0,d0
    beq.w m21g_verify_done
    cmp.l m21e_cm,d0
    bne.w m21g_verify_done
    cmpi.w #256,2(a0)
    bcs.w m21g_verify_done
    lea m21g_get_tags,a1
    move.l #$80000026,(a1)
    clr.l 4(a1)
    move.l #$80000027,8(a1)
    clr.l 12(a1)
    move.l #$80000039,16(a1)
    clr.l 20(a1)
    movea.l m21d_gfxbase,a6
    jsr -708(a6)
    tst.l d0
    bne.s m21g_verify_done
    cmpi.l #$8000002a,m21g_get_tags
    bne.s m21g_verify_done
    cmpi.l #$8000002b,m21g_get_tags+8
    bne.s m21g_verify_done
    cmpi.l #$80000038,m21g_get_tags+16
    bne.s m21g_verify_done
    tst.l m21g_get_tags+20
    beq.s m21g_verify_done
    move.l m21g_get_tags+4,d0
    cmp.l m21e_set_tags+4,d0
    bne.s m21g_verify_done
    move.l m21g_get_tags+12,d0
    cmp.l m21e_set_tags+12,d0
    bne.s m21g_verify_done
    moveq #1,d2
m21g_verify_done:
    move.l d2,d0
    lea m21g_read_hex,a1
    bsr.w m21d_hex8
    lea m21g_read_msg,a0
    move.l #m21g_read_end-m21g_read_msg,d0
    bsr.w m21d_write
    move.l d2,d0
    movem.l (sp)+,d2-d7/a2-a6
    rts

m21g_memory:
    movem.l d2-d7/a2-a6,-(sp)
    movea.l $0004.w,a6
    moveq #2,d1
    jsr -216(a6)
    lea m21g_mem_chip,a1
    bsr.w m21d_hex8
    moveq #4,d1
    jsr -216(a6)
    lea m21g_mem_fast,a1
    bsr.w m21d_hex8
    move.l m21g_cycle,d0
    lea m21g_mem_cycle,a1
    bsr.w m21d_hex8
    lea m21g_mem_msg,a0
    move.l #m21g_mem_end-m21g_mem_msg,d0
    bsr.w m21d_write
    movem.l (sp)+,d2-d7/a2-a6
    rts
