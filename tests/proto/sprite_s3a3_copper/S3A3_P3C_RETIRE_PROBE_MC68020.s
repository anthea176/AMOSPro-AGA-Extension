; AGA_NATIVE_MIN_CPU: MC68020
; M19 S3a.3 P3c independent AmigaDOS/WinUAE 3-generation sprite1 probe.
; AGA_NATIVE_PURPOSE: TEST_ONLY
; Parent P3b source Git blob b384d60ecd9f2daf6a2830d35bb3878280578dd2.
; P2_OS helper Git blob 9f832fdec3d25b79dd1e5baf8c0f9981cdd88ed6.
; Own screen, window and channel1 only. NEVER acquire/FreeSprite(0).
; Three PRE-BUILT UCLs: A red, B yellow, C neutral/blank sprite1.
; All transitions via Intuition MakeScreen/RethinkDisplay/P2_OS.
; Do not patch live Copper. Do not write to custom registers directly.
; Reuse two separate 60B P2 contexts; both keep old streams HELD.
; No actual DMA fence, no automatic FreeMem/FreeSprite/FreeCopList.
; One-shot only, reset emulator after saving RAM:M19_P3C_RETIRE.BIN.
; RC64 = two OS handoff requests accepted, NOT safe-to-free proof.
        section probe,code

