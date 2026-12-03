; AGA_NATIVE_MIN_CPU: MC68020
; S3a.3 P5c - standalone AmigaDOS repeated screen lifecycle, NOT AMOS.
; Derived from P3a.1 2047c4e4f28c3c955392aee4f4d7661f62f25d5d,
; P3b 2337b52415ca933d492d471e12a5741d42cd06d1,
; P3c 91e6f243f66244ce688748b81b6f1f5fe6ff41a2 (visual PASS);
; P5b f378321b969471fab4390b77ac2583916afee83e (WinUAE RC0).
; Twelve fresh open/close cycles, 16/32/64px four times.
; Exact width-specific P3 data formats, ownership, raster and cleanup.
; Clear per-run state only at entry after previous cycle completed RC0.
; Snapshot normal global sprite width/FMODE and empty hard mask/table
; before opening; after close and two TOFs verify same mode, empty hard
; mask/table and active view no longer pointing to closed VP.
; If the final witness fails, retain potentially live allocations; RC31.
; Stop immediately on any failed cycle; no retry on uncertain cleanup.
; Exec AvailMem(MEMF_CHIP/FAST), DOS VPrintf before first and after each
; completed/failed cycle. Free bytes are system-wide diagnostics only;
; no assertion that OS caches or concurrent tasks leave them identical.
; RC30 DOS open/log failure (original probe error has priority).
; FD v40 dos_lib.fd b32ef63c1c474f0cb6748a026df8befe7cae9291,
; exec_lib.fd 4736821f3d4e9905bbc37a522877aad85bba8374.
; VPrintf -954 D1/D2, AvailMem -216 D1. No direct custom writes.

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
NORMAL_MODE equ 100
STATE_BYTES equ 104
GB_MEMTYPE equ 237
GB_WIDTH equ 444
GB_FMODE equ 446
HANDOFF_Y equ 32
HANDOFF_H equ $40
SPRITE_Y equ 96

        movem.l d2-d7/a2-a6,-(sp)
        movea.l 4.w,a6
        lea dos_name(pc),a1
        moveq #36,d0
        jsr -552(a6)
        move.l d0,d4
        beq.w log_open_failed
        movea.l d4,a6
        cmpi.w #954,16(a6)
        bcs.w log_failed
        lea log_values(pc),a4
        moveq #0,d6
        moveq #16,d7
        moveq #0,d5
        bsr.w report
        tst.l d0
        bmi.w log_failed
next_screen:
        addq.l #1,d6
        move.l d6,(a4)
        move.l d7,4(a4)
        cmpi.l #16,d7
        beq.s call16
        cmpi.l #32,d7
        beq.s call32
        bsr.w w64_entry
        bra.s cycle_done
call16:
        bsr.w w16_entry
        bra.s cycle_done
call32:
        bsr.w w32_entry
cycle_done:
        move.l d0,d5
        move.l d5,8(a4)
        bsr.w report
        tst.l d5
        bne.s program_done
        tst.l d0
        bmi.s log_failed
        cmpi.l #12,d6
        bcc.s program_done
        add.l d7,d7
        cmpi.l #64,d7
        bls.s next_screen
        moveq #16,d7
        bra.s next_screen

report:
        movea.l 4.w,a6
        moveq #2,d1                  ; MEMF_CHIP
        jsr -216(a6)
        move.l d0,12(a4)
        moveq #4,d1                  ; MEMF_FAST
        jsr -216(a6)
        move.l d0,16(a4)
        lea log_format(pc),a0
        move.l a0,d1
        move.l a4,d2
        movea.l d4,a6
        jsr -954(a6)                ; VPrintf
        rts

log_failed:
        moveq #30,d5
program_done:
        movea.l 4.w,a6
        movea.l d4,a1
        jsr -414(a6)
        move.l d5,d0
        bra.s program_return
log_open_failed:
        moveq #30,d0
program_return:
        movem.l (sp)+,d2-d7/a2-a6
        rts

; All observations within a short read-only Forbid. Caller supplies d7:
; 0 = capture initial mode; 1 = require restored mode and no closed VP.
boundary:
        movea.l 4.w,a6
        jsr -132(a6)
        bsr.w boundary_locked
        move.l d0,-(sp)
        movea.l 4.w,a6
        jsr -138(a6)
        move.l (sp)+,d0
        rts
boundary_locked:
        movea.l GFX(a5),a0
        cmpi.b #1,166(a0)
        bne.s boundary_no
        cmpi.b #1,448(a0)
        bne.s boundary_no
        move.l 208(a0),d0
        beq.s boundary_no
        movea.l d0,a1
        lea 4(a1),a1
        moveq #7,d1
boundary_table:
        tst.l (a1)+
        bne.s boundary_no
        subq.l #1,d1
        bne.s boundary_table
        move.l GB_WIDTH(a0),d0
        andi.l #$ffff000c,d0
        tst.l d7
        bne.s boundary_after
        cmpi.l #$00010000,d0
        beq.s boundary_store
        cmpi.l #$00020004,d0
        beq.s boundary_store
        cmpi.l #$00020008,d0
        beq.s boundary_store
        cmpi.l #$0004000c,d0
        bne.s boundary_no
boundary_store:
        move.l d0,NORMAL_MODE(a5)
        bra.s boundary_yes
boundary_after:
        cmp.l NORMAL_MODE(a5),d0
        bne.s boundary_no
        move.l 34(a0),d0
        beq.s boundary_yes
        movea.l d0,a1
        move.l (a1),d0
        cmp.l VP(a5),d0
        beq.s boundary_no
boundary_yes:
        moveq #1,d0
        rts
boundary_no:
        moveq #0,d0
        rts

        even
dos_name: dc.b "dos.library",0
log_format: dc.b "P5c cycle %ld width %ld RC %ld CHIP %lu FAST %lu",10,0
        even
log_values: dcb.l 5,0

; Width 16: independent P3 source, fresh screen and state each entry.
w16_STREAM_BYTES equ 4096
w16_STREAM_TOTAL equ 8192
w16_SPRITE_WIDTH equ 16
w16_SPRITE_WORDS equ 1
w16_SPRITE_BYTES equ 72
w16_SPRITE_HEAD equ 4
w16_SPRITE_BODY equ 64
w16_SPRITE_TAIL equ 68

w16_entry:
        movem.l d2-d7/a2-a6,-(sp)
        lea w16_state(pc),a5
        movea.l a5,a0
        moveq #STATE_BYTES/4-1,d0
w16_reset_state:
        clr.l (a0)+
        dbra d0,w16_reset_state
        moveq #10,d0
        move.l d0,STAGE(a5)
        movea.l 4.w,a6
        lea w16_gfx_name(pc),a1
        moveq #39,d0
        jsr -552(a6)                ; OpenLibrary
        move.l d0,GFX(a5)
        beq.w w16_failed
        movea.l d0,a0
        cmpi.w #453,18(a0)
        bcs.w w16_early_close
        cmpi.w #1032,16(a0)
        bcs.w w16_early_close
        moveq #11,d0
        move.l d0,STAGE(a5)
        lea w16_intui_name(pc),a1
        moveq #39,d0
        jsr -552(a6)
        move.l d0,INTUI(a5)
        beq.w w16_failed
        movea.l d0,a6
        cmpi.w #612,16(a6)
        bcs.w w16_early_close
        moveq #31,d0
        move.l d0,STAGE(a5)
        moveq #0,d7
        bsr.w boundary
        tst.l d0
        beq.w w16_early_close
        movea.l INTUI(a5),a6
        moveq #12,d0
        move.l d0,STAGE(a5)
        suba.l a0,a0
        lea w16_screen_tags(pc),a1
        jsr -612(a6)                ; OpenScreenTagList
        move.l d0,SCREEN(a5)
        beq.w w16_failed
        movea.l d0,a0
        lea 44(a0),a4               ; Screen.ViewPort, public NDK
        move.l a4,VP(a5)
        cmpi.w #320,24(a4)
        bne.w w16_failed
        cmpi.w #256,26(a4)
        bne.w w16_failed
        tst.l 20(a4)
        bne.w w16_failed
        movea.l GFX(a5),a6
        movea.l a4,a0
        jsr -792(a6)                ; GetVPModeID
        cmpi.l #$21000,d0
        bne.w w16_failed

        moveq #13,d0
        move.l d0,STAGE(a5)
        movea.l INTUI(a5),a6
        lea w16_window_screen(pc),a0
        move.l SCREEN(a5),(a0)
        suba.l a0,a0
        lea w16_window_tags(pc),a1
        jsr -606(a6)                ; OpenWindowTagList
        move.l d0,WINDOW(a5)
        beq.w w16_failed
        movea.l 4.w,a6
        moveq #72,d0
        move.l #$10002,d1           ; MEMF_CHIP | MEMF_CLEAR
        jsr -198(a6)
        move.l d0,BLANK(a5)
        beq.w w16_failed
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
        lea w16_video_tags(pc),a1
        jsr -708(a6)                ; VideoControl on owned ColorMap
        tst.l d0
        bne.w w16_failed
        movea.l VP(a5),a0
        lea w16_colours(pc),a1
        moveq #32,d0
        jsr -192(a6)                ; LoadRGB4, private screen only
        bsr.w w16_rebuild
        tst.l d0
        beq.w w16_failed
        bsr.w w16_two_frames
        bsr.w w16_front
        tst.l d0
        beq.w w16_failed
        movea.l GFX(a5),a6
        cmpi.b #1,166(a6)          ; test requires only normal soft pointer initially
        bne.w w16_failed
        cmpi.b #1,448(a6)
        bne.w w16_failed

        moveq #15,d0
        move.l d0,STAGE(a5)
        lea w16_bitmap(pc),a0
        moveq #4,d0
        moveq #w16_SPRITE_WIDTH,d1
        moveq #16,d2
        jsr -390(a6)                ; InitBitMap
        lea w16_bitmap(pc),a0
        cmpi.w #2,(a0)
        bne.w w16_failed
        cmpi.w #16,2(a0)
        bne.w w16_failed
        cmpi.b #4,5(a0)
        bne.w w16_failed
        lea w16_plane_a(pc),a1
        move.l a1,8(a0)
        lea w16_plane_b(pc),a1
        move.l a1,12(a0)
        lea w16_plane_c(pc),a1
        move.l a1,16(a0)
        lea w16_plane_d(pc),a1
        move.l a1,20(a0)
        moveq #0,d7
w16_alloc_loop:
        lea w16_bitmap(pc),a2
        lea w16_plane_a(pc),a0
        move.l a0,8(a2)
        lea w16_plane_b(pc),a0
        move.l a0,12(a2)
        lea w16_sprite_tags(pc),a1
        cmpi.l #1,d7
        bne.s w16_alloc_normal
        ; A real, independently allocated blank nonattached ExtSprite.
        ; Its header is visible to graphics.library, not our private odd stream.
        lea w16_zero_plane(pc),a0
        move.l a0,8(a2)
        move.l a0,12(a2)
        bra.s w16_alloc_tags_ready
w16_alloc_normal:
        btst #0,d7
        beq.s w16_alloc_tags_ready
        lea w16_attached_tags(pc),a1
w16_alloc_tags_ready:
        movea.l GFX(a5),a6
        jsr -1020(a6)               ; AllocSpriteDataA
        tst.l d0
        beq.w w16_failed
        move.l d0,DESCS(a5,d7.l*4)
        movea.l d0,a0
        cmpi.w #16,4(a0)
        bne.w w16_failed
        cmpi.w #w16_SPRITE_WORDS,12(a0)
        bne.w w16_failed
        move.l (a0),d0
        move.l d0,d1
        andi.l #1,d1
        bne.w w16_failed
        move.l #w16_SPRITE_BYTES,d1
        bsr.w w16_chip_span
        tst.l d0
        beq.w w16_failed
        movea.l DESCS(a5,d7.l*4),a0
        movea.l (a0),a0
        tst.l w16_SPRITE_TAIL(a0)
        bne.w w16_failed
        cmpi.l #1,d7
        beq.s w16_neutral_data
        btst #0,d7
        beq.s w16_even_data
        movea.l GFX(a5),a6
        cmpi.w #39,20(a6)
        bne.s w16_check_odd
        bset #7,3(a0)             ; documented V39 workaround, detached only
w16_check_odd:
        btst #7,3(a0)
        beq.w w16_failed
        bra.s w16_attach_data_ok
w16_neutral_data:
        ; Prove all 16 rows are transparent before acquiring channel 1.
        lea w16_SPRITE_HEAD(a0),a1
        moveq #16,d6
w16_neutral_check:
        tst.l (a1)+
        bne.w w16_failed
        subq.l #1,d6
        bne.s w16_neutral_check
w16_even_data:
        btst #7,3(a0)
        bne.w w16_failed
