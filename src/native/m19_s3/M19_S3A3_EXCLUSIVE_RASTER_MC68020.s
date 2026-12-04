; AGA_NATIVE_MIN_CPU: MC68020
; I2f private raster geometry and selected-list prefix verifier.
; I2F_NATURAL opt-in: P9d phase3, measured top44 / PAL, policy2,
; absolute WAIT14, no reset, exactly four pointer MOVEs at LOF start.
; Experimental eligibility only; not a new public geometry restriction.
; Sources: P3c 91e6f243f66244ce688748b81b6f1f5fe6ff41a2,
; P8 551317ce4b77485204f4dd2f3257ff3477a63320 (visual FAIL),
; I2e.3 stream 51b84e44c3be2381c15fa682b335b5216b12e442,
; WinUAE f46074378db53d3c1050627590428622e58367dc custom.cpp
; lines 9806-9833, 9934-9956, 10436-10445: fixed PAL VB ends at 25,
; sprite DMA control fetch forced on that line; NOT an OS ABI promise.
; AGA SPRxPOS/CTL: V8 bits 2/1, HSTART bit 0; POS bit7 is X
; when SSCAN2 is disabled. See iKod AGA registers SPRxPOS/CTL.
; Caller proof D0=1: standard PAL progressive, unprogrammed blanking,
; lowres sprite resolution, SSCAN2 off; owned pinned, disjoint spans,
; calibrated hardware top and raw X, caller serializes all access.
; Entry +0 plan, A0 request 44o: top,minY,maxYexclusive,policy,y,h,x
; as seven LONGs; outputs +28 relative WAIT (signed LONG),
; +32 actual WAIT instruction, +36 reset WORD zero-extended,
; +40 even raw POSCTL for the unchanged I2e.3 packer.
; minY/maxY are invariant envelope for entire overlay lifetime.
; policy0 historical +32; policy1 experimental early WAIT, no earlier
; than line26, reset next line and >=3 lines before earliest VSTART.
; VSTOP<=304 retained conservative P8 envelope, NOT public limitation.
; D0=1 plan, 0 refusal; no output written on refusal.
; Entry +4 selected-list scan, A0 request24: list,count,WAIT,ptr0,ptr1,
; reset WORD zero-extended. Count is bounded allocation extent in LONGs.
; Reject earlier WAIT beyond target, non-full/BFD WAIT before target,
; non-contiguous eight MOVEs, competing pair writes, SKIP, jump,
; and DMACON clears of master/Copper/sprite. Exact block only once.
; D0=1 structural witness, 0 argument, -1 WAIT/order, -2 block,
; -3 competing write/control flow, -4 missing block/terminator.
; This supplements the full context/FMODE/palette/ownership witness;
; does NOT establish Copper execution time, DMA/pixels or focus.
; No OS calls, allocation, live writes, IRQ, tokens or Lib activation.
; Preserve D1-D7/A0-A6/A7.

    bra.w i2f_plan
    bra.w i2f_scan

i2f_plan:
    movem.l d1-d7/a0-a6,-(sp)
    cmpi.l #1,d0
    bne.w i2f_plan_no
    move.l a0,d0
    beq.w i2f_plan_no
    btst #0,d0
    bne.w i2f_plan_no
    addi.l #44,d0
    bcs.w i2f_plan_no
    move.l (a0),d1
    cmpi.l #64,d1
    bhi.w i2f_plan_no
    move.l 4(a0),d2
    move.l 8(a0),d3
    cmpi.l #256,d3
    bhi.w i2f_plan_no
    cmp.l d3,d2
    bcc.w i2f_plan_no
    move.l 12(a0),d4
    ifd I2F_NATURAL
    cmpi.l #2,d4
    bne.w i2f_plan_no
    cmpi.l #44,d1
    bne.w i2f_plan_no
    else
    cmpi.l #1,d4
    bhi.w i2f_plan_no
    endc
    move.l 16(a0),d5
    cmp.l d2,d5
    bcs.w i2f_plan_no
    cmp.l d3,d5
    bcc.w i2f_plan_no
    move.l 20(a0),d6
    beq.w i2f_plan_no
    cmpi.l #256,d6
    bhi.w i2f_plan_no
    add.l d5,d6
    cmp.l d3,d6
    bhi.w i2f_plan_no
    move.l 24(a0),d7
    cmpi.l #511,d7
    bhi.w i2f_plan_no
    add.l d1,d3
    cmpi.l #304,d3
    bhi.w i2f_plan_no
    add.l d1,d2
    add.l d1,d5
    add.l d1,d6
    ifd I2F_NATURAL
    moveq #14,d0
    else
    move.l d1,d0
    tst.l d4
    bne.w i2f_plan_early
    addi.l #32,d0
    bra.w i2f_plan_margin
