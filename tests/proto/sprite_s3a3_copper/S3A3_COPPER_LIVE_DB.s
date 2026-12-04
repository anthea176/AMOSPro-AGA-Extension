; AGA_NATIVE_MIN_CPU: MC68020
; P12/DB2 experimental serial screen + private sprite swaps, NOT AMOS.
; P11 source blob 35a03b16a380e852db60f6b9ab96d50d70a40ebe, P7 DB blob b89b0a233979584c02576ad0fb0d190cc342e0b6.
; Same fixed progressive V40 screen and four private CHIP banks as P11.
; Screen change only AFTER successful sprite publication and BEFORE reclaim.
; No repack with Safe/Disp pending; no parallel writers or focus changes.
; Require same View generation, CPR/LOF identity and empty graphics DBList
; after exact Safe/Disp replies; post-Swap I2g witness action2 then strict
; guard and P11 fence. If changed list identity, quarantine, not re-adopt.
; This is an experimental conservative witness, not a physical DMA proof.
; RC32 allocation,33 clean screen refusal,34 drain,35 witness,
; 94 uncertain DB or context: no close/free; reboot snapshot.
; Other RCs P11; trace P12T = first 16 P11 longs plus DB counters.
        section probe,code
GFX     equ 0
INTUI   equ 4
SCREEN  equ 8
VP      equ 12
WINDOW  equ 16
BLANK   equ 20
UCL     equ 24
OVERLAY  equ 28
OWNED   equ 32
STAGE   equ 36
RESULT  equ 40
POSCTL  equ 44
DATA0   equ 48
DESCS   equ 52
KEEP    equ 84
RESET0  equ 88
WAIT0   equ 92
DATA1   equ 96
TOP0 equ 100
P9_BANK0 equ 104
P9_R equ 120
P9_W equ 176
P9_LEGACY equ 240
P9_CACHE equ 280
P9_CTL equ 288
P9_PLAN equ 320
P9_PACK equ 364
P9_COUNT equ 408
P9_RETRY equ 412
P11_VIEWGEN equ 416
P11_SAFEGEN equ 420
P11_READY equ 424
P11_BASEX equ 428
P11_TRACE equ 432
P11_MAGIC equ 432
P11_RC equ 436
P11_VERSION equ 440
P11_REV equ 444
P11_BEGIN equ 448
P11_END equ 452
P11_ATTEMPTS equ 456
P11_REFUSALS equ 460
P11_COMMITS equ 464
P11_RECLAIMS equ 468
P11_PACKS equ 472
P11_LAST_BEAM equ 476
P11_GEN equ 480
P11_STAGE_LOG equ 484
P11_READY_LOG equ 488
P11_FRAME_COUNT equ 492
P12_DB_SWAPS equ 496
P12_DB_SAFE_COUNT equ 500
P12_DB_DISP_COUNT equ 504
P12_DB_REFUSALS equ 508
TRACE_TOTAL equ 80
; Legacy DBState prefix at 512, exact 48 bytes, page/ports/pending layout.
DB_SB0 equ 512
DB_SB1 equ 516
DB_FRONT equ 520
DB_SAFE equ 524
DB_DISP equ 528
DB_PENDING equ 532
DB_BM0 equ 560
DB_BM1 equ 564
DB_DI0 equ 568
DB_DI1 equ 572
DB_READY equ 576
STATE_BYTES equ 580
GB_SPECIAL equ 472
GB_DBLIST equ 476
GB_VBCOUNTER equ 500
FULL_BODY equ 4096
STREAM_BYTES equ 8192
SPRITE_WIDTH equ 64
SPRITE_WORDS equ 4
SPRITE_BYTES equ 288
SPRITE_HEAD equ 16
SPRITE_BODY equ 256
SPRITE_TAIL equ 272
GB_MEMTYPE equ 237
GB_WIDTH equ 444
GB_FMODE equ 446
p9_start:
        movem.l d2-d7/a2-a6,-(sp)
        lea state(pc),a5
        moveq #10,d0
        move.l d0,STAGE(a5)
        movea.l 4.w,a6
        lea gfx_name(pc),a1
        moveq #39,d0
        jsr -552(a6)                ; OpenLibrary
        move.l d0,GFX(a5)
        beq.w failed
        movea.l d0,a0
        move.l #64,STAGE(a5)
        cmpi.w #40,20(a0)
        bne.w early_close
        cmpi.w #504,18(a0)
        bcs.w early_close
        moveq #0,d0
        move.w 20(a0),d0
        move.l d0,P11_VERSION(a5)
        move.w 22(a0),d0
        move.l d0,P11_REV(a5)
        cmpi.w #1032,16(a0)
        bcs.w early_close
        moveq #11,d0
        move.l d0,STAGE(a5)
        lea intui_name(pc),a1
        moveq #39,d0
        jsr -552(a6)
        move.l d0,INTUI(a5)
        beq.w failed
        movea.l d0,a6
        cmpi.w #780,16(a6)
        bcs.w early_close
        moveq #12,d0
        move.l d0,STAGE(a5)
        suba.l a0,a0
        lea screen_tags(pc),a1
        jsr -612(a6)                ; OpenScreenTagList
        move.l d0,SCREEN(a5)
        beq.w failed
        movea.l d0,a0
        lea 44(a0),a4               ; Screen.ViewPort, public NDK
        move.l a4,VP(a5)
        cmpi.w #320,24(a4)
        bne.w failed
        cmpi.w #256,26(a4)
        bne.w failed
        tst.l 20(a4)
        bne.w failed
        movea.l GFX(a5),a6
        movea.l a4,a0
        jsr -792(a6)                ; GetVPModeID
        cmpi.l #$21000,d0
        bne.w failed

        moveq #13,d0
        move.l d0,STAGE(a5)
        movea.l INTUI(a5),a6
        lea window_screen(pc),a0
        move.l SCREEN(a5),(a0)
        suba.l a0,a0
        lea window_tags(pc),a1
        jsr -606(a6)                ; OpenWindowTagList
        move.l d0,WINDOW(a5)
        beq.w failed
        movea.l 4.w,a6
        moveq #72,d0
        move.l #$10002,d1           ; MEMF_CHIP | MEMF_CLEAR
        jsr -198(a6)
        move.l d0,BLANK(a5)
        beq.w failed
        movea.l INTUI(a5),a6
        movea.l WINDOW(a5),a0
        movea.l BLANK(a5),a1
        moveq #16,d0
        moveq #16,d1
        moveq #0,d2
        moveq #0,d3
        jsr -270(a6)                ; SetPointer, window-local transparent cursor

        moveq #14,d0
        move.l d0,STAGE(a5)
        movea.l GFX(a5),a6
        movea.l VP(a5),a4
        movea.l 4(a4),a0
        lea video_tags(pc),a1
        jsr -708(a6)                ; VideoControl on owned ColorMap
        tst.l d0
        bne.w failed
        movea.l VP(a5),a0
        lea colours(pc),a1
        moveq #32,d0
        jsr -192(a6)                ; LoadRGB4, private screen only
        bsr.w rebuild
        tst.l d0
        beq.w failed
        bsr.w two_frames
        bsr.w front
        tst.l d0
        beq.w failed
        movea.l GFX(a5),a6
        cmpi.b #1,166(a6)          ; test requires only normal soft pointer initially
        bne.w failed
        cmpi.b #1,448(a6)
        bne.w failed
        ; Full AA 4x fetch capability; FMODE negotiation stays with graphics.library.
        cmpi.b #3,GB_MEMTYPE(a6)
        bne.w failed

        moveq #15,d0
        move.l d0,STAGE(a5)
        lea bitmap(pc),a0
        moveq #4,d0
        moveq #SPRITE_WIDTH,d1
        moveq #16,d2
        jsr -390(a6)                ; InitBitMap
        lea bitmap(pc),a0
        cmpi.w #8,(a0)
        bne.w failed
        cmpi.w #16,2(a0)
        bne.w failed
        cmpi.b #4,5(a0)
        bne.w failed
        lea plane_a(pc),a1
        move.l a1,8(a0)
        lea plane_b(pc),a1
        move.l a1,12(a0)
        lea plane_c(pc),a1
        move.l a1,16(a0)
        lea plane_d(pc),a1
        move.l a1,20(a0)
        moveq #0,d7
alloc_loop:
        lea bitmap(pc),a2
        lea plane_a(pc),a0
        move.l a0,8(a2)
        lea plane_b(pc),a0
        move.l a0,12(a2)
        lea sprite_tags(pc),a1
        cmpi.l #1,d7
        bne.s alloc_normal
        ; A real, independently allocated blank nonattached ExtSprite.
        ; Its header is visible to graphics.library, not our private odd stream.
        lea zero_plane(pc),a0
        move.l a0,8(a2)
        move.l a0,12(a2)
        bra.s alloc_tags_ready
