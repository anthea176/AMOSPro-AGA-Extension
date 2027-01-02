; AGA_NATIVE_MIN_CPU: MC68020
; Public AP20 bridge. Anchor offset follows frozen alpha.35 group146 State.
; Context allocated MEMF_PUBLIC|CLEAR, retained on uncertain OS teardown.
; No new AMOS A5 slots. Old State remains entirely single-PF.
    ifd M21_DPF_PAD
    ifd HWARF_DPF2A_R3
    ifd HWARF_DPF2B
    ifd HWARF_DPF2E
    ifd HWARF_DPF2F
    ifd HWARF_DPF_SCROLL
    ifd M21_G4B1
    ifd M21_G5B1
    ifd M21_G5B2
    ifd M21_G5B3A
    ifd M21_G5B3B1
    ifd M21_G5B3B2
    ifd M21_G5B3C2
    ifd M21_G5C2P
M21_CTX_SIZE equ 8340
    else
M21_CTX_SIZE equ 8332
    endc
    else
M21_CTX_SIZE equ 8324
    endc
    else
M21_CTX_SIZE equ 4164
    endc
    else
M21_CTX_SIZE equ 4100
    endc
    else
M21_CTX_SIZE equ 3056
    endc
    else
M21_CTX_SIZE equ 2908  ; 860-byte owner + 64 x 32 byte CPU-only slots
    endc
    else
M21_CTX_SIZE equ 860
    endc
    else
M21_CTX_SIZE equ 848
    endc
    else
M21_CTX_SIZE equ 744
    endc
    else
M21_CTX_SIZE equ 672
    endc
    else
M21_CTX_SIZE equ 632
    endc
M21_BOB_BASE equ 624
M21_BOB_USED equ 628
    else
M21_CTX_SIZE equ 624
    endc
    else
M21_CTX_SIZE equ 584
    endc
M21_LOG1 equ 572
M21_LOG2 equ 576
    else
M21_CTX_SIZE equ 576
    endif
M21_ROUTE equ 540
M21_INTUI equ 544
M21_GFX equ 548
M21_AMOS equ 552
M21_END1 equ 556
M21_END2 equ 560
M21_ANCHOR equ 64926

    ifd HWARF_DPF2B
    include "hwarf_dpf_bob_symbols.inc"
    endc
    bra.w m21_public_open
    bra.w m21_public_select

; Resolver from gated old AP20 groups. Stack layout as original V2 dispatcher.
; Generated complete key -> target table; unknown/private offsets fall back.
m21_public_route:
    lea m21_routes(pc),a0
m21_public_lookup:
    tst.l (a0)
    beq.s m21_public_route_out
    cmp.l (a0),d0
    beq.s m21_public_route_found
    addq.l #8,a0
    bra.s m21_public_lookup
m21_public_route_found:
    move.l 4(a0),d0
    lea m21_routes(pc),a0
    adda.l d0,a0
    move.l a0,8(sp)
m21_public_route_out:
    movem.l (sp)+,d0/a0
    rts