w16_attach_data_ok:
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w w16_alloc_loop
        ; One guarded allocation split into two independent 4096-byte streams.
        ; At 16px, a full PAL field of unintended fetches fits each half.
        ; No pointer to either stream is passed to graphics.library as a sprite.
        movea.l 4.w,a6
        move.l #w16_STREAM_TOTAL,d0
        move.l #$10002,d1
        jsr -198(a6)                ; AllocMem CHIP | CLEAR
        move.l d0,DATA0(a5)
        beq.w w16_failed
        move.l d0,d1
        andi.l #1,d1
        bne.w w16_failed
        move.l #w16_STREAM_TOTAL,d1
        bsr.w w16_chip_span
        tst.l d0
        beq.w w16_failed
        move.l DATA0(a5),d0
        addi.l #w16_STREAM_BYTES,d0
        move.l d0,DATA1(a5)

        moveq #16,d0
        move.l d0,STAGE(a5)
        moveq #1,d7
w16_get_loop:
        movea.l DESCS(a5,d7.l*4),a2
        lea w16_get_num(pc),a0
        move.l d7,(a0)
        lea w16_get_tags(pc),a1
        movea.l GFX(a5),a6
        jsr -930(a6)                ; GetExtSpriteA, explicit 1..7 only
        cmp.l d7,d0
        beq.w w16_got_exact
        cmpi.l #-1,d0
        beq.w w16_failed
        ; Unexpected return cannot authorize freeing its data or channel.
        move.l #1,KEEP(a5)
        bra.w w16_failed
w16_got_exact:
        move.l OWNED(a5),d1
        bset d7,d1
        move.l d1,OWNED(a5)
        cmp.w 10(a2),d7
        bne.w w16_failed
        bsr.w w16_wide_mode
        tst.l d0
        beq.w w16_failed
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w w16_get_loop
        movea.l GFX(a5),a6
        cmpi.b #$ff,166(a6)
        bne.w w16_failed
        cmpi.b #1,448(a6)
        bne.w w16_failed
        bsr.w w16_wide_mode
        tst.l d0
        beq.w w16_failed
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
        bsr.w w16_two_frames
        bsr.w w16_front
        tst.l d0
        beq.w w16_failed
        ; First show the three complete OS-owned pairs 2/3, 4/5, 6/7.
        ; Channel 1 remains neutral and has no visible pixels.
        moveq #2,d7
w16_move_loop:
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
        bcs.w w16_move_loop
        ; Verify that the OS positioned both members identically and kept
        ; ATTACH only on the odd member. No private OS-field writes.
        moveq #2,d7
w16_pair_check:
        movea.l DESCS(a5,d7.l*4),a0
        movea.l (a0),a0
        movea.l DESCS+4(a5,d7.l*4),a1
        movea.l (a1),a1
        move.l (a0),d0
        move.l (a1),d1
        btst #7,d0
        bne.w w16_failed
        btst #7,d1
        beq.w w16_failed
        bclr #7,d1
        cmp.l d0,d1
        bne.w w16_failed
        addq.l #2,d7
        cmpi.l #8,d7
        bcs.w w16_pair_check
        moveq #75,d7
        bsr.w w16_show_frames           ; three attached reference pairs
        tst.l d0
        beq.w w16_failed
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
        andi.l #1,d1
        bne.w w16_failed
        move.l #w16_SPRITE_BYTES,d1
        bsr.w w16_chip_span
        tst.l d0
        beq.w w16_failed
        movea.l DESCS+4(a5),a0
        movea.l (a0),a0
        move.l (a0),POSCTL(a5)
        ; Neutral OS header MUST remain nonattached. The two private
        ; headers will share its position; only private odd gets ATTACH.
        btst #7,POSCTL+3(a5)
        bne.w w16_failed
        ; Limit this timing probe to a 16-line sprite whose
        ; VSTART/VSTOP fit the low eight vertical bits; no 9/10-bit alias.
        move.w POSCTL+2(a5),d0
        andi.w #$e6,d0             ; ATTACH and extended vertical bits
        bne.w w16_failed
        btst #7,1(a0)              ; AGA double-scan position bit
        bne.w w16_failed
        moveq #0,d0
        move.w POSCTL(a5),d0
        lsr.w #8,d0                ; actual raster VSTART for screen-relative 96
        cmpi.w #SPRITE_Y,d0
        bcs.w w16_failed
        cmpi.w #239,d0
        bhi.w w16_failed
        move.w POSCTL+2(a5),d1
        lsr.w #8,d1
        move.w d0,d2
        addi.w #16,d2
        cmp.w d2,d1
        bne.w w16_failed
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
        move.l POSCTL(a5),(a1)+      ; even POS/CTL, ATTACH clear
        movea.l DESCS(a5),a0
        movea.l (a0),a0
        addq.l #w16_SPRITE_HEAD,a0
        moveq #16,d6
w16_copy_stream:
        move.l (a0)+,(a1)+
        subq.l #1,d6
        bne.w w16_copy_stream
        tst.l (a1)
        bne.w w16_failed
        ; Odd 3 uses the same diagnostic high planes as odd 1. Read only
        ; our immutable pixels from it; this shared-pattern probe does not
        ; change its header or any live OS data.
        movea.l DATA1(a5),a1
        move.l POSCTL(a5),d0
        ori.l #$80,d0
        move.l d0,(a1)+
        movea.l DESCS+12(a5),a0
        movea.l (a0),a0
        addq.l #w16_SPRITE_HEAD,a0
        moveq #16,d6
w16_copy_odd:
        move.l (a0)+,(a1)+
        subq.l #1,d6
        bne.s w16_copy_odd
        tst.l (a1)
        bne.w w16_failed

        moveq #18,d0
        move.l d0,STAGE(a5)
        movea.l 4.w,a6
        moveq #12,d0
        move.l #$10001,d1           ; MEMF_PUBLIC | MEMF_CLEAR
        jsr -198(a6)
        move.l d0,UCL(a5)
        beq.w w16_failed
        movea.l d0,a0
        moveq #12,d0
        movea.l GFX(a5),a6
        jsr -594(a6)                ; UCopperListInit
        tst.l d0
        beq.w w16_failed
        ; After sprite DMA slots, redirect BOTH pointers and force BOTH
        ; control fetches on the next line. All eight MOVEs must fit before
        ; the next sprite DMA slots; actual raster timing is a native test.
        moveq #HANDOFF_Y,d0
        moveq #HANDOFF_H,d1
        bsr.w w16_cop_wait
        move.l #$dff120,d0
        move.l DATA0(a5),d1
        swap d1
        andi.l #$ffff,d1
        bsr.w w16_cop_move
        move.l #$dff122,d0
        move.l DATA0(a5),d1
        andi.l #$ffff,d1
        bsr.w w16_cop_move
        move.l #$dff124,d0
        move.l DATA1(a5),d1
        swap d1
        andi.l #$ffff,d1
        bsr.w w16_cop_move
        move.l #$dff126,d0
        move.l DATA1(a5),d1
        andi.l #$ffff,d1
        bsr.w w16_cop_move
        move.l #$dff140,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w w16_cop_move
        move.l #$dff142,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w w16_cop_move
        move.l #$dff148,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w w16_cop_move
        move.l #$dff14a,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w w16_cop_move
        move.l #10000,d0
        move.l #255,d1
        bsr.w w16_cop_wait              ; CEND (CWait+CBump)
        movea.l UCL(a5),a0
        movea.l 4(a0),a1
        cmpa.l 8(a0),a1
        bne.w w16_failed
        cmpi.w #10,28(a1)
        bne.w w16_failed
        bsr.w w16_front
        tst.l d0
        beq.w w16_failed
        movea.l VP(a5),a0
        tst.l 20(a0)
        bne.w w16_failed
        move.l UCL(a5),20(a0)       ; OWN private ViewPort, never foreign list
        moveq #1,d0
        move.l d0,ATTACH(a5)
        moveq #19,d0
        move.l d0,STAGE(a5)
        bsr.w w16_rebuild
        tst.l d0
        beq.w w16_failed
        bsr.w w16_two_frames
        bsr.w w16_merged
        tst.l d0
        beq.w w16_failed
        moveq #20,d0
        move.l d0,STAGE(a5)
        moveq #40,d7
        bsr.w w16_show_frames           ; four complete attached sprites
        tst.l d0
        beq.w w16_failed
        moveq #21,d0
        move.l d0,STAGE(a5)
        bsr.w w16_detach
        tst.l d0
        beq.w w16_failed
        ; Retire odd 1 before making the OS cursor visible again.
        ; The other three pairs remain allocated and displayed.
        moveq #1,d7
        bsr.w w16_release_one
        tst.l d0
        beq.w w16_failed
        bsr.w w16_two_frames
        movea.l INTUI(a5),a6
        movea.l WINDOW(a5),a0
        jsr -60(a6)                 ; ClearPointer, normal cursor restored
        moveq #25,d7
        bsr.w w16_show_frames           ; three pairs + normal cursor
        tst.l d0
        beq.w w16_failed
        clr.l RESULT(a5)
        bra.w w16_cleanup

w16_early_close:
        move.l STAGE(a5),RESULT(a5)
        bra.w w16_close_libs
w16_failed:
        move.l STAGE(a5),RESULT(a5)
w16_cleanup:
        tst.l ATTACH(a5)
        beq.w w16_release_channels
        bsr.w w16_detach
        tst.l d0
        bne.w w16_release_channels
        move.l #90,RESULT(a5)
        ; Keep hard reservations until the screen is closed and fenced.
        ; Do not detach odd 1 or restore the visible pointer on a live overlay.
        bra.w w16_close_window
w16_release_channels:
        moveq #1,d7
w16_free_loop:
        bsr.w w16_release_one
        tst.l d0
        bne.s w16_free_next
        move.l #91,RESULT(a5)
        move.l #1,KEEP(a5)
w16_free_next:
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w w16_free_loop
        clr.l OWNED(a5)
        tst.l SCREEN(a5)
        beq.w w16_close_done
w16_close_window:
        tst.l WINDOW(a5)
        beq.w w16_close_screen
        movea.l INTUI(a5),a6
        tst.l ATTACH(a5)
        bne.s w16_close_hidden
        movea.l WINDOW(a5),a0
        jsr -60(a6)
w16_close_hidden:
        movea.l WINDOW(a5),a0
        jsr -72(a6)                 ; CloseWindow owns window pointer lifetime
        clr.l WINDOW(a5)
w16_close_screen:
        tst.l SCREEN(a5)
        beq.w w16_close_done
        movea.l INTUI(a5),a6
        movea.l SCREEN(a5),a0
        jsr -66(a6)                 ; CloseScreen frees attached UCopList
        tst.l d0
        beq.w w16_close_uncertain
        clr.l SCREEN(a5)
        tst.l ATTACH(a5)
        beq.w w16_close_done
        clr.l ATTACH(a5)
        clr.l UCL(a5)
w16_close_done:
        tst.l GFX(a5)
        beq.w w16_close_libs
        bsr.w w16_two_frames
        tst.l OWNED(a5)
        bne.w w16_release_channels     ; fallback CloseScreen succeeded and fenced
        tst.l KEEP(a5)
        bne.w w16_close_libs
        ; Only a nominal close may authorize the next cycle. On uncertain
        ; post-close context retain the data rather than recycle live DMA.
        tst.l RESULT(a5)
        bne.s w16_retire_verified
        moveq #1,d7
        bsr.w boundary
        tst.l d0
        bne.s w16_retire_verified
        move.l #31,RESULT(a5)
        move.l #1,KEEP(a5)
        bra.w w16_close_libs
w16_retire_verified:
        bsr.w w16_free_ucl
        moveq #0,d7
w16_free_data:
        move.l DESCS(a5,d7.l*4),d0
        beq.w w16_data_next
        movea.l d0,a2
        movea.l GFX(a5),a6
        jsr -1032(a6)               ; FreeSpriteData
w16_data_next:
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w w16_free_data
        ; Only after detach/CloseScreen and two TOF, never on uncertain close.
        move.l DATA0(a5),d0
        beq.w w16_free_blank
        movea.l d0,a1
        move.l #w16_STREAM_TOTAL,d0
        movea.l 4.w,a6
        jsr -210(a6)
        clr.l DATA0(a5)
        clr.l DATA1(a5)
w16_free_blank:
        move.l BLANK(a5),d0
        beq.w w16_close_libs
        movea.l d0,a1
        moveq #72,d0
        movea.l 4.w,a6
        jsr -210(a6)
        bra.w w16_close_libs
w16_close_uncertain:
        move.l #92,RESULT(a5)       ; preserve all potentially live allocations
w16_close_libs:
        movea.l 4.w,a6
        move.l INTUI(a5),d0
        beq.w w16_close_gfx
        movea.l d0,a1
        jsr -414(a6)                ; Exec CloseLibrary
w16_close_gfx:
        move.l GFX(a5),d0
        beq.w w16_done
        movea.l d0,a1
        jsr -414(a6)
w16_done:
        move.l RESULT(a5),d0
        movem.l (sp)+,d2-d7/a2-a6
        rts