alloc_normal:
        btst #0,d7
        beq.s alloc_tags_ready
        lea attached_tags(pc),a1
alloc_tags_ready:
        movea.l GFX(a5),a6
        jsr -1020(a6)               ; AllocSpriteDataA
        tst.l d0
        beq.w failed
        move.l d0,DESCS(a5,d7.l*4)
        movea.l d0,a0
        cmpi.w #16,4(a0)
        bne.w failed
        cmpi.w #SPRITE_WORDS,12(a0)
        bne.w failed
        move.l (a0),d0
        move.l d0,d1
        andi.l #7,d1
        bne.w failed
        move.l #SPRITE_BYTES,d1
        bsr.w chip_span
        tst.l d0
        beq.w failed
        movea.l DESCS(a5,d7.l*4),a0
        movea.l (a0),a0
        tst.l SPRITE_TAIL(a0)
        bne.w failed
        tst.l SPRITE_TAIL+4(a0)
        bne.w failed
        tst.l SPRITE_TAIL+8(a0)
        bne.w failed
        tst.l SPRITE_TAIL+12(a0)
        bne.w failed
        cmpi.l #1,d7
        beq.s neutral_data
        btst #0,d7
        beq.s even_data
        movea.l GFX(a5),a6
        cmpi.w #39,20(a6)
        bne.s check_odd
        bset #7,3(a0)             ; documented V39 workaround, detached only
        bset #7,9(a0)             ; actual 64px DMA CTL
check_odd:
        btst #7,3(a0)
        beq.w failed
        btst #7,9(a0)
        beq.w failed
        bra.s attach_data_ok
neutral_data:
        ; Prove all 16 rows are transparent before acquiring channel 1.
        lea SPRITE_HEAD(a0),a1
        moveq #64,d6
neutral_check:
        tst.l (a1)+
        bne.w failed
        subq.l #1,d6
        bne.s neutral_check
even_data:
        btst #7,3(a0)
        bne.w failed
        btst #7,9(a0)
        bne.w failed
attach_data_ok:
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w alloc_loop
        moveq #0,d7
p9_alloc:
        movea.l 4.w,a6
        move.l #STREAM_BYTES,d0
        move.l #$10002,d1
        jsr -198(a6)
        move.l d0,P9_BANK0(a5,d7.l*4)
        beq.w failed
        move.l d0,d1
        andi.l #7,d1
        bne.w failed
        move.l #STREAM_BYTES,d1
        bsr.w chip_span
        tst.l d0
        beq.w failed
        addq.l #1,d7
        cmpi.l #4,d7
        bcs.s p9_alloc

        moveq #16,d0
        move.l d0,STAGE(a5)
        moveq #2,d7
get_loop:
        movea.l DESCS(a5,d7.l*4),a2
        lea get_num(pc),a0
        move.l d7,(a0)
        lea get_tags(pc),a1
        movea.l GFX(a5),a6
        jsr -930(a6)                ; GetExtSpriteA, explicit 1..7 only
        cmp.l d7,d0
        beq.w got_exact
        cmpi.l #-1,d0
        beq.w failed
        ; Unexpected return cannot authorize freeing its data or channel.
        move.l #1,KEEP(a5)
        bra.w failed
got_exact:
        move.l OWNED(a5),d1
        bset d7,d1
        move.l d1,OWNED(a5)
        cmp.w 10(a2),d7
        bne.w failed
        bsr.w wide_mode
        tst.l d0
        beq.w failed
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w get_loop
        movea.l GFX(a5),a6
        cmpi.b #$fd,166(a6)
        bne.w failed
        cmpi.b #1,448(a6)
        bne.w failed
        bsr.w wide_mode
        tst.l d0
        beq.w failed
        moveq #17,d0
        move.l d0,STAGE(a5)
        ; The six reference reservations may change the global sprite
        ; width. V40 change_sprite_width blanks soft sprites and sets
        ; gb_SprMoveDisable before I2g's pre-Get witness. Reapply now.
        movea.l INTUI(a5),a6
        movea.l WINDOW(a5),a0
        movea.l BLANK(a5),a1
        moveq #16,d0
        moveq #16,d1
        moveq #0,d2
        moveq #0,d3
        jsr -270(a6)
        bsr.w two_frames
        move.l #50,STAGE(a5)
        lea P9_R(a5),a0
        move.l GFX(a5),4(a0)
        move.l INTUI(a5),8(a0)
        move.l SCREEN(a5),12(a0)
        move.l VP(a5),16(a0)
        move.l DESCS+4(a5),20(a0)
        movea.l 20(a0),a1
        move.l (a1),24(a0)
        move.l #$fc,28(a0)
        move.l P9_BANK0(a5),36(a0)
        move.l P9_BANK0+4(a5),40(a0)
        moveq #1,d0
        moveq #1,d1
        bsr.w i2g_fusion
        cmpi.l #1,P9_R(a5)
        beq.s p9_got
        cmpi.l #6,P9_R(a5)
        beq.s p9_got
        cmpi.l #5,P9_R(a5)
        bne.w failed
        move.l #1,KEEP(a5)
        bra.w failed
p9_got:
        ori.l #2,OWNED(a5)
        cmpi.l #1,d0
        bne.w failed
        ; The OS may have blanked/converted its soft cursor during negotiation.
        ; Reapply the legacy transparent pointer via Intuition (16px input).
        movea.l INTUI(a5),a6
        movea.l WINDOW(a5),a0
        movea.l BLANK(a5),a1
        moveq #16,d0
        moveq #16,d1
        moveq #0,d2
        moveq #0,d3
        jsr -270(a6)
        bsr.w two_frames
        bsr.w front
        tst.l d0
        beq.w failed
        ; First show the three complete OS-owned pairs 2/3, 4/5, 6/7.
        ; Channel 1 remains neutral and has no visible pixels.
        moveq #2,d7
move_loop:
        movea.l VP(a5),a0
        movea.l DESCS(a5,d7.l*4),a1
        move.l d7,d0
        lsr.l #1,d0
        mulu.w #72,d0
        addi.l #20,d0
        moveq #96,d1
        movea.l GFX(a5),a6
        jsr -426(a6)
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w move_loop
        ; Verify that the OS positioned both members identically and kept
        ; OVERLAY only on the odd member. No private OS-field writes.
        moveq #2,d7
pair_check:
        movea.l DESCS(a5,d7.l*4),a0
        movea.l (a0),a0
        movea.l DESCS+4(a5,d7.l*4),a1
        movea.l (a1),a1
        move.l (a0),d0
        move.l (a1),d1
        ; Both hardware CTLs must match the respective legacy CTLs.
        cmp.w 8(a0),d0
        bne.w failed
        cmp.w 8(a1),d1
        bne.w failed
        btst #7,d0
        bne.w failed
        btst #7,d1
        beq.w failed
        bclr #7,d1
        cmp.l d0,d1
        bne.w failed
        addq.l #2,d7
        cmpi.l #8,d7
        bcs.w pair_check
        move.l #51,STAGE(a5)
        lea P9_R(a5),a0
        moveq #2,d0
        moveq #1,d1
        bsr.w i2g_fusion
        cmpi.l #1,d0
        bne.w failed
        movea.l P9_R+24(a5),a0
        moveq #0,d2
        move.b 1(a0),d2
        add.l d2,d2
        moveq #0,d0
        move.b 3(a0),d0
        andi.l #1,d0
        or.l d0,d2
        lea P9_PLAN(a5),a0
        move.l P9_R+44(a5),(a0)
        clr.l 4(a0)
        move.l #256,8(a0)
        move.l #2,12(a0)            ; I2f natural policy
        clr.l 16(a0)
        move.l #256,20(a0)
        move.l d2,24(a0)
        move.l d2,P11_BASEX(a5)
        moveq #1,d0
        bsr.w i2f_plan
        cmpi.l #1,d0
        bne.w failed
        move.l #52,STAGE(a5)
        moveq #0,d7
        bsr.w p9_build_bank
        cmpi.l #1,d0
        bne.w failed
        moveq #1,d7
        bsr.w p9_build_bank
        cmpi.l #1,d0
        bne.w failed
        movea.l 4.w,a6
        moveq #12,d0
        move.l #$10001,d1
        jsr -198(a6)
        move.l d0,UCL(a5)
        beq.w failed
        move.l d0,P9_R+32(a5)
        lea P9_R(a5),a0
        moveq #1,d0
        moveq #1,d1
        bsr.w i2g_prepare
        cmpi.l #-211,d0
        bne.s p9_prepare_result
        move.l #1,KEEP(a5)
