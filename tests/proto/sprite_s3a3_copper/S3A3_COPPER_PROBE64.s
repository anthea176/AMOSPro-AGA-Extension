; AGA_NATIVE_MIN_CPU: MC68020
; S3a.3 P2b - standalone AmigaDOS feasibility probe, NOT an AMOS extension.
; Derived from P2a afb5a1f8baf5d4213081d1bfc1c88a5e4e0cdff8, unchanged.
; Eight static 64x16 sprites, two rows of four. OS negotiates 4-word width.
; V40 simplesprites.asm 9795ab23dfb810f04511002fc05d20df48203027:
; POS at 0, legacy CTL at 2, actual DMA CTL at 8, other header words padded.
; 16-byte control, 16 bytes per row, 16-byte terminator.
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
STATE_BYTES equ 96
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
HANDOFF_Y equ 32
HANDOFF_H equ $40
SPRITE_Y equ 96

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
        ; 64px needs the full 4x AA memory fetch capability (MemType=3).
        ; graphics.library negotiates the mode, no raw FMODE write.
        cmpi.b #3,GB_MEMTYPE(a6)
        bne.w failed

        moveq #15,d0
        move.l d0,STAGE(a5)
        lea bitmap(pc),a0
        moveq #2,d0
        moveq #SPRITE_WIDTH,d1
        moveq #16,d2
        jsr -390(a6)                ; InitBitMap
        lea bitmap(pc),a0
        cmpi.w #8,(a0)
        bne.w failed
        cmpi.w #16,2(a0)
        bne.w failed
        cmpi.b #2,5(a0)
        bne.w failed
        lea plane_a(pc),a1
        move.l a1,8(a0)
        lea plane_b(pc),a1
        move.l a1,12(a0)
        moveq #0,d7
alloc_loop:
        lea bitmap(pc),a2
        lea sprite_tags(pc),a1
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
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w alloc_loop
        ; Private padded stream: 16-byte header, 256 pixel bytes, 16-byte end.
        ; At 64px, a full PAL field of unintended 16-byte fetches is < 8192 bytes.
        ; This bounds a bad state transition, not arbitrary torn pointer writes.
        movea.l 4.w,a6
        move.l #STREAM_BYTES,d0
        move.l #$10002,d1
        jsr -198(a6)                ; AllocMem CHIP | CLEAR
        move.l d0,DATA0(a5)
        beq.w failed
        move.l d0,d1
        andi.l #7,d1
        bne.w failed
        move.l #STREAM_BYTES,d1
        bsr.w chip_span
        tst.l d0
        beq.w failed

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
        ; V40 MoveSprite writes legacy POS/CTL at 0/2 and real CTL at 8.
        ; Refuse inconsistent control words, then copy the entire wide header.
        move.w 8(a0),d0
        cmp.w POSCTL+2(a5),d0
        bne.w failed
        ; Limit this timing probe to a nonattached 16-line sprite whose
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
        ; The next raster line after our late CWAIT is a forced VSTOP.
        ; Equal VSTART and VSTOP -> fetch new control words, no dummy output.
        subi.w #SPRITE_Y-HANDOFF_Y-1,d0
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
        move.l (a0)+,(a1)+          ; POS and legacy CTL
        move.l (a0)+,(a1)+          ; remainder of the POS fetch
        move.l (a0)+,(a1)+          ; real DMA CTL and padding
        move.l (a0),(a1)+
        movea.l DESCS(a5),a0
        movea.l (a0),a0
        adda.w #SPRITE_HEAD,a0
        moveq #64,d6
copy_stream:
        move.l (a0)+,(a1)+
        subq.l #1,d6
        bne.w copy_stream
        tst.l (a1)
        bne.w failed
        tst.l 4(a1)
        bne.w failed
        tst.l 8(a1)
        bne.w failed
        tst.l 12(a1)
        bne.w failed
        moveq #1,d7
move_loop:
        movea.l VP(a5),a0
        movea.l DESCS(a5,d7.l*4),a1
        move.l d7,d0
        andi.l #3,d0
        mulu.w #72,d0
        addi.l #20,d0
        moveq #96,d1
        cmpi.l #4,d7
        bcs.s move_row_ready
        addi.l #48,d1
move_row_ready:
        movea.l GFX(a5),a6
        jsr -426(a6)
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w move_loop
        moveq #75,d7
        bsr.w show_frames           ; first: seven regular sprites
        tst.l d0
        beq.w failed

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
        ; After sprite DMA slots, redirect to the complete private stream,
        ; then force a control-word fetch on the NEXT raster line.
        ; No assumed reset of the already active OS cursor DMA state.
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
        move.l #$dff140,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w cop_move
        move.l #$dff142,d0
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
        cmpi.w #6,28(a1)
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
        move.l #250,d7
        bsr.w show_frames           ; eight static sprites, observe both rows
        tst.l d0
        beq.w failed
        moveq #21,d0
        move.l d0,STAGE(a5)
        bsr.w detach
        tst.l d0
        beq.w failed
        movea.l INTUI(a5),a6
        movea.l WINDOW(a5),a0
        jsr -60(a6)                 ; ClearPointer, normal cursor restored
        move.l #100,d7
        bsr.w show_frames           ; seven again + pointer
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
        ; Freeing the last hard sprite could restore a different FMODE while
        ; the still-attached overlay uses a 64px stream.
        bra.w close_window
