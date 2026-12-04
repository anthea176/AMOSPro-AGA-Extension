; AGA_NATIVE_MIN_CPU: MC68020
; P9c static diagnostic, derived from visual PASS P3c exact source
; 91e6f243f66244ce688748b81b6f1f5fe6ff41a2.
; Four independent open/close lifetimes, identical OS references/pattern,
; no double buffer, no live stream edits. Change one raster factor at a time:
; 1 late +32 y96 H16, 2 early -4 y96 H16, 3 early -4 y0 H16,
; 4 early -4 y0 H256. Four labelled 350-TOF observation windows.
; RC0 remains SOFTWARE ONLY. Stop on any nonzero RC, no further allocation.
; P9b remains historical: RC0, only three references visible.
; S3a.3 P3c - standalone AmigaDOS feasibility probe, NOT an AMOS extension.
; Derived from P3b 2337b52415ca933d492d471e12a5741d42cd06d1 and P2b
; d803b61668365a6096db0cdfedfafb97cb957324 (both visual PASS).
; Four attached 64x16 pairs, indices 0..15. SPR0/1 use screen-local Copper.
; OS owns neutral transparent nonattached descriptor 1, never attached data.
; V40 MoveSprite recursively moves attached odd neighbor of even sprite:
; keep bit7 clear in OS descriptor 1, and set it only in private DMA stream 1.
; OS allocates odd data 3/5/7 from planes 2/3 using SPRITEA_Attached.
; V39 Autodoc repair on owned detached odd data only; V40+ verify, never patch.
; 16-byte control, 16 bytes per row, 16-byte terminator. Legacy CTL +2,
; actual DMA CTL +8 (V40 simplesprites.asm 9795ab23dfb810f04511002fc05d20df48203027).
; V39 repair both byte +3 and +9, as in M19_S2D_EXT_ATTACH_V39_MC68020.s.
; No FreeSprite(0), no writes to GfxBase/IntuitionBase, no direct custom writes.
; Source only until assembled and qualified. Normal OS multitasking remains on.
; D0 DOS exit code: 0 = OS calls and merged Copper witness OK, visual still required.
; 10..29 = failing stage, 90.. = uncertain cleanup (retain DMA allocations).

        section probe,code

GFX     equ 0
INTUI   equ 4
SCREEN  equ 8
VP      equ 12
WINDOW  equ 16
BLANK   equ 20
UCL     equ 24
ATTACH  equ 28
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
CASE_HEIGHT equ 100
CASE_WAIT equ 104
STATE_BYTES equ 108
STREAM_BYTES equ 8192
STREAM_TOTAL equ 16384
SPRITE_WIDTH equ 64
SPRITE_WORDS equ 4
SPRITE_BYTES equ 288
SPRITE_HEAD equ 16
SPRITE_BODY equ 256
SPRITE_TAIL equ 272
GB_MEMTYPE equ 237
GB_WIDTH equ 444
GB_FMODE equ 446
HANDOFF_Y equ 32
HANDOFF_H equ $40
SPRITE_Y equ 96

diag_start:
        lea diag_case(pc),a0
        clr.l (a0)
diag_next_case:
        lea state(pc),a0
        moveq #26,d0
diag_clear:
        clr.l (a0)+
        dbra d0,diag_clear
        bsr.w diag_case_run
        tst.l d0
        bne.s diag_exit
        lea diag_case(pc),a0
        addq.l #1,(a0)
        cmpi.l #4,(a0)
        bcs.s diag_next_case
        moveq #0,d0
diag_exit:
        rts