; D7 channel 1..7; return 1 for already free or confirmed release.
; Never free the foreign sprite 0; refuse a conflicting OS table entry.
w16_release_one:
        move.l OWNED(a5),d0
        btst d7,d0
        beq.s w16_released
        movea.l GFX(a5),a6
        btst d7,166(a6)
        beq.s w16_release_no
        move.l 208(a6),d0
        beq.s w16_release_no
        movea.l d0,a0
        move.l (a0,d7.l*4),d0
        beq.s w16_release_owned
        cmp.l DESCS(a5,d7.l*4),d0
        bne.s w16_release_no
w16_release_owned:
        move.l d7,d0
        jsr -414(a6)
        move.l OWNED(a5),d0
        bclr d7,d0
        move.l d0,OWNED(a5)
w16_released:
        moveq #1,d0
        rts
w16_release_no:
        moveq #0,d0
        rts

; Read-only observation of the OS-negotiated 16px global mode.
w16_wide_mode:
        movea.l GFX(a5),a0
        cmpi.w #w16_SPRITE_WORDS,GB_WIDTH(a0)
        bne.s w16_wide_no
        move.w GB_FMODE(a0),d0
        andi.w #$c,d0
        bne.s w16_wide_no
w16_wide_yes:
        moveq #1,d0
        rts
w16_wide_no:
        moveq #0,d0
        rts

; Front test: private viewport is active head, progressive, not VP_HIDE.
w16_front:
        movea.l 4.w,a6
        jsr -132(a6)                ; Forbid only during the read-only witness
        bsr.w w16_front_locked
        move.l d0,-(sp)
        movea.l 4.w,a6
        jsr -138(a6)
        move.l (sp)+,d0
        rts
w16_front_locked:
        movea.l GFX(a5),a0
        move.l OWNED(a5),d0
        cmpi.l #$fe,d0
        beq.s w16_front_mask
        cmpi.l #$fc,d0
        bne.s w16_front_view
w16_front_mask:
        ori.b #1,d0
        cmp.b 166(a0),d0
        bne.w w16_not_front
        cmpi.b #1,448(a0)
        bne.w w16_not_front
        bsr.w w16_wide_mode
        tst.l d0
        beq.w w16_not_front
        ; During overlay the OS's registered channel 1 must be our neutral
        ; descriptor, never the private high-plane stream. Read-only check.
        tst.l ATTACH(a5)
        beq.s w16_front_view
        move.l 208(a0),d0
        beq.w w16_not_front
        movea.l d0,a1
        move.l 4(a1),d0
        cmp.l DESCS+4(a5),d0
        bne.w w16_not_front
        movea.l d0,a1
        movea.l (a1),a1
        btst #7,3(a1)
        bne.w w16_not_front
w16_front_view:
        move.l 34(a0),d0
        beq.w w16_not_front
        movea.l d0,a1
        move.l (a1),d0
        cmp.l VP(a5),d0
        bne.w w16_not_front
        tst.l 8(a1)
        bne.w w16_not_front
        btst #2,17(a1)
        bne.w w16_not_front
        btst #2,159(a0)
        bne.w w16_not_front
        movea.l d0,a1
        btst #5,32(a1)
        bne.w w16_not_front
        moveq #1,d0
        rts
w16_not_front:
        moveq #0,d0
        rts

w16_show_frames:
        movea.l GFX(a5),a6
        jsr -270(a6)
        bsr.w w16_front
        tst.l d0
        beq.w w16_frames_done
        subq.l #1,d7
        bne.w w16_show_frames
w16_frames_done:
        rts

w16_two_frames:
        movea.l GFX(a5),a6
        jsr -270(a6)
        jsr -270(a6)
        rts

w16_rebuild:
        movea.l INTUI(a5),a6
        movea.l SCREEN(a5),a0
        jsr -378(a6)
        tst.l d0
        bne.w w16_rebuild_no
        jsr -390(a6)
        tst.l d0
        bne.w w16_rebuild_no
        moveq #1,d0
        rts
w16_rebuild_no:
        moveq #0,d0
        rts

w16_detach:
        movea.l VP(a5),a0
        move.l UCL(a5),d0
        cmp.l 20(a0),d0
        bne.w w16_detach_no
        clr.l 20(a0)
        bsr.w w16_rebuild
        tst.l d0
        beq.w w16_reattach
        bsr.w w16_two_frames
        clr.l ATTACH(a5)
        bsr.w w16_free_ucl
        moveq #1,d0
        rts
w16_reattach:
        movea.l VP(a5),a0
        move.l UCL(a5),20(a0)
        bsr.w w16_rebuild
w16_detach_no:
        moveq #0,d0
        rts

w16_free_ucl:
        move.l UCL(a5),d0
        beq.w w16_ucl_done
        movea.l d0,a0
        move.l 4(a0),d0
        beq.w w16_ucl_header
        movea.l d0,a0
        movea.l GFX(a5),a6
        jsr -546(a6)                ; FreeCopList (only ours)
w16_ucl_header:
        movea.l UCL(a5),a1
        moveq #12,d0
        movea.l 4.w,a6
        jsr -210(a6)
        clr.l UCL(a5)
w16_ucl_done:
        rts

w16_cop_move:
        movea.l UCL(a5),a1
        movea.l GFX(a5),a6
        jsr -372(a6)
        bra.w w16_cop_bump
w16_cop_wait:
        movea.l UCL(a5),a1
        movea.l GFX(a5),a6
        jsr -378(a6)
w16_cop_bump:
        movea.l UCL(a5),a1
        jsr -366(a6)
        rts

; D0 address, D1 bytes; TypeOfMem endpoints must both be CHIP.
w16_chip_span:
        movem.l d2-d3/a6,-(sp)
        move.l d0,d2
        beq.w w16_chip_no
        btst #0,d2
        bne.w w16_chip_no
        tst.l d1
        beq.w w16_chip_no
        move.l d2,d3
        subq.l #1,d1
        add.l d1,d3
        bcs.w w16_chip_no
        movea.l 4.w,a6
        movea.l d2,a1
        jsr -534(a6)
        btst #1,d0
        beq.w w16_chip_no
        movea.l d3,a1
        jsr -534(a6)
        andi.l #2,d0
        bra.w w16_chip_out
w16_chip_no:
        moveq #0,d0
w16_chip_out:
        movem.l (sp)+,d2-d3/a6
        rts

; Check the ACTUAL merged LOF: same late WAIT, eight ordered SPR0/1 writes,
; no competing sprite-0/1 data writes. Not a bus-cycle timing proof.
; Copper list is read-only. Count/extent bounds are those of the probe.
; No claim that modeled CPU proves raster timing or image output.
w16_merged:
        movea.l 4.w,a6
        jsr -132(a6)
        bsr.w w16_merged_locked
        move.l d0,-(sp)
        movea.l 4.w,a6
        jsr -138(a6)
        move.l (sp)+,d0
        rts
w16_merged_locked:
        bsr.w w16_front_locked
        tst.l d0
        beq.w w16_merged_no
        movea.l GFX(a5),a0
        movea.l 34(a0),a1
        move.l 4(a1),d0
        beq.w w16_merged_no
        movea.l d0,a1
        movea.l 4(a1),a3
        cmpa.l 50(a0),a3
        bne.w w16_merged_no
        moveq #0,d5
        move.w 8(a1),d5
        beq.w w16_merged_no
        cmpi.l #8192,d5
        bhi.w w16_merged_no
        move.l a3,d0
        move.l d5,d1
        lsl.l #2,d1
        bsr.w w16_chip_span
        tst.l d0
        beq.w w16_merged_no
        lea w16_expected(pc),a2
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
w16_scan:
        move.l (a3)+,d0
        cmpi.l #$fffffffe,d0
        beq.w w16_end_scan
        swap d0
        btst #0,d0
        beq.w w16_scan_move
        swap d0
        move.l d0,d4
        bra.w w16_scan_next
w16_scan_move:
        andi.w #$01fe,d0
        cmpi.w #$120,d0
        beq.w w16_check_move
        cmpi.w #$122,d0
        beq.w w16_check_move
        cmpi.w #$124,d0
        beq.w w16_check_move
        cmpi.w #$126,d0
        beq.w w16_check_move
        cmpi.w #$140,d0
        beq.w w16_check_move
        cmpi.w #$142,d0
        beq.w w16_check_move
        cmpi.w #$144,d0
        beq.w w16_merged_no
        cmpi.w #$146,d0
        beq.w w16_merged_no
        cmpi.w #$148,d0
        beq.w w16_check_move
        cmpi.w #$14a,d0
        beq.w w16_check_move
        cmpi.w #$14c,d0
        beq.w w16_merged_no
        cmpi.w #$14e,d0
        beq.w w16_merged_no
        cmpi.w #$1fc,d0
        bne.w w16_scan_next
        ; If the selected LOF includes FMODE writes, their sprite field
        ; must agree with the OS state. Never write FMODE ourselves.
        swap d0
        andi.w #$c,d0
        movea.l GFX(a5),a0
        move.w GB_FMODE(a0),d1
        andi.w #$c,d1
        cmp.w d1,d0
        bne.w w16_merged_no
        bra.w w16_scan_next
w16_check_move:
        cmp.l WAIT0(a5),d4
        bne.w w16_merged_no
        cmpi.l #8,d6
        bcc.w w16_merged_no
        cmp.w (a2),d0
        bne.w w16_merged_no
        swap d0
        cmp.w 2(a2),d0
        bne.w w16_merged_no
        lea 4(a2),a2
        addq.l #1,d6
w16_scan_next:
        subq.l #1,d5
        bne.w w16_scan
        bra.w w16_merged_no
w16_end_scan:
        cmpi.l #8,d6
        bne.w w16_merged_no
        moveq #1,d0
        rts
w16_merged_no:
        moveq #0,d0
        rts

        even
w16_gfx_name: dc.b "graphics.library",0
w16_intui_name: dc.b "intuition.library",0
        even
w16_screen_tags:
        dc.l $80000023,320,$80000024,256,$80000025,8
        dc.l $8000002d,15,$80000032,$21000
        dc.l $80000036,0,$80000038,1,$80000039,0
        dc.l $8000003e,0,$8000003f,1,0,0
w16_window_tags:
        dc.l $80000064,0,$80000065,0,$80000066,320,$80000067,256
        dc.l $80000070
w16_window_screen: dc.l 0
        dc.l $80000085,1,$80000088,1,$80000089,1,$8000008a,1,0,0
w16_video_tags:
        dc.l $8000002c,16,$8000002d,16,$80000031,1
        dc.l $80000033,4,$80000024,0,0,0
w16_sprite_tags:
        dc.l $81000000,w16_SPRITE_WIDTH,0,0
w16_attached_tags:
        dc.l $81000000,w16_SPRITE_WIDTH,$81000008,1,0,0
w16_get_tags:
        dc.l $82000020
w16_get_num: dc.l 0
        dc.l 0,0
w16_colours:
        dc.w $012,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        dc.w 0,$f22,$2f2,$22f,$ff2,$f2f,$2ff,$fff
        dc.w $840,$408,$084,$f80,$8f0,$08f,$f08,$aaa
; 4x4 blocks of 4x4 pixels, row-major colour indices 0..15.
w16_plane_a:
        dcb.w 16,$0f0f
w16_plane_b:
        dcb.w 16,$00ff
w16_plane_c:
        dcb.w 4,$0000
        dcb.w 4,$ffff
        dcb.w 4,$0000
        dcb.w 4,$ffff
w16_plane_d:
        dcb.w 8,$0000
        dcb.w 8,$ffff
w16_zero_plane:
        dcb.w 16,0
w16_expected:
        dc.w $120,0,$122,0,$124,0,$126,0
        dc.w $140,0,$142,0,$148,0,$14a,0
w16_bitmap: dcb.b 40,0
        even
w16_state: dcb.b STATE_BYTES,0


; Width 32: independent P3 source, fresh screen and state each entry.
w32_STREAM_BYTES equ 4096
w32_STREAM_TOTAL equ 8192
w32_SPRITE_WIDTH equ 32
w32_SPRITE_WORDS equ 2
w32_SPRITE_BYTES equ 144
w32_SPRITE_HEAD equ 8
w32_SPRITE_BODY equ 128
w32_SPRITE_TAIL equ 136

w32_entry:
        movem.l d2-d7/a2-a6,-(sp)
        lea w32_state(pc),a5
        movea.l a5,a0
        moveq #STATE_BYTES/4-1,d0
