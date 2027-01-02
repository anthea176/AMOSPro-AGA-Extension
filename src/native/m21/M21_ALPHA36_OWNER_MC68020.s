; AGA_NATIVE_MIN_CPU: MC68020
; Alpha.36 production owner: P1b/P1c + P2a + R5 DB. All caller-owned
; context, no static references. A0 pinned zero-initialized context >=540
; bytes, A5 pinned Intuition V39+, A6 pinned Gfx V39+, serialized owner.
; OPEN input request already at P1b +32..+60. CLOSE does NOT free context
; or libraries. D0=1/0/-211, D1 reason. -211 means retain EVERYTHING
; still owned and retry CLOSE; no optimistic grant after failure.
; Palette SET: D0 local pen, D1 packed 00RRGGBB; GET: D0 local pen.
; Both use selected PF, SET returns 1/0; GET returns RGB24/-1.
; All public native helpers preserve D2-D7/A0-A6.
; Source: P1g readback protocol and R5 PASS; NDK graphics.library
; VideoControl -708, LoadRGB32 -882, GetRGB32 -900, GetBitMapAttr -960.
; Owner fields:
M21O_TSTATE     equ 96
M21O_GEN        equ 100
M21O_PF         equ 104
M21O_DESC1      equ 108
M21O_DESC2      equ 144
M21O_SAFE1      equ 140
M21O_SAFE2      equ 176
M21O_DBSTATE    equ 180
M21O_CM         equ 512
M21O_OLD1       equ 516
M21O_OLD2       equ 520
M21O_OLDFULL    equ 524
M21O_EXPECT1    equ 528
M21O_EXPECT2    equ 532
M21O_CHANGED    equ 536

M21A36_OWNER_OPEN:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    bsr.w m21o_valid
    tst.l d0
    beq.w m21o_invalid
    tst.l (a4)
    bne.w m21o_invalid
    tst.l M21O_CHANGED(a4)
    bne.w m21o_invalid
    tst.l M21O_DBSTATE(a4)
    bne.w m21o_invalid
    tst.l M21O_TSTATE(a4)
    bne.w m21o_invalid
    ; AGA palette base 16 needs both physical AGA chips even in 2+2.
    ; ECS legacy fixed bank 8 is not a production alpha.36 path.
    moveq #0,d0
    move.b 236(a6),d0
    andi.b #$0c,d0
    cmpi.b #$0c,d0
    bne.w m21o_invalid
    bsr.w M21A36_MODE
    tst.l d0
    beq.w m21o_out
    bsr.w M21B_PREPARE
    cmpi.l #1,d0
    bne.w m21o_out
    ; Prepare owns standard Screen and detached PF2; descriptor grants=0
    ; throughout. Palette bases must be set BEFORE first MakeScreen.
    bsr.w m21o_palette_setup
    tst.l d0
    beq.s m21o_open_rollback
    ifd M21_G5C2P
    bsr.l g5p_setup
    tst.l d0
    beq.w m21o_open_rollback
    endc
    bsr.w m21o_bind
    tst.l d0
    beq.s m21o_open_rollback
    ifd M21_DPF_PAD
    ; Before attach, validate distinct physical planes and zero padding.
    lea M21O_DESC1(a4),a2
    lea M21O_DESC2(a4),a3
    bsr.w m21db_disjoint
    tst.l d0
    beq.s m21o_open_rollback
    move.l M21_LOG1(a4),d0
    bsr.w m21r3_clear_padding
    tst.l d0
    beq.s m21o_open_rollback
    lea M21O_DESC2(a4),a2
    move.l M21_LOG2(a4),d0
    bsr.w m21r3_clear_padding
    tst.l d0
    beq.s m21o_open_rollback
    endif
    movea.l a4,a0
    bsr.w M21C_ATTACH
    cmpi.l #1,d0
    bne.s m21o_open_rollback
    bsr.w M21A36_PALETTE_VERIFY
    tst.l d0
    beq.s m21o_open_rollback
    ifd M21_G5C2P
    bsr.l g5p_verify
    tst.l d0
    beq.w m21o_open_rollback
    endc
    moveq #1,d0
    move.l #3,M21O_CHANGED(a4)  ; bit 1 palette API authorized
    move.l d0,M21O_TSTATE(a4)    ; publish draw context only now
    moveq #0,d1
    bra.w m21o_out