diag_case_run:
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
        cmpi.w #453,18(a0)
        bcs.w early_close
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
        cmpi.w #612,16(a6)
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
        ; One guarded allocation split into two independent 8192-byte streams.
        ; At 64px, a full PAL field of unintended 16-byte fetches fits each half.
        ; No pointer to either stream is passed to graphics.library as a sprite.
        movea.l 4.w,a6
        move.l #STREAM_TOTAL,d0
        move.l #$10002,d1
        jsr -198(a6)                ; AllocMem CHIP | CLEAR
        move.l d0,DATA0(a5)
        beq.w failed
        move.l d0,d1
        andi.l #7,d1
        bne.w failed
        move.l #STREAM_TOTAL,d1
        bsr.w chip_span
        tst.l d0
        beq.w failed
        move.l DATA0(a5),d0
        addi.l #STREAM_BYTES,d0
        move.l d0,DATA1(a5)

        moveq #16,d0
        move.l d0,STAGE(a5)
        moveq #1,d7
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
        cmpi.b #$ff,166(a6)
        bne.w failed
        cmpi.b #1,448(a6)
        bne.w failed
        bsr.w wide_mode
        tst.l d0
        beq.w failed
        moveq #17,d0
        move.l d0,STAGE(a5)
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
        ; ATTACH only on the odd member. No private OS-field writes.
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
        bsr.w diag_label
        moveq #75,d7
        bsr.w show_frames           ; three attached reference pairs
        tst.l d0
        beq.w failed
        movea.l GFX(a5),a6
        ; Borrow only the control WORDS computed by OS for our owned sprite 1.
        ; Do not use MoveSprite/GetExtSprite on the Intuition-owned number 0.
        movea.l VP(a5),a0
        movea.l DESCS+4(a5),a1
        moveq #20,d0
        moveq #96,d1
        jsr -426(a6)
        movea.l DESCS+4(a5),a0
        move.l (a0),d0
        move.l d0,d1
        andi.l #7,d1
        bne.w failed
        move.l #SPRITE_BYTES,d1
        bsr.w chip_span
        tst.l d0
        beq.w failed
        movea.l DESCS+4(a5),a0
        movea.l (a0),a0
        move.l (a0),POSCTL(a5)
        move.w 8(a0),d0
        cmp.w POSCTL+2(a5),d0
        bne.w failed
        ; Neutral OS header MUST remain nonattached. The two private
        ; headers will share its position; only private odd gets ATTACH.
        btst #7,POSCTL+3(a5)
        bne.w failed
        ; Limit this timing probe to a 16-line sprite whose
        ; VSTART/VSTOP fit the low eight vertical bits; no 9/10-bit alias.
        move.w POSCTL+2(a5),d0
        andi.w #$e6,d0             ; ATTACH and extended vertical bits
        bne.w failed
        btst #7,1(a0)              ; AGA double-scan position bit
        bne.w failed
        moveq #0,d0
        move.w POSCTL(a5),d0
        lsr.w #8,d0                ; actual raster VSTART for screen-relative 96
        cmpi.w #SPRITE_Y,d0
        bcs.w failed
        cmpi.w #239,d0
        bhi.w failed
        move.w POSCTL+2(a5),d1
        lsr.w #8,d1
        move.w d0,d2
        addi.w #16,d2
        cmp.w d2,d1
        bne.w failed
        ; Original OS calibration at y96 has been checked above.
        ; Derive private geometry, WAIT and reset without touching live data.
        bsr.w diag_geometry
        cmpi.l #1,d0
        bne.w failed
        ; Populate only our Chip allocation. The clear tail is the terminator
        ; and guard, not part of the actual sprite image.
        movea.l DATA0(a5),a1
        move.l POSCTL(a5),(a1)+      ; even POS/legacy CTL, ATTACH clear
        clr.l (a1)+                 ; remainder of POS fetch
        move.w POSCTL+2(a5),(a1)+    ; actual DMA CTL at +8
        clr.w (a1)+
        clr.l (a1)+                 ; remainder of CTL fetch
        movea.l DESCS(a5),a0
        movea.l (a0),a0
        adda.w #SPRITE_HEAD,a0
        bsr.w diag_copy_body
        tst.l (a1)
        bne.w failed
        tst.l 4(a1)
        bne.w failed
        tst.l 8(a1)
        bne.w failed
        tst.l 12(a1)
        bne.w failed
        ; Odd 3 uses the same diagnostic high planes as odd 1. Read only
        ; our immutable pixels from it; this shared-pattern probe does not
        ; change its header or any live OS data.
        movea.l DATA1(a5),a1
        move.l POSCTL(a5),d0
        ori.l #$80,d0
        move.l d0,(a1)+             ; odd legacy CTL, ATTACH set
        clr.l (a1)+
        move.w d0,(a1)+             ; actual DMA CTL, ATTACH set at +8
        clr.w (a1)+
        clr.l (a1)+
        movea.l DESCS+12(a5),a0
        movea.l (a0),a0
        adda.w #SPRITE_HEAD,a0
        bsr.w diag_copy_body
        tst.l (a1)
        bne.w failed
        tst.l 4(a1)
        bne.w failed
        tst.l 8(a1)
        bne.w failed
        tst.l 12(a1)
        bne.w failed

        moveq #18,d0
        move.l d0,STAGE(a5)
        movea.l 4.w,a6
        moveq #12,d0
        move.l #$10001,d1           ; MEMF_PUBLIC | MEMF_CLEAR
        jsr -198(a6)
        move.l d0,UCL(a5)
        beq.w failed
        movea.l d0,a0
        moveq #12,d0
        movea.l GFX(a5),a6
        jsr -594(a6)                ; UCopperListInit
        tst.l d0
        beq.w failed
        ; After sprite DMA slots, redirect BOTH pointers and force BOTH
        ; control fetches on the next line. All eight MOVEs must fit before
        ; the next sprite DMA slots; actual raster timing is a native test.
        move.l CASE_WAIT(a5),d0
        moveq #HANDOFF_H,d1
        bsr.w cop_wait
        move.l #$dff120,d0
        move.l DATA0(a5),d1
        swap d1
        andi.l #$ffff,d1
        bsr.w cop_move
        move.l #$dff122,d0
        move.l DATA0(a5),d1
        andi.l #$ffff,d1
        bsr.w cop_move
        move.l #$dff124,d0
        move.l DATA1(a5),d1
        swap d1
        andi.l #$ffff,d1
        bsr.w cop_move
        move.l #$dff126,d0
        move.l DATA1(a5),d1
        andi.l #$ffff,d1
        bsr.w cop_move
        move.l #$dff140,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w cop_move
        move.l #$dff142,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w cop_move
        move.l #$dff148,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w cop_move
        move.l #$dff14a,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w cop_move
        move.l #10000,d0
        move.l #255,d1
        bsr.w cop_wait              ; CEND (CWait+CBump)
        movea.l UCL(a5),a0
        movea.l 4(a0),a1
        cmpa.l 8(a0),a1
        bne.w failed
        cmpi.w #10,28(a1)
        bne.w failed
        bsr.w front
        tst.l d0
        beq.w failed
        movea.l VP(a5),a0
        tst.l 20(a0)
        bne.w failed
        move.l UCL(a5),20(a0)       ; OWN private ViewPort, never foreign list
        moveq #1,d0
        move.l d0,ATTACH(a5)
        moveq #19,d0
        move.l d0,STAGE(a5)
        bsr.w rebuild
        tst.l d0
        beq.w failed
        bsr.w two_frames
        bsr.w merged
        tst.l d0
        beq.w failed
        moveq #20,d0
        move.l d0,STAGE(a5)
        move.l #350,d7
        bsr.w show_frames           ; four complete attached sprites
        tst.l d0
        beq.w failed
        moveq #21,d0
        move.l d0,STAGE(a5)
        bsr.w detach
        tst.l d0
        beq.w failed
        ; Retire odd 1 before making the OS cursor visible again.
        ; The other three pairs remain allocated and displayed.
        moveq #1,d7
        bsr.w release_one
        tst.l d0
        beq.w failed
        bsr.w two_frames
        movea.l INTUI(a5),a6
        movea.l WINDOW(a5),a0
        jsr -60(a6)                 ; ClearPointer, normal cursor restored
        move.l #100,d7
        bsr.w show_frames           ; three pairs + normal cursor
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
        tst.l ATTACH(a5)
        beq.w release_channels
        bsr.w detach
        tst.l d0
        bne.w release_channels
        move.l #90,RESULT(a5)
        ; Keep hard reservations until the screen is closed and fenced.
        ; Do not detach odd 1 or restore the visible pointer on a live overlay.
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
        tst.l ATTACH(a5)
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
        tst.l ATTACH(a5)
        beq.w close_done
        clr.l ATTACH(a5)
        clr.l UCL(a5)