i2f_plan_early:
    subq.l #4,d0
    cmpi.l #26,d0
    bge.w i2f_plan_margin
    moveq #26,d0
    endc
i2f_plan_margin:
    move.l d0,d4
    addq.l #4,d4
    cmp.l d2,d4
    bhi.w i2f_plan_no
    ; All checks complete: output four LONGs.
    move.l d0,d4
    sub.l d1,d4
    move.l d4,28(a0)
    move.l d0,d4
    lsl.l #8,d4
    ori.w #$41,d4
    swap d4
    move.w #$fffe,d4
    move.l d4,32(a0)
    ifd I2F_NATURAL
    clr.l 36(a0)
    else
    addq.l #1,d0
    lsl.l #8,d0
    move.l d0,36(a0)
    endc
    ; Encode visible geometry independently of the 16/32/64 width.
    move.l d5,d2
    andi.l #$ff,d2
    lsl.l #8,d2
    move.l d7,d3
    lsr.l #1,d3
    or.l d2,d3
    swap d3
    move.l d6,d2
    andi.l #$ff,d2
    lsl.l #8,d2
    btst #8,d5
    beq.w i2f_plan_stop
    ori.l #4,d2
i2f_plan_stop:
    btst #8,d6
    beq.w i2f_plan_x
    ori.l #2,d2
i2f_plan_x:
    andi.l #1,d7
    or.l d7,d2
    or.l d2,d3
    move.l d3,40(a0)
    moveq #1,d0
    bra.w i2f_plan_out
i2f_plan_no:
    moveq #0,d0
i2f_plan_out:
    movem.l (sp)+,d1-d7/a0-a6
    rts

i2f_scan:
    movem.l d1-d7/a0-a6,-(sp)
    suba.w #32,sp
    cmpi.l #1,d0
    bne.w i2f_scan_arg
    move.l a0,d0
    beq.w i2f_scan_arg
    btst #0,d0
    bne.w i2f_scan_arg
    addi.l #24,d0
    bcs.w i2f_scan_arg
    move.l (a0),d0
    beq.w i2f_scan_arg
    btst #0,d0
    bne.w i2f_scan_arg
    movea.l d0,a1
    move.l 4(a0),d7
    beq.w i2f_scan_arg
    cmpi.l #8192,d7
    bhi.w i2f_scan_arg
    move.l d7,d1
    lsl.l #2,d1
    add.l d1,d0
    bcs.w i2f_scan_arg
    move.l 8(a0),d2
    move.l d2,d0
    andi.l #$00ffffff,d0
    cmpi.l #$0041fffe,d0
    bne.w i2f_scan_arg
    ifd I2F_NATURAL
    cmpi.l #$0e41fffe,d2
    bne.w i2f_scan_arg
    move.l 20(a0),d5
    bne.w i2f_scan_arg
    cmp.l (a1),d2
    bne.w i2f_scan_order
    else
    move.l d2,d0
    swap d0
    lsr.w #8,d0
    andi.l #$ff,d0
    cmpi.l #26,d0
    bcs.w i2f_scan_arg
    cmpi.l #96,d0
    bhi.w i2f_scan_arg
    addq.l #1,d0
    lsl.l #8,d0
    move.l 20(a0),d5
    cmp.l d5,d0
    bne.w i2f_scan_arg
    endc
    move.l 12(a0),d3
    beq.w i2f_scan_arg
    move.l 16(a0),d4
    beq.w i2f_scan_arg
    cmp.l d3,d4
    beq.w i2f_scan_arg
    move.l d3,d0
    or.l d4,d0
    btst #0,d0
    bne.w i2f_scan_arg
    movea.l sp,a2
    move.l d3,d0
    swap d0
    andi.l #$ffff,d0
    ori.l #$01200000,d0
    move.l d0,(a2)+
    andi.l #$ffff,d3
    ori.l #$01220000,d3
    move.l d3,(a2)+
    move.l d4,d0
    swap d0
    andi.l #$ffff,d0
    ori.l #$01240000,d0
    move.l d0,(a2)+
    andi.l #$ffff,d4
    ori.l #$01260000,d4
    move.l d4,(a2)+
    ifd I2F_NATURAL
    else
    move.l d5,d0
    ori.l #$01400000,d0
    move.l d0,(a2)+
    move.l d5,d0
    ori.l #$01420000,d0
    move.l d0,(a2)+
    move.l d5,d0
    ori.l #$01480000,d0
    move.l d0,(a2)+
    move.l d5,d0
    ori.l #$014a0000,d0
    move.l d0,(a2)
    endc
    moveq #0,d6