m21o_open_rollback:
    movea.l a4,a0
    bsr.w M21A36_OWNER_CLOSE
    cmpi.l #1,d0
    bne.w m21o_uncertain
    moveq #0,d0
    moveq #2,d1
    bra.w m21o_out

M21A36_OWNER_CLOSE:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    bsr.w m21o_valid
    tst.l d0
    beq.w m21o_invalid
    andi.l #1,M21O_CHANGED(a4)  ; revoke palette API, retain restore obligation
    clr.l M21O_SAFE1(a4)
    clr.l M21O_SAFE2(a4)
    ; DB_CLOSE requires the original live P2a descriptors while retiring
    ; ScreenBuffers. It is an idempotent no-op if no DB was opened.
    movea.l a4,a0
    bsr.w M21A36_DB_CLOSE
    cmpi.l #1,d0
    bne.w m21o_uncertain
    clr.l M21O_SAFE1(a4)
    clr.l M21O_SAFE2(a4)
    move.l #2,M21O_TSTATE(a4)
    ifd M21_G5C2P
    bsr.l g5p_restore
    tst.l d0
    beq.w m21o_uncertain
    endc
    bsr.w m21o_palette_restore
    tst.l d0
    beq.w m21o_uncertain
    move.l (a4),d0
    cmpi.l #3,d0
    beq.s m21o_detach
    cmpi.l #4,d0
    bne.s m21o_close_prepared
m21o_detach:
    movea.l a4,a0
    bsr.w M21C_DETACH
    cmpi.l #1,d0
    bne.w m21o_uncertain
m21o_close_prepared:
    tst.l (a4)
    beq.s m21o_release
    movea.l a4,a0
    bsr.w M21B_CLOSE
    cmpi.l #1,d0
    bne.w m21o_uncertain
m21o_release:
    ; Alternate PF2 may have been displayed before original was restored.
    ; Free it only AFTER actual successful close/state0; caller retains
    ; context/libraries if DB_RELEASE fails (can retry without screen).
    movea.l a4,a0
    bsr.w M21A36_DB_RELEASE
    cmpi.l #1,d0
    bne.w m21o_uncertain
    clr.l M21O_TSTATE(a4)
    clr.l M21O_PF(a4)
    lea M21O_DESC1(a4),a2
    moveq #17,d0
m21o_retire_desc:
    clr.l (a2)+
    dbf d0,m21o_retire_desc
    lea M21O_CM(a4),a2
    moveq #6,d0
m21o_retire_palette:
    clr.l (a2)+
    dbf d0,m21o_retire_palette
    moveq #1,d0
    moveq #0,d1
    bra.s m21o_out
m21o_uncertain:
    clr.l M21O_SAFE1(a4)
    clr.l M21O_SAFE2(a4)
    move.l #2,M21O_TSTATE(a4)   ; no Select or draw until successful Close
    move.l #-211,d0
    moveq #3,d1
    bra.s m21o_out
m21o_invalid:
    moveq #0,d0
    moveq #1,d1
m21o_out:
    movem.l (sp)+,d2-d7/a0-a6
    rts

