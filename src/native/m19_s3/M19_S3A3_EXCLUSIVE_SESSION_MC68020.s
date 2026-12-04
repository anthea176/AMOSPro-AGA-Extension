; AGA_NATIVE_MIN_CPU: MC68020
; S3a.3 I1c private one-shot screen/window creation transaction.
; NOT linked into AP20 or public Open. Caller supplies a readable/writable
; 16-byte private receipt, exact closed runtime proof and valid Intuition
; base/capabilities as required by I1b. No writes to historical State.
; Source: I1b helper ed616f98868c071d545756bbeedd657351c24cef;
; alpha.14 legacy Open helper 2e33983bfab09db24f52b4ce5cbfdaa56e948891.
; Intuition V40 intuition.h blob 2944d7bfccf5aa1768e5b0fa0b8d2db1321d608b.
; Receipt: mode.L, Screen*.L, Window*.L, IntuitionBase*.L.
; 0 idle, 1 next-open requested, 2 created (NOT sprite overlay active),
; 3 pending (keep resources). No second logical sprite registry.
; +0 select: D0=0/1, A0 receipt. Only clean/closed, returns 1/0.
; +4 open: D0-D3 width,height,depth,ModeID; A0 receipt,A6 Intuition.
; Requires request=1; consumes on attempt, returns 1 created, 0 clean
; refusal or rollback, -211 uncertain. No classic fallback.
; +8 retry: A0 receipt,A6 same owned Intuition. ONLY pending Screen
; without Window; 1 closed, 0 refusal, -211 still pending.
; No live Window retirement here: IDCMP drain and pointer/Copper/DB
; cleanup remain in integrated lifecycle. Owner must consume receipt.
; D1-D7/A0-A6 preserved, A7 balanced on all paths.

XS_MODE equ 0
XS_SCREEN equ 4
XS_WINDOW equ 8
XS_INTUI equ 12
XS_PENDING equ 3
XS_CREATED equ 2
XS_WSCREEN equ 46

    bra.w s3s_select
    bra.w s3s_open
    bra.w s3s_retry

s3s_select:
    movem.l d1-d7/a0-a6,-(sp)
    cmpi.l #1,d0
    bhi.w s3s_refuse
    bsr.w s3s_ptr
    tst.l d5
    beq.w s3s_refuse
    cmpi.l #1,XS_MODE(a4)
    bhi.w s3s_refuse
    bsr.w s3s_empty
    tst.l d5
    beq.w s3s_refuse
    move.l d0,XS_MODE(a4)
    moveq #1,d0
    bra.w s3s_done

s3s_open:
    movem.l d1-d7/a0-a6,-(sp)
    bsr.w s3s_ptr
    tst.l d5
    beq.w s3s_refuse
    cmpi.l #1,XS_MODE(a4)
    bne.w s3s_refuse
    bsr.w s3s_empty
    tst.l d5
    beq.w s3s_refuse
    clr.l XS_MODE(a4)             ; consume one-shot, even on refusal
    moveq #1,d4
    bsr.w AGSP_S3A3_EXCLUSIVE_OPEN
    tst.l d0
    beq.w s3s_refuse
    move.l d0,XS_SCREEN(a4)
    move.l a6,XS_INTUI(a4)
    move.l #XS_PENDING,XS_MODE(a4)
    ; Match the qualified classic NewWindow ABI and input flags.
    lea -48(sp),sp
    movea.l sp,a0
    moveq #11,d5
s3s_win_clear:
    clr.l (a0)+
    dbra d5,s3s_win_clear
    move.w #320,4(sp)
    move.w #256,6(sp)
    move.l #$000c0408,10(sp)      ; ACTIVE/INACTIVE, RAWKEY, MOUSEBUTTONS
    move.l #$00031900,14(sp)      ; legacy flags, no focus contract change
    move.l XS_SCREEN(a4),30(sp)
    move.w #15,46(sp)             ; CUSTOMSCREEN
    movea.l sp,a0
    jsr -204(a6)                 ; OpenWindow(NewWindow*)
    lea 48(sp),sp
    tst.l d0
    beq.w s3s_rollback
    move.l d0,XS_WINDOW(a4)
    move.l d0,d5
    btst #0,d5
    bne.w s3s_uncertain
    addi.l #XS_WSCREEN+3,d5
    bcs.w s3s_uncertain
    movea.l d0,a0
    move.l XS_SCREEN(a4),d5
    cmp.l XS_WSCREEN(a0),d5
    bne.w s3s_uncertain          ; retain both; never close foreign window
    move.l #XS_CREATED,XS_MODE(a4)
    moveq #1,d0
    bra.w s3s_done

s3s_rollback:
    bsr.w s3s_close_screen
    tst.l d0
    bmi.w s3s_done
    bra.w s3s_refuse              ; clean failed Open

s3s_retry:
    movem.l d1-d7/a0-a6,-(sp)
    bsr.w s3s_ptr
    tst.l d5
    beq.w s3s_refuse
    cmpi.l #XS_PENDING,XS_MODE(a4)
    bne.w s3s_refuse
    tst.l XS_WINDOW(a4)
    bne.w s3s_refuse
    tst.l XS_SCREEN(a4)
    beq.w s3s_refuse
    move.l a6,d5
    beq.w s3s_refuse
    btst #0,d5
    bne.w s3s_refuse
    cmp.l XS_INTUI(a4),d5
    bne.w s3s_refuse
    ; Caller must still own the original live library and Screen receipt.
    bsr.w s3s_close_screen
    bra.w s3s_done

s3s_close_screen:
    movea.l XS_SCREEN(a4),a0
    jsr -66(a6)                  ; CloseScreen BOOL, as in P5c
    tst.l d0
    beq.w s3s_close_no
    clr.l XS_SCREEN(a4)
    clr.l XS_WINDOW(a4)
    clr.l XS_INTUI(a4)
    clr.l XS_MODE(a4)
    moveq #1,d0
    rts
s3s_close_no:
    move.l #-211,d0
    rts

s3s_ptr:
    move.l a0,d5
    beq.w s3s_ptr_no
    btst #0,d5
    bne.w s3s_ptr_no
    addi.l #15,d5
    bcs.w s3s_ptr_no
    movea.l a0,a4
    moveq #1,d5
    rts
s3s_ptr_no:
    moveq #0,d5
    rts

s3s_empty:
    move.l XS_SCREEN(a4),d5
    or.l XS_WINDOW(a4),d5
    or.l XS_INTUI(a4),d5
    bne.w s3s_ptr_no
    moveq #1,d5
    rts

s3s_uncertain:
    move.l #-211,d0
    bra.w s3s_done
s3s_refuse:
    moveq #0,d0
s3s_done:
    movem.l (sp)+,d1-d7/a0-a6
    rts

    include "M19_S3A3_EXCLUSIVE_OPEN_MC68020.s"