w32_reset_state:
        clr.l (a0)+
        dbra d0,w32_reset_state
        moveq #10,d0
        move.l d0,STAGE(a5)
        movea.l 4.w,a6
        lea w32_gfx_name(pc),a1
        moveq #39,d0
        jsr -552(a6)                ; OpenLibrary
        move.l d0,GFX(a5)
        beq.w w32_failed
        movea.l d0,a0
        cmpi.w #453,18(a0)
        bcs.w w32_early_close
        cmpi.w #1032,16(a0)
        bcs.w w32_early_close
        moveq #11,d0
        move.l d0,STAGE(a5)
        lea w32_intui_name(pc),a1
        moveq #39,d0
        jsr -552(a6)
        move.l d0,INTUI(a5)
        beq.w w32_failed
        movea.l d0,a6
        cmpi.w #612,16(a6)
        bcs.w w32_early_close
        moveq #31,d0
        move.l d0,STAGE(a5)
        moveq #0,d7
        bsr.w boundary
        tst.l d0
        beq.w w32_early_close
        movea.l INTUI(a5),a6
        moveq #12,d0
        move.l d0,STAGE(a5)
        suba.l a0,a0
        lea w32_screen_tags(pc),a1
        jsr -612(a6)                ; OpenScreenTagList
        move.l d0,SCREEN(a5)
        beq.w w32_failed
        movea.l d0,a0
        lea 44(a0),a4               ; Screen.ViewPort, public NDK
        move.l a4,VP(a5)
        cmpi.w #320,24(a4)
        bne.w w32_failed
        cmpi.w #256,26(a4)
        bne.w w32_failed
        tst.l 20(a4)
        bne.w w32_failed
        movea.l GFX(a5),a6
        movea.l a4,a0
        jsr -792(a6)                ; GetVPModeID
        cmpi.l #$21000,d0
        bne.w w32_failed

        moveq #13,d0
        move.l d0,STAGE(a5)
        movea.l INTUI(a5),a6
        lea w32_window_screen(pc),a0
        move.l SCREEN(a5),(a0)
        suba.l a0,a0
        lea w32_window_tags(pc),a1
        jsr -606(a6)                ; OpenWindowTagList
        move.l d0,WINDOW(a5)
        beq.w w32_failed
        movea.l 4.w,a6
        moveq #72,d0
        move.l #$10002,d1           ; MEMF_CHIP | MEMF_CLEAR
        jsr -198(a6)
        move.l d0,BLANK(a5)
        beq.w w32_failed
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
        lea w32_video_tags(pc),a1
        jsr -708(a6)                ; VideoControl on owned ColorMap
        tst.l d0
        bne.w w32_failed
        movea.l VP(a5),a0
        lea w32_colours(pc),a1
        moveq #32,d0
        jsr -192(a6)                ; LoadRGB4, private screen only
        bsr.w w32_rebuild
        tst.l d0
        beq.w w32_failed
        bsr.w w32_two_frames
        bsr.w w32_front
        tst.l d0
        beq.w w32_failed
        movea.l GFX(a5),a6
        cmpi.b #1,166(a6)          ; test requires only normal soft pointer initially
        bne.w w32_failed
        cmpi.b #1,448(a6)
        bne.w w32_failed
        ; Capability only; leave FMODE negotiation to graphics.library.
        cmpi.b #1,GB_MEMTYPE(a6)
        bcs.w w32_failed
        cmpi.b #3,GB_MEMTYPE(a6)
        bhi.w w32_failed

        moveq #15,d0
        move.l d0,STAGE(a5)
        lea w32_bitmap(pc),a0
        moveq #4,d0
        moveq #w32_SPRITE_WIDTH,d1
        moveq #16,d2
        jsr -390(a6)                ; InitBitMap
        lea w32_bitmap(pc),a0
        cmpi.w #4,(a0)
        bne.w w32_failed
        cmpi.w #16,2(a0)
        bne.w w32_failed
        cmpi.b #4,5(a0)
        bne.w w32_failed
        lea w32_plane_a(pc),a1
        move.l a1,8(a0)
        lea w32_plane_b(pc),a1
        move.l a1,12(a0)
        lea w32_plane_c(pc),a1
        move.l a1,16(a0)
        lea w32_plane_d(pc),a1
        move.l a1,20(a0)
        moveq #0,d7
w32_alloc_loop:
        lea w32_bitmap(pc),a2
        lea w32_plane_a(pc),a0
        move.l a0,8(a2)
        lea w32_plane_b(pc),a0
        move.l a0,12(a2)
        lea w32_sprite_tags(pc),a1
        cmpi.l #1,d7
        bne.s w32_alloc_normal
        ; A real, independently allocated blank nonattached ExtSprite.
        ; Its header is visible to graphics.library, not our private odd stream.
        lea w32_zero_plane(pc),a0
        move.l a0,8(a2)
        move.l a0,12(a2)
        bra.s w32_alloc_tags_ready
w32_alloc_normal:
        btst #0,d7
        beq.s w32_alloc_tags_ready
        lea w32_attached_tags(pc),a1
w32_alloc_tags_ready:
        movea.l GFX(a5),a6
        jsr -1020(a6)               ; AllocSpriteDataA
        tst.l d0
        beq.w w32_failed
        move.l d0,DESCS(a5,d7.l*4)
        movea.l d0,a0
        cmpi.w #16,4(a0)
        bne.w w32_failed
        cmpi.w #w32_SPRITE_WORDS,12(a0)
        bne.w w32_failed
        move.l (a0),d0
        move.l d0,d1
        andi.l #3,d1
        bne.w w32_failed
        move.l #w32_SPRITE_BYTES,d1
        bsr.w w32_chip_span
        tst.l d0
        beq.w w32_failed
        movea.l DESCS(a5,d7.l*4),a0
        movea.l (a0),a0
        tst.l w32_SPRITE_TAIL(a0)
        bne.w w32_failed
        tst.l w32_SPRITE_TAIL+4(a0)
        bne.w w32_failed
        cmpi.l #1,d7
        beq.s w32_neutral_data
        btst #0,d7
        beq.s w32_even_data
        movea.l GFX(a5),a6
        cmpi.w #39,20(a6)
        bne.s w32_check_odd
        bset #7,3(a0)             ; documented V39 workaround, detached only
        bset #7,5(a0)             ; actual 32px DMA CTL
w32_check_odd:
        btst #7,3(a0)
        beq.w w32_failed
        btst #7,5(a0)
        beq.w w32_failed
        bra.s w32_attach_data_ok
w32_neutral_data:
        ; Prove all 16 rows are transparent before acquiring channel 1.
        lea w32_SPRITE_HEAD(a0),a1
        moveq #32,d6
w32_neutral_check:
        tst.l (a1)+
        bne.w w32_failed
        subq.l #1,d6
        bne.s w32_neutral_check
w32_even_data:
        btst #7,3(a0)
        bne.w w32_failed
        btst #7,5(a0)
        bne.w w32_failed
w32_attach_data_ok:
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w w32_alloc_loop
        ; One guarded allocation split into two independent 4096-byte streams.
        ; At 32px, a full PAL field of unintended fetches fits each half.
        ; No pointer to either stream is passed to graphics.library as a sprite.
        movea.l 4.w,a6
        move.l #w32_STREAM_TOTAL,d0
        move.l #$10002,d1
        jsr -198(a6)                ; AllocMem CHIP | CLEAR
        move.l d0,DATA0(a5)
        beq.w w32_failed
        move.l d0,d1
        andi.l #3,d1
        bne.w w32_failed
        move.l #w32_STREAM_TOTAL,d1
        bsr.w w32_chip_span
        tst.l d0
        beq.w w32_failed
        move.l DATA0(a5),d0
        addi.l #w32_STREAM_BYTES,d0
        move.l d0,DATA1(a5)

        moveq #16,d0
        move.l d0,STAGE(a5)
        moveq #1,d7
w32_get_loop:
        movea.l DESCS(a5,d7.l*4),a2
        lea w32_get_num(pc),a0
        move.l d7,(a0)
        lea w32_get_tags(pc),a1
        movea.l GFX(a5),a6
        jsr -930(a6)                ; GetExtSpriteA, explicit 1..7 only
        cmp.l d7,d0
        beq.w w32_got_exact
        cmpi.l #-1,d0
        beq.w w32_failed
        ; Unexpected return cannot authorize freeing its data or channel.
        move.l #1,KEEP(a5)
        bra.w w32_failed
w32_got_exact:
        move.l OWNED(a5),d1
        bset d7,d1
        move.l d1,OWNED(a5)
        cmp.w 10(a2),d7
        bne.w w32_failed
        bsr.w w32_wide_mode
        tst.l d0
        beq.w w32_failed
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w w32_get_loop
        movea.l GFX(a5),a6
        cmpi.b #$ff,166(a6)
        bne.w w32_failed
        cmpi.b #1,448(a6)
        bne.w w32_failed
        bsr.w w32_wide_mode
        tst.l d0
        beq.w w32_failed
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
        bsr.w w32_two_frames
        bsr.w w32_front
        tst.l d0
        beq.w w32_failed
        ; First show the three complete OS-owned pairs 2/3, 4/5, 6/7.
        ; Channel 1 remains neutral and has no visible pixels.
        moveq #2,d7
w32_move_loop:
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
        bcs.w w32_move_loop
        ; Verify that the OS positioned both members identically and kept
        ; ATTACH only on the odd member. No private OS-field writes.
        moveq #2,d7
w32_pair_check:
        movea.l DESCS(a5,d7.l*4),a0
        movea.l (a0),a0
        movea.l DESCS+4(a5,d7.l*4),a1
        movea.l (a1),a1
        move.l (a0),d0
        move.l (a1),d1
        ; Both hardware CTLs must match the respective legacy CTLs.
        cmp.w 4(a0),d0
        bne.w w32_failed
        cmp.w 4(a1),d1
        bne.w w32_failed
        btst #7,d0
        bne.w w32_failed
        btst #7,d1
        beq.w w32_failed
        bclr #7,d1
        cmp.l d0,d1
        bne.w w32_failed
        addq.l #2,d7
        cmpi.l #8,d7
        bcs.w w32_pair_check
        moveq #75,d7
        bsr.w w32_show_frames           ; three attached reference pairs
        tst.l d0
        beq.w w32_failed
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
        andi.l #3,d1
        bne.w w32_failed
        move.l #w32_SPRITE_BYTES,d1
        bsr.w w32_chip_span
        tst.l d0
        beq.w w32_failed
        movea.l DESCS+4(a5),a0
        movea.l (a0),a0
        move.l (a0),POSCTL(a5)
        move.w 4(a0),d0
        cmp.w POSCTL+2(a5),d0
        bne.w w32_failed
        ; Neutral OS header MUST remain nonattached. The two private
        ; headers will share its position; only private odd gets ATTACH.
        btst #7,POSCTL+3(a5)
        bne.w w32_failed
        ; Limit this timing probe to a 16-line sprite whose
        ; VSTART/VSTOP fit the low eight vertical bits; no 9/10-bit alias.
        move.w POSCTL+2(a5),d0
        andi.w #$e6,d0             ; ATTACH and extended vertical bits
        bne.w w32_failed
        btst #7,1(a0)              ; AGA double-scan position bit
        bne.w w32_failed
        moveq #0,d0
        move.w POSCTL(a5),d0
        lsr.w #8,d0                ; actual raster VSTART for screen-relative 96
        cmpi.w #SPRITE_Y,d0
        bcs.w w32_failed
        cmpi.w #239,d0
        bhi.w w32_failed
        move.w POSCTL+2(a5),d1
        lsr.w #8,d1
        move.w d0,d2
        addi.w #16,d2
        cmp.w d2,d1
        bne.w w32_failed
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
        move.l POSCTL(a5),(a1)+      ; even POS/legacy CTL, ATTACH clear
        move.w POSCTL+2(a5),(a1)+    ; actual DMA CTL
        clr.w (a1)+                 ; padding
        movea.l DESCS(a5),a0
        movea.l (a0),a0
        addq.l #w32_SPRITE_HEAD,a0
        moveq #32,d6
w32_copy_stream:
        move.l (a0)+,(a1)+
        subq.l #1,d6
        bne.w w32_copy_stream
        tst.l (a1)
        bne.w w32_failed
        tst.l 4(a1)
        bne.w w32_failed
        ; Odd 3 uses the same diagnostic high planes as odd 1. Read only
        ; our immutable pixels from it; this shared-pattern probe does not
        ; change its header or any live OS data.
        movea.l DATA1(a5),a1
        move.l POSCTL(a5),d0
        ori.l #$80,d0
        move.l d0,(a1)+             ; odd legacy CTL, ATTACH set
        move.w d0,(a1)+             ; actual DMA CTL, ATTACH set
        clr.w (a1)+
        movea.l DESCS+12(a5),a0
        movea.l (a0),a0
        addq.l #w32_SPRITE_HEAD,a0
        moveq #32,d6
