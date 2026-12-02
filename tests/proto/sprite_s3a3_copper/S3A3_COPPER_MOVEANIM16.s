; AGA_NATIVE_MIN_CPU: MC68020
; S3a.3 P4c - standalone AmigaDOS movement + animation probe, NOT AMOS.
; Derived from P4a f376c41e03b24b9ce7020894f073671a26ba7764 (WinUAE RC0)
; and P4b c9e35cf56a7fb9790f728bef9fcd9c85e5189af5 (WinUAE visual PASS).
; 256 accepted positions, 32 image transitions, fixed 16px ATTACH pair 0/1
; ownership and three fixed OS-owned reference pairs as in P4a/P4b.
; MoveSprite on owned neutral 1 calibrates every requested position.
; One bounded critical section per accepted frame: two LONG headers plus
; 32 unrolled body LONG writes only at indexes divisible by 8.
; WaitTOF, front/LOF/UCL, VBeamPos <= WAIT-16, publication, VBeamPos < WAIT,
; Enable. Late arrival retries without a write or an advance of either index.
; RC25 = post-copy beam too late or wrapped; bytes already written, no rollback.
; No blocking calls, allocation, loop, or Copper reconstruction under Disable.
; Private streams retain their addresses, terminators and padding.
; Same V39 repair, neutral descriptor, ownership and cleanup as P4a.
; RC0 = 256 publications and clean return; visual/physical timing still required.
; RC22 deadline, RC23 calibration, RC24 identity; other RC as P4a.
; Beam witnesses do not measure DMA cycles or actual IRQ duration.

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
TOP0    equ 100
EARLY_LIMIT equ 104
LOF_WITNESS equ 108
STATE_BYTES equ 112
STREAM_BYTES equ 4096
STREAM_TOTAL equ 8192
SPRITE_WIDTH equ 16
SPRITE_WORDS equ 1
SPRITE_BYTES equ 72
SPRITE_HEAD equ 4
SPRITE_BODY equ 64
SPRITE_TAIL equ 68
GB_WIDTH equ 444
GB_FMODE equ 446
HANDOFF_Y equ 32
HANDOFF_H equ $40
SPRITE_Y equ 112
MOVE_FRAMES equ 256
MAX_RETRIES equ 32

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

        moveq #15,d0
        move.l d0,STAGE(a5)
        lea bitmap(pc),a0
        moveq #4,d0
        moveq #SPRITE_WIDTH,d1
        moveq #16,d2
        jsr -390(a6)                ; InitBitMap
        lea bitmap(pc),a0
        cmpi.w #2,(a0)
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
        andi.l #1,d1
        bne.w failed
        move.l #SPRITE_BYTES,d1
        bsr.w chip_span
        tst.l d0
        beq.w failed
        movea.l DESCS(a5,d7.l*4),a0
        movea.l (a0),a0
        tst.l SPRITE_TAIL(a0)
        bne.w failed
        cmpi.l #1,d7
        beq.s neutral_data
        btst #0,d7
        beq.s even_data
        movea.l GFX(a5),a6
        cmpi.w #39,20(a6)
        bne.s check_odd
        bset #7,3(a0)             ; documented V39 workaround, detached only
check_odd:
        btst #7,3(a0)
        beq.w failed
        bra.s attach_data_ok
neutral_data:
        ; Prove all 16 rows are transparent before acquiring channel 1.
        lea SPRITE_HEAD(a0),a1
        moveq #16,d6
neutral_check:
        tst.l (a1)+
        bne.w failed
        subq.l #1,d6
        bne.s neutral_check
even_data:
        btst #7,3(a0)
        bne.w failed