p9_prepare_result:
        cmpi.l #1,d0
        bne.w failed
        move.l #53,STAGE(a5)
        lea P9_R(a5),a0
        moveq #3,d0
        moveq #1,d1
        bsr.w i2g_fusion
        movea.l VP(a5),a1
        move.l UCL(a5),d1
        cmp.l 20(a1),d1
        bne.s p9_fusion_mismatch
        move.l #1,OVERLAY(a5)
        bra.s p9_fused_result
p9_fusion_mismatch:
        cmpi.l #3,P9_R(a5)
        bne.s p9_fused_result
        ; Once attached, a lost intermediate identity is not a clean
        ; refusal. Never free a possibly consumed or selected UCL.
        move.l #1,KEEP(a5)
p9_fused_result:
        cmpi.l #1,d0
        bne.w failed
        tst.l OVERLAY(a5)
        beq.w failed
        bsr.w p9_mark              ; title only after successful fusion
        lea P9_LEGACY(a5),a2
        move.l SCREEN(a5),(a2)
        move.l INTUI(a5),4(a2)
        move.l GFX(a5),8(a2)
        move.l WINDOW(a5),36(a2)
        lea P9_CACHE(a5),a3
        move.l BLANK(a5),(a3)
        move.l WINDOW(a5),4(a3)
        ; P7 wrappers + detached page preparation, BEFORE initial I2g witness.
        bsr.w db_init
        cmpi.l #1,d0
        bne.w failed
        lea DB_SB0(a5),a0
        move.l a0,P9_LEGACY+32(a5)
        move.l #59,STAGE(a5)
        moveq #0,d0
        bsr.w p9_context
        cmpi.l #1,d0
        bne.w failed
        lea P9_CTL(a5),a4
        lea P9_R(a5),a0
        move.l a0,4(a4)
        move.l P9_BANK0(a5),8(a4)
        move.l P9_BANK0+4(a5),12(a4)
        move.l P9_BANK0+8(a5),16(a4)
        move.l P9_BANK0+12(a5),20(a4)
        move.l #60,STAGE(a5)
        moveq #0,d0
        bsr.w p9_swap
        cmpi.l #1,d0
        bne.w failed
        move.l #62,STAGE(a5)
        movea.l GFX(a5),a0
        move.l GB_SPECIAL(a0),P11_VIEWGEN(a5)
        bsr.w p11_check
        cmpi.l #1,d0
        bne.w failed
        ; Initial B has never been published.
        move.l #1,P11_READY(a5)
        move.l #54,STAGE(a5)
        move.l #100,d7
        bsr.w show_frames
        tst.l d0
        beq.w failed
        movea.l GFX(a5),a0
        move.l GB_VBCOUNTER(a0),P11_BEGIN(a5)
        move.l GB_VBCOUNTER(a0),P11_END(a5)
        move.l #64,P9_COUNT(a5)
p11_next:
        move.l #63,STAGE(a5)
        bsr.w p11_prepare
        cmpi.l #1,d0
        bne.w failed
        move.l #8,P9_RETRY(a5)
p11_try:
        move.l #62,STAGE(a5)
        bsr.w p11_check
        cmpi.l #1,d0
        bne.w failed
        move.l #55,STAGE(a5)
        addq.l #1,P11_ATTEMPTS(a5)
        moveq #1,d0
        bsr.w p9_swap
        move.l d0,-(sp)
        bsr.w p11_stamp
        move.l (sp)+,d0
        cmpi.l #1,d0
        beq.s p11_published
        tst.l d0
        bne.w failed
        addq.l #1,P11_REFUSALS(a5)
        subq.l #1,P9_RETRY(a5)
        bne.s p11_try
        move.l #61,STAGE(a5)
        bra.w failed
p11_published:
        addq.l #1,P11_COMMITS(a5)
        bsr.w p12_change
        cmpi.l #1,d0
        bne.w failed
        move.l #62,STAGE(a5)
        bsr.w p11_fence
        move.l d0,-(sp)
        bsr.w p11_stamp
        move.l (sp)+,d0
        cmpi.l #1,d0
        bne.w failed
        subq.l #1,P9_COUNT(a5)
        bne.w p11_next
        cmpi.l #64,P9_CTL+28(a5)
        bne.w failed
        cmpi.l #64,P11_PACKS(a5)
        bne.w failed
        cmpi.l #64,P11_RECLAIMS(a5)
        bne.w failed
        tst.l P9_CTL+24(a5)
        bne.w failed
        tst.l DB_FRONT(a5)
        bne.w failed
        cmpi.l #64,P12_DB_SWAPS(a5)
        bne.w failed
        cmpi.l #64,P12_DB_SAFE_COUNT(a5)
        bne.w failed
        cmpi.l #64,P12_DB_DISP_COUNT(a5)
        bne.w failed
        move.l #54,STAGE(a5)
        move.l #100,d7
        bsr.w show_frames
        tst.l d0
        beq.w failed
        move.l #57,STAGE(a5)
        bsr.w p9_retire_live
        cmpi.l #1,d0
        bne.w p9_retire_failed
        bsr.w db_release
        cmpi.l #1,d0
        bne.w p12_quarantine
        clr.l P9_LEGACY+32(a5)
        movea.l INTUI(a5),a6
        movea.l WINDOW(a5),a0
        jsr -60(a6)
        lea p9_end_text(pc),a0
        moveq #24,d0
        moveq #40,d1
        bsr.w p9_text
        move.l #58,STAGE(a5)
        move.l #100,d7
        bsr.w show_frames
        tst.l d0
        beq.w failed
        clr.l RESULT(a5)
        bra.w cleanup

early_close:
        move.l STAGE(a5),RESULT(a5)
        bra.w close_libs
failed:
        move.l STAGE(a5),RESULT(a5)
cleanup:
        ; Do not free or close a screen with unproved DB state.
        tst.l DB_READY(a5)
        beq.s p12_cleanup_db
        tst.l KEEP(a5)
        bne.w p12_quarantine
        cmpi.l #3,P9_R(a5)
        beq.w p12_quarantine
        cmpi.l #3,P9_CTL(a5)
        beq.w p12_quarantine
p12_cleanup_db:
        bsr.w db_release
        cmpi.l #1,d0
        bne.w p12_quarantine
        clr.l P9_LEGACY+32(a5)
        tst.l KEEP(a5)
        bne.w p9_quarantine
        tst.l OVERLAY(a5)
        beq.w release_channels
        bsr.w p9_retire_live
        cmpi.l #1,d0
        beq.w release_channels
p9_retire_failed:
        tst.l DB_READY(a5)
        bne.w p12_quarantine
        move.l #1,KEEP(a5)
p9_quarantine:
        move.l #90,RESULT(a5)
        bra.w close_window
release_channels:
        moveq #1,d7
free_loop:
        bsr.w release_one
        tst.l d0
        bne.s free_next
        move.l #91,RESULT(a5)
        move.l #1,KEEP(a5)
free_next:
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w free_loop
        clr.l OWNED(a5)
        tst.l SCREEN(a5)
        beq.w close_done
close_window:
        tst.l WINDOW(a5)
        beq.w close_screen
        movea.l INTUI(a5),a6
        tst.l OVERLAY(a5)
        bne.s close_hidden
        movea.l WINDOW(a5),a0
        jsr -60(a6)
close_hidden:
        movea.l WINDOW(a5),a0
        jsr -72(a6)                 ; CloseWindow owns window pointer lifetime
        clr.l WINDOW(a5)
close_screen:
        tst.l SCREEN(a5)
        beq.w close_done
        movea.l INTUI(a5),a6
        movea.l SCREEN(a5),a0
        jsr -66(a6)                 ; CloseScreen frees attached UCopList
        tst.l d0
        beq.w close_uncertain
        clr.l SCREEN(a5)
        tst.l OVERLAY(a5)
        beq.w close_done
        clr.l OVERLAY(a5)
        clr.l UCL(a5)
close_done:
        tst.l GFX(a5)
        beq.w close_libs
        bsr.w two_frames
        tst.l KEEP(a5)
        bne.w done
        tst.l OWNED(a5)
        bne.w release_channels
        bsr.w free_ucl
        moveq #0,d7
free_data:
        move.l DESCS(a5,d7.l*4),d0
        beq.w data_next
        movea.l d0,a2
        movea.l GFX(a5),a6
        jsr -1032(a6)               ; FreeSpriteData
data_next:
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w free_data
        ; Only after detach/CloseScreen and two TOF, never on uncertain close.
        moveq #0,d7
p9_free_banks:
        move.l P9_BANK0(a5,d7.l*4),d0
        beq.s p9_free_next
        movea.l d0,a1
        move.l #STREAM_BYTES,d0
        movea.l 4.w,a6
        jsr -210(a6)
        clr.l P9_BANK0(a5,d7.l*4)
p9_free_next:
        addq.l #1,d7
        cmpi.l #4,d7
        bcs.s p9_free_banks