close_done:
        tst.l GFX(a5)
        beq.w close_libs
        bsr.w two_frames
        tst.l OWNED(a5)
        bne.w release_channels     ; fallback CloseScreen succeeded and fenced
        tst.l KEEP(a5)
        bne.w close_libs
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
        move.l DATA0(a5),d0
        beq.w free_blank
        movea.l d0,a1
        move.l #STREAM_TOTAL,d0
        movea.l 4.w,a6
        jsr -210(a6)
        clr.l DATA0(a5)
        clr.l DATA1(a5)
free_blank:
        move.l BLANK(a5),d0
        beq.w close_libs
        movea.l d0,a1
        moveq #72,d0
        movea.l 4.w,a6
        jsr -210(a6)
        bra.w close_libs
close_uncertain:
        move.l #92,RESULT(a5)       ; preserve all potentially live allocations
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
done:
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

; Front test: private viewport is active head, progressive, not VP_HIDE.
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
        tst.l ATTACH(a5)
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

detach:
        movea.l VP(a5),a0
        move.l UCL(a5),d0
        cmp.l 20(a0),d0
        bne.w detach_no
        clr.l 20(a0)
        bsr.w rebuild
        tst.l d0
        beq.w reattach
        bsr.w two_frames
        clr.l ATTACH(a5)
        bsr.w free_ucl
        moveq #1,d0
        rts