; New Open uses D3 full candidate ModeID, A3 col2,col1,H,W.
m21_public_open:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    move.l d3,d7
    move.l (a3)+,d0
    bsr.w m21_public_depth
    move.l d0,d6
    move.l (a3)+,d0
    bsr.w m21_public_depth
    move.l d0,d5
    move.l (a3)+,d4
    move.l (a3)+,d3
    tst.l d5
    beq.w m21_public_fail
    tst.l d6
    beq.w m21_public_fail
    ; A5 owner State must exist, single-PF closed, no prior DPF.
    movea.l 456(a5),a4
    move.l a4,d0
    cmpi.l #4096,d0
    blo.w m21_public_fail
    btst #0,d0
    bne.w m21_public_fail
    tst.l (a4)
    bne.w m21_public_fail
    tst.l M21_ANCHOR(a4)
    bne.w m21_public_fail
    ; Original End callbacks must still be the known alpha.35 pair.
    lea -$168(a4),a2
    cmpa.l 460(a5),a2
    bne.w m21_public_fail
    cmpa.l 464(a5),a2
    bne.w m21_public_fail
    cmpi.l #$48e7fffe,(a2)
    bne.w m21_public_fail
    cmpi.l #$246d01c8,4(a2)
    bne.w m21_public_fail
    cmpi.l #$60000978,8(a2)
    bne.w m21_public_fail
    movea.l 4.w,a6
    cmpi.w #39,20(a6)
    blo.w m21_public_fail
    cmpi.w #552,16(a6)
    blo.w m21_public_fail
    btst #1,297(a6)
    beq.w m21_public_fail
    move.l d3,-(sp)                  ; W (OS may clobber only d0/d1/a0/a1)
    move.l #M21_CTX_SIZE,d0
    move.l #$10001,d1
    jsr -198(a6)                     ; AllocMem
    move.l (sp)+,d3
    tst.l d0
    beq.w m21_public_fail
    movea.l d0,a2
    move.l d3,36(a2)
    move.l d3,48(a2)
    move.l d4,40(a2)
    move.l d4,52(a2)
    ifd M21_DPF_PAD
    ; AGA DPF physical slots alternate PF1/PF2. Use equal physical
    ; depths, but retain the requested local pen limits independently.
    move.l d5,M21_LOG1(a2)
    move.l d6,M21_LOG2(a2)
    cmp.l d5,d6
    bls.s m21_public_pad_pf2
    move.l d6,d5
m21_public_pad_pf2:
    move.l d5,d6
    endif
    move.l d5,44(a2)
    move.l d6,56(a2)
    move.l d7,60(a2)
    andi.l #$fffffbbf,d7             ; derive legacy standard ID, core checks both
    move.l d7,32(a2)
    move.l a5,M21_AMOS(a2)
    move.l 460(a5),M21_END1(a2)
    move.l 464(a5),M21_END2(a2)
    lea m21_public_route(pc),a0
    move.l a0,M21_ROUTE(a2)
    lea m21_public_intui(pc),a1
    moveq #39,d0
    jsr -552(a6)
    move.l d0,M21_INTUI(a2)
    beq.s m21_public_open_discard
    lea m21_public_gfx(pc),a1
    moveq #39,d0
    jsr -552(a6)
    move.l d0,M21_GFX(a2)
    beq.s m21_public_open_discard
    ; Arm hooks and publish anchor BEFORE any OS display allocation.
    lea m21_public_end(pc),a0
    move.l a0,460(a5)
    move.l a0,464(a5)
    move.l a2,M21_ANCHOR(a4)
    movea.l a5,a4                     ; original AMOS A5
    movea.l M21_INTUI(a2),a5
    movea.l M21_GFX(a2),a6
    movea.l a2,a0
    bsr.w M21A36_OWNER_OPEN
    movea.l a4,a5
    cmpi.l #1,d0
    beq.s m21_public_open_ok
    ; Retry only on explicit Close if anything remains owned.
    tst.l (a2)
    bne.w m21_public_fail
    tst.l 180(a2)
    bne.w m21_public_fail
    movea.l a2,a0
    bsr.w m21_public_retire
    bra.w m21_public_fail
m21_public_open_ok:
    moveq #1,d3
    bra.w m21_public_return
m21_public_open_discard:
    movea.l a2,a0
    bsr.w m21_public_free
    bra.w m21_public_fail

; Convert exactly 2/4/8/16 colors to 1..4 planes.
m21_public_depth:
    cmpi.l #2,d0
    beq.s m21_public_one
    cmpi.l #4,d0
    beq.s m21_public_two
    cmpi.l #8,d0
    beq.s m21_public_three
    cmpi.l #16,d0
    beq.s m21_public_four
    moveq #0,d0
    rts
m21_public_one:
    moveq #1,d0
    rts