free_blank:
        move.l BLANK(a5),d0
        beq.w close_libs
        movea.l d0,a1
        moveq #72,d0
        movea.l 4.w,a6
        jsr -210(a6)
        bra.w close_libs
close_uncertain:
        move.l #92,RESULT(a5)
        bra.w done
close_libs:
        movea.l 4.w,a6
        move.l INTUI(a5),d0
        beq.w close_gfx
        movea.l d0,a1
        jsr -414(a6)                ; Exec CloseLibrary
close_gfx:
        move.l GFX(a5),d0
        beq.w done
        movea.l d0,a1
        jsr -414(a6)
        bra.s done
p12_quarantine:
        move.l #94,RESULT(a5)
        bra.s done
done:
        move.l #$50313254,P11_MAGIC(a5)
        move.l RESULT(a5),P11_RC(a5)
        move.l P9_CTL+28(a5),P11_GEN(a5)
        move.l STAGE(a5),P11_STAGE_LOG(a5)
        move.l P11_READY(a5),P11_READY_LOG(a5)
        move.l P11_END(a5),d0
        sub.l P11_BEGIN(a5),d0
        move.l d0,P11_FRAME_COUNT(a5)
        bsr.w p11_write_trace
        cmpi.l #1,d0
        beq.s p11_trace_done
        tst.l RESULT(a5)
        bne.s p11_trace_done
        move.l #93,RESULT(a5)
p11_trace_done:
        move.l RESULT(a5),d0
        movem.l (sp)+,d2-d7/a2-a6
        rts

; D7 channel 1..7; return 1 for already free or confirmed release.
; Never free the foreign sprite 0; refuse a conflicting OS table entry.
release_one:
        move.l OWNED(a5),d0
        btst d7,d0
        beq.s released
        movea.l GFX(a5),a6
        btst d7,166(a6)
        beq.s release_no
        move.l 208(a6),d0
        beq.s release_no
        movea.l d0,a0
        move.l (a0,d7.l*4),d0
        beq.s release_owned
        cmp.l DESCS(a5,d7.l*4),d0
        bne.s release_no
release_owned:
        move.l d7,d0
        jsr -414(a6)
        move.l OWNED(a5),d0
        bclr d7,d0
        move.l d0,OWNED(a5)
released:
        moveq #1,d0
        rts
release_no:
        moveq #0,d0
        rts

; Read-only observation of OS-negotiated 64px global mode; FMODE $c.
wide_mode:
        movea.l GFX(a5),a0
        cmpi.w #SPRITE_WORDS,GB_WIDTH(a0)
        bne.s wide_no
        move.w GB_FMODE(a0),d0
        andi.w #$c,d0
        cmpi.w #$c,d0
        bne.s wide_no
wide_yes:
        moveq #1,d0
        rts
wide_no:
        moveq #0,d0
        rts

p9_context:
        lea P9_R(a5),a0
        lea P9_W(a5),a1
        lea P9_LEGACY(a5),a2
        lea P9_CACHE(a5),a3
        moveq #1,d1
        bra.w i2g_context
p9_swap:
        lea P9_R(a5),a0
        lea P9_W(a5),a1
        lea P9_LEGACY(a5),a2
        lea P9_CACHE(a5),a3
        lea P9_CTL(a5),a4
        moveq #1,d1
        cmpi.l #2,d0
        bne.s p11_swap_proof
        moveq #2,d1
p11_swap_proof:
        bra.w i2h_swap
p9_retire_live:
        lea P9_R(a5),a0
        moveq #1,d0
        moveq #1,d1
        moveq #1,d2
        moveq #0,d3
        bsr.w AGSP_S3A3_PAIR_RETIRE
        cmpi.l #1,d0
        bne.s p9_retire_out
        clr.l UCL(a5)
        clr.l OVERLAY(a5)
        andi.l #$fffffffd,OWNED(a5)
p9_retire_out:
        rts

; D7 bank 0/1, before attach only.
p9_build_bank:
        movem.l d1-d7/a0-a4,-(sp)
        cmpi.l #1,d7
        bhi.w p9_pack_no
        tst.l OVERLAY(a5)
        bne.w p9_pack_no
        lea staging0(pc),a0
        lea staging1(pc),a1
        moveq #0,d6
p9_fill_row:
        tst.l d7
        bne.s p9_bands
        move.l #-1,(a0)+
        clr.l (a0)+
        clr.l (a0)+
        move.l #-1,(a0)+
        clr.l (a1)+
        clr.l (a1)+
        clr.l (a1)+
        clr.l (a1)+
        bra.s p9_row_next
p9_bands:
        moveq #0,d0
        btst #4,d6
        beq.s p9_band_colour
        moveq #-1,d0
p9_band_colour:
        move.l d0,(a0)+
        move.l d0,(a0)+
        move.l d0,(a0)+
        move.l d0,(a0)+
        move.l #-1,(a1)+
        move.l #-1,(a1)+
        clr.l (a1)+
        clr.l (a1)+
p9_row_next:
        addq.l #1,d6
        cmpi.l #256,d6
        bcs.s p9_fill_row
        lea P9_PACK(a5),a0
        move.l #64,(a0)
        move.l #256,4(a0)
        move.l #4,8(a0)
        move.l #1,12(a0)
        move.l P9_PLAN+40(a5),16(a0)
        lea staging0(pc),a1
        move.l a1,20(a0)
        lea staging1(pc),a1
        move.l a1,24(a0)
        move.l P9_BANK0(a5,d7.l*8),28(a0)
        move.l P9_BANK0+4(a5,d7.l*8),32(a0)
        move.l #FULL_BODY,36(a0)
        move.l #STREAM_BYTES,40(a0)
        moveq #1,d0
        bsr.w i2k_pack
        bra.s p9_pack_out
p9_pack_no:
        moveq #0,d0
p9_pack_out:
        movem.l (sp)+,d1-d7/a0-a4
        rts

; External diagnostic sample, NOT I2h's under-IRQ beam.
p11_stamp:
        movem.l d1/a0/a1/a6,-(sp)
        movea.l GFX(a5),a6
        move.l GB_VBCOUNTER(a6),P11_END(a5)
        jsr -384(a6)
        move.l d0,P11_LAST_BEAM(a5)
        movem.l (sp)+,d1/a0/a1/a6
        rts

p11_check:
        movea.l 4.w,a6
        jsr -132(a6)
        bsr.w p11_guard
        move.l d0,-(sp)
        movea.l 4.w,a6
        jsr -138(a6)
        move.l (sp)+,d0
        rts

; Caller owns the private V40 screen and excludes other hardware writers.
p11_guard:
        movem.l d1-d7/a0-a6,-(sp)
        cmpi.l #1,OVERLAY(a5)
        bne.w p11_guard_no
        lea DB_SB0(a5),a0
        cmpa.l P9_LEGACY+32(a5),a0
        bne.w p11_guard_no
        cmpi.l #1,DB_READY(a5)
        bne.w p11_guard_no
        tst.l DB_PENDING(a5)
        bne.w p11_guard_no
        move.l P9_CTL(a5),d0
        cmpi.l #1,d0
        beq.s p11_guard_phase
        cmpi.l #2,d0
        bne.w p11_guard_no
p11_guard_phase:
        bsr.w p11_banks
        cmpi.l #1,d0
        bne.w p11_guard_no
        movea.l GFX(a5),a0
        move.l GB_SPECIAL(a0),d0
        cmp.l P11_VIEWGEN(a5),d0
        bne.w p11_guard_no
        tst.l GB_DBLIST(a0)         ; V40 gb_DBList
        bne.w p11_guard_no
        moveq #1,d0
        bsr.w p9_context
        cmpi.l #1,d0
        bne.w p11_guard_no
        movea.l GFX(a5),a0
        move.l GB_SPECIAL(a0),d0
        cmp.l P11_VIEWGEN(a5),d0
        bne.w p11_guard_no
        move.w $dff002,d0           ; DMACONR read only
        andi.w #$02a0,d0
        cmpi.w #$02a0,d0
        bne.w p11_guard_no
        ; Context verified exact CHIP span of CopInit and selected LOF.
        movea.l 38(a0),a0
        bsr.w p11_startup
        cmpi.l #1,d0
        bne.w p11_guard_no
        movea.l P9_W+20(a5),a0
        moveq #0,d1
        move.w 8(a0),d1
        movea.l P9_W+24(a5),a0
        bsr.w p11_other_ptrs
        bra.s p11_guard_out
p11_guard_no:
        moveq #0,d0
p11_guard_out:
        movem.l (sp)+,d1-d7/a0-a6
        rts