reattach:
        movea.l VP(a5),a0
        move.l UCL(a5),20(a0)
        bsr.w rebuild
detach_no:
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

cop_move:
        movea.l UCL(a5),a1
        movea.l GFX(a5),a6
        jsr -372(a6)
        bra.w cop_bump
cop_wait:
        movea.l UCL(a5),a1
        movea.l GFX(a5),a6
        jsr -378(a6)
cop_bump:
        movea.l UCL(a5),a1
        jsr -366(a6)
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

; Check the ACTUAL merged LOF: same late WAIT, eight ordered SPR0/1 writes,
; no competing sprite-0/1 data writes. Not a bus-cycle timing proof.
; Copper list is read-only. Count/extent bounds are those of the probe.
; No claim that modeled CPU proves raster timing or image output.
merged:
        movea.l 4.w,a6
        jsr -132(a6)
        bsr.w merged_locked
        move.l d0,-(sp)
        movea.l 4.w,a6
        jsr -138(a6)
        move.l (sp)+,d0
        rts
merged_locked:
        bsr.w front_locked
        tst.l d0
        beq.w merged_no
        movea.l GFX(a5),a0
        movea.l 34(a0),a1
        move.l 4(a1),d0
        beq.w merged_no
        movea.l d0,a1
        movea.l 4(a1),a3
        cmpa.l 50(a0),a3
        bne.w merged_no
        moveq #0,d5
        move.w 8(a1),d5
        beq.w merged_no
        cmpi.l #8192,d5
        bhi.w merged_no
        move.l a3,d0
        move.l d5,d1
        lsl.l #2,d1
        bsr.w chip_span
        tst.l d0
        beq.w merged_no
        lea expected(pc),a2
        move.w DATA0(a5),2(a2)
        move.w DATA0+2(a5),6(a2)
        move.w DATA1(a5),10(a2)
        move.w DATA1+2(a5),14(a2)
        move.w RESET0(a5),18(a2)
        move.w RESET0(a5),22(a2)
        move.w RESET0(a5),26(a2)
        move.w RESET0(a5),30(a2)
        moveq #0,d6
        moveq #0,d4                ; most recent WAIT (full instruction)