release_channels:
        moveq #1,d7
free_loop:
        move.l OWNED(a5),d0
        btst d7,d0
        beq.w free_next
        movea.l GFX(a5),a6
        btst d7,166(a6)
        beq.w drift
        move.l 208(a6),d0
        beq.w drift
        movea.l d0,a0
        move.l (a0,d7.l*4),d0
        beq.w free_owned
        cmp.l DESCS(a5,d7.l*4),d0
        bne.w drift
free_owned:
        move.l d7,d0
        jsr -414(a6)                ; FreeSprite, NEVER 0
        bra.w free_next
drift:
        move.l #91,RESULT(a5)
        moveq #1,d0
        move.l d0,KEEP(a5)          ; do not free potentially referenced data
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
        movea.l WINDOW(a5),a0
        jsr -60(a6)
        movea.l WINDOW(a5),a0
        jsr -72(a6)                 ; CloseWindow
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
        move.l #STREAM_BYTES,d0
        movea.l 4.w,a6
        jsr -210(a6)
        clr.l DATA0(a5)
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

; Read-only observation of the OS-negotiated 64px global mode.
; FMODE sprite field $0c is the full 4x fetch mode.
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
        cmpi.l #$fe,OWNED(a5)
        bne.s front_view
        cmpi.b #$ff,166(a0)
        bne.w not_front
        cmpi.b #1,448(a0)
        bne.w not_front
        bsr.w wide_mode
        tst.l d0
        beq.w not_front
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

; Check the ACTUAL merged LOF: same late WAIT, four ordered SPR0 writes,
; no competing sprite-0 data writes. Not a bus-cycle timing proof.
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
        move.w RESET0(a5),10(a2)
        move.w RESET0(a5),14(a2)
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
        cmpi.w #$140,d0
        beq.w check_move
        cmpi.w #$142,d0
        beq.w check_move
        cmpi.w #$144,d0
        beq.w merged_no
        cmpi.w #$146,d0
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
        cmpi.l #4,d6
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
        cmpi.l #4,d6
        bne.w merged_no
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
get_tags:
        dc.l $82000020
get_num: dc.l 0
        dc.l 0,0
colours:
        dc.w $012,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        dc.w 0,$f44,$ff0,$fff,0,$0f4,$4ff,$fff
        dc.w 0,$48f,$f4f,$fff,0,$fa0,$0ff,$fff
; Four distinct 16px motifs: detect truncation, word swaps and alignment.
plane_a:
        dc.w $ffff,$ffff,$ffff,$ffff
        dc.w $8001,$8001,$8001,$8001
        dc.w $bffd,$8101,$cccc,$8181
        dc.w $a005,$8301,$b333,$8181
        dc.w $afed,$8701,$cccc,$8181
        dc.w $a82d,$8f01,$b333,$bffd
        dc.w $abed,$9f01,$cccc,$bffd
        dc.w $a82d,$bf01,$b333,$8181
        dc.w $abed,$bf01,$cccc,$8181
        dc.w $a82d,$9f01,$b333,$bffd
        dc.w $afed,$8f01,$cccc,$bffd
        dc.w $a005,$8701,$b333,$8181
        dc.w $bffd,$8301,$cccc,$8181
        dc.w $8001,$8101,$8001,$8001
        dc.w $ffff,$ffff,$ffff,$ffff
        dc.w $0000,$0000,$0000,$0000
plane_b:
        dc.w $0000,$0000,$0000,$0000
        dc.w $7ffe,$7ffe,$7ffe,$7ffe
        dc.w $4002,$7efe,$3333,$7e7e
        dc.w $5ffa,$7cfe,$4ccc,$7e7e
        dc.w $5012,$78fe,$3333,$7e7e
        dc.w $57d2,$70fe,$4ccc,$4002
        dc.w $5412,$60fe,$3333,$4002
        dc.w $57d2,$40fe,$4ccc,$7e7e
        dc.w $5412,$40fe,$3333,$7e7e
        dc.w $57d2,$60fe,$4ccc,$4002
        dc.w $5012,$70fe,$3333,$4002
        dc.w $5ffa,$78fe,$4ccc,$7e7e
        dc.w $4002,$7cfe,$3333,$7e7e
        dc.w $7ffe,$7efe,$7ffe,$7ffe
        dc.w $0000,$0000,$0000,$0000
        dc.w $0000,$0000,$0000,$0000
expected:
        dc.w $120,0,$122,0,$140,0,$142,0
bitmap: dcb.b 40,0
        even
state: dcb.b STATE_BYTES,0