attach_data_ok:
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w alloc_loop
        ; One guarded allocation split into two independent 4096-byte streams.
        ; At 16px, a full PAL field of unintended fetches fits each half.
        ; No pointer to either stream is passed to graphics.library as a sprite.
        movea.l 4.w,a6
        move.l #STREAM_TOTAL,d0
        move.l #$10002,d1
        jsr -198(a6)                ; AllocMem CHIP | CLEAR
        move.l d0,DATA0(a5)
        beq.w failed
        move.l d0,d1
        andi.l #1,d1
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
        lsl.l #6,d0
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
        moveq #SPRITE_Y,d1
        jsr -426(a6)
        movea.l DESCS+4(a5),a0
        move.l (a0),d0
        move.l d0,d1
        andi.l #1,d1
        bne.w failed
        move.l #SPRITE_BYTES,d1
        bsr.w chip_span
        tst.l d0
        beq.w failed
        movea.l DESCS+4(a5),a0
        movea.l (a0),a0
        move.l (a0),POSCTL(a5)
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
        move.l d0,d2
        subi.l #SPRITE_Y,d2
        ; Full path must fit VSTART/VSTOP low eight bits.
        cmpi.l #64,d2
        bhi.w failed
        move.l d2,TOP0(a5)
        move.w POSCTL+2(a5),d1
        lsr.w #8,d1
        move.w d0,d2
        addi.w #16,d2
        cmp.w d2,d1
        bne.w failed
        ; The next raster line after our late CWAIT is a forced VSTOP.
        ; Equal VSTART and VSTOP -> fetch new control words, no dummy output.
        subi.w #SPRITE_Y-HANDOFF_Y-1,d0
        moveq #0,d2
        move.w d0,d2
        subi.l #17,d2             ; at least 16 full lines before the WAIT
        move.l d2,EARLY_LIMIT(a5)
        lsl.w #8,d0
        move.w d0,RESET0(a5)
        subi.w #$100,d0
        ori.w #HANDOFF_H+1,d0
        swap d0
        move.w #$fffe,d0
        move.l d0,WAIT0(a5)
        ; Populate only our Chip allocation. The clear tail is the terminator
        ; and guard, not part of the actual sprite image.
        movea.l DATA0(a5),a1
        move.l POSCTL(a5),(a1)+      ; even POS/CTL, ATTACH clear
        movea.l DESCS(a5),a0
        movea.l (a0),a0
        addq.l #SPRITE_HEAD,a0
        moveq #16,d6
copy_stream:
        move.l (a0)+,(a1)+
        subq.l #1,d6
        bne.w copy_stream
        tst.l (a1)
        bne.w failed
        ; Odd 3 uses the same diagnostic high planes as odd 1. Read only
        ; our immutable pixels from it; this shared-pattern probe does not
        ; change its header or any live OS data.
        movea.l DATA1(a5),a1
        move.l POSCTL(a5),d0
        ori.l #$80,d0
        move.l d0,(a1)+
        movea.l DESCS+12(a5),a0
        movea.l (a0),a0
        addq.l #SPRITE_HEAD,a0
        moveq #16,d6
copy_odd:
        move.l (a0)+,(a1)+
        subq.l #1,d6
        bne.s copy_odd
        tst.l (a1)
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
        moveq #HANDOFF_Y,d0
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
        bsr.w motion_frames         ; 0/1 moves and rotates its image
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

; Read-only observation of the OS-negotiated 16px global mode.
wide_mode:
        movea.l GFX(a5),a0
        cmpi.w #SPRITE_WORDS,GB_WIDTH(a0)
        bne.s wide_no
        move.w GB_FMODE(a0),d0
        andi.w #$c,d0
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

; Move only pair 0/1 over a 64x64 path below the three reference pairs.
; 256 accepted positions, one per frame when on time, repeated corner
; samples intentional. d7 is position index, d6 remaining late retries.
; Calibrate OUTSIDE the short critical section. No live Copper mutation.
motion_frames:
        moveq #0,d7
motion_next:
        bsr.w front
        tst.l d0
        beq.w motion_no
        move.l d7,d2
        andi.l #63,d2
        moveq #20,d4
        moveq #SPRITE_Y,d5
        btst #7,d7
        bne.s motion_lower
        btst #6,d7
        bne.s motion_down
        add.l d2,d4                ; top edge, x 20..83
        bra.s motion_cal
motion_down:
        addi.l #63,d4
        add.l d2,d5                ; right edge, y 112..175
        bra.s motion_cal
motion_lower:
        addi.l #63,d5
        btst #6,d7
        bne.s motion_up
        addi.l #63,d4
        sub.l d2,d4                ; bottom edge, x 83..20
        bra.s motion_cal
motion_up:
        sub.l d2,d5                ; left edge, y 175..112