m21_public_two:
    moveq #2,d0
    rts
m21_public_three:
    moveq #3,d0
    rts
m21_public_four:
    moveq #4,d0
    rts

; Resolve live context, check matching AMOS owner. Returns A0 or NULL.
m21_public_ctx:
    movea.l 456(a5),a0
    cmpa.w #0,a0
    beq.s m21_public_ctx_no
    movea.l M21_ANCHOR(a0),a0
    cmpa.w #0,a0
    beq.s m21_public_ctx_no
    cmpa.l M21_AMOS(a0),a5
    beq.s m21_public_ctx_out
m21_public_ctx_no:
    suba.l a0,a0
m21_public_ctx_out:
    rts

m21_public_select:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    bne.s m21_public_select_dp
    ; With an existing single playfield only PF1 is meaningful.
    movea.l 456(a5),a0
    cmpa.w #0,a0
    beq.w m21_public_fail
    tst.l (a0)
    beq.w m21_public_fail
    cmpi.l #1,d3
    bne.w m21_public_fail
    moveq #1,d3
    bra.w m21_public_return
m21_public_select_dp:
    movea.l M21_GFX(a0),a6
    bsr.w M21A36_DRAW_SELECT
    bra.w m21_public_return

; Public wrappers preserve AMOS A5 and original A0/A6. Route resolver only
; sends these when DPF anchor was nonzero. Fail closed even during rollback.
m21_public_db:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    ifd M21_DB_DIAG
    beq.w m21_public_db_noctx
    else
    beq.w m21_public_fail
    endc
    cmpi.l #3,(a0)
    ifd M21_DB_DIAG
    bne.w m21_public_db_badstate
    else
    bne.w m21_public_fail
    endc
    movea.l M21_INTUI(a0),a5
    movea.l M21_GFX(a0),a6
    bsr.w M21A36_DB_OPEN
    ifd M21_DB_DIAG
    ; Only the isolated R2 diagnostic build returns a negative trace.
    ; Native return/ownership and production 1/0 API remain unchanged.
    cmpi.l #1,d0
    beq.s m21_public_db_success
    move.l 564(a0),d3
    mulu.w #1000,d3
    add.l 568(a0),d3
    cmpi.l #-211,d0
    bne.s m21_public_db_diag_out
    addi.l #1000000,d3
m21_public_db_diag_out:
    neg.l d3
    bra.w m21_public_return
m21_public_db_noctx:
    moveq #-1,d3
    bra.w m21_public_return
m21_public_db_badstate:
    moveq #-2,d3
    bra.w m21_public_return
m21_public_db_success:
    endc
    bra.s m21_public_db_return
m21_public_swap:
    movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(sp)
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    beq.w m21_public_fail
    cmpi.l #3,(a0)
    bne.w m21_public_fail
    movea.l M21_INTUI(a0),a5
    movea.l M21_GFX(a0),a6
    bsr.w M21A36_DB_SWAP
    ifd HWARF_DPF_SCROLL
    cmpi.l #1,d0
    beq.s m21_scroll_swap_ok
    move.l a4,-(sp)
    movea.l a0,a4
    bsr.w sc_stop_owner
    movea.l (sp)+,a4
m21_scroll_swap_ok:
    endc
    ifd HWARF_DPF2D
    ; Private profiling build ONLY: successful DPF Swap carries samples.
    ; 0 remains failure, 1 means success but sample invalid.
    cmpi.l #1,d0
    bne.w m21_public_fail
    move.l M21DB_PROFILE(a0),d3
    bmi.s m21_public_db_return
    ori.l #$40000000,d3
    bra.w m21_public_return
    endc
m21_public_db_return:
    cmpi.l #1,d0
    bne.w m21_public_fail
    moveq #1,d3
    bra.w m21_public_return
m21_public_fail:
    moveq #0,d3
m21_public_return:
    movem.l (sp)+,d0-d1/d4-d7/a0-a2/a4-a6
    moveq #0,d2
    rts

