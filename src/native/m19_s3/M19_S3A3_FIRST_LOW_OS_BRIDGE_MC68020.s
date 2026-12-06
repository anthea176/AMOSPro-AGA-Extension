; AGA_NATIVE_MIN_CPU: MC68020
; M19 S3a.3 P4 - AMOS owner -> two-generation Intuition OS handoff.
; SOURCE-ONLY candidate: NOT wired into AP20, NOT a Lib replacement.
; Native provenance: ROOT blob c8c6b6ce12a876c71da27bcc63f6e2373090726f,
; OWNER blob 4afb73ae321fa5e45a7ec53ff6a2bc0fae1b59e3,
; SWAP blob 1bee2dee9ce845167f14382049653874490cd0b4,
; P2 helper blob 9f832fdec3d25b79dd1e5baf8c0f9981cdd88ed6.
; Caller must already own the typed named AMOS root under the public borrow,
; two immutable independent front/back bank pairs, a detached complete
; UCL (not the current UCopIns) and a permanent zeroed 60-byte P2 context.
; The public RC1 is NOT granted by P4; P2_OS only reports OS request.
; No live LOF writes, no VBeamPos deadline, no changes to channel 0.
; No FreeMem/FreeSprite nor reset of ROOT; P2_RETIRE always returns 0.
;
; Call entry +0: P4_BIND(A0=root,A1=ctx60,A2=new detached UCL,D0=1)
;   -> 1 staged / 0 refused. All other registers preserved.
; Call entry +4: P4_REQUEST(A0=ctx60,A6=IntuitionBase) -> P2_OS reply.
;   -> 1 requested, 0 refused, -211 uncertain. All others preserved.
; Call entry +8: P4_RETIRE(A0=ctx60) -> ALWAYS 0 (unconditional hold).
; Never call from IRQ or under Disable/Forbid.
;
; Root offsets from M19_S3A3_EXCLUSIVE_ROOT_MC68020.s, one named root.
P4_SESS         equ 1656
P4_PAIR         equ 1676
P4_WIT          equ 1732
P4_SWAP         equ 1796
P4_GFX          equ 1840
P4_GFX_ACTIVE   equ 34
P4_GFX_LOF      equ 50
P4_SWAP_FR     equ P4_SWAP+24
P4_SWAP_A0     equ P4_SWAP+8
P4_SWAP_A1     equ P4_SWAP+12
P4_SWAP_B0     equ P4_SWAP+16
P4_SWAP_B1     equ P4_SWAP+20
P4_CONTEXT_SZ   equ 60
P4_MIN_MODE     equ 2
P4_P2_MAGIC     equ $50324832
P4_P2_STAGED    equ 1

    bra.w P4_BIND
    bra.w P4_REQUEST
    bra.w P4_RETIRE

P4_BIND:
    movem.l d1-d7/a0-a6,-(sp)
    movea.l a0,a5
    movea.l a1,a4
    movea.l a2,a3
    tst.l a5
    beq.w p4_refuse
    tst.l a4
    beq.w p4_refuse
    tst.l a3
    beq.w p4_refuse
    cmpi.l #1,d0                ; caller-supplied epoch 1
    bne.w p4_refuse
    move.l a4,d0
    or.l a3,d0
    btst #0,d0
    bne.w p4_refuse
    ; Bind only to a currently open *owned* Intuition Screen.
    cmpi.l #P4_MIN_MODE,P4_SESS(a5)
    bne.w p4_refuse
    movea.l P4_SESS+4(a5),a6   ; Screen*
    tst.l a6
    beq.w p4_refuse
    tst.l P4_SESS+8(a5)       ; Window*
    beq.w p4_refuse
    tst.l P4_SESS+12(a5)      ; IntuitionBase*
    beq.w p4_refuse
    cmpa.l P4_PAIR+12(a5),a6
    bne.w p4_refuse
    lea 44(a6),a2             ; PUBLIC Screen.ViewPort
    cmpa.l P4_PAIR+16(a5),a2
    bne.w p4_refuse
    cmpi.l #4,P4_PAIR(a5)     ; overlay, acquired
    bne.w p4_refuse
    cmpi.l #1,P4_SWAP(a5)     ; stage1, bank B not published
    bne.w p4_refuse
    lea P4_PAIR(a5),a0
    cmpa.l P4_SWAP+4(a5),a0
    bne.w p4_refuse
    movea.l P4_PAIR+32(a5),a1
    tst.l a1
    beq.w p4_refuse
    cmpa.l 20(a2),a1          ; old UCL still attached
    bne.w p4_refuse
    cmpa.l a3,a1              ; new UCL fully independent
    beq.w p4_refuse
    movea.l P4_GFX(a5),a6
    tst.l a6
    beq.w p4_refuse
    cmpa.l P4_PAIR+4(a5),a6
    bne.w p4_refuse
    cmpi.w #40,20(a6)        ; known production Gfx version
    bcs.w p4_refuse
    move.l P4_GFX_ACTIVE(a6),d6
    beq.w p4_refuse
    cmp.l P4_WIT+16(a5),d6
    bne.w p4_refuse
    move.l P4_GFX_LOF(a6),d5
    beq.w p4_refuse
    cmp.l P4_WIT+24(a5),d5
    bne.w p4_refuse
    ; Never repurpose a previously used/uncertain P2 context.
    movea.l a4,a0
    moveq #14,d7