scan:
        move.l (a3)+,d0
        cmpi.l #$fffffffe,d0
        beq.w end_scan
        swap d0
        btst #0,d0
        beq.w scan_move
        swap d0
        move.l d0,d4
        bra.w scan_next
scan_move:
        andi.w #$01fe,d0
        cmpi.w #$120,d0
        beq.w check_move
        cmpi.w #$122,d0
        beq.w check_move
        cmpi.w #$124,d0
        beq.w check_move
        cmpi.w #$126,d0
        beq.w check_move
        cmpi.w #$140,d0
        beq.w check_move
        cmpi.w #$142,d0
        beq.w check_move
        cmpi.w #$144,d0
        beq.w merged_no
        cmpi.w #$146,d0
        beq.w merged_no
        cmpi.w #$148,d0
        beq.w check_move
        cmpi.w #$14a,d0
        beq.w check_move
        cmpi.w #$14c,d0
        beq.w merged_no
        cmpi.w #$14e,d0
        beq.w merged_no
        cmpi.w #$1fc,d0
        bne.w scan_next
        ; If the selected LOF includes FMODE writes, their sprite field
        ; must agree with the OS state. Never write FMODE ourselves.
        swap d0
        andi.w #$c,d0
        movea.l GFX(a5),a0
        move.w GB_FMODE(a0),d1
        andi.w #$c,d1
        cmp.w d1,d0
        bne.w merged_no
        bra.w scan_next
check_move:
        cmp.l WAIT0(a5),d4
        bne.w merged_no
        cmpi.l #8,d6
        bcc.w merged_no
        cmp.w (a2),d0
        bne.w merged_no
        swap d0
        cmp.w 2(a2),d0
        bne.w merged_no
        lea 4(a2),a2
        addq.l #1,d6
scan_next:
        subq.l #1,d5
        bne.w scan
        bra.w merged_no
end_scan:
        cmpi.l #8,d6
        bne.w merged_no
        moveq #1,d0
        rts
merged_no:
        moveq #0,d0
        rts

; Private, pure geometry helper. A5 state, original OS POSCTL at y96.
; Output only on success. No OS calls, hardware reads/writes or publication.
diag_geometry:
        movem.l d1-d7/a0,-(sp)
        move.l POSCTL(a5),d0
        move.l d0,d1
        swap d1
        lsr.w #8,d1
        andi.l #$ff,d1
        subi.l #96,d1
        cmpi.l #30,d1
        bcs.w diag_geo_no
        cmpi.l #48,d1
        bhi.w diag_geo_no
        move.l diag_case(pc),d4
        cmpi.l #3,d4
        bhi.w diag_geo_no
        lea diag_params(pc),a0
        lsl.l #3,d4
        adda.l d4,a0
        move.w (a0),d5
        ext.l d5
        moveq #0,d6
        move.w 2(a0),d6
        moveq #0,d7
        move.w 4(a0),d7
        move.l d1,d2
        add.l d6,d2
        move.l d2,d3
        add.l d7,d3
        cmpi.l #304,d3
        bhi.w diag_geo_no
        move.l d1,d4
        add.l d5,d4
        cmpi.l #26,d4
        bcs.w diag_geo_no
        move.l d4,d1
        addq.l #4,d1
        cmp.l d2,d1
        bhi.w diag_geo_no
        ; Same full WAIT as P3c/I2f; force reset on next raster line.
        move.l d4,d1
        lsl.l #8,d1
        ori.w #$41,d1
        swap d1
        move.w #$fffe,d1
        move.l d1,WAIT0(a5)
        addq.l #1,d4
        lsl.w #8,d4
        move.w d4,RESET0(a5)
        ; Preserve calibrated horizontal bits. Re-encode 9-bit VSTART/VSTOP.
        andi.l #$00ff0001,d0
        move.l d2,d4
        andi.l #$ff,d4
        lsl.w #8,d4
        swap d4
        or.l d4,d0
        move.l d3,d4
        andi.l #$ff,d4
        lsl.w #8,d4
        or.l d4,d0
        btst #8,d2
        beq.s diag_geo_stop
        ori.l #4,d0