; Guard only ABI/pointer shape; provenance is caller ownership.
m21o_valid:
    moveq #0,d0
    move.l a4,d1
    cmpi.l #4096,d1
    blo.s m21o_valid_out
    btst #0,d1
    bne.s m21o_valid_out
    move.l a5,d1
    cmpi.l #4096,d1
    blo.s m21o_valid_out
    btst #0,d1
    bne.s m21o_valid_out
    move.l a6,d1
    cmpi.l #4096,d1
    blo.s m21o_valid_out
    btst #0,d1
    bne.s m21o_valid_out
    cmpi.w #39,20(a5)
    blo.s m21o_valid_out
    cmpi.w #612,16(a5)
    blo.s m21o_valid_out
    cmpi.w #39,20(a6)
    blo.s m21o_valid_out
    cmpi.w #960,16(a6)
    blo.s m21o_valid_out
    moveq #1,d0
m21o_valid_out:
    rts

; Bind original PF1/PF2 only after prepared ownership verified. Standard
; non-interleaved physical layout, exact independent depths, capacity from
; actual Rows*BytesPerRow. No grant: owner/DB must first guarantee Safe.
m21o_bind:
    cmpi.l #1,(a4)
    bne.w m21o_bind_no
    movea.l 12(a4),a2
    move.l a2,d0
    beq.w m21o_bind_no
    movea.l 16(a4),a3
    move.l a3,d0
    beq.w m21o_bind_no
    cmp.l 36(a2),d0
    bne.w m21o_bind_no
    tst.l (a3)
    bne.w m21o_bind_no
    movea.l 4(a3),a3
    move.l a3,d0
    beq.w m21o_bind_no
    cmp.l 8(a4),d0
    beq.w m21o_bind_no
    move.l M21O_GEN(a4),d7
    addq.l #1,d7
    beq.w m21o_bind_no
    lea M21O_DESC1(a4),a2
    move.l 44(a4),d6
    bsr.s m21o_descriptor
    tst.l d0
    beq.w m21o_bind_no
    lea M21O_DESC2(a4),a2
    movea.l 8(a4),a3
    move.l 56(a4),d6
    bsr.s m21o_descriptor
    tst.l d0
    beq.s m21o_bind_no
    move.l M21O_DESC2+16(a4),d0
    cmp.l 92(a4),d0
    bne.s m21o_bind_no
    lsl.l #3,d0
    cmp.l 48(a4),d0
    blo.s m21o_bind_no
    move.l M21O_DESC2+20(a4),d0
    cmp.l 52(a4),d0
    blo.s m21o_bind_no
    move.l d7,M21O_GEN(a4)
    move.l #1,M21O_PF(a4)
    moveq #1,d0
    rts
m21o_bind_no:
    moveq #0,d0
    rts
m21o_descriptor:
    move.l a3,d0
    cmpi.l #4096,d0
    blo.w m21o_desc_no
    btst #0,d0
    bne.w m21o_desc_no
    movea.l a3,a0
    moveq #12,d1
    jsr -960(a6)
    andi.l #14,d0
    cmpi.l #10,d0
    bne.w m21o_desc_no
    movea.l a3,a0
    moveq #4,d1
    jsr -960(a6)
    cmp.l d6,d0
    bne.w m21o_desc_no
    cmp.b 5(a3),d0
    bne.w m21o_desc_no
    movea.l a3,a0
    moveq #8,d1
    jsr -960(a6)
    cmp.l 36(a4),d0
    blo.w m21o_desc_no
    movea.l a3,a0
    moveq #0,d1
    jsr -960(a6)
    cmp.l 40(a4),d0
    blo.w m21o_desc_no
    moveq #0,d2
    move.w 2(a3),d2
    cmp.l d2,d0
    bne.w m21o_desc_no
    moveq #0,d3
    move.w (a3),d3
    beq.s m21o_desc_no
    btst #0,d3
    bne.s m21o_desc_no
    move.l d3,d0
    lsl.l #3,d0
    cmp.l 36(a4),d0
    blo.s m21o_desc_no
    move.l a3,(a2)
    move.l 36(a4),4(a2)
    move.l 40(a4),8(a2)
    move.l d6,12(a2)
    move.l d3,16(a2)
    move.l d2,20(a2)
    mulu.w d3,d2
    move.l d2,24(a2)
    move.l d7,28(a2)
    clr.l 32(a2)
    moveq #1,d0
    rts