GFX             equ 0
INTUI           equ 4
SCREEN          equ 8
VP              equ 12
UCLA            equ 16
UCLB            equ 20
CHIP            equ 24
DOS             equ 28
FILEH           equ 32
STAGE           equ 36
RESULT          equ 40
ATTACH          equ 44
OLD_LOF         equ 48
NEW_LOF         equ 52
VIEW            equ 56
P2CTX           equ 60
TRACE_MAGIC     equ 120
TRACE_SIZE      equ 124
WINDOW          equ 128
BLANK           equ 132
DESC            equ 136
OWN1            equ 140
OSDATA          equ 144
POSCTL          equ 148
RESET1          equ 152
WAIT1           equ 156
SPR_A           equ 160
SPR_B           equ 164
SPR_WIDTH       equ 168
SPR_HW_PROOF    equ 172
P2CTX2          equ 192
UCLC            equ 252
SPR_C           equ 256
LOF_C           equ 260
PHASE           equ 264
DMA_RELEASE     equ 268
DMA_FETCH       equ 272
STATE_BYTES     equ 320
CHIP_BYTES      equ 24576
STREAM_BYTES    equ 4096
P3_MAGIC        equ $50334331
HANDOFF_Y       equ 32
SPRITE_Y        equ 96

        movem.l d2-d7/a2-a6,-(sp)
        lea p3_state(pc),a5
        moveq #10,d0
        move.l d0,STAGE(a5)
        movea.l 4.w,a6
        lea gfx_name(pc),a1
        moveq #39,d0
        jsr -552(a6)                 ; Exec OpenLibrary
        move.l d0,GFX(a5)
        beq.w p3_failed
        moveq #11,d0
        move.l d0,STAGE(a5)
        movea.l 4.w,a6
        lea intui_name(pc),a1
        moveq #39,d0
        jsr -552(a6)
        move.l d0,INTUI(a5)
        beq.w p3_failed
        ; Private progressive PAL screen, no external ViewPort touched.
        moveq #12,d0
        move.l d0,STAGE(a5)
        movea.l INTUI(a5),a6
        suba.l a0,a0
        lea screen_tags(pc),a1
        jsr -612(a6)                 ; OpenScreenTagList
        move.l d0,SCREEN(a5)
        beq.w p3_failed
        movea.l d0,a0
        lea 44(a0),a4                ; public Screen.ViewPort
        move.l a4,VP(a5)
        tst.l 20(a4)                 ; UCopIns must be empty
        bne.w p3_failed
        cmpi.w #320,24(a4)
        bne.w p3_failed
        cmpi.w #256,26(a4)
        bne.w p3_failed
        movea.l GFX(a5),a6
        movea.l a4,a0
        jsr -792(a6)                 ; GetVPModeID
        cmpi.l #$21000,d0
        bne.w p3_failed
        ; V40 private width/ownership witnesses are read-only and
        ; must never be assumed valid on an unknown graphics library.
        movea.l GFX(a5),a6
        cmpi.w #40,20(a6)
        bcs.w p3_failed
        cmpi.w #1032,16(a6)
        bcs.w p3_failed
        ; Own window plus transparent pointer; never seize channel0.
        movea.l INTUI(a5),a6
        lea window_screen(pc),a0
        move.l SCREEN(a5),(a0)
        suba.l a0,a0
        lea window_tags(pc),a1
        jsr -606(a6)
        move.l d0,WINDOW(a5)
        beq.w p3_failed
        movea.l 4.w,a6
        moveq #72,d0
        move.l #$10002,d1
        jsr -198(a6)
        move.l d0,BLANK(a5)
        beq.w p3_failed
        move.l #72,d1
        bsr.w p3_chip_span
        tst.l d0
        beq.w p3_failed
        movea.l INTUI(a5),a6
        movea.l WINDOW(a5),a0
        movea.l BLANK(a5),a1
        moveq #16,d0
        moveq #16,d1
        moveq #0,d2
        moveq #0,d3
        jsr -270(a6)                ; SetPointer, own window only
        movea.l GFX(a5),a6
        movea.l VP(a5),a4
        movea.l 4(a4),a0
        lea video_tags(pc),a1
        jsr -708(a6)                ; VideoControl owner ColorMap
        tst.l d0
        bne.w p3_failed
        movea.l VP(a5),a0
        lea colours(pc),a1
        moveq #32,d0
        jsr -192(a6)                ; LoadRGB4: sprite1 pens17/18

        ; Six guarded 4096-byte DMA-accessible CHIP blocks.
        ; A is block1, B block3, neutral C block5. Blocks0/2/4
        ; remain unreferenced guards. No block is freed here.
        moveq #13,d0
        move.l d0,STAGE(a5)
        movea.l 4.w,a6
        move.l #CHIP_BYTES,d0
        move.l #$10002,d1            ; MEMF_CHIP | MEMF_CLEAR
        jsr -198(a6)
        move.l d0,CHIP(a5)
        beq.w p3_failed
        move.l #CHIP_BYTES,d1
        bsr.w p3_chip_span
        tst.l d0
        beq.w p3_failed
        bsr.w p3_prepare_sprite
        tst.l d0
        beq.w p3_failed
        ; Prepare THREE detached, complete immutable UCLs before A starts.
        moveq #14,d0
        move.l d0,STAGE(a5)
        movea.l 4.w,a6
        moveq #12,d0
        move.l #$10001,d1            ; MEMF_PUBLIC | MEMF_CLEAR
        jsr -198(a6)
        move.l d0,UCLA(a5)
        beq.w p3_failed
        movea.l d0,a0
        moveq #12,d0
        movea.l GFX(a5),a6
        jsr -594(a6)                 ; UCopperListInit
        tst.l d0
        beq.w p3_failed
        movea.l UCLA(a5),a2
        movea.l SPR_A(a5),a3
        move.l #$00f,d2              ; blue lower part, red sprite1
        bsr.w p3_build_ucl
        tst.l d0
        beq.w p3_failed
        movea.l 4.w,a6
        moveq #12,d0
        move.l #$10001,d1
        jsr -198(a6)
        move.l d0,UCLB(a5)
        beq.w p3_failed
        movea.l d0,a0
        moveq #12,d0
        movea.l GFX(a5),a6
        jsr -594(a6)
        tst.l d0
        beq.w p3_failed
        movea.l UCLB(a5),a2
        movea.l SPR_B(a5),a3
        move.l #$f0f,d2              ; magenta lower part, yellow sprite1
        bsr.w p3_build_ucl
        tst.l d0
        beq.w p3_failed
        ; UCL C uses block5 (entirely zeroed Chip stream).
        ; Do NOT write a sprite header or any pixels there.
        movea.l 4.w,a6
        moveq #12,d0
        move.l #$10001,d1
        jsr -198(a6)
        move.l d0,UCLC(a5)
        beq.w p3_failed
        movea.l d0,a0
        moveq #12,d0
        movea.l GFX(a5),a6
        jsr -594(a6)
        tst.l d0
        beq.w p3_failed
        movea.l UCLC(a5),a2
        movea.l SPR_C(a5),a3
        move.l #$0f0,d2              ; green lower part, blank sprite1
        bsr.w p3_build_ucl
        tst.l d0
        beq.w p3_failed
        ; Initial attachment only to our screen, before OS reconstruction.
        moveq #15,d0
        move.l d0,STAGE(a5)
        movea.l VP(a5),a0
        tst.l 20(a0)
        bne.w p3_failed
        move.l UCLA(a5),20(a0)
        move.l #1,ATTACH(a5)
        bsr.w p3_rebuild
        tst.l d0
        beq.w p3_failed
        movea.l GFX(a5),a6
        move.l 50(a6),OLD_LOF(a5)    ; CPU-side LOF pointer, not Copper PC
        move.l 34(a6),VIEW(a5)
        move.l #1,PHASE(a5)
        move.l #500,d7              ; ~10 seconds PAL to inspect A
        bsr.w p3_frames
        tst.l d0
        beq.w p3_failed
        ; Four 4096B regions disjoint; only old1/new1 are actually
        ; referenced by UCLs; retention covers all four.
        moveq #16,d0
        move.l d0,STAGE(a5)
        lea P2CTX(a5),a2
        move.l #$50324832,(a2)      ; P2_MAGIC
        move.l #1,4(a2)             ; STAGED
        move.l SCREEN(a5),8(a2)
        move.l VP(a5),12(a2)
        move.l UCLA(a5),16(a2)
        move.l UCLB(a5),20(a2)
        move.l CHIP(a5),d0
        move.l d0,24(a2)
        addi.l #STREAM_BYTES,d0
        move.l d0,28(a2)
        addi.l #STREAM_BYTES,d0
        move.l d0,32(a2)
        addi.l #STREAM_BYTES,d0
        move.l d0,36(a2)
        move.l #1,40(a2)            ; pinned
        move.l VIEW(a5),44(a2)
        move.l OLD_LOF(a5),48(a2)
        clr.l 52(a2)                ; progressive SHF absent
        move.l #1,56(a2)            ; epoch
        movea.l a2,a0
        movea.l INTUI(a5),a6
        bsr.w P2_OS                 ; actual Intuition -378 / -390
        cmpi.l #1,d0
        bne.w p3_handoff_failed
        move.l #2,ATTACH(a5)
        move.l #2,PHASE(a5)
        movea.l GFX(a5),a6
        move.l 50(a6),NEW_LOF(a5)
        move.l #1000,d7             ; ~20 seconds PAL to inspect B
        bsr.w p3_frames
        tst.l d0
        beq.w p3_failed
        movea.l VP(a5),a0
        move.l UCLB(a5),d1
        cmp.l 20(a0),d1
        bne.w p3_failed
        ; Second independent P2 context: B -> neutral C. Keep *both*
        ; previous generations pinned; no attempt to reclaim A or B.
        moveq #18,d0
        move.l d0,STAGE(a5)
        lea P2CTX2(a5),a2
        move.l #$50324832,(a2)
        move.l #1,4(a2)              ; STAGED
        move.l SCREEN(a5),8(a2)
        move.l VP(a5),12(a2)
        move.l UCLB(a5),16(a2)
        move.l UCLC(a5),20(a2)
        move.l CHIP(a5),d0
        addi.l #STREAM_BYTES*2,d0
        move.l d0,24(a2)             ; old guard block2
        addi.l #STREAM_BYTES,d0
        move.l d0,28(a2)             ; old sprite B, block3
        addi.l #STREAM_BYTES,d0
        move.l d0,32(a2)             ; new guard block4
        addi.l #STREAM_BYTES,d0
        move.l d0,36(a2)             ; new neutral C, block5
        move.l #1,40(a2)             ; pinned (no DMA fence)
        move.l VIEW(a5),44(a2)
        move.l NEW_LOF(a5),48(a2)
        clr.l 52(a2)
        move.l #2,56(a2)
        movea.l a2,a0
        movea.l INTUI(a5),a6
        bsr.w P2_OS
        cmpi.l #1,d0
        bne.w p3c_handoff_failed
        move.l #3,ATTACH(a5)
        move.l #3,PHASE(a5)
        movea.l GFX(a5),a6
        move.l 50(a6),LOF_C(a5)
        move.l #1000,d7             ; ~20 seconds PAL neutral green C
        bsr.w p3_frames
        tst.l d0
        beq.w p3_failed
        movea.l VP(a5),a0
        move.l UCLC(a5),d1
        cmp.l 20(a0),d1
        bne.w p3_failed
        ; Both P2_RETIRE calls ALWAYS refuse. No DMA retirement.
        lea P2CTX(a5),a0
        bsr.w P2_RETIRE
        tst.l d0
        bne.w p3_failed
        lea P2CTX2(a5),a0
        bsr.w P2_RETIRE
        tst.l d0
        bne.w p3_failed
        moveq #19,d0
        move.l d0,STAGE(a5)
        move.l #64,RESULT(a5)       ; 2 OS requests only, DMA not proven
        bsr.w p3_trace
        tst.l d0
        bne.w p3_cleanup
        move.l #65,RESULT(a5)
        bra.w p3_cleanup