i2f_scan_loop:
    move.l (a1)+,d0
    cmpi.l #$fffffffe,d0
    beq.w i2f_scan_end
    move.l d0,d1
    swap d1
    btst #0,d1
    beq.w i2f_scan_move
    btst #0,d0
    bne.w i2f_scan_flow
    tst.l d6
    bne.w i2f_scan_next
    cmpi.w #$fffe,d0
    bne.w i2f_scan_order
    cmp.l d2,d0
    bhi.w i2f_scan_order
    bne.w i2f_scan_next
    ; No unrelated MOVEs or later WAIT interleaved into the handoff.
    ifd I2F_NATURAL
    cmpi.l #7,d7
    bcs.w i2f_scan_block
    movea.l sp,a2
    moveq #3,d1
    else
    cmpi.l #9,d7
    bcs.w i2f_scan_block
    movea.l sp,a2
    moveq #7,d1
    endc
i2f_scan_eight:
    move.l (a1)+,d0
    cmp.l (a2)+,d0
    bne.w i2f_scan_block
    dbra d1,i2f_scan_eight
    ifd I2F_NATURAL
    subq.l #4,d7
    cmpi.l #$2201fffe,(a1)
    bne.w i2f_scan_order
    moveq #1,d6
    else
    subq.l #8,d7
    moveq #1,d6
    endc
    bra.w i2f_scan_next
i2f_scan_move:
    andi.w #$01fe,d1
    cmpi.w #$0080,d1
    bcs.w i2f_scan_dma
    cmpi.w #$008a,d1
    bls.w i2f_scan_flow
i2f_scan_dma:
    cmpi.w #$0096,d1
    bne.w i2f_scan_pair
    btst #15,d0
    bne.w i2f_scan_next
    andi.w #$02a0,d0
    bne.w i2f_scan_flow
    bra.w i2f_scan_next
i2f_scan_pair:
    cmpi.w #$0120,d1
    bcs.w i2f_scan_next
    cmpi.w #$0126,d1
    bls.w i2f_scan_flow
    cmpi.w #$0140,d1
    bcs.w i2f_scan_next
    cmpi.w #$014e,d1
    bls.w i2f_scan_flow
i2f_scan_next:
    subq.l #1,d7
    bne.w i2f_scan_loop
    bra.w i2f_scan_missing
i2f_scan_end:
    tst.l d6
    beq.w i2f_scan_missing
    moveq #1,d0
    bra.w i2f_scan_out
i2f_scan_arg:
    moveq #0,d0
    bra.w i2f_scan_out
i2f_scan_order:
    moveq #-1,d0
    bra.w i2f_scan_out
i2f_scan_block:
    moveq #-2,d0
    bra.w i2f_scan_out
i2f_scan_flow:
    moveq #-3,d0
    bra.w i2f_scan_out
i2f_scan_missing:
    moveq #-4,d0
i2f_scan_out:
    adda.w #32,sp
    movem.l (sp)+,d1-d7/a0-a6
    rts