w32_copy_odd:
        move.l (a0)+,(a1)+
        subq.l #1,d6
        bne.s w32_copy_odd
        tst.l (a1)
        bne.w w32_failed
        tst.l 4(a1)
        bne.w w32_failed

        moveq #18,d0
        move.l d0,STAGE(a5)
        movea.l 4.w,a6
        moveq #12,d0
        move.l #$10001,d1           ; MEMF_PUBLIC | MEMF_CLEAR
        jsr -198(a6)
        move.l d0,UCL(a5)
        beq.w w32_failed
        movea.l d0,a0
        moveq #12,d0
        movea.l GFX(a5),a6
        jsr -594(a6)                ; UCopperListInit
        tst.l d0
        beq.w w32_failed
        ; After sprite DMA slots, redirect BOTH pointers and force BOTH
        ; control fetches on the next line. All eight MOVEs must fit before
        ; the next sprite DMA slots; actual raster timing is a native test.
        moveq #HANDOFF_Y,d0
        moveq #HANDOFF_H,d1
        bsr.w w32_cop_wait
        move.l #$dff120,d0
        move.l DATA0(a5),d1
        swap d1
        andi.l #$ffff,d1
        bsr.w w32_cop_move
        move.l #$dff122,d0
        move.l DATA0(a5),d1
        andi.l #$ffff,d1
        bsr.w w32_cop_move
        move.l #$dff124,d0
        move.l DATA1(a5),d1
        swap d1
        andi.l #$ffff,d1
        bsr.w w32_cop_move
        move.l #$dff126,d0
        move.l DATA1(a5),d1
        andi.l #$ffff,d1
        bsr.w w32_cop_move
        move.l #$dff140,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w w32_cop_move
        move.l #$dff142,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w w32_cop_move
        move.l #$dff148,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w w32_cop_move
        move.l #$dff14a,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w w32_cop_move
        move.l #10000,d0
        move.l #255,d1
        bsr.w w32_cop_wait              ; CEND (CWait+CBump)
        movea.l UCL(a5),a0
        movea.l 4(a0),a1
        cmpa.l 8(a0),a1
        bne.w w32_failed
        cmpi.w #10,28(a1)
        bne.w w32_failed
        bsr.w w32_front
        tst.l d0
        beq.w w32_failed
        movea.l VP(a5),a0
        tst.l 20(a0)
        bne.w w32_failed
        move.l UCL(a5),20(a0)       ; OWN private ViewPort, never foreign list
        moveq #1,d0
        move.l d0,ATTACH(a5)
        moveq #19,d0
        move.l d0,STAGE(a5)
        bsr.w w32_rebuild
        tst.l d0
        beq.w w32_failed
        bsr.w w32_two_frames
        bsr.w w32_merged
        tst.l d0
        beq.w w32_failed
        moveq #20,d0
        move.l d0,STAGE(a5)
        moveq #40,d7
        bsr.w w32_show_frames           ; four complete attached sprites
        tst.l d0
        beq.w w32_failed
        moveq #21,d0
        move.l d0,STAGE(a5)
        bsr.w w32_detach
        tst.l d0
        beq.w w32_failed
        ; Retire odd 1 before making the OS cursor visible again.
        ; The other three pairs remain allocated and displayed.
        moveq #1,d7
        bsr.w w32_release_one
        tst.l d0
        beq.w w32_failed
        bsr.w w32_two_frames
        movea.l INTUI(a5),a6
        movea.l WINDOW(a5),a0
        jsr -60(a6)                 ; ClearPointer, normal cursor restored
        moveq #25,d7
        bsr.w w32_show_frames           ; three pairs + normal cursor
        tst.l d0
        beq.w w32_failed
        clr.l RESULT(a5)
        bra.w w32_cleanup

w32_early_close:
        move.l STAGE(a5),RESULT(a5)
        bra.w w32_close_libs
w32_failed:
        move.l STAGE(a5),RESULT(a5)
w32_cleanup:
        tst.l ATTACH(a5)
        beq.w w32_release_channels
        bsr.w w32_detach
        tst.l d0
        bne.w w32_release_channels
        move.l #90,RESULT(a5)
        ; Keep hard reservations until the screen is closed and fenced.
        ; Do not detach odd 1 or restore the visible pointer on a live overlay.
        bra.w w32_close_window
w32_release_channels:
        moveq #1,d7
w32_free_loop:
        bsr.w w32_release_one
        tst.l d0
        bne.s w32_free_next
        move.l #91,RESULT(a5)
        move.l #1,KEEP(a5)
w32_free_next:
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w w32_free_loop
        clr.l OWNED(a5)
        tst.l SCREEN(a5)
        beq.w w32_close_done
w32_close_window:
        tst.l WINDOW(a5)
        beq.w w32_close_screen
        movea.l INTUI(a5),a6
        tst.l ATTACH(a5)
        bne.s w32_close_hidden
        movea.l WINDOW(a5),a0
        jsr -60(a6)
w32_close_hidden:
        movea.l WINDOW(a5),a0
        jsr -72(a6)                 ; CloseWindow owns window pointer lifetime
        clr.l WINDOW(a5)
w32_close_screen:
        tst.l SCREEN(a5)
        beq.w w32_close_done
        movea.l INTUI(a5),a6
        movea.l SCREEN(a5),a0
        jsr -66(a6)                 ; CloseScreen frees attached UCopList
        tst.l d0
        beq.w w32_close_uncertain
        clr.l SCREEN(a5)
        tst.l ATTACH(a5)
        beq.w w32_close_done
        clr.l ATTACH(a5)
        clr.l UCL(a5)
w32_close_done:
        tst.l GFX(a5)
        beq.w w32_close_libs
        bsr.w w32_two_frames
        tst.l OWNED(a5)
        bne.w w32_release_channels     ; fallback CloseScreen succeeded and fenced
        tst.l KEEP(a5)
        bne.w w32_close_libs
        ; Only a nominal close may authorize the next cycle. On uncertain
        ; post-close context retain the data rather than recycle live DMA.
        tst.l RESULT(a5)
        bne.s w32_retire_verified
        moveq #1,d7
        bsr.w boundary
        tst.l d0
        bne.s w32_retire_verified
        move.l #31,RESULT(a5)
        move.l #1,KEEP(a5)
        bra.w w32_close_libs
w32_retire_verified:
        bsr.w w32_free_ucl
        moveq #0,d7
w32_free_data:
        move.l DESCS(a5,d7.l*4),d0
        beq.w w32_data_next
        movea.l d0,a2
        movea.l GFX(a5),a6
        jsr -1032(a6)               ; FreeSpriteData
w32_data_next:
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w w32_free_data
        ; Only after detach/CloseScreen and two TOF, never on uncertain close.
        move.l DATA0(a5),d0
        beq.w w32_free_blank
        movea.l d0,a1
        move.l #w32_STREAM_TOTAL,d0
        movea.l 4.w,a6
        jsr -210(a6)
        clr.l DATA0(a5)
        clr.l DATA1(a5)
w32_free_blank:
        move.l BLANK(a5),d0
        beq.w w32_close_libs
        movea.l d0,a1
        moveq #72,d0
        movea.l 4.w,a6
        jsr -210(a6)
        bra.w w32_close_libs
w32_close_uncertain:
        move.l #92,RESULT(a5)       ; preserve all potentially live allocations
w32_close_libs:
        movea.l 4.w,a6
        move.l INTUI(a5),d0
        beq.w w32_close_gfx
        movea.l d0,a1
        jsr -414(a6)                ; Exec CloseLibrary
w32_close_gfx:
        move.l GFX(a5),d0
        beq.w w32_done
        movea.l d0,a1
        jsr -414(a6)
w32_done:
        move.l RESULT(a5),d0
        movem.l (sp)+,d2-d7/a2-a6
        rts

; D7 channel 1..7; return 1 for already free or confirmed release.
; Never free the foreign sprite 0; refuse a conflicting OS table entry.
w32_release_one:
        move.l OWNED(a5),d0
        btst d7,d0
        beq.s w32_released
        movea.l GFX(a5),a6
        btst d7,166(a6)
        beq.s w32_release_no
        move.l 208(a6),d0
        beq.s w32_release_no
        movea.l d0,a0
        move.l (a0,d7.l*4),d0
        beq.s w32_release_owned
        cmp.l DESCS(a5,d7.l*4),d0
        bne.s w32_release_no
w32_release_owned:
        move.l d7,d0
        jsr -414(a6)
        move.l OWNED(a5),d0
        bclr d7,d0
        move.l d0,OWNED(a5)
w32_released:
        moveq #1,d0
        rts
w32_release_no:
        moveq #0,d0
        rts

; Read-only observation of OS-negotiated 32px global mode; FMODE $4/$8.
w32_wide_mode:
        movea.l GFX(a5),a0
        cmpi.w #w32_SPRITE_WORDS,GB_WIDTH(a0)
        bne.s w32_wide_no
        move.w GB_FMODE(a0),d0
        andi.w #$c,d0
        cmpi.w #4,d0
        beq.s w32_wide_yes
        cmpi.w #8,d0
        bne.s w32_wide_no
w32_wide_yes:
        moveq #1,d0
        rts
w32_wide_no:
        moveq #0,d0
        rts

; Front test: private viewport is active head, progressive, not VP_HIDE.
w32_front:
        movea.l 4.w,a6
        jsr -132(a6)                ; Forbid only during the read-only witness
        bsr.w w32_front_locked
        move.l d0,-(sp)
        movea.l 4.w,a6
        jsr -138(a6)
        move.l (sp)+,d0
        rts
w32_front_locked:
        movea.l GFX(a5),a0
        move.l OWNED(a5),d0
        cmpi.l #$fe,d0
        beq.s w32_front_mask
        cmpi.l #$fc,d0
        bne.s w32_front_view
w32_front_mask:
        ori.b #1,d0
        cmp.b 166(a0),d0
        bne.w w32_not_front
        cmpi.b #1,448(a0)
        bne.w w32_not_front
        bsr.w w32_wide_mode
        tst.l d0
        beq.w w32_not_front
        ; During overlay the OS's registered channel 1 must be our neutral
        ; descriptor, never the private high-plane stream. Read-only check.
        tst.l ATTACH(a5)
        beq.s w32_front_view
        move.l 208(a0),d0
        beq.w w32_not_front
        movea.l d0,a1
        move.l 4(a1),d0
        cmp.l DESCS+4(a5),d0
        bne.w w32_not_front
        movea.l d0,a1
        movea.l (a1),a1
        btst #7,3(a1)
        bne.w w32_not_front
        btst #7,5(a1)
        bne.w w32_not_front
        move.w 2(a1),d0
        cmp.w 4(a1),d0
        bne.w w32_not_front
w32_front_view:
        move.l 34(a0),d0
        beq.w w32_not_front
        movea.l d0,a1
        move.l (a1),d0
        cmp.l VP(a5),d0
        bne.w w32_not_front
        tst.l 8(a1)
        bne.w w32_not_front
        btst #2,17(a1)
        bne.w w32_not_front
        btst #2,159(a0)
        bne.w w32_not_front
        movea.l d0,a1
        btst #5,32(a1)
        bne.w w32_not_front
        moveq #1,d0
        rts
w32_not_front:
        moveq #0,d0
        rts

w32_show_frames:
        movea.l GFX(a5),a6
        jsr -270(a6)
        bsr.w w32_front
        tst.l d0
        beq.w w32_frames_done
        subq.l #1,d7
        bne.w w32_show_frames
w32_frames_done:
        rts

w32_two_frames:
        movea.l GFX(a5),a6
        jsr -270(a6)
        jsr -270(a6)
        rts

w32_rebuild:
        movea.l INTUI(a5),a6
        movea.l SCREEN(a5),a0
        jsr -378(a6)
        tst.l d0
        bne.w w32_rebuild_no
        jsr -390(a6)
        tst.l d0
        bne.w w32_rebuild_no
        moveq #1,d0
        rts
w32_rebuild_no:
        moveq #0,d0
        rts

w32_detach:
        movea.l VP(a5),a0
        move.l UCL(a5),d0
        cmp.l 20(a0),d0
        bne.w w32_detach_no
        clr.l 20(a0)
        bsr.w w32_rebuild
        tst.l d0
        beq.w w32_reattach
        bsr.w w32_two_frames
        clr.l ATTACH(a5)
        bsr.w w32_free_ucl
        moveq #1,d0
        rts
w32_reattach:
        movea.l VP(a5),a0
        move.l UCL(a5),20(a0)
        bsr.w w32_rebuild
w32_detach_no:
        moveq #0,d0
        rts

w32_free_ucl:
        move.l UCL(a5),d0
        beq.w w32_ucl_done
        movea.l d0,a0
        move.l 4(a0),d0
        beq.w w32_ucl_header
        movea.l d0,a0
        movea.l GFX(a5),a6
        jsr -546(a6)                ; FreeCopList (only ours)
w32_ucl_header:
        movea.l UCL(a5),a1
        moveq #12,d0
        movea.l 4.w,a6
        jsr -210(a6)
        clr.l UCL(a5)
w32_ucl_done:
        rts

w32_cop_move:
        movea.l UCL(a5),a1
        movea.l GFX(a5),a6
        jsr -372(a6)
        bra.w w32_cop_bump
w32_cop_wait:
        movea.l UCL(a5),a1
        movea.l GFX(a5),a6
        jsr -378(a6)
w32_cop_bump:
        movea.l UCL(a5),a1
        jsr -366(a6)
        rts

; D0 address, D1 bytes; TypeOfMem endpoints must both be CHIP.
w32_chip_span:
        movem.l d2-d3/a6,-(sp)
        move.l d0,d2
        beq.w w32_chip_no
        btst #0,d2
        bne.w w32_chip_no
        tst.l d1
        beq.w w32_chip_no
        move.l d2,d3
        subq.l #1,d1
        add.l d1,d3
        bcs.w w32_chip_no
        movea.l 4.w,a6
        movea.l d2,a1
        jsr -534(a6)
        btst #1,d0
        beq.w w32_chip_no
        movea.l d3,a1
        jsr -534(a6)
        andi.l #2,d0
        bra.w w32_chip_out