p3c_handoff_failed:
        move.l #215,RESULT(a5)      ; possible effects; all streams pinned
        bra.w p3_cleanup
p3_handoff_failed:
        move.l #213,RESULT(a5)
        bra.w p3_cleanup
p3_failed:
        move.l STAGE(a5),RESULT(a5)
p3_cleanup:
        tst.l WINDOW(a5)
        beq.s p3_no_window
        movea.l INTUI(a5),a6
        movea.l WINDOW(a5),a0
        jsr -60(a6)                 ; ClearPointer
        movea.l WINDOW(a5),a0
        jsr -72(a6)                 ; CloseWindow, before CloseScreen
        clr.l WINDOW(a5)
p3_no_window:
        ; Always ask Intuition to close the owned screen. Never change
        ; the current UCopIns after an ambiguous handoff; do not free
        ; any UCL or CHIP memory post-effect without an actual DMA fence.
        tst.l SCREEN(a5)
        beq.s p3_close_libraries
        movea.l INTUI(a5),a6
        movea.l SCREEN(a5),a0
        jsr -66(a6)                 ; CloseScreen
        tst.l d0
        bne.s p3_close_libraries
        move.l #214,RESULT(a5)      ; failed CloseScreen: memory stays pinned
p3_close_libraries:
        movea.l 4.w,a6
        move.l INTUI(a5),d0
        beq.s p3_close_gfx
        movea.l d0,a1
        jsr -414(a6)                ; CloseLibrary