diag_geo_stop:
        btst #8,d3
        beq.s diag_geo_store
        ori.l #2,d0
diag_geo_store:
        move.l d0,POSCTL(a5)
        move.l d7,CASE_HEIGHT(a5)
        move.l d5,CASE_WAIT(a5)
        moveq #1,d0
        bra.s diag_geo_out
diag_geo_no:
        moveq #0,d0
diag_geo_out:
        movem.l (sp)+,d1-d7/a0
        rts

; A0 exact P3c 16-row body, A1 detached CHIP destination after header.
; Repeat the SAME pattern to H16 or H256; returns A1 at terminator.
; Caller proved exact 8192-byte allocation, disjoint source/destination.
diag_copy_body:
        movem.l d6-d7/a0/a2,-(sp)
        movea.l a0,a2
        move.l CASE_HEIGHT(a5),d7
        lsr.l #4,d7
diag_copy_block:
        movea.l a2,a0
        moveq #64,d6
diag_copy_long:
        move.l (a0)+,(a1)+
        subq.l #1,d6
        bne.s diag_copy_long
        subq.l #1,d7
        bne.s diag_copy_block
        movem.l (sp)+,d6-d7/a0/a2
        rts

; Labels are in the playfield, outside the private column; same graphics LVO
; sequence as P9b. Nothing is drawn into the sprite allocation here.
diag_rp:
        movea.l WINDOW(a5),a1
        movea.l 50(a1),a1
        movea.l GFX(a5),a6
        rts
diag_label:
        movem.l d2-d7/a2-a4,-(sp)
        bsr.s diag_rp
        moveq #1,d0
        jsr -342(a6)
        bsr.s diag_rp
        moveq #0,d0
        jsr -348(a6)
        bsr.s diag_rp
        moveq #1,d0
        jsr -354(a6)
        bsr.s diag_rp
        moveq #96,d0
        moveq #20,d1
        jsr -240(a6)
        bsr.s diag_rp
        move.l diag_case(pc),d0
        mulu.w #20,d0
        lea diag_labels(pc),a0
        adda.l d0,a0
        moveq #20,d0
        jsr -60(a6)
        movea.l GFX(a5),a6
        jsr -228(a6)
        movem.l (sp)+,d2-d7/a2-a4
        rts

        even
diag_params:
        dc.w 32,96,16,0
        dc.w -4,96,16,0
        dc.w -4,0,16,0
        dc.w -4,0,256,0
diag_labels:
        dc.b "P9C 1 LATE Y96 H16  "
        dc.b "P9C 2 EARLY Y96 H16 "
        dc.b "P9C 3 EARLY Y0 H16  "
        dc.b "P9C 4 EARLY Y0 H256 "
        even
diag_case: dc.l 0
diag_manifest:
        dc.b "P9CM"
        dc.l diag_geometry-diag_start,diag_copy_body-diag_start
        dc.l diag_case-diag_start,state-diag_start,STATE_BYTES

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
expected:
        dc.w $120,0,$122,0,$124,0,$126,0
        dc.w $140,0,$142,0,$148,0,$14a,0
bitmap: dcb.b 40,0
        even
state: dcb.b STATE_BYTES,0