w32_chip_no:
        moveq #0,d0
w32_chip_out:
        movem.l (sp)+,d2-d3/a6
        rts

; Check the ACTUAL merged LOF: same late WAIT, eight ordered SPR0/1 writes,
; no competing sprite-0/1 data writes. Not a bus-cycle timing proof.
; Copper list is read-only. Count/extent bounds are those of the probe.
; No claim that modeled CPU proves raster timing or image output.
w32_merged:
        movea.l 4.w,a6
        jsr -132(a6)
        bsr.w w32_merged_locked
        move.l d0,-(sp)
        movea.l 4.w,a6
        jsr -138(a6)
        move.l (sp)+,d0
        rts
w32_merged_locked:
        bsr.w w32_front_locked
        tst.l d0
        beq.w w32_merged_no
        movea.l GFX(a5),a0
        movea.l 34(a0),a1
        move.l 4(a1),d0
        beq.w w32_merged_no
        movea.l d0,a1
        movea.l 4(a1),a3
        cmpa.l 50(a0),a3
        bne.w w32_merged_no
        moveq #0,d5
        move.w 8(a1),d5
        beq.w w32_merged_no
        cmpi.l #8192,d5
        bhi.w w32_merged_no
        move.l a3,d0
        move.l d5,d1
        lsl.l #2,d1
        bsr.w w32_chip_span
        tst.l d0
        beq.w w32_merged_no
        lea w32_expected(pc),a2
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
w32_scan:
        move.l (a3)+,d0
        cmpi.l #$fffffffe,d0
        beq.w w32_end_scan
        swap d0
        btst #0,d0
        beq.w w32_scan_move
        swap d0
        move.l d0,d4
        bra.w w32_scan_next
w32_scan_move:
        andi.w #$01fe,d0
        cmpi.w #$120,d0
        beq.w w32_check_move
        cmpi.w #$122,d0
        beq.w w32_check_move
        cmpi.w #$124,d0
        beq.w w32_check_move
        cmpi.w #$126,d0
        beq.w w32_check_move
        cmpi.w #$140,d0
        beq.w w32_check_move
        cmpi.w #$142,d0
        beq.w w32_check_move
        cmpi.w #$144,d0
        beq.w w32_merged_no
        cmpi.w #$146,d0
        beq.w w32_merged_no
        cmpi.w #$148,d0
        beq.w w32_check_move
        cmpi.w #$14a,d0
        beq.w w32_check_move
        cmpi.w #$14c,d0
        beq.w w32_merged_no
        cmpi.w #$14e,d0
        beq.w w32_merged_no
        cmpi.w #$1fc,d0
        bne.w w32_scan_next
        ; If the selected LOF includes FMODE writes, their sprite field
        ; must agree with the OS state. Never write FMODE ourselves.
        swap d0
        andi.w #$c,d0
        movea.l GFX(a5),a0
        move.w GB_FMODE(a0),d1
        andi.w #$c,d1
        cmp.w d1,d0
        bne.w w32_merged_no
        bra.w w32_scan_next
w32_check_move:
        cmp.l WAIT0(a5),d4
        bne.w w32_merged_no
        cmpi.l #8,d6
        bcc.w w32_merged_no
        cmp.w (a2),d0
        bne.w w32_merged_no
        swap d0
        cmp.w 2(a2),d0
        bne.w w32_merged_no
        lea 4(a2),a2
        addq.l #1,d6
w32_scan_next:
        subq.l #1,d5
        bne.w w32_scan
        bra.w w32_merged_no
w32_end_scan:
        cmpi.l #8,d6
        bne.w w32_merged_no
        moveq #1,d0
        rts
w32_merged_no:
        moveq #0,d0
        rts

        even
w32_gfx_name: dc.b "graphics.library",0
w32_intui_name: dc.b "intuition.library",0
        even
w32_screen_tags:
        dc.l $80000023,320,$80000024,256,$80000025,8
        dc.l $8000002d,15,$80000032,$21000
        dc.l $80000036,0,$80000038,1,$80000039,0
        dc.l $8000003e,0,$8000003f,1,0,0
w32_window_tags:
        dc.l $80000064,0,$80000065,0,$80000066,320,$80000067,256
        dc.l $80000070
w32_window_screen: dc.l 0
        dc.l $80000085,1,$80000088,1,$80000089,1,$8000008a,1,0,0
w32_video_tags:
        dc.l $8000002c,16,$8000002d,16,$80000031,1
        dc.l $80000033,4,$80000024,0,0,0
w32_sprite_tags:
        dc.l $81000000,w32_SPRITE_WIDTH,0,0
w32_attached_tags:
        dc.l $81000000,w32_SPRITE_WIDTH,$81000008,1,0,0
w32_get_tags:
        dc.l $82000020
w32_get_num: dc.l 0
        dc.l 0,0
w32_colours:
        dc.w $012,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        dc.w 0,$f22,$2f2,$22f,$ff2,$f2f,$2ff,$fff
        dc.w $840,$408,$084,$f80,$8f0,$08f,$f08,$aaa
; Two distinct 16px halves: left 0..15, right 15..0, all four planes.
; Each half uses 4x4 blocks of 4x4 pixels, no repeated half ambiguity.
w32_plane_a:
        dcb.l 16,$0f0ff0f0
w32_plane_b:
        dcb.l 16,$00ffff00
w32_plane_c:
        dcb.l 4,$0000ffff
        dcb.l 4,$ffff0000
        dcb.l 4,$0000ffff
        dcb.l 4,$ffff0000
w32_plane_d:
        dcb.l 8,$0000ffff
        dcb.l 8,$ffff0000
w32_zero_plane:
        dcb.l 16,0
w32_expected:
        dc.w $120,0,$122,0,$124,0,$126,0
        dc.w $140,0,$142,0,$148,0,$14a,0
w32_bitmap: dcb.b 40,0
        even
w32_state: dcb.b STATE_BYTES,0


; Width 64: independent P3 source, fresh screen and state each entry.
w64_STREAM_BYTES equ 8192
w64_STREAM_TOTAL equ 16384
w64_SPRITE_WIDTH equ 64
w64_SPRITE_WORDS equ 4
w64_SPRITE_BYTES equ 288
w64_SPRITE_HEAD equ 16
w64_SPRITE_BODY equ 256
w64_SPRITE_TAIL equ 272

w64_entry:
        movem.l d2-d7/a2-a6,-(sp)
        lea w64_state(pc),a5
        movea.l a5,a0
        moveq #STATE_BYTES/4-1,d0
w64_reset_state:
        clr.l (a0)+
        dbra d0,w64_reset_state
        moveq #10,d0
        move.l d0,STAGE(a5)
        movea.l 4.w,a6
        lea w64_gfx_name(pc),a1
        moveq #39,d0
        jsr -552(a6)                ; OpenLibrary
        move.l d0,GFX(a5)
        beq.w w64_failed
        movea.l d0,a0
        cmpi.w #453,18(a0)
        bcs.w w64_early_close
        cmpi.w #1032,16(a0)
        bcs.w w64_early_close
        moveq #11,d0
        move.l d0,STAGE(a5)
        lea w64_intui_name(pc),a1
        moveq #39,d0
        jsr -552(a6)
        move.l d0,INTUI(a5)
        beq.w w64_failed
        movea.l d0,a6
        cmpi.w #612,16(a6)
        bcs.w w64_early_close
        moveq #31,d0
        move.l d0,STAGE(a5)
        moveq #0,d7
        bsr.w boundary
        tst.l d0
        beq.w w64_early_close
        movea.l INTUI(a5),a6
        moveq #12,d0
        move.l d0,STAGE(a5)
        suba.l a0,a0
        lea w64_screen_tags(pc),a1
        jsr -612(a6)                ; OpenScreenTagList
        move.l d0,SCREEN(a5)
        beq.w w64_failed
        movea.l d0,a0
        lea 44(a0),a4               ; Screen.ViewPort, public NDK
        move.l a4,VP(a5)
        cmpi.w #320,24(a4)
        bne.w w64_failed
        cmpi.w #256,26(a4)
        bne.w w64_failed
        tst.l 20(a4)
        bne.w w64_failed
        movea.l GFX(a5),a6
        movea.l a4,a0
        jsr -792(a6)                ; GetVPModeID
        cmpi.l #$21000,d0
        bne.w w64_failed

        moveq #13,d0
        move.l d0,STAGE(a5)
        movea.l INTUI(a5),a6
        lea w64_window_screen(pc),a0
        move.l SCREEN(a5),(a0)
        suba.l a0,a0
        lea w64_window_tags(pc),a1
        jsr -606(a6)                ; OpenWindowTagList
        move.l d0,WINDOW(a5)
        beq.w w64_failed
        movea.l 4.w,a6
        moveq #72,d0
        move.l #$10002,d1           ; MEMF_CHIP | MEMF_CLEAR
        jsr -198(a6)
        move.l d0,BLANK(a5)
        beq.w w64_failed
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
        lea w64_video_tags(pc),a1
        jsr -708(a6)                ; VideoControl on owned ColorMap
        tst.l d0
        bne.w w64_failed
        movea.l VP(a5),a0
        lea w64_colours(pc),a1
        moveq #32,d0
        jsr -192(a6)                ; LoadRGB4, private screen only
        bsr.w w64_rebuild
        tst.l d0
        beq.w w64_failed
        bsr.w w64_two_frames
        bsr.w w64_front
        tst.l d0
        beq.w w64_failed
        movea.l GFX(a5),a6
        cmpi.b #1,166(a6)          ; test requires only normal soft pointer initially
        bne.w w64_failed
        cmpi.b #1,448(a6)
        bne.w w64_failed
        ; Full AA 4x fetch capability; FMODE negotiation stays with graphics.library.
        cmpi.b #3,GB_MEMTYPE(a6)
        bne.w w64_failed

        moveq #15,d0
        move.l d0,STAGE(a5)
        lea w64_bitmap(pc),a0
        moveq #4,d0
        moveq #w64_SPRITE_WIDTH,d1
        moveq #16,d2
        jsr -390(a6)                ; InitBitMap
        lea w64_bitmap(pc),a0
        cmpi.w #8,(a0)
        bne.w w64_failed
        cmpi.w #16,2(a0)
        bne.w w64_failed
        cmpi.b #4,5(a0)
        bne.w w64_failed
        lea w64_plane_a(pc),a1
        move.l a1,8(a0)
        lea w64_plane_b(pc),a1
        move.l a1,12(a0)
        lea w64_plane_c(pc),a1
        move.l a1,16(a0)
        lea w64_plane_d(pc),a1
        move.l a1,20(a0)
        moveq #0,d7
w64_alloc_loop:
        lea w64_bitmap(pc),a2
        lea w64_plane_a(pc),a0
        move.l a0,8(a2)
        lea w64_plane_b(pc),a0
        move.l a0,12(a2)
        lea w64_sprite_tags(pc),a1
        cmpi.l #1,d7
        bne.s w64_alloc_normal
        ; A real, independently allocated blank nonattached ExtSprite.
        ; Its header is visible to graphics.library, not our private odd stream.
        lea w64_zero_plane(pc),a0
        move.l a0,8(a2)
        move.l a0,12(a2)
        bra.s w64_alloc_tags_ready
w64_alloc_normal:
        btst #0,d7
        beq.s w64_alloc_tags_ready
        lea w64_attached_tags(pc),a1
w64_alloc_tags_ready:
        movea.l GFX(a5),a6
        jsr -1020(a6)               ; AllocSpriteDataA
        tst.l d0
        beq.w w64_failed
        move.l d0,DESCS(a5,d7.l*4)
        movea.l d0,a0
        cmpi.w #16,4(a0)
        bne.w w64_failed
        cmpi.w #w64_SPRITE_WORDS,12(a0)
        bne.w w64_failed
        move.l (a0),d0
        move.l d0,d1
        andi.l #7,d1
        bne.w w64_failed
        move.l #w64_SPRITE_BYTES,d1
        bsr.w w64_chip_span
        tst.l d0
        beq.w w64_failed
        movea.l DESCS(a5,d7.l*4),a0
        movea.l (a0),a0
        tst.l w64_SPRITE_TAIL(a0)
        bne.w w64_failed
        tst.l w64_SPRITE_TAIL+4(a0)
        bne.w w64_failed
        tst.l w64_SPRITE_TAIL+8(a0)
        bne.w w64_failed
        tst.l w64_SPRITE_TAIL+12(a0)
        bne.w w64_failed
        cmpi.l #1,d7
        beq.s w64_neutral_data
        btst #0,d7
        beq.s w64_even_data
        movea.l GFX(a5),a6
        cmpi.w #39,20(a6)
        bne.s w64_check_odd
        bset #7,3(a0)             ; documented V39 workaround, detached only
        bset #7,9(a0)             ; actual 64px DMA CTL
w64_check_odd:
        btst #7,3(a0)
        beq.w w64_failed
        btst #7,9(a0)
        beq.w w64_failed
        bra.s w64_attach_data_ok