p3_close_gfx:
        move.l GFX(a5),d0
        beq.s p3_done
        movea.l d0,a1
        jsr -414(a6)
p3_done:
        move.l RESULT(a5),d0
        movem.l (sp)+,d2-d7/a2-a6
        rts


; Own channel1, keep its OS-visible descriptor completely blank.
; After MoveSprite, borrow only its validated 16px POS/CTL header;
; private streams retain original shape/16 rows/zero terminator.
p3_prepare_sprite:
        movem.l d2-d7/a2-a4/a6,-(sp)
        movea.l GFX(a5),a6
        lea bitmap(pc),a0
        moveq #2,d0
        moveq #16,d1
        moveq #16,d2
        jsr -390(a6)                 ; InitBitMap
        lea bitmap(pc),a0
        cmpi.w #2,(a0)
        bne.w p3_sprite_no
        cmpi.w #16,2(a0)
        bne.w p3_sprite_no
        cmpi.b #2,5(a0)             ; two bitplanes, not four
        bne.w p3_sprite_no
        lea zero_plane(pc),a1
        move.l a1,8(a0)
        move.l a1,12(a0)
        lea bitmap(pc),a2
        lea sprite_tags(pc),a1
        jsr -1020(a6)                ; AllocSpriteDataA
        move.l d0,DESC(a5)
        beq.w p3_sprite_no
        movea.l d0,a2
        cmpi.w #16,4(a2)
        bne.w p3_sprite_no
        cmpi.w #1,12(a2)
        bne.w p3_sprite_no
        move.l (a2),d0
        move.l d0,OSDATA(a5)
        moveq #72,d1
        bsr.w p3_chip_span
        tst.l d0
        beq.w p3_sprite_no
        movea.l OSDATA(a5),a0
        tst.l 68(a0)
        bne.w p3_sprite_no
        lea 4(a0),a1
        moveq #15,d6