m21o_desc_no:
    moveq #0,d0
    rts

; Resolve and validate private ViewPort/ColorMap from our Screen.
; Return A0 ColorMap, A2 ViewPort, D0=1/0. If pinned CM nonzero, identity
; must match. Never allow FullPalette with less than 256 entries.
m21o_cm:
    moveq #0,d0
    move.l 4(a4),d1
    beq.s m21o_cm_out
    addi.l #44,d1
    cmp.l 12(a4),d1
    bne.s m21o_cm_out
    movea.l d1,a2
    move.l 4(a2),d1
    cmpi.l #4096,d1
    blo.s m21o_cm_out
    btst #0,d1
    bne.s m21o_cm_out
    tst.l M21O_CM(a4)
    beq.s m21o_cm_unpinned
    cmp.l M21O_CM(a4),d1
    bne.s m21o_cm_out
m21o_cm_unpinned:
    movea.l d1,a0
    cmpi.w #256,2(a0)
    blo.s m21o_cm_out
    moveq #1,d0
m21o_cm_out:
    rts

; A1 writable 32-byte caller stack area. VideoControl GET mutates tags;
; reset every item and validate returned tag IDs. D0=1/0.
m21o_palette_get_tags:
    move.l #$80000026,(a1)
    clr.l 4(a1)
    move.l #$80000027,8(a1)
    clr.l 12(a1)
    move.l #$80000039,16(a1)
    clr.l 20(a1)
    clr.l 24(a1)
    clr.l 28(a1)
    move.l a1,-(sp)
    jsr -708(a6)
    movea.l (sp)+,a1
    tst.l d0
    bne.s m21o_tags_no
    cmpi.l #$8000002a,(a1)
    bne.s m21o_tags_no
    cmpi.l #$8000002b,8(a1)
    bne.s m21o_tags_no
    cmpi.l #$80000038,16(a1)
    beq.s m21o_tags_yes
    cmpi.l #$8000003a,16(a1)
    bne.s m21o_tags_no
m21o_tags_yes:
    moveq #1,d0
    rts
m21o_tags_no:
    moveq #0,d0
    rts

; Mirror R5's observed V40 8/0 versus alternate 0/8 mapping. Preserve
; original raw bases and fullpalette. Reject unknown layouts, not guess.
m21o_palette_setup:
    bsr.w m21o_cm
    tst.l d0
    beq.w m21o_setup_fail
    move.l a0,M21O_CM(a4)
    lea -32(sp),sp
    movea.l sp,a1
    bsr.w m21o_palette_get_tags
    tst.l d0
    beq.w m21o_setup_frame_fail
    move.l 4(a1),d2
    move.l 12(a1),d3
    move.l 16(a1),d4
    cmpi.l #$80000038,d4
    bne.s m21o_full_saved
    tst.l 20(a1)
    bne.s m21o_full_saved
    move.l #$8000003a,d4        ; V40 GET may return SET with data=0
m21o_full_saved:
    tst.l d2
    bne.s m21o_swapped_base
    cmpi.l #8,d3
    bne.s m21o_setup_frame_fail
    clr.l M21O_EXPECT1(a4)
    move.l #16,M21O_EXPECT2(a4)
    bra.s m21o_palette_save
m21o_swapped_base:
    cmpi.l #8,d2
    bne.s m21o_setup_frame_fail
    tst.l d3
    bne.s m21o_setup_frame_fail
    move.l #16,M21O_EXPECT1(a4)
    clr.l M21O_EXPECT2(a4)