motion_cal:
        movea.l VP(a5),a0
        movea.l DESCS+4(a5),a1
        move.l d4,d0
        move.l d5,d1
        movea.l GFX(a5),a6
        jsr -426(a6)               ; owned transparent neutral descriptor
        movea.l DESCS+4(a5),a0
        movea.l (a0),a0
        move.l (a0),d3             ; candidate even POS/CTL
        move.l d3,d0
        andi.l #$008000e6,d0       ; scan double, ATTACH, vertical extension
        bne.w motion_cal_bad
        move.l d3,d0
        rol.l #8,d0
        andi.l #255,d0             ; VSTART
        move.l TOP0(a5),d1
        add.l d5,d1
        cmp.l d1,d0
        bne.w motion_cal_bad
        move.l d3,d0
        lsr.w #8,d0
        andi.l #255,d0             ; VSTOP
        addi.l #16,d1
        cmp.l d1,d0
        bne.w motion_cal_bad
        ; Low-res HSTART = POS low byte * 2 + CTL bit0.
        ; Compare delta against initial OS calibration, retaining fine bits.
        move.l POSCTL(a5),d0
        move.l d0,d1
        swap d0
        andi.l #255,d0
        add.l d0,d0
        andi.l #1,d1
        or.l d1,d0
        subi.l #20,d0
        add.l d4,d0
        move.l d3,d1
        swap d1
        andi.l #255,d1
        add.l d1,d1
        move.l d3,d2
        andi.l #1,d2
        or.l d2,d1
        cmp.l d0,d1
        bne.w motion_cal_bad
        move.l POSCTL(a5),d0
        eor.l d3,d0
        andi.l #$18,d0
        bne.w motion_cal_bad
        move.l d3,d4
        ori.l #$80,d4              ; odd header, identical position + ATTACH
        movea.l DATA0(a5),a2
        movea.l DATA1(a5),a3
        ; Same immutable 4-image table as P4b. At t=0,8,...,248 publish
        ; image (t/8+1) mod 4; all intervening frames retain their pixels.
        move.l d7,d0
        lsr.l #3,d0
        addq.l #1,d0
        andi.l #3,d0
        lsl.l #7,d0
        lea animation_pixels(pc),a4
        adda.l d0,a4
        moveq #MAX_RETRIES,d6
motion_wait:
        movea.l GFX(a5),a6
        jsr -270(a6)               ; WaitTOF, interrupts enabled
        movea.l 4.w,a6
        jsr -120(a6)               ; Disable: bounded publication only
        bsr.w front_locked
        tst.l d0
        beq.w motion_abort
        movea.l VP(a5),a0
        move.l UCL(a5),d0
        cmp.l 20(a0),d0
        bne.w motion_identity
        movea.l GFX(a5),a6
        move.l LOF_WITNESS(a5),d0
        cmp.l 50(a6),d0
        bne.w motion_identity
        jsr -384(a6)               ; VBeamPos, read-only, no wait
        cmp.l EARLY_LIMIT(a5),d0
        bhi.w motion_late
        move.l d0,d5               ; pre-publication beam witness
        move.l d3,(a2)+
        move.l d4,(a3)+
        move.l d7,d0
        andi.l #7,d0
        bne.w motion_post
        ; Exactly 128 body bytes in addition to the 8 header bytes.
        ; No OS call or task switch between any of the paired writes.
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
        move.l (a4)+,(a2)+
        move.l (a4)+,(a3)+
motion_post:
        jsr -384(a6)              ; coarse post-publication witness
        cmp.l d5,d0
        bcs.w motion_overrun
        move.l EARLY_LIMIT(a5),d1
        addi.l #15,d1
        cmp.l d1,d0
        bhi.w motion_overrun
        movea.l 4.w,a6
        jsr -126(a6)               ; Enable immediately
        addq.l #1,d7
        cmpi.l #MOVE_FRAMES,d7
        bcs.w motion_next
        moveq #1,d7
        bra.w show_frames          ; last published position gets a frame
motion_late:
        movea.l 4.w,a6
        jsr -126(a6)               ; NEVER wait with interrupts disabled
        subq.l #1,d6
        bne.w motion_wait
        move.l #22,STAGE(a5)
        bra.w motion_no
motion_overrun:
        move.l #25,STAGE(a5)
        bra.w motion_abort
motion_identity:
        move.l #24,STAGE(a5)
motion_abort:
        movea.l 4.w,a6
        jsr -126(a6)
        bra.w motion_no
motion_cal_bad:
        move.l #23,STAGE(a5)
motion_no:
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
        movea.l GFX(a5),a0
        move.l 50(a0),LOF_WITNESS(a5) ; exact witnessed list, read-only thereafter
        moveq #1,d0
        rts
merged_no:
        moveq #0,d0
        rts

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
        dc.w $012,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        dc.w 0,$f22,$2f2,$22f,$ff2,$f2f,$2ff,$fff
        dc.w $840,$408,$084,$f80,$8f0,$08f,$f08,$aaa
; 4x4 blocks of 4x4 pixels, row-major colour indices 0..15.
plane_a:
        dcb.w 16,$0f0f
plane_b:
        dcb.w 16,$00ff
plane_c:
        dcb.w 4,$0000
        dcb.w 4,$ffff
        dcb.w 4,$0000
        dcb.w 4,$ffff