; Owned four exact 8192-byte allocations; match immutable I2h receipt,
; check all spans pairwise (not merely pointer inequality) and front.
; This does not replace the original CHIP allocation/type proof.
p11_banks:
        movem.l d1-d7/a0-a3,-(sp)
        lea P9_R(a5),a0
        cmpa.l P9_CTL+4(a5),a0
        bne.w p11_banks_no
        lea P9_BANK0(a5),a0
        lea P9_CTL+8(a5),a1
        moveq #3,d7
p11_banks_outer:
        move.l (a0)+,d0
        cmp.l (a1)+,d0
        bne.w p11_banks_no
        tst.l d0
        beq.w p11_banks_no
        move.l d0,d1
        andi.l #7,d1
        bne.w p11_banks_no
        move.l d0,d1
        addi.l #STREAM_BYTES,d1
        bcs.w p11_banks_no
        move.w d7,d6
        beq.s p11_banks_next
        subq.w #1,d6
        movea.l a0,a2
p11_banks_inner:
        move.l (a2)+,d2
        sub.l d0,d2
        cmpi.l #STREAM_BYTES,d2
        bcs.w p11_banks_no
        neg.l d2
        cmpi.l #STREAM_BYTES,d2
        bcs.w p11_banks_no
        dbra d6,p11_banks_inner
p11_banks_next:
        dbra d7,p11_banks_outer
        move.l P9_CTL+24(a5),d0
        cmpi.l #1,d0
        bhi.s p11_banks_no
        move.l P9_BANK0(a5,d0.l*8),d1
        cmp.l P9_R+36(a5),d1
        bne.s p11_banks_no
        move.l P9_BANK0+4(a5,d0.l*8),d1
        cmp.l P9_R+40(a5),d1
        bne.s p11_banks_no
        moveq #1,d0
        bra.s p11_banks_out
p11_banks_no:
        moveq #0,d0
p11_banks_out:
        movem.l (sp)+,d1-d7/a0-a3
        rts

; A0 exact CopInit span (at least 164 CHIP bytes), A5 state.
; Validate the V40 startup layout and rule out references to our banks.
p11_startup:
        movem.l d1-d7/a0-a4,-(sp)
        cmpi.l #$0c01fffe,152(a0)
        bne.w p11_startup_no
        cmpi.l #$0c01fffe,156(a0)
        bne.w p11_startup_no
        cmpi.l #$008a0000,160(a0)
        bne.w p11_startup_no
        movea.l a0,a1
        moveq #21,d7
p11_ci_prefix:
        move.w (a1),d0
        btst #0,d0
        bne.s p11_ci_wait
        andi.w #$01fe,d0
        cmpi.w #$80,d0
        bcs.s p11_ci_dma
        cmpi.w #$8a,d0
        bls.w p11_startup_no
p11_ci_dma:
        cmpi.w #$96,d0
        bne.s p11_ci_sprite
        move.w 2(a1),d1
        btst #15,d1
        bne.s p11_ci_next
        andi.w #$02a0,d1
        bne.w p11_startup_no
        bra.s p11_ci_next
p11_ci_sprite:
        cmpi.w #$120,d0
        bcs.s p11_ci_next
        cmpi.w #$13e,d0
        bls.w p11_startup_no
        bra.s p11_ci_next
p11_ci_wait:
        btst #0,3(a1)
        bne.w p11_startup_no
p11_ci_next:
        addq.l #4,a1
        dbra d7,p11_ci_prefix
        moveq #7,d7
        move.w #$120,d6
p11_ci_pair:
        cmp.w (a1),d6
        bne.w p11_startup_no
        addq.w #2,d6
        cmp.w 4(a1),d6
        bne.w p11_startup_no
        addq.w #2,d6
        moveq #0,d0
        move.w 2(a1),d0
        swap d0
        move.w 6(a1),d0
        tst.l d0                    ; low WORD may be zero, pointer is LONG
        beq.w p11_startup_no
        lea P9_BANK0(a5),a2
        moveq #3,d5
p11_ci_bank:
        move.l d0,d1
        sub.l (a2)+,d1
        cmpi.l #STREAM_BYTES,d1
        bcs.w p11_startup_no
        dbra d5,p11_ci_bank
        addq.l #8,a1
        dbra d7,p11_ci_pair
        moveq #1,d0
        bra.s p11_startup_out
p11_startup_no:
        moveq #0,d0
p11_startup_out:
        movem.l (sp)+,d1-d7/a0-a4
        rts

; Selected LOF count is bounded and validated by the existing core.
; This experiment only accepts other sprite pointers from CopInit.
p11_other_ptrs:
        movem.l d1-d2/a0,-(sp)
        tst.l d1
        beq.s p11_other_no
        cmpi.l #8192,d1
        bhi.s p11_other_no
p11_other_loop:
        move.l (a0)+,d0
        cmpi.l #$fffffffe,d0
        beq.s p11_other_yes
        swap d0
        btst #0,d0
        bne.s p11_other_next
        andi.w #$01fe,d0
        cmpi.w #$128,d0
        bcs.s p11_other_next
        cmpi.w #$13e,d0
        bls.s p11_other_no
p11_other_next:
        subq.l #1,d1
        bne.s p11_other_loop
p11_other_no:
        moveq #0,d0
        bra.s p11_other_out
p11_other_yes:
        moveq #1,d0
p11_other_out:
        movem.l (sp)+,d1-d2/a0
        rts

; Controlled fixed-view fence. Extra two observed VBlank increments
; with renewed guard, then normal I2h reclaim adds its two waits.
; No claim that these samples observe all DMA transfers or all IRQs.
p11_fence:
        movem.l d1-d7/a0-a6,-(sp)
        cmpi.l #2,P9_CTL(a5)
        bne.w p11_fence_no
        tst.l P11_READY(a5)
        bne.w p11_fence_no
        bsr.w p11_check
        cmpi.l #1,d0
        bne.w p11_fence_no
        movea.l GFX(a5),a6
        move.l GB_VBCOUNTER(a6),d6
        moveq #1,d7
p11_fence_wait:
        movea.l GFX(a5),a6
        jsr -270(a6)
        bsr.w p11_check
        cmpi.l #1,d0
        bne.w p11_fence_no
        movea.l GFX(a5),a6
        move.l GB_VBCOUNTER(a6),d0
        move.l d0,d1
        sub.l d6,d1
        beq.w p11_fence_no
        cmpi.l #16,d1
        bhi.w p11_fence_no
        move.l d0,d6
        dbra d7,p11_fence_wait
        moveq #2,d0
        bsr.w p9_swap
        cmpi.l #1,d0
        bne.w p11_fence_no
        bsr.w p11_check
        cmpi.l #1,d0
        bne.w p11_fence_no
        cmpi.l #1,P9_CTL(a5)
        bne.w p11_fence_no
        movea.l GFX(a5),a6
        move.l GB_VBCOUNTER(a6),d0
        sub.l d6,d0
        cmpi.l #2,d0
        bcs.w p11_fence_no
        cmpi.l #16,d0
        bhi.w p11_fence_no
        move.l P9_CTL+28(a5),P11_SAFEGEN(a5)
        move.l #1,P11_READY(a5)
        addq.l #1,P11_RECLAIMS(a5)
        moveq #1,d0
        bra.s p11_fence_out
p11_fence_no:
        moveq #0,d0
p11_fence_out:
        movem.l (sp)+,d1-d7/a0-a6
        rts

; Bounded guard+pack under Forbid, not Disable. No waits or allocation.
p11_prepare:
        movea.l 4.w,a6
        jsr -132(a6)
        bsr.w p11_guard
        cmpi.l #1,d0
        bne.s p11_prepare_out
        bsr.w p11_stage
p11_prepare_out:
        move.l d0,-(sp)
        movea.l 4.w,a6
        jsr -138(a6)
        move.l (sp)+,d0
        rts

; Actual one-shot detached-bank update, pure CPU, after caller's guard.
p11_stage:
        movem.l d1-d7/a0-a6,-(sp)
        cmpi.l #1,OVERLAY(a5)
        bne.w p11_stage_no
        cmpi.l #1,P9_CTL(a5)
        bne.w p11_stage_no
        cmpi.l #1,P11_READY(a5)
        bne.w p11_stage_no
        bsr.w p11_banks
        cmpi.l #1,d0
        bne.w p11_stage_no
        move.l P9_CTL+28(a5),d4
        cmp.l P11_SAFEGEN(a5),d4
        bne.w p11_stage_no
        cmpi.l #64,d4
        bcc.w p11_stage_no
        move.l P9_CTL+24(a5),d7
        cmpi.l #1,d7
        bhi.w p11_stage_no
        move.l P9_BANK0(a5,d7.l*8),d0
        cmp.l P9_R+36(a5),d0
        bne.w p11_stage_no
        move.l P9_BANK0+4(a5,d7.l*8),d0
        cmp.l P9_R+40(a5),d0
        bne.w p11_stage_no
        eori.l #1,d7
        move.l P9_BANK0(a5,d7.l*8),d0
        cmp.l P9_R+36(a5),d0
        beq.w p11_stage_no
        cmp.l P9_R+40(a5),d0
        beq.w p11_stage_no
        move.l P9_BANK0+4(a5,d7.l*8),d0
        cmp.l P9_R+36(a5),d0
        beq.w p11_stage_no
        cmp.l P9_R+40(a5),d0
        beq.w p11_stage_no
        addq.l #1,d4
        lea P9_PLAN(a5),a0
        moveq #64,d5
        move.l d4,d0
        andi.l #15,d0
        bne.s p11_stage_short
        move.l #256,d5
        moveq #0,d0
        bra.s p11_stage_geom
