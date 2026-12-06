; AGA_NATIVE_MIN_CPU: MC68020
; M19 S3a.3 P3a - standalone AmigaDOS/WinUAE Intuition handoff probe.
; No AMOS extension, AP20, sprite acquisition or sprite DMA writes.
; Real path: owned Custom Screen / UCL A / MakeScreen / RethinkDisplay,
;            detached UCL B / exact P2_OS / RethinkDisplay.
; Deliberate RC=60: OS request and CPU observations, NOT DMA qualification.
; Trace: RAM:M19_P3A_HANDOFF.BIN (128 bytes; state fields below).
; After an OS handoff, resources remain PINNED until emulator restart.
; One-shot only. Never FreeSprite(0), direct custom write, Disable or JIT hack.
; Base screen/tag patterns from verified S3A3_COPPER_PROBE.s
; Git blob aa85257e4cc2c7f4a68c1e57b86eebb7e33ea302.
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
STATE_BYTES     equ 128
CHIP_BYTES      equ 288
P3_MAGIC        equ $50334131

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
        ; Four 72-byte CHIP-only witness regions, never referenced by UCL.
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
        ; Prepare two separate, immutable CPU-owned intermediate UCLs.
        moveq #14,d0
        move.l d0,STAGE(a5)
        movea.l 4.w,a6
        moveq #12,d0
        move.l #$10001,d1            ; MEMF_PUBLIC | MEMF_CLEAR
        jsr -198(a6)
        move.l d0,UCLA(a5)
        beq.w p3_failed
        movea.l d0,a0
        moveq #6,d0
        movea.l GFX(a5),a6
        jsr -594(a6)                 ; UCopperListInit
        tst.l d0
        beq.w p3_failed
        movea.l UCLA(a5),a2
        move.l #$00f,d2              ; blue lower part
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
        moveq #6,d0
        movea.l GFX(a5),a6
        jsr -594(a6)
        tst.l d0
        beq.w p3_failed
        movea.l UCLB(a5),a2
        move.l #$f0f,d2              ; magenta lower part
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
        move.l #150,d7              ; 3 seconds PAL for phase A
        bsr.w p3_frames
        tst.l d0
        beq.w p3_failed
        ; Build exact P2 private context; all dummy regions are disjoint.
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
        addi.l #72,d0
        move.l d0,28(a2)
        addi.l #72,d0
        move.l d0,32(a2)
        addi.l #72,d0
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
        movea.l GFX(a5),a6
        move.l 50(a6),NEW_LOF(a5)
        move.l #600,d7              ; 12 seconds PAL for phase B/debugger
        bsr.w p3_frames
        tst.l d0
        beq.w p3_failed
        movea.l VP(a5),a0
        move.l UCLB(a5),d1
        cmp.l 20(a0),d1
        bne.w p3_failed
        ; P2_RETIRE is an unconditional refusal: do not make a DMA claim.
        lea P2CTX(a5),a0
        bsr.w P2_RETIRE
        tst.l d0
        bne.w p3_failed
        moveq #17,d0
        move.l d0,STAGE(a5)
        move.l #60,RESULT(a5)       ; expected, NOT PASS of sprite DMA
        bsr.w p3_trace
        tst.l d0
        bne.w p3_cleanup
        move.l #61,RESULT(a5)
        bra.w p3_cleanup
p3_handoff_failed:
        ; A new pointer may already have reached Intuition: sticky.
        move.l #211,RESULT(a5)
        bra.w p3_cleanup
p3_failed:
        move.l STAGE(a5),RESULT(a5)
p3_cleanup:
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
        move.l #212,RESULT(a5)      ; failed CloseScreen: memory stays pinned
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

p3_build_ucl:
        ; A2=our UCL; D2=COLOR00 data, unchanged input across helpers.
        movem.l d2-d3/a2/a6,-(sp)
        moveq #100,d0
        moveq #$40,d1
        bsr.w p3_wait
        move.l #$dff180,d0          ; COLOR00 only, no sprite pointer
        move.l d2,d1
        bsr.w p3_move
        move.l #10000,d0
        move.l #255,d1               ; CEND; positive LONG (no sign extension)
        bsr.w p3_wait
        movea.l 4(a2),a0
        tst.l a0
        beq.s p3_build_no
        cmpa.l 8(a2),a0
        bne.s p3_build_no
        cmpi.w #3,28(a0)
        bne.s p3_build_no
        moveq #1,d0
        bra.s p3_build_out
p3_build_no:
        moveq #0,d0
p3_build_out:
        movem.l (sp)+,d2-d3/a2/a6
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
trace_name:  dc.b "RAM:M19_P3A_HANDOFF.BIN",0
        even
screen_tags:
        dc.l $80000023,320,$80000024,256,$80000025,8
        dc.l $8000002d,15,$80000032,$21000
        dc.l $80000036,0,$80000038,1,$80000039,0
        dc.l $8000003e,0,$8000003f,1,0,0
        even
p3_state:    dcb.b STATE_BYTES,0
        include "M19_S3A3_HANDOFF_P2_MC68020.s"