w64_neutral_data:
        ; Prove all 16 rows are transparent before acquiring channel 1.
        lea w64_SPRITE_HEAD(a0),a1
        moveq #64,d6
w64_neutral_check:
        tst.l (a1)+
        bne.w w64_failed
        subq.l #1,d6
        bne.s w64_neutral_check
w64_even_data:
        btst #7,3(a0)
        bne.w w64_failed
        btst #7,9(a0)
        bne.w w64_failed
w64_attach_data_ok:
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w w64_alloc_loop
        ; One guarded allocation split into two independent 8192-byte streams.
        ; At 64px, a full PAL field of unintended 16-byte fetches fits each half.
        ; No pointer to either stream is passed to graphics.library as a sprite.
        movea.l 4.w,a6
        move.l #w64_STREAM_TOTAL,d0
        move.l #$10002,d1
        jsr -198(a6)                ; AllocMem CHIP | CLEAR
        move.l d0,DATA0(a5)
        beq.w w64_failed
        move.l d0,d1
        andi.l #7,d1
        bne.w w64_failed
        move.l #w64_STREAM_TOTAL,d1
        bsr.w w64_chip_span
        tst.l d0
        beq.w w64_failed
        move.l DATA0(a5),d0
        addi.l #w64_STREAM_BYTES,d0
        move.l d0,DATA1(a5)

        moveq #16,d0
        move.l d0,STAGE(a5)
        moveq #1,d7
w64_get_loop:
        movea.l DESCS(a5,d7.l*4),a2
        lea w64_get_num(pc),a0
        move.l d7,(a0)
        lea w64_get_tags(pc),a1
        movea.l GFX(a5),a6
        jsr -930(a6)                ; GetExtSpriteA, explicit 1..7 only
        cmp.l d7,d0
        beq.w w64_got_exact
        cmpi.l #-1,d0
        beq.w w64_failed
        ; Unexpected return cannot authorize freeing its data or channel.
        move.l #1,KEEP(a5)
        bra.w w64_failed
w64_got_exact:
        move.l OWNED(a5),d1
        bset d7,d1
        move.l d1,OWNED(a5)
        cmp.w 10(a2),d7
        bne.w w64_failed
        bsr.w w64_wide_mode
        tst.l d0
        beq.w w64_failed
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w w64_get_loop
        movea.l GFX(a5),a6
        cmpi.b #$ff,166(a6)
        bne.w w64_failed
        cmpi.b #1,448(a6)
        bne.w w64_failed
        bsr.w w64_wide_mode
        tst.l d0
        beq.w w64_failed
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
        bsr.w w64_two_frames
        bsr.w w64_front
        tst.l d0
        beq.w w64_failed
        ; First show the three complete OS-owned pairs 2/3, 4/5, 6/7.
        ; Channel 1 remains neutral and has no visible pixels.
        moveq #2,d7
w64_move_loop:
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
        bcs.w w64_move_loop
        ; Verify that the OS positioned both members identically and kept
        ; ATTACH only on the odd member. No private OS-field writes.
        moveq #2,d7
w64_pair_check:
        movea.l DESCS(a5,d7.l*4),a0
        movea.l (a0),a0
        movea.l DESCS+4(a5,d7.l*4),a1
        movea.l (a1),a1
        move.l (a0),d0
        move.l (a1),d1
        ; Both hardware CTLs must match the respective legacy CTLs.
        cmp.w 8(a0),d0
        bne.w w64_failed
        cmp.w 8(a1),d1
        bne.w w64_failed
        btst #7,d0
        bne.w w64_failed
        btst #7,d1
        beq.w w64_failed
        bclr #7,d1
        cmp.l d0,d1
        bne.w w64_failed
        addq.l #2,d7
        cmpi.l #8,d7
        bcs.w w64_pair_check
        moveq #75,d7
        bsr.w w64_show_frames           ; three attached reference pairs
        tst.l d0
        beq.w w64_failed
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
        bne.w w64_failed
        move.l #w64_SPRITE_BYTES,d1
        bsr.w w64_chip_span
        tst.l d0
        beq.w w64_failed
        movea.l DESCS+4(a5),a0
        movea.l (a0),a0
        move.l (a0),POSCTL(a5)
        move.w 8(a0),d0
        cmp.w POSCTL+2(a5),d0
        bne.w w64_failed
        ; Neutral OS header MUST remain nonattached. The two private
        ; headers will share its position; only private odd gets ATTACH.
        btst #7,POSCTL+3(a5)
        bne.w w64_failed
        ; Limit this timing probe to a 16-line sprite whose
        ; VSTART/VSTOP fit the low eight vertical bits; no 9/10-bit alias.
        move.w POSCTL+2(a5),d0
        andi.w #$e6,d0             ; ATTACH and extended vertical bits
        bne.w w64_failed
        btst #7,1(a0)              ; AGA double-scan position bit
        bne.w w64_failed
        moveq #0,d0
        move.w POSCTL(a5),d0
        lsr.w #8,d0                ; actual raster VSTART for screen-relative 96
        cmpi.w #SPRITE_Y,d0
        bcs.w w64_failed
        cmpi.w #239,d0
        bhi.w w64_failed
        move.w POSCTL+2(a5),d1
        lsr.w #8,d1
        move.w d0,d2
        addi.w #16,d2
        cmp.w d2,d1
        bne.w w64_failed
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
        move.l POSCTL(a5),(a1)+      ; even POS/legacy CTL, ATTACH clear
        clr.l (a1)+                 ; remainder of POS fetch
        move.w POSCTL+2(a5),(a1)+    ; actual DMA CTL at +8
        clr.w (a1)+
        clr.l (a1)+                 ; remainder of CTL fetch
        movea.l DESCS(a5),a0
        movea.l (a0),a0
        adda.w #w64_SPRITE_HEAD,a0
        moveq #64,d6
w64_copy_stream:
        move.l (a0)+,(a1)+
        subq.l #1,d6
        bne.w w64_copy_stream
        tst.l (a1)
        bne.w w64_failed
        tst.l 4(a1)
        bne.w w64_failed
        tst.l 8(a1)
        bne.w w64_failed
        tst.l 12(a1)
        bne.w w64_failed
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
        adda.w #w64_SPRITE_HEAD,a0
        moveq #64,d6
w64_copy_odd:
        move.l (a0)+,(a1)+
        subq.l #1,d6
        bne.s w64_copy_odd
        tst.l (a1)
        bne.w w64_failed
        tst.l 4(a1)
        bne.w w64_failed
        tst.l 8(a1)
        bne.w w64_failed
        tst.l 12(a1)
        bne.w w64_failed

        moveq #18,d0
        move.l d0,STAGE(a5)
        movea.l 4.w,a6
        moveq #12,d0
        move.l #$10001,d1           ; MEMF_PUBLIC | MEMF_CLEAR
        jsr -198(a6)
        move.l d0,UCL(a5)
        beq.w w64_failed
        movea.l d0,a0
        moveq #12,d0
        movea.l GFX(a5),a6
        jsr -594(a6)                ; UCopperListInit
        tst.l d0
        beq.w w64_failed
        ; After sprite DMA slots, redirect BOTH pointers and force BOTH
        ; control fetches on the next line. All eight MOVEs must fit before
        ; the next sprite DMA slots; actual raster timing is a native test.
        moveq #HANDOFF_Y,d0
        moveq #HANDOFF_H,d1
        bsr.w w64_cop_wait
        move.l #$dff120,d0
        move.l DATA0(a5),d1
        swap d1
        andi.l #$ffff,d1
        bsr.w w64_cop_move
        move.l #$dff122,d0
        move.l DATA0(a5),d1
        andi.l #$ffff,d1
        bsr.w w64_cop_move
        move.l #$dff124,d0
        move.l DATA1(a5),d1
        swap d1
        andi.l #$ffff,d1
        bsr.w w64_cop_move
        move.l #$dff126,d0
        move.l DATA1(a5),d1
        andi.l #$ffff,d1
        bsr.w w64_cop_move
        move.l #$dff140,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w w64_cop_move
        move.l #$dff142,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w w64_cop_move
        move.l #$dff148,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w w64_cop_move
        move.l #$dff14a,d0
        moveq #0,d1
        move.w RESET0(a5),d1
        bsr.w w64_cop_move
        move.l #10000,d0
        move.l #255,d1
        bsr.w w64_cop_wait              ; CEND (CWait+CBump)
        movea.l UCL(a5),a0
        movea.l 4(a0),a1
        cmpa.l 8(a0),a1
        bne.w w64_failed
        cmpi.w #10,28(a1)
        bne.w w64_failed
        bsr.w w64_front
        tst.l d0
        beq.w w64_failed
        movea.l VP(a5),a0
        tst.l 20(a0)
        bne.w w64_failed
        move.l UCL(a5),20(a0)       ; OWN private ViewPort, never foreign list
        moveq #1,d0
        move.l d0,ATTACH(a5)
        moveq #19,d0
        move.l d0,STAGE(a5)
        bsr.w w64_rebuild
        tst.l d0
        beq.w w64_failed
        bsr.w w64_two_frames
        bsr.w w64_merged
        tst.l d0
        beq.w w64_failed
        moveq #20,d0
        move.l d0,STAGE(a5)
        moveq #40,d7
        bsr.w w64_show_frames           ; four complete attached sprites
        tst.l d0
        beq.w w64_failed
        moveq #21,d0
        move.l d0,STAGE(a5)
        bsr.w w64_detach
        tst.l d0
        beq.w w64_failed
        ; Retire odd 1 before making the OS cursor visible again.
        ; The other three pairs remain allocated and displayed.
        moveq #1,d7
        bsr.w w64_release_one
        tst.l d0
        beq.w w64_failed
        bsr.w w64_two_frames
        movea.l INTUI(a5),a6
        movea.l WINDOW(a5),a0
        jsr -60(a6)                 ; ClearPointer, normal cursor restored
        moveq #25,d7
        bsr.w w64_show_frames           ; three pairs + normal cursor
        tst.l d0
        beq.w w64_failed
        clr.l RESULT(a5)
        bra.w w64_cleanup

w64_early_close:
        move.l STAGE(a5),RESULT(a5)
        bra.w w64_close_libs
w64_failed:
        move.l STAGE(a5),RESULT(a5)
w64_cleanup:
        tst.l ATTACH(a5)
        beq.w w64_release_channels
        bsr.w w64_detach
        tst.l d0
        bne.w w64_release_channels
        move.l #90,RESULT(a5)
        ; Keep hard reservations until the screen is closed and fenced.
        ; Do not detach odd 1 or restore the visible pointer on a live overlay.
        bra.w w64_close_window
w64_release_channels:
        moveq #1,d7
w64_free_loop:
        bsr.w w64_release_one
        tst.l d0
        bne.s w64_free_next
        move.l #91,RESULT(a5)
        move.l #1,KEEP(a5)
w64_free_next:
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w w64_free_loop
        clr.l OWNED(a5)
        tst.l SCREEN(a5)
        beq.w w64_close_done
w64_close_window:
        tst.l WINDOW(a5)
        beq.w w64_close_screen
        movea.l INTUI(a5),a6
        tst.l ATTACH(a5)
        bne.s w64_close_hidden
        movea.l WINDOW(a5),a0
        jsr -60(a6)
w64_close_hidden:
        movea.l WINDOW(a5),a0
        jsr -72(a6)                 ; CloseWindow owns window pointer lifetime
        clr.l WINDOW(a5)
w64_close_screen:
        tst.l SCREEN(a5)
        beq.w w64_close_done
        movea.l INTUI(a5),a6
        movea.l SCREEN(a5),a0
        jsr -66(a6)                 ; CloseScreen frees attached UCopList
        tst.l d0
        beq.w w64_close_uncertain
        clr.l SCREEN(a5)
        tst.l ATTACH(a5)
        beq.w w64_close_done
        clr.l ATTACH(a5)
        clr.l UCL(a5)
w64_close_done:
        tst.l GFX(a5)
        beq.w w64_close_libs
        bsr.w w64_two_frames
        tst.l OWNED(a5)
        bne.w w64_release_channels     ; fallback CloseScreen succeeded and fenced
        tst.l KEEP(a5)
        bne.w w64_close_libs
        ; Only a nominal close may authorize the next cycle. On uncertain
        ; post-close context retain the data rather than recycle live DMA.
        tst.l RESULT(a5)
        bne.s w64_retire_verified
        moveq #1,d7
        bsr.w boundary
        tst.l d0
        bne.s w64_retire_verified
        move.l #31,RESULT(a5)
        move.l #1,KEEP(a5)
        bra.w w64_close_libs
w64_retire_verified:
        bsr.w w64_free_ucl
        moveq #0,d7
w64_free_data:
        move.l DESCS(a5,d7.l*4),d0
        beq.w w64_data_next
        movea.l d0,a2
        movea.l GFX(a5),a6
        jsr -1032(a6)               ; FreeSpriteData