p11_stage_short:
        move.l d4,d0
        andi.l #31,d0
        mulu.w #6,d0
p11_stage_geom:
        move.l d0,16(a0)
        move.l d5,20(a0)
        move.l d4,d0
        andi.l #7,d0
        subq.l #4,d0
        add.l P11_BASEX(a5),d0
        move.l d0,24(a0)
        moveq #1,d0
        bsr.w i2f_plan
        cmpi.l #1,d0
        bne.w p11_stage_no
        clr.l P11_READY(a5)         ; consume lease before any stream write
        lea staging0(pc),a0
        lea staging1(pc),a1
        move.l d4,d6
        lsl.l #2,d6
        move.l d5,d3
p11_stage_row:
        moveq #-1,d0
        moveq #0,d1
        btst #4,d6
        beq.s p11_stage_colour
        exg d0,d1
p11_stage_colour:
        move.l d0,(a0)+
        move.l d0,(a0)+
        move.l d1,(a0)+
        move.l d1,(a0)+
        moveq #0,d0
        btst #1,d4
        beq.s p11_stage_upper
        moveq #-1,d0
p11_stage_upper:
        move.l d0,(a1)+
        move.l d0,(a1)+
        clr.l (a1)+
        clr.l (a1)+
        addq.l #1,d6
        subq.l #1,d3
        bne.s p11_stage_row
        lea P9_PACK(a5),a0
        move.l #64,(a0)
        move.l d5,4(a0)
        move.l #4,8(a0)
        move.l #1,12(a0)
        move.l P9_PLAN+40(a5),16(a0)
        lea staging0(pc),a1
        move.l a1,20(a0)
        lea staging1(pc),a1
        move.l a1,24(a0)
        move.l P9_BANK0(a5,d7.l*8),28(a0)
        move.l P9_BANK0+4(a5,d7.l*8),32(a0)
        lsl.l #4,d5
        move.l d5,36(a0)
        move.l #STREAM_BYTES,40(a0)
        moveq #1,d0
        bsr.w i2k_pack
        cmpi.l #1,d0
        bne.s p11_stage_no
        addq.l #1,P11_PACKS(a5)
        bra.s p11_stage_out
p11_stage_no:
        moveq #0,d0
p11_stage_out:
        movem.l (sp)+,d1-d7/a0-a6
        rts

; Window.RPort +50, V40 intuition.i; graphics_lib.fd exact LVOs.
p9_rp:
        movea.l WINDOW(a5),a1
        movea.l 50(a1),a1
        movea.l GFX(a5),a6
        rts
p9_mark:
        movem.l d2-d7/a2-a4,-(sp)
        bsr.w p9_rp
        moveq #1,d0
        jsr -342(a6)
        bsr.w p9_rp
        moveq #0,d0
        jsr -348(a6)
        bsr.w p9_rp
        moveq #1,d0
        jsr -354(a6)
        bsr.w p9_rp
        moveq #18,d0
        moveq #0,d1
        moveq #18,d2
        move.l #255,d3
        jsr -306(a6)
        bsr.w p9_rp
        moveq #85,d0
        moveq #0,d1
        moveq #85,d2
        move.l #255,d3
        jsr -306(a6)
        lea p9_title(pc),a0
        moveq #22,d0
        moveq #16,d1
        bsr.w p9_text
        lea p9_left_text(pc),a0
        moveq #21,d0
        moveq #28,d1
        bsr.w p9_text
        lea p9_right_text(pc),a0
        moveq #23,d0
        moveq #80,d1
        bsr.w p9_text
        bsr.w p9_phase
        movea.l GFX(a5),a6
        jsr -228(a6)
        movem.l (sp)+,d2-d7/a2-a4
        rts
p9_phase:
        lea p9_a_text(pc),a0
        tst.l P9_CTL+24(a5)
        beq.s p9_phase_label
        lea p9_b_text(pc),a0
p9_phase_label:
        moveq #24,d0
        moveq #40,d1
        bra.w p9_text
p9_text:
        movem.l d2-d7/a2-a4,-(sp)
        movea.l a0,a3
        move.l d0,d6
        bsr.w p9_rp
        moveq #96,d0
        jsr -240(a6)
        bsr.w p9_rp
        movea.l a3,a0
        move.l d6,d0
        jsr -60(a6)
        movem.l (sp)+,d2-d7/a2-a4
        rts
        even
p9_title: dc.b "P12: SCREEN + SPRITES "
p9_left_text: dc.b "LEFT: MOVING 64 PIXELS"
p9_right_text: dc.b "RIGHT: 3 OS REFERENCES "
p9_a_text: dc.b "A/B: NEW GEOMETRY/BODY  "
p9_b_text: dc.b "A/B: NEW GEOMETRY/BODY  "
p9_end_text: dc.b "END: 3 + NORMAL CURSOR  "
        even

; Phase2: the old sprite bank is not yet reusable. Advance only the screen.
; Post-Swap witness must identify the other page, with unchanged list roots.
p12_change:
        movem.l d1-d7/a0-a6,-(sp)
        move.l #35,STAGE(a5)
        cmpi.l #2,P9_CTL(a5)
        bne.w p12_change_no
        tst.l P11_READY(a5)
        bne.w p12_change_no
        bsr.w p11_check
        cmpi.l #1,d0
        bne.w p12_change_uncertain
        move.l DB_FRONT(a5),d7
        cmpi.l #1,d7
        bhi.w p12_change_uncertain
        eori.l #1,d7
        move.l P9_W+20(a5),d5
        move.l P9_W+24(a5),d6
        movea.l GFX(a5),a6
        jsr -228(a6)
        move.l #33,STAGE(a5)
        movea.l SCREEN(a5),a0
        movea.l DB_SB0(a5,d7.l*4),a1
        movea.l INTUI(a5),a6
        jsr -780(a6)
        tst.l d0
        bne.s p12_change_accepted
        addq.l #1,P12_DB_REFUSALS(a5)
        ; No screen publication on clean refusal. Sprite bank remains pinned.
        bsr.w p11_check
        cmpi.l #1,d0
        bne.w p12_change_uncertain
        bra.w p12_change_no
p12_change_accepted:
        move.l d7,DB_FRONT(a5)
        move.l #3,DB_PENDING(a5)
        addq.l #1,P12_DB_SWAPS(a5)
        move.l #34,STAGE(a5)
        bsr.w db_drain
        cmpi.l #1,d0
        bne.w p12_change_uncertain
        move.l #35,STAGE(a5)
        moveq #2,d0
        bsr.w p9_context
        cmpi.l #1,d0
        bne.w p12_change_uncertain
        cmp.l P9_W+20(a5),d5
        bne.w p12_change_uncertain
        cmp.l P9_W+24(a5),d6
        bne.w p12_change_uncertain
        bsr.w p11_check
        cmpi.l #1,d0
        bne.w p12_change_uncertain
        moveq #1,d0
        bra.s p12_change_out
p12_change_uncertain:
        move.l #1,KEEP(a5)
p12_change_no:
        moveq #0,d0
p12_change_out:
        movem.l (sp)+,d1-d7/a0-a6
        rts

p6b_type:
    movem.l d1-d3/a0-a1/a6,-(sp)
    tst.l d0
    beq.s p6b_type_no
    btst #0,d0
    bne.s p6b_type_no
    tst.l d1
    beq.s p6b_type_no
    move.l d0,d2
    move.l d0,d3
    subq.l #1,d1
    add.l d1,d3
    bcs.s p6b_type_no
    movea.l 4.w,a6
    movea.l d2,a1
    jsr -534(a6)
    tst.l d0
    beq.s p6b_type_no
    move.l d0,d2
    movea.l d3,a1
    jsr -534(a6)
    and.l d2,d0
    bra.s p6b_type_out
p6b_type_no:
    moveq #0,d0
p6b_type_out:
    movem.l (sp)+,d1-d3/a0-a1/a6
    rts