plane_d:
        dcb.w 8,$0000
        dcb.w 8,$ffff
zero_plane:
        dcb.w 16,0
; Four orientations of the same 16-index diagnostic image.
; Each row is plane0/1 LONG then plane2/3 LONG, 128 bytes per frame.
        even
animation_pixels:
        ; frame 0
        dc.w $0f0f,$00ff,$0000,$0000
        dc.w $0f0f,$00ff,$0000,$0000
        dc.w $0f0f,$00ff,$0000,$0000
        dc.w $0f0f,$00ff,$0000,$0000
        dc.w $0f0f,$00ff,$ffff,$0000
        dc.w $0f0f,$00ff,$ffff,$0000
        dc.w $0f0f,$00ff,$ffff,$0000
        dc.w $0f0f,$00ff,$ffff,$0000
        dc.w $0f0f,$00ff,$0000,$ffff
        dc.w $0f0f,$00ff,$0000,$ffff
        dc.w $0f0f,$00ff,$0000,$ffff
        dc.w $0f0f,$00ff,$0000,$ffff
        dc.w $0f0f,$00ff,$ffff,$ffff
        dc.w $0f0f,$00ff,$ffff,$ffff
        dc.w $0f0f,$00ff,$ffff,$ffff
        dc.w $0f0f,$00ff,$ffff,$ffff
        ; frame 1
        dc.w $ffff,$ffff,$0f0f,$00ff
        dc.w $ffff,$ffff,$0f0f,$00ff
        dc.w $ffff,$ffff,$0f0f,$00ff
        dc.w $ffff,$ffff,$0f0f,$00ff
        dc.w $0000,$ffff,$0f0f,$00ff
        dc.w $0000,$ffff,$0f0f,$00ff
        dc.w $0000,$ffff,$0f0f,$00ff
        dc.w $0000,$ffff,$0f0f,$00ff
        dc.w $ffff,$0000,$0f0f,$00ff
        dc.w $ffff,$0000,$0f0f,$00ff
        dc.w $ffff,$0000,$0f0f,$00ff
        dc.w $ffff,$0000,$0f0f,$00ff
        dc.w $0000,$0000,$0f0f,$00ff
        dc.w $0000,$0000,$0f0f,$00ff
        dc.w $0000,$0000,$0f0f,$00ff
        dc.w $0000,$0000,$0f0f,$00ff
        ; frame 2
        dc.w $f0f0,$ff00,$ffff,$ffff
        dc.w $f0f0,$ff00,$ffff,$ffff
        dc.w $f0f0,$ff00,$ffff,$ffff
        dc.w $f0f0,$ff00,$ffff,$ffff
        dc.w $f0f0,$ff00,$0000,$ffff
        dc.w $f0f0,$ff00,$0000,$ffff
        dc.w $f0f0,$ff00,$0000,$ffff
        dc.w $f0f0,$ff00,$0000,$ffff
        dc.w $f0f0,$ff00,$ffff,$0000
        dc.w $f0f0,$ff00,$ffff,$0000
        dc.w $f0f0,$ff00,$ffff,$0000
        dc.w $f0f0,$ff00,$ffff,$0000
        dc.w $f0f0,$ff00,$0000,$0000
        dc.w $f0f0,$ff00,$0000,$0000
        dc.w $f0f0,$ff00,$0000,$0000
        dc.w $f0f0,$ff00,$0000,$0000
        ; frame 3
        dc.w $0000,$0000,$f0f0,$ff00
        dc.w $0000,$0000,$f0f0,$ff00
        dc.w $0000,$0000,$f0f0,$ff00
        dc.w $0000,$0000,$f0f0,$ff00
        dc.w $ffff,$0000,$f0f0,$ff00
        dc.w $ffff,$0000,$f0f0,$ff00
        dc.w $ffff,$0000,$f0f0,$ff00
        dc.w $ffff,$0000,$f0f0,$ff00
        dc.w $0000,$ffff,$f0f0,$ff00
        dc.w $0000,$ffff,$f0f0,$ff00
        dc.w $0000,$ffff,$f0f0,$ff00
        dc.w $0000,$ffff,$f0f0,$ff00
        dc.w $ffff,$ffff,$f0f0,$ff00
        dc.w $ffff,$ffff,$f0f0,$ff00
        dc.w $ffff,$ffff,$f0f0,$ff00
        dc.w $ffff,$ffff,$f0f0,$ff00
expected:
        dc.w $120,0,$122,0,$124,0,$126,0
        dc.w $140,0,$142,0,$148,0,$14a,0
bitmap: dcb.b 40,0
        even
state: dcb.b STATE_BYTES,0