w64_data_next:
        addq.l #1,d7
        cmpi.l #8,d7
        bcs.w w64_free_data
        ; Only after detach/CloseScreen and two TOF, never on uncertain close.
        move.l DATA0(a5),d0
        beq.w w64_free_blank
        movea.l d0,a1
        move.l #w64_STREAM_TOTAL,d0
        movea.l 4.w,a6
        jsr -210(a6)
        clr.l DATA0(a5)
        clr.l DATA1(a5)
w64_free_blank:
        move.l BLANK(a5),d0
        beq.w w64_close_libs
        movea.l d0,a1
        moveq #72,d0
        movea.l 4.w,a6
        jsr -210(a6)
        bra.w w64_close_libs
w64_close_uncertain:
        move.l #92,RESULT(a5)       ; preserve all potentially live allocations
w64_close_libs:
        movea.l 4.w,a6
        move.l INTUI(a5),d0
        beq.w w64_close_gfx
        movea.l d0,a1
        jsr -414(a6)                ; Exec CloseLibrary
w64_close_gfx:
        move.l GFX(a5),d0
        beq.w w64_done
        movea.l d0,a1
        jsr -414(a6)
w64_done:
        move.l RESULT(a5),d0
        movem.l (sp)+,d2-d7/a2-a6
        rts

; D7 channel 1..7; return 1 for already free or confirmed release.
; Never free the foreign sprite 0; refuse a conflicting OS table entry.
w64_release_one:
        move.l OWNED(a5),d0
        btst d7,d0
        beq.s w64_released
        movea.l GFX(a5),a6
        btst d7,166(a6)
        beq.s w64_release_no
        move.l 208(a6),d0
        beq.s w64_release_no
        movea.l d0,a0
        move.l (a0,d7.l*4),d0
        beq.s w64_release_owned
        cmp.l DESCS(a5,d7.l*4),d0
        bne.s w64_release_no
w64_release_owned:
        move.l d7,d0
        jsr -414(a6)
        move.l OWNED(a5),d0
        bclr d7,d0
        move.l d0,OWNED(a5)
w64_released:
        moveq #1,d0
        rts
w64_release_no:
        moveq #0,d0
        rts

; Read-only observation of OS-negotiated 64px global mode; FMODE $c.
w64_wide_mode:
        movea.l GFX(a5),a0
        cmpi.w #w64_SPRITE_WORDS,GB_WIDTH(a0)
        bne.s w64_wide_no
        move.w GB_FMODE(a0),d0
        andi.w #$c,d0
        cmpi.w #$c,d0
        bne.s w64_wide_no
w64_wide_yes:
        moveq #1,d0
        rts
w64_wide_no:
        moveq #0,d0
        rts

; Front test: private viewport is active head, progressive, not VP_HIDE.
w64_front:
        movea.l 4.w,a6
        jsr -132(a6)                ; Forbid only during the read-only witness
        bsr.w w64_front_locked
        move.l d0,-(sp)
        movea.l 4.w,a6
        jsr -138(a6)
        move.l (sp)+,d0
        rts
w64_front_locked:
        movea.l GFX(a5),a0
        move.l OWNED(a5),d0
        cmpi.l #$fe,d0
        beq.s w64_front_mask
        cmpi.l #$fc,d0
        bne.s w64_front_view
w64_front_mask:
        ori.b #1,d0
        cmp.b 166(a0),d0
        bne.w w64_not_front
        cmpi.b #1,448(a0)
        bne.w w64_not_front
        bsr.w w64_wide_mode
        tst.l d0
        beq.w w64_not_front
        ; During overlay the OS's registered channel 1 must be our neutral
        ; descriptor, never the private high-plane stream. Read-only check.
        tst.l ATTACH(a5)
        beq.s w64_front_view
        move.l 208(a0),d0
        beq.w w64_not_front
        movea.l d0,a1
        move.l 4(a1),d0
        cmp.l DESCS+4(a5),d0
        bne.w w64_not_front
        movea.l d0,a1
        movea.l (a1),a1
        btst #7,3(a1)
        bne.w w64_not_front
        btst #7,9(a1)
        bne.w w64_not_front
        move.w 2(a1),d0
        cmp.w 8(a1),d0
        bne.w w64_not_front
w64_front_view:
        move.l 34(a0),d0
        beq.w w64_not_front
        movea.l d0,a1
        move.l (a1),d0
        cmp.l VP(a5),d0
        bne.w w64_not_front
        tst.l 8(a1)
        bne.w w64_not_front
        btst #2,17(a1)
        bne.w w64_not_front
        btst #2,159(a0)
        bne.w w64_not_front
        movea.l d0,a1
        btst #5,32(a1)
        bne.w w64_not_front
        moveq #1,d0
        rts
w64_not_front:
        moveq #0,d0
        rts

w64_show_frames:
        movea.l GFX(a5),a6
        jsr -270(a6)
        bsr.w w64_front
        tst.l d0
        beq.w w64_frames_done
        subq.l #1,d7
        bne.w w64_show_frames
w64_frames_done:
        rts

w64_two_frames:
        movea.l GFX(a5),a6
        jsr -270(a6)
        jsr -270(a6)
        rts

w64_rebuild:
        movea.l INTUI(a5),a6
        movea.l SCREEN(a5),a0
        jsr -378(a6)
        tst.l d0
        bne.w w64_rebuild_no
        jsr -390(a6)
        tst.l d0
        bne.w w64_rebuild_no
        moveq #1,d0
        rts
w64_rebuild_no:
        moveq #0,d0
        rts

w64_detach:
        movea.l VP(a5),a0
        move.l UCL(a5),d0
        cmp.l 20(a0),d0
        bne.w w64_detach_no
        clr.l 20(a0)
        bsr.w w64_rebuild
        tst.l d0
        beq.w w64_reattach
        bsr.w w64_two_frames
        clr.l ATTACH(a5)
        bsr.w w64_free_ucl
        moveq #1,d0
        rts
w64_reattach:
        movea.l VP(a5),a0
        move.l UCL(a5),20(a0)
        bsr.w w64_rebuild
w64_detach_no:
        moveq #0,d0
        rts

w64_free_ucl:
        move.l UCL(a5),d0
        beq.w w64_ucl_done
        movea.l d0,a0
        move.l 4(a0),d0
        beq.w w64_ucl_header
        movea.l d0,a0
        movea.l GFX(a5),a6
        jsr -546(a6)                ; FreeCopList (only ours)
w64_ucl_header:
        movea.l UCL(a5),a1
        moveq #12,d0
        movea.l 4.w,a6
        jsr -210(a6)
        clr.l UCL(a5)
w64_ucl_done:
        rts

w64_cop_move:
        movea.l UCL(a5),a1
        movea.l GFX(a5),a6
        jsr -372(a6)
        bra.w w64_cop_bump
w64_cop_wait:
        movea.l UCL(a5),a1
        movea.l GFX(a5),a6
        jsr -378(a6)
w64_cop_bump:
        movea.l UCL(a5),a1
        jsr -366(a6)
        rts

; D0 address, D1 bytes; TypeOfMem endpoints must both be CHIP.
w64_chip_span:
        movem.l d2-d3/a6,-(sp)
        move.l d0,d2
        beq.w w64_chip_no
        btst #0,d2
        bne.w w64_chip_no
        tst.l d1
        beq.w w64_chip_no
        move.l d2,d3
        subq.l #1,d1
        add.l d1,d3
        bcs.w w64_chip_no
        movea.l 4.w,a6
        movea.l d2,a1
        jsr -534(a6)
        btst #1,d0
        beq.w w64_chip_no
        movea.l d3,a1
        jsr -534(a6)
        andi.l #2,d0
        bra.w w64_chip_out
w64_chip_no:
        moveq #0,d0
w64_chip_out:
        movem.l (sp)+,d2-d3/a6
        rts

; Check the ACTUAL merged LOF: same late WAIT, eight ordered SPR0/1 writes,
; no competing sprite-0/1 data writes. Not a bus-cycle timing proof.
; Copper list is read-only. Count/extent bounds are those of the probe.
; No claim that modeled CPU proves raster timing or image output.
w64_merged:
        movea.l 4.w,a6
        jsr -132(a6)
        bsr.w w64_merged_locked
        move.l d0,-(sp)
        movea.l 4.w,a6
        jsr -138(a6)
        move.l (sp)+,d0
        rts
w64_merged_locked:
        bsr.w w64_front_locked
        tst.l d0
        beq.w w64_merged_no
        movea.l GFX(a5),a0
        movea.l 34(a0),a1
        move.l 4(a1),d0
        beq.w w64_merged_no
        movea.l d0,a1
        movea.l 4(a1),a3
        cmpa.l 50(a0),a3
        bne.w w64_merged_no
        moveq #0,d5
        move.w 8(a1),d5
        beq.w w64_merged_no
        cmpi.l #8192,d5
        bhi.w w64_merged_no
        move.l a3,d0
        move.l d5,d1
        lsl.l #2,d1
        bsr.w w64_chip_span
        tst.l d0
        beq.w w64_merged_no
        lea w64_expected(pc),a2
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
w64_scan:
        move.l (a3)+,d0
        cmpi.l #$fffffffe,d0
        beq.w w64_end_scan
        swap d0
        btst #0,d0
        beq.w w64_scan_move
        swap d0
        move.l d0,d4
        bra.w w64_scan_next
w64_scan_move:
        andi.w #$01fe,d0
        cmpi.w #$120,d0
        beq.w w64_check_move
        cmpi.w #$122,d0
        beq.w w64_check_move
        cmpi.w #$124,d0
        beq.w w64_check_move
        cmpi.w #$126,d0
        beq.w w64_check_move
        cmpi.w #$140,d0
        beq.w w64_check_move
        cmpi.w #$142,d0
        beq.w w64_check_move
        cmpi.w #$144,d0
        beq.w w64_merged_no
        cmpi.w #$146,d0
        beq.w w64_merged_no
        cmpi.w #$148,d0
        beq.w w64_check_move
        cmpi.w #$14a,d0
        beq.w w64_check_move
        cmpi.w #$14c,d0
        beq.w w64_merged_no
        cmpi.w #$14e,d0
        beq.w w64_merged_no
        cmpi.w #$1fc,d0
        bne.w w64_scan_next
        ; If the selected LOF includes FMODE writes, their sprite field
        ; must agree with the OS state. Never write FMODE ourselves.
        swap d0
        andi.w #$c,d0
        movea.l GFX(a5),a0
        move.w GB_FMODE(a0),d1
        andi.w #$c,d1
        cmp.w d1,d0
        bne.w w64_merged_no
        bra.w w64_scan_next
w64_check_move:
        cmp.l WAIT0(a5),d4
        bne.w w64_merged_no
        cmpi.l #8,d6
        bcc.w w64_merged_no
        cmp.w (a2),d0
        bne.w w64_merged_no
        swap d0
        cmp.w 2(a2),d0
        bne.w w64_merged_no
        lea 4(a2),a2
        addq.l #1,d6
w64_scan_next:
        subq.l #1,d5
        bne.w w64_scan
        bra.w w64_merged_no
w64_end_scan:
        cmpi.l #8,d6
        bne.w w64_merged_no
        moveq #1,d0
        rts
w64_merged_no:
        moveq #0,d0
        rts

        even
w64_gfx_name: dc.b "graphics.library",0
w64_intui_name: dc.b "intuition.library",0
        even
w64_screen_tags:
        dc.l $80000023,320,$80000024,256,$80000025,8
        dc.l $8000002d,15,$80000032,$21000
        dc.l $80000036,0,$80000038,1,$80000039,0
        dc.l $8000003e,0,$8000003f,1,0,0
w64_window_tags:
        dc.l $80000064,0,$80000065,0,$80000066,320,$80000067,256
        dc.l $80000070
w64_window_screen: dc.l 0
        dc.l $80000085,1,$80000088,1,$80000089,1,$8000008a,1,0,0
w64_video_tags:
        dc.l $8000002c,16,$8000002d,16,$80000031,1
        dc.l $80000033,4,$80000024,0,0,0
w64_sprite_tags:
        dc.l $81000000,w64_SPRITE_WIDTH,0,0
w64_attached_tags:
        dc.l $81000000,w64_SPRITE_WIDTH,$81000008,1,0,0
w64_get_tags:
        dc.l $82000020
w64_get_num: dc.l 0
        dc.l 0,0
w64_colours:
        dc.w $012,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        dc.w 0,$f22,$2f2,$22f,$ff2,$f2f,$2ff,$fff
        dc.w $840,$408,$084,$f80,$8f0,$08f,$f08,$aaa
; Four distinct 16px quarters. Each contains the 16 indices in a 4x4 grid.
; Quarters use XOR masks 0,15,5,10, so swaps or truncation are visible.
w64_plane_a:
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
w64_plane_b:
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
w64_plane_c:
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
w64_plane_d:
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
w64_zero_plane:
        dcb.l 32,0
w64_expected:
        dc.w $120,0,$122,0,$124,0,$126,0
        dc.w $140,0,$142,0,$148,0,$14a,0
w64_bitmap: dcb.b 40,0
        even
w64_state: dcb.b STATE_BYTES,0