p3_sprite_neutral:
        tst.l (a1)+                  ; 16 rows of zero data
        bne.w p3_sprite_no
        dbra d6,p3_sprite_neutral
        lea get_tags(pc),a1          ; SPRITEA_Num = 1 (not 0)
        movea.l GFX(a5),a6
        jsr -930(a6)                 ; GetExtSpriteA
        cmpi.l #1,d0
        bne.w p3_sprite_no
        move.l #1,OWN1(a5)          ; never FreeSprite until DMA retired
        cmpi.w #1,10(a2)
        bne.w p3_sprite_no
        btst #1,166(a6)             ; V40 read-only allocation witness
        beq.w p3_sprite_no
        cmpi.w #1,444(a6)           ; 16px width
        bne.w p3_sprite_no
        movea.l VP(a5),a0
        movea.l DESC(a5),a1
        moveq #48,d0
        moveq #SPRITE_Y,d1
        jsr -426(a6)                 ; MoveSprite on owned 1
        movea.l OSDATA(a5),a0
        move.l (a0),POSCTL(a5)
        move.w 2(a0),d0
        andi.w #$e6,d0               ; non-attached, no high Y flags
        bne.w p3_sprite_no
        btst #7,1(a0)
        bne.w p3_sprite_no
        moveq #0,d0
        move.w POSCTL(a5),d0
        lsr.w #8,d0
        cmpi.w #SPRITE_Y,d0
        bcs.w p3_sprite_no
        cmpi.w #239,d0
        bhi.w p3_sprite_no
        moveq #0,d1
        move.w POSCTL+2(a5),d1
        lsr.w #8,d1
        move.w d0,d2
        addi.w #16,d2
        cmp.w d2,d1
        bne.w p3_sprite_no
        subi.w #SPRITE_Y-HANDOFF_Y-1,d0
        lsl.w #8,d0
        move.w d0,RESET1(a5)
        move.l CHIP(a5),d0
        addi.l #STREAM_BYTES,d0
        move.l d0,SPR_A(a5)
        addi.l #STREAM_BYTES*2,d0
        move.l d0,SPR_B(a5)
        addi.l #STREAM_BYTES*2,d0
        move.l d0,SPR_C(a5)          ; blank generation: block5
        movea.l SPR_A(a5),a0
        movea.l SPR_B(a5),a1
        move.l POSCTL(a5),(a0)+
        move.l POSCTL(a5),(a1)+
        moveq #15,d6
p3_sprite_pixels:
        move.w #$ffff,(a0)+         ; old sprite1 = pen1 (red)
        clr.w (a0)+
        clr.w (a1)+
        move.w #$ffff,(a1)+         ; new sprite1 = pen2 (yellow)
        dbra d6,p3_sprite_pixels
        tst.l (a0)                  ; terminators remain zero
        bne.w p3_sprite_no
        tst.l (a1)
        bne.w p3_sprite_no
        move.l #16,SPR_WIDTH(a5)
        move.l #$2041fffe,WAIT1(a5)
        moveq #1,d0
        bra.s p3_sprite_out
p3_sprite_no:
        moveq #0,d0
p3_sprite_out:
        movem.l (sp)+,d2-d7/a2-a4/a6
        rts

p3_build_ucl:
        ; A2 private UCL, A3 pinned stream, D2 COLOR00.
        ; All instructions built while detached; never patch merged LOF.
        movem.l d2-d3/a2-a3/a6,-(sp)
        moveq #HANDOFF_Y,d0
        moveq #$40,d1
        bsr.w p3_wait
        move.l #$dff124,d0         ; SPR1PTH, channel1 acquired by OS
        move.l a3,d1
        swap d1
        andi.l #$ffff,d1
        bsr.w p3_move
        move.l #$dff126,d0         ; SPR1PTL
        move.l a3,d1
        andi.l #$ffff,d1
        bsr.w p3_move
        move.l #$dff148,d0         ; SPR1POS, force header refetch
        moveq #0,d1
        move.w RESET1(a5),d1
        bsr.w p3_move
        move.l #$dff14a,d0         ; SPR1CTL
        moveq #0,d1
        move.w RESET1(a5),d1
        bsr.w p3_move
        moveq #100,d0
        moveq #$40,d1
        bsr.w p3_wait
        move.l #$dff180,d0         ; background COLOR00
        move.l d2,d1
        bsr.w p3_move
        move.l #10000,d0
        move.l #255,d1
        bsr.w p3_wait
        movea.l 4(a2),a0
        tst.l a0
        beq.s p3_build_no
        cmpa.l 8(a2),a0
        bne.s p3_build_no
        cmpi.w #8,28(a0)
        bne.s p3_build_no
        moveq #1,d0
        bra.s p3_build_out
p3_build_no:
        moveq #0,d0
p3_build_out:
        movem.l (sp)+,d2-d3/a2-a3/a6
        rts