; Explicit Close (instruction) and End callback. Close keeps original
; registers and A3. End invokes original only once successful teardown.
m21_public_close:
    movem.l d0-d7/a0-a6,-(sp)
    bsr.w m21_public_close_once
    movem.l (sp)+,d0-d7/a0-a6
    rts
m21_public_end:
    movem.l d0-d7/a0-a6,-(sp)
    bsr.w m21_public_close_once
    cmpi.l #1,d0
    bne.s m21_public_end_done
    ; retire restored the legacy callback slots. Original End gets original
    ; register set, not our OS scratch registers.
    movem.l (sp)+,d0-d7/a0-a6
    move.l 460(a5),-(sp)
    rts
m21_public_end_done:
    movem.l (sp)+,d0-d7/a0-a6
    rts

m21_public_close_once:
    bsr.w m21_public_ctx
    cmpa.w #0,a0
    beq.s m21_public_close_no
    movea.l a0,a2
    ifd HWARF_DPF_SCROLL
    movea.l a2,a4
    bsr.w sc_stop_owner
    movea.l a2,a0
    endc
    ifd HWARF_DPF2B
    tst.l M21_BOB_USED(a2)
    beq.s m21_public_close_no_bob
    movea.l M21_GFX(a2),a4
    movea.l M21_BOB_BASE(a2),a0
    jsr DPF_BOB_P2B_CLOSE_ENTRY(a0)
    tst.l d3
    beq.s m21_public_close_no
    clr.l M21_BOB_USED(a2)
m21_public_close_no_bob:
    movea.l a2,a0
    endc
    movea.l a5,a4
    movea.l M21_INTUI(a2),a5
    movea.l M21_GFX(a2),a6
    bsr.w M21A36_OWNER_CLOSE
    movea.l a4,a5
    cmpi.l #1,d0
    bne.s m21_public_close_no
    movea.l a2,a0
    bsr.w m21_public_retire
    moveq #1,d0
    rts
m21_public_close_no:
    moveq #0,d0
    rts

; A0 context, A5 restored AMOS. Only called for clean, fully retired owner.
m21_public_retire:
    movea.l 456(a5),a1
    clr.l M21_ANCHOR(a1)
    move.l M21_END1(a0),460(a5)
    move.l M21_END2(a0),464(a5)
m21_public_free:
    ifd M21_G4B2
    ifd M21_G5B2
    ifd M21_G5B3B2
    bsr.l g5b3b2_free_prepare
    else
    bsr.l g5b2_free_prepare
    endc
    else
    bsr.l g4b2_free_prepare      ; exact 6-byte hook
    endc
    else
    ifd M21_G4B1
    bsr.l g4b_free_prepare       ; exactly replaces 6 bytes; A2=context,A6=Exec
    else
    movea.l a0,a2
    movea.l 4.w,a6
    endc
    endc
    movea.l M21_GFX(a2),a1
    cmpa.w #0,a1
    beq.s m21_public_free_intui
    jsr -414(a6)
m21_public_free_intui:
    movea.l M21_INTUI(a2),a1
    cmpa.w #0,a1
    beq.s m21_public_free_mem
    jsr -414(a6)
m21_public_free_mem:
    movea.l a2,a1
    move.l #M21_CTX_SIZE,d0
    jsr -210(a6)
    rts

; Route wrappers generated from approved public adapters, and exact
; parameter-count refusal handlers for all other public commands.
    include "m21_public_routes.inc"
m21_public_intui: dc.b "intuition.library",0
m21_public_gfx: dc.b "graphics.library",0
    even

; Same private core used at previous gate; no standalone test code.
    include "M21_ALPHA36_CORE_MC68020.s"
    include "M21_ALPHA36_OWNER_MC68020.s"
    include "M21_ALPHA36_DB_MC68020.s"
    include "M21_ALPHA36_DRAW_MC68020.s"