db_init:
        move.l #32,STAGE(a5)
        movea.l 4.w,a6
        jsr -666(a6)               ; CreateMsgPort
        move.l d0,DB_SAFE(a5)
        beq.w db_no
        jsr -666(a6)
        move.l d0,DB_DISP(a5)
        beq.w db_no
        moveq #0,d7
db_alloc:
        movea.l SCREEN(a5),a0
        suba.l a1,a1
        moveq #1,d0                ; SB_SCREEN_BITMAP for page 0
        tst.l d7
        beq.s db_alloc_call
        moveq #2,d0                ; SB_COPY_BITMAP for page 1
db_alloc_call:
        movea.l INTUI(a5),a6
        jsr -768(a6)               ; AllocScreenBuffer
        move.l d0,DB_SB0(a5,d7.l*4)
        beq.w db_no
        movea.l d0,a0
        move.l (a0),d0
        move.l d0,DB_BM0(a5,d7.l*4)
        beq.w db_no
        move.l 4(a0),d0
        move.l d0,DB_DI0(a5,d7.l*4)
        beq.w db_no
        addq.l #1,d7
        cmpi.l #2,d7
        bcs.s db_alloc
        move.l DB_SB0(a5),d0
        cmp.l DB_SB1(a5),d0
        beq.w db_no
        move.l DB_BM0(a5),d0
        cmp.l DB_BM1(a5),d0
        beq.w db_no
        move.l DB_DI0(a5),d0
        cmp.l DB_DI1(a5),d0
        beq.w db_no
        moveq #0,d7
db_ports:
        movea.l DB_DI0(a5,d7.l*4),a0
        move.l DB_SAFE(a5),22(a0)
        move.l DB_DISP(a5),54(a0)
        addq.l #1,d7
        cmpi.l #2,d7
        bcs.s db_ports
        bsr.w db_bitmap
        tst.l d0
        beq.w db_no
        moveq #1,d0
        move.l d0,DB_READY(a5)
        lea db_rastport(pc),a1
        movea.l GFX(a5),a6
        jsr -198(a6)               ; InitRastPort
        lea db_rastport(pc),a1
        move.l DB_BM1(a5),4(a1)
        moveq #1,d0
        jsr -234(a6)               ; SetRast (only the detached BitMap)
        jsr -228(a6)               ; WaitBlit
        moveq #1,d0
        rts

; Verify RasInfo.BitMap against the exact currently selected wrapper.
; Read-only; no assumption that CPR or LOF pointer stays constant.
db_bitmap:
        move.l DB_FRONT(a5),d2
        cmpi.l #1,d2
        bhi.s db_bitmap_no
        movea.l VP(a5),a0
        move.l 36(a0),d0
        movea.l d0,a2
        moveq #12,d1
        bsr.w p6b_type
        tst.l d0
        beq.s db_bitmap_no
        move.l DB_BM0(a5,d2.l*4),d0
        beq.s db_bitmap_no
        cmp.l 4(a2),d0
        bne.s db_bitmap_no
        moveq #1,d0
        rts
db_bitmap_no:
        moveq #0,d0
        rts
; Pending bit0 Safe, bit1 Disp. Poll only expected replies; neither
; reply is sent again. Timeout retains the pending bits for cleanup retry.
; Unexpected message permanently quarantines the DB context.
db_drain:
        movem.l d2-d7/a2-a4,-(sp)
        move.w #179,d7
db_drain_next:
        move.l DB_PENDING(a5),d6
        beq.w db_drain_yes
        cmpi.l #3,d6
        bhi.w db_drain_no
        move.l DB_FRONT(a5),d4
        cmpi.l #1,d4
        bhi.w db_drain_no
        movea.l DB_DI0(a5,d4.l*4),a4
        move.l a4,d0
        beq.w db_drain_no
        btst #0,d6
        beq.s db_poll_disp
        movea.l DB_SAFE(a5),a0
        movea.l 4.w,a6
        jsr -372(a6)               ; GetMsg
        tst.l d0
        beq.s db_poll_disp
        lea 8(a4),a3               ; &dbi_SafeMessage
        cmpa.l d0,a3
        bne.s db_bad_msg
        bclr #0,d6
        move.l d6,DB_PENDING(a5)
        addq.l #1,P12_DB_SAFE_COUNT(a5)
db_poll_disp:
        btst #1,d6
        beq.s db_poll_end
        movea.l DB_DISP(a5),a0
        movea.l 4.w,a6
        jsr -372(a6)
        tst.l d0
        beq.s db_poll_end
        lea 40(a4),a3              ; &dbi_DispMessage
        cmpa.l d0,a3
        bne.s db_bad_msg
        bclr #1,d6
        move.l d6,DB_PENDING(a5)
        addq.l #1,P12_DB_DISP_COUNT(a5)
db_poll_end:
        tst.l d6
        beq.s db_drain_yes
        movea.l GFX(a5),a6
        jsr -270(a6)
        dbra d7,db_drain_next
        bra.s db_drain_no
db_bad_msg:
        moveq #-1,d0
        move.l d0,DB_PENDING(a5)
db_drain_no:
        moveq #0,d0
        bra.s db_drain_out
db_drain_yes:
        moveq #1,d0
db_drain_out:
        movem.l (sp)+,d2-d7/a2-a4
        rts

; Free noninstalled wrapper first, installed one last. V39+ Autodoc:
; FreeScreenBuffer of currently installed wrapper keeps its bitmap,
; CloseScreen later owns it. Never FreeScreenBuffer before both replies.
; No frees on unsafe identity, no forced restoration swap on failure.
db_release:
        bsr.w db_drain
        tst.l d0
        beq.w db_no
        tst.l DB_READY(a5)
        beq.s db_release_slots
        bsr.w db_bitmap
        tst.l d0
        beq.w db_no
db_release_slots:
        move.l DB_SB0(a5),d0
        or.l DB_SB1(a5),d0
        beq.s db_release_ports
        ; Refuse double free on an impossible aliased wrapper identity.
        move.l DB_SB0(a5),d0
        beq.s db_release_blit
        cmp.l DB_SB1(a5),d0
        beq.w db_no
db_release_blit:
        movea.l GFX(a5),a6
        jsr -228(a6)
        move.l DB_FRONT(a5),d7
        eori.l #1,d7
        bsr.s db_free_slot
        eori.l #1,d7
        bsr.s db_free_slot
        clr.l DB_READY(a5)
db_release_ports:
        move.l DB_DISP(a5),d0
        beq.s db_release_safe
        movea.l d0,a0
        movea.l 4.w,a6
        jsr -672(a6)               ; DeleteMsgPort
        clr.l DB_DISP(a5)
db_release_safe:
        move.l DB_SAFE(a5),d0
        beq.s db_release_done
        movea.l d0,a0
        movea.l 4.w,a6
        jsr -672(a6)
        clr.l DB_SAFE(a5)
db_release_done:
        moveq #1,d0
        rts
db_free_slot:
        move.l DB_SB0(a5,d7.l*4),d0
        beq.s db_free_slot_done
        movea.l d0,a1
        movea.l SCREEN(a5),a0
        movea.l INTUI(a5),a6
        jsr -774(a6)               ; FreeScreenBuffer
        clr.l DB_SB0(a5,d7.l*4)
db_free_slot_done:
        rts
db_no:
        moveq #0,d0
        rts


front:
        movea.l 4.w,a6
        jsr -132(a6)                ; Forbid only during the read-only witness
        bsr.w front_locked
        move.l d0,-(sp)
        movea.l 4.w,a6
        jsr -138(a6)
        move.l (sp)+,d0
        rts
front_locked:
        movea.l GFX(a5),a0
        move.l OWNED(a5),d0
        cmpi.l #$fe,d0
        beq.s front_mask
        cmpi.l #$fc,d0
        bne.s front_view
front_mask:
        ori.b #1,d0
        cmp.b 166(a0),d0
        bne.w not_front
        cmpi.b #1,448(a0)
        bne.w not_front
        bsr.w wide_mode
        tst.l d0
        beq.w not_front
        ; During overlay the OS's registered channel 1 must be our neutral
        ; descriptor, never the private high-plane stream. Read-only check.
        tst.l OVERLAY(a5)
        beq.s front_view
        move.l 208(a0),d0
        beq.w not_front
        movea.l d0,a1
        move.l 4(a1),d0
        cmp.l DESCS+4(a5),d0
        bne.w not_front
        movea.l d0,a1
        movea.l (a1),a1
        btst #7,3(a1)
        bne.w not_front
        btst #7,9(a1)
        bne.w not_front
        move.w 2(a1),d0
        cmp.w 8(a1),d0
        bne.w not_front