p3_move:
        movea.l a2,a1
        movea.l GFX(a5),a6
        jsr -372(a6)                ; CMove
        bra.s p3_bump
p3_wait:
        movea.l a2,a1
        movea.l GFX(a5),a6
        jsr -378(a6)                ; CWait
p3_bump:
        movea.l a2,a1
        jsr -366(a6)                ; CBump
        rts
p3_rebuild:
        movea.l INTUI(a5),a6
        movea.l SCREEN(a5),a0
        jsr -378(a6)                ; MakeScreen, D0=0 means success >=V39
        tst.l d0
        bne.s p3_rebuild_no
        jsr -390(a6)                ; RethinkDisplay
        tst.l d0
        bne.s p3_rebuild_no
        moveq #1,d0
        rts
p3_rebuild_no:
        moveq #0,d0
        rts
p3_frames:
        movea.l GFX(a5),a6
        jsr -270(a6)                ; WaitTOF: observation, not DMA fence
        subq.l #1,d7
        bne.s p3_frames
        moveq #1,d0
        rts
p3_chip_span:
        ; D0 start, D1 size. Check both endpoints Chip; not ownership.
        movem.l d2-d3/a6,-(sp)
        move.l d0,d2
        beq.s p3_chip_no
        btst #0,d2
        bne.s p3_chip_no
        tst.l d1
        beq.s p3_chip_no
        move.l d2,d3
        subq.l #1,d1
        add.l d1,d3
        bcs.s p3_chip_no
        movea.l 4.w,a6
        movea.l d2,a1
        jsr -534(a6)
        btst #1,d0
        beq.s p3_chip_no
        movea.l d3,a1
        jsr -534(a6)
        andi.l #2,d0
        bra.s p3_chip_out
p3_chip_no:
        moveq #0,d0
p3_chip_out:
        movem.l (sp)+,d2-d3/a6
        rts

; Binary trace in RAM: CPU observation only. No privilege, no IRQ hack.
p3_trace:
        movem.l d1-d7/a0-a4/a6,-(sp)
        moveq #0,d7                    ; fail closed even if Open fails
        move.l #P3_MAGIC,TRACE_MAGIC(a5)
        move.l #STATE_BYTES,TRACE_SIZE(a5)
        movea.l 4.w,a6
        lea dos_name(pc),a1
        moveq #36,d0
        jsr -552(a6)
        move.l d0,DOS(a5)
        beq.s p3_trace_no
        movea.l d0,a6
        lea trace_name(pc),a0
        move.l a0,d1
        move.l #1006,d2             ; MODE_NEWFILE
        jsr -30(a6)
        move.l d0,FILEH(a5)
        beq.s p3_trace_close_dos
        move.l d0,d1
        lea p3_state(pc),a0
        move.l a0,d2
        move.l #STATE_BYTES,d3
        jsr -48(a6)                 ; Write(D1,D2,D3)
        moveq #0,d7
        cmpi.l #STATE_BYTES,d0
        bne.s p3_trace_close_file
        moveq #1,d7
p3_trace_close_file:
        movea.l DOS(a5),a6
        move.l FILEH(a5),d1
        jsr -36(a6)                 ; Close
        tst.l d0
        bne.s p3_trace_close_dos
        moveq #0,d7
p3_trace_close_dos:
        movea.l 4.w,a6
        movea.l DOS(a5),a1
        jsr -414(a6)
        move.l d7,d0
        bra.s p3_trace_out
p3_trace_no:
        moveq #0,d0
p3_trace_out:
        movem.l (sp)+,d1-d7/a0-a4/a6
        rts

        even
gfx_name:    dc.b "graphics.library",0
intui_name:  dc.b "intuition.library",0
dos_name:    dc.b "dos.library",0
trace_name:  dc.b "RAM:M19_P3C_RETIRE.BIN",0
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
        dc.l $81000000,16,0,0
get_tags:
        dc.l $82000020,1,0,0
colours:
        dc.w $012,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        dc.w 0,$f44,$ff0,$fff,0,$0f4,$4ff,$fff
        dc.w 0,$48f,$f4f,$fff,0,$fa0,$0ff,$fff
zero_plane: dcb.b 32,0
bitmap:     dcb.b 40,0
        even
p3_state:    dcb.b STATE_BYTES,0
        include "M19_S3A3_HANDOFF_P2_MC68020.s"