m21o_palette_save:
    move.l d2,M21O_OLD1(a4)
    move.l d3,M21O_OLD2(a4)
    move.l d4,M21O_OLDFULL(a4)
    move.l M21O_EXPECT1(a4),4(a1)
    move.l M21O_EXPECT2(a4),12(a1)
    move.l #$80000038,16(a1)
    clr.l 20(a1)
    move.l #1,M21O_CHANGED(a4)  ; even partial SET must be rolled back
    movea.l M21O_CM(a4),a0
    jsr -708(a6)
    lea 32(sp),sp
    tst.l d0
    bne.s m21o_setup_fail
    moveq #1,d0
    rts
m21o_setup_frame_fail:
    lea 32(sp),sp
m21o_setup_fail:
    moveq #0,d0
    rts

; Restore original settings BEFORE P1c DETACH. If SET fails, retain
; screen, CM and all allocations; retry must not dereference stale CM.
m21o_palette_restore:
    tst.l M21O_CHANGED(a4)
    beq.w m21o_restore_yes
    bsr.w m21o_cm
    tst.l d0
    beq.w m21o_restore_no
    lea -32(sp),sp
    movea.l sp,a1
    move.l #$8000002a,(a1)
    move.l M21O_OLD1(a4),4(a1)
    move.l #$8000002b,8(a1)
    move.l M21O_OLD2(a4),12(a1)
    move.l M21O_OLDFULL(a4),16(a1)
    clr.l 20(a1)
    clr.l 24(a1)
    clr.l 28(a1)
    jsr -708(a6)
    tst.l d0
    bne.s m21o_restore_frame_no
    ; A nominal successful SET can be ignored; verify the saved raw bases
    ; and normalized FULLPALETTE state before releasing the screen.
    movea.l M21O_CM(a4),a0
    movea.l sp,a1
    bsr.w m21o_palette_get_tags
    tst.l d0
    beq.s m21o_restore_frame_no
    move.l 4(a1),d0
    cmp.l M21O_OLD1(a4),d0
    bne.s m21o_restore_frame_no
    move.l 12(a1),d0
    cmp.l M21O_OLD2(a4),d0
    bne.s m21o_restore_frame_no
    move.l 16(a1),d0
    cmpi.l #$80000038,d0
    bne.s m21o_restore_full
    tst.l 20(a1)
    bne.s m21o_restore_full
    move.l #$8000003a,d0
m21o_restore_full:
    cmp.l M21O_OLDFULL(a4),d0
    bne.s m21o_restore_frame_no
    lea 32(sp),sp
    clr.l M21O_CHANGED(a4)
m21o_restore_yes:
    moveq #1,d0
    rts
m21o_restore_frame_no:
    lea 32(sp),sp
m21o_restore_no:
    moveq #0,d0
    rts

; Callable by DB on every chain verify (no task-switch forbidden).
; Does not require draw grant or palette-public flag; checks expected
; raw tags against actual GET, CM identity, Count and fullpalette on.
M21A36_PALETTE_VERIFY:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    bsr.w m21o_cm
    tst.l d0
    beq.s m21o_verify_out
    tst.l M21O_CHANGED(a4)
    beq.s m21o_verify_no
    lea -32(sp),sp
    movea.l sp,a1
    bsr.w m21o_palette_get_tags
    tst.l d0
    beq.s m21o_verify_frame_no
    cmpi.l #$80000038,16(a1)
    bne.s m21o_verify_frame_no
    tst.l 20(a1)
    beq.s m21o_verify_frame_no
    move.l 4(a1),d0
    cmp.l M21O_EXPECT1(a4),d0
    bne.s m21o_verify_frame_no
    move.l 12(a1),d0
    cmp.l M21O_EXPECT2(a4),d0
    bne.s m21o_verify_frame_no
    lea 32(sp),sp
    moveq #1,d0
    bra.s m21o_verify_out
m21o_verify_frame_no:
    lea 32(sp),sp
m21o_verify_no:
    moveq #0,d0
m21o_verify_out:
    movem.l (sp)+,d2-d7/a0-a6
    rts