front_view:
        move.l 34(a0),d0
        beq.w not_front
        movea.l d0,a1
        move.l (a1),d0
        cmp.l VP(a5),d0
        bne.w not_front
        tst.l 8(a1)
        bne.w not_front
        btst #2,17(a1)
        bne.w not_front
        btst #2,159(a0)
        bne.w not_front
        movea.l d0,a1
        btst #5,32(a1)
        bne.w not_front
        moveq #1,d0
        rts
not_front:
        moveq #0,d0
        rts

show_frames:
        movea.l GFX(a5),a6
        jsr -270(a6)
        bsr.w front
        tst.l d0
        beq.w frames_done
        subq.l #1,d7
        bne.w show_frames
frames_done:
        rts

two_frames:
        movea.l GFX(a5),a6
        jsr -270(a6)
        jsr -270(a6)
        rts

rebuild:
        movea.l INTUI(a5),a6
        movea.l SCREEN(a5),a0
        jsr -378(a6)
        tst.l d0
        bne.w rebuild_no
        jsr -390(a6)
        tst.l d0
        bne.w rebuild_no
        moveq #1,d0
        rts
rebuild_no:
        moveq #0,d0
        rts

free_ucl:
        move.l UCL(a5),d0
        beq.w ucl_done
        movea.l d0,a0
        move.l 4(a0),d0
        beq.w ucl_header
        movea.l d0,a0
        movea.l GFX(a5),a6
        jsr -546(a6)                ; FreeCopList (only ours)
ucl_header:
        movea.l UCL(a5),a1
        moveq #12,d0
        movea.l 4.w,a6
        jsr -210(a6)
        clr.l UCL(a5)
ucl_done:
        rts

; D0 address, D1 bytes; TypeOfMem endpoints must both be CHIP.
chip_span:
        movem.l d2-d3/a6,-(sp)
        move.l d0,d2
        beq.w chip_no
        btst #0,d2
        bne.w chip_no
        tst.l d1
        beq.w chip_no
        move.l d2,d3
        subq.l #1,d1
        add.l d1,d3
        bcs.w chip_no
        movea.l 4.w,a6
        movea.l d2,a1
        jsr -534(a6)
        btst #1,d0
        beq.w chip_no
        movea.l d3,a1
        jsr -534(a6)
        andi.l #2,d0
        bra.w chip_out
chip_no:
        moveq #0,d0
chip_out:
        movem.l (sp)+,d2-d3/a6
        rts


; V40 dos_lib.fd: Open -30(D1/D2), Close -36(D1), Write -48(D1/D2/D3).
; Called after cleanup. D0=1 full trace written and closed, else 0.
p11_write_trace:
        movem.l d1-d7/a0-a6,-(sp)
        movea.l 4.w,a6
        lea dos_name(pc),a1
        moveq #39,d0
        jsr -552(a6)
        tst.l d0
        beq.w p11_log_no
        movea.l d0,a6
        move.l a6,-(sp)
        lea trace_name(pc),a0
        move.l a0,d1
        move.l #1006,d2
        jsr -30(a6)
        tst.l d0
        beq.s p11_log_open_fail
        move.l d0,-(sp)
        move.l d0,d1
        lea P11_TRACE(a5),a0
        move.l a0,d2
        move.l #TRACE_TOTAL,d3
        jsr -48(a6)
        cmpi.l #TRACE_TOTAL,d0
        seq d7
        andi.l #1,d7
        move.l (sp)+,d1
        jsr -36(a6)
        tst.l d0
        bne.s p11_log_close_lib
p11_log_open_fail:
        moveq #0,d7
p11_log_close_lib:
        movea.l (sp)+,a1
        movea.l 4.w,a6
        jsr -414(a6)
        move.l d7,d0
        bra.s p11_log_out
p11_log_no:
        moveq #0,d0
p11_log_out:
        movem.l (sp)+,d1-d7/a0-a6
        rts

        even
dos_name: dc.b "dos.library",0
trace_name: dc.b "RAM:P12_DB.BIN",0
        even

        even
gfx_name: dc.b "graphics.library",0
intui_name: dc.b "intuition.library",0
        even
screen_tags:
        dc.l $80000023,320,$80000024,256,$80000025,8
        dc.l $8000002d,15,$80000032,$21000
        dc.l $80000036,0,$80000038,1,$80000039,0
        dc.l $8000003e,0,$8000003f,1,0,0
window_tags:
        dc.l $80000064,0,$80000065,0,$80000066,320,$80000067,256
        dc.l $80000070
window_screen: dc.l 0
        dc.l $80000085,1,$80000088,1,$80000089,1,$8000008a,1,0,0
video_tags:
        dc.l $8000002c,16,$8000002d,16,$80000031,1
        dc.l $80000033,4,$80000024,0,0,0
sprite_tags:
        dc.l $81000000,SPRITE_WIDTH,0,0
attached_tags:
        dc.l $81000000,SPRITE_WIDTH,$81000008,1,0,0
get_tags:
        dc.l $82000020
get_num: dc.l 0
        dc.l 0,0
colours:
        dc.w $012,$fff,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        dc.w 0,$f22,$2f2,$22f,$ff2,$f2f,$2ff,$fff
        dc.w $840,$408,$084,$f80,$8f0,$08f,$f08,$aaa
; Four distinct 16px quarters. Each contains the 16 indices in a 4x4 grid.
; Quarters use XOR masks 0,15,5,10, so swaps or truncation are visible.
plane_a:
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
        dc.w $0f0f,$f0f0,$f0f0,$0f0f
plane_b:
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
        dc.w $00ff,$ff00,$00ff,$ff00
plane_c:
        dc.w $0000,$ffff,$ffff,$0000
        dc.w $0000,$ffff,$ffff,$0000
        dc.w $0000,$ffff,$ffff,$0000
        dc.w $0000,$ffff,$ffff,$0000
        dc.w $ffff,$0000,$0000,$ffff
        dc.w $ffff,$0000,$0000,$ffff
        dc.w $ffff,$0000,$0000,$ffff
        dc.w $ffff,$0000,$0000,$ffff
        dc.w $0000,$ffff,$ffff,$0000
        dc.w $0000,$ffff,$ffff,$0000
        dc.w $0000,$ffff,$ffff,$0000
        dc.w $0000,$ffff,$ffff,$0000
        dc.w $ffff,$0000,$0000,$ffff
        dc.w $ffff,$0000,$0000,$ffff
        dc.w $ffff,$0000,$0000,$ffff
        dc.w $ffff,$0000,$0000,$ffff
plane_d:
        dc.w $0000,$ffff,$0000,$ffff
        dc.w $0000,$ffff,$0000,$ffff
        dc.w $0000,$ffff,$0000,$ffff
        dc.w $0000,$ffff,$0000,$ffff
        dc.w $0000,$ffff,$0000,$ffff
        dc.w $0000,$ffff,$0000,$ffff
        dc.w $0000,$ffff,$0000,$ffff
        dc.w $0000,$ffff,$0000,$ffff
        dc.w $ffff,$0000,$ffff,$0000
        dc.w $ffff,$0000,$ffff,$0000
        dc.w $ffff,$0000,$ffff,$0000
        dc.w $ffff,$0000,$ffff,$0000
        dc.w $ffff,$0000,$ffff,$0000
        dc.w $ffff,$0000,$ffff,$0000
        dc.w $ffff,$0000,$ffff,$0000
        dc.w $ffff,$0000,$ffff,$0000
zero_plane:
        dcb.l 32,0
bitmap: dcb.b 40,0
        even
db_rastport: dcb.b 128,0
state: dcb.b STATE_BYTES,0
        even
staging0: dcb.b FULL_BODY,0
staging1: dcb.b FULL_BODY,0

        even
p9_manifest:
        dc.b "P12M"
        dc.l p11_stage-p9_start,p11_startup-p9_start,p11_other_ptrs-p9_start
        dc.l p11_fence-p9_start,p11_check-p9_start,p9_swap-p9_start
        dc.l state-p9_start,STATE_BYTES,p9_core-p9_start
        dc.l P9_BANK0,P9_PLAN,OVERLAY,P9_CTL,P9_R
        dc.l P11_READY,P11_SAFEGEN,P11_BASEX,P11_TRACE,P11_RECLAIMS
        dc.l p11_write_trace-p9_start,p11_banks-p9_start
p12_manifest:
        dc.b "DB2M"
        dc.l p12_change-p9_start,db_drain-p9_start,p9_context-p9_start
        dc.l p11_check-p9_start,db_release-p9_start
        dc.l DB_SB0,DB_FRONT,DB_PENDING,DB_READY,DB_DI0
        dc.l P12_DB_SWAPS,P12_DB_SAFE_COUNT,P12_DB_DISP_COUNT,P12_DB_REFUSALS
        dc.l KEEP,P9_W,P9_LEGACY
p9_core:
        include "M19_S3A3_EXCLUSIVE_FULLPAIR_MC68020.s"