p4_check_zero:
    tst.l (a0)+
    bne.w p4_refuse
    dbra d7,p4_check_zero
    move.l P4_SWAP_FR(a5),d4
    cmpi.l #1,d4
    bhi.w p4_refuse
    tst.l d4
    beq.s p4_front_a
    movem.l P4_SWAP_B0(a5),d0-d3
    bra.s p4_front_pair
p4_front_a:
    movem.l P4_SWAP_A0(a5),d0-d3
p4_front_pair:
    ; D0/D1=front pair; D2/D3=back pair from exact 32B receipt.
    ; The B-first variant must swap, avoiding alias of old and new.
    tst.l d4
    beq.s p4_banks_order
    exg d0,d2
    exg d1,d3
p4_banks_order:
    tst.l d0
    beq.w p4_refuse
    tst.l d1
    beq.w p4_refuse
    tst.l d2
    beq.w p4_refuse
    tst.l d3
    beq.w p4_refuse
    move.l d0,d7
    or.l d1,d7
    or.l d2,d7
    or.l d3,d7
    btst #0,d7
    bne.w p4_refuse
    cmp.l P4_PAIR+36(a5),d0
    bne.w p4_refuse
    cmp.l P4_PAIR+40(a5),d1
    bne.w p4_refuse
    cmp.l d0,d1
    beq.w p4_refuse
    cmp.l d0,d2
    beq.w p4_refuse
    cmp.l d0,d3
    beq.w p4_refuse
    cmp.l d1,d2
    beq.w p4_refuse
    cmp.l d1,d3
    beq.w p4_refuse
    cmp.l d2,d3
    beq.w p4_refuse
    ; No side effects until ALL preconditions pass.
    move.l #P4_P2_MAGIC,(a4)
    move.l #P4_P2_STAGED,4(a4)
    move.l P4_SESS+4(a5),8(a4)
    move.l a2,12(a4)
    move.l a1,16(a4)
    move.l a3,20(a4)
    movem.l d0-d3,24(a4)
    move.l #1,40(a4)         ; held, cannot reclaim
    move.l d6,44(a4)         ; active View
    move.l d5,48(a4)         ; previous CPU LOF
    clr.l 52(a4)            ; progressive SHF precondition
    move.l #1,56(a4)        ; transaction generation
    moveq #1,d0
    bra.s p4_done
p4_refuse:
    moveq #0,d0
p4_done:
    movem.l (sp)+,d1-d7/a0-a6
    rts

P4_REQUEST:
    ; The only OS side effect is the existing validated P2_OS helper.
    ; The Intuition owner/requester and detached UCL must be provided
    ; by the public caller. Never convert D0=1 into public sprite RC1.
    bra.w P2_OS

P4_RETIRE:
    bra.w P2_RETIRE

    include "M19_S3A3_HANDOFF_P2_MC68020.s"