; D0 local pen -> D0=1/0, D2 physical pen on success; A0 CM, A2 VP.
; Called from public palette wrappers ONLY; depth from selected PF.
; Reject any uncertain DB, non-live owner, invalid pen, or changed base.
m21o_palette_index:
    cmpi.l #3,(a4)
    bne.w m21o_index_no
    cmpi.l #1,M21O_TSTATE(a4)
    bne.w m21o_index_no
    cmpi.l #3,M21O_CHANGED(a4)
    bne.w m21o_index_no
    cmpi.l #2,M21O_DBSTATE(a4)
    beq.w m21o_index_no
    move.l M21O_PF(a4),d3
    moveq #0,d4
    cmpi.l #1,d3
    bne.s m21o_index_pf2
    ifd M21_DPF_PAD
    move.l M21_LOG1(a4),d3
    else
    move.l 44(a4),d3
    endif
    bra.s m21o_index_depth
m21o_index_pf2:
    cmpi.l #2,d3
    bne.s m21o_index_no
    moveq #16,d4
    ifd M21_DPF_PAD
    move.l M21_LOG2(a4),d3
    else
    move.l 56(a4),d3
    endif
m21o_index_depth:
    cmpi.l #1,d3
    blo.s m21o_index_no
    cmpi.l #4,d3
    bhi.s m21o_index_no
    moveq #1,d2
    lsl.l d3,d2
    cmp.l d2,d0              ; unsigned, negative rejects
    bhs.s m21o_index_no
    move.l d0,d2
    add.l d4,d2
    movea.l a4,a0
    bsr.w M21A36_PALETTE_VERIFY
    tst.l d0
    beq.s m21o_index_no
    bsr.w m21o_cm
    tst.l d0
    beq.s m21o_index_no
    cmp.w 2(a0),d2
    bhs.s m21o_index_no
    moveq #1,d0
    rts
m21o_index_no:
    moveq #0,d0
    rts

M21A36_PALETTE_SET:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    move.l d1,d5
    cmpi.l #$00ffffff,d5
    bhi.s m21o_set_no
    bsr.w m21o_palette_index
    tst.l d0
    beq.s m21o_set_no
    ; Single RGB32 record (count=1), replicate each 8-bit fraction.
    ; No WaitTOF; caller controls presentation cadence.
    lea -20(sp),sp
    movea.l sp,a1
    addi.l #$00010000,d2
    move.l d2,(a1)+
    move.l d5,d3
    swap d3
    andi.l #$ff,d3
    mulu.l #$01010101,d3
    move.l d3,(a1)+
    move.l d5,d3
    lsr.l #8,d3
    andi.l #$ff,d3
    mulu.l #$01010101,d3
    move.l d3,(a1)+
    andi.l #$ff,d5
    mulu.l #$01010101,d5
    move.l d5,(a1)+
    clr.l (a1)
    movea.l a2,a0
    movea.l sp,a1
    jsr -882(a6)
    lea 20(sp),sp
    moveq #1,d0
    bra.s m21o_set_out
m21o_set_no:
    moveq #0,d0
m21o_set_out:
    movem.l (sp)+,d2-d7/a0-a6
    rts

M21A36_PALETTE_GET:
    movem.l d2-d7/a0-a6,-(sp)
    movea.l a0,a4
    bsr.w m21o_palette_index
    tst.l d0
    beq.s m21o_get_no
    lea -12(sp),sp
    movea.l sp,a1
    move.l d2,d0
    moveq #1,d1
    jsr -900(a6)
    moveq #0,d0
    move.b (sp),d0
    lsl.l #8,d0
    move.b 4(sp),d0
    lsl.l #8,d0
    move.b 8(sp),d0
    lea 12(sp),sp
    bra.s m21o_get_out
m21o_get_no:
    moveq #-1,d0
m21o_get_out:
    movem.l (sp)+,d2-d7/a0-a6
    rts

    ifd M21_G5C2P
    include "M21_G5C2P_SPRITE_BASE_MC68020.s"
    endc
