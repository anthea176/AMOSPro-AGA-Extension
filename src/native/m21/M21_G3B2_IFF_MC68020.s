; AGA_NATIVE_MIN_CPU: MC68020
; G3B2: transactional local ILBM. Parser and ByteRun1 rules from
; tools/build_m5_generic.py (Generic R2), not a binary disassembly.
; Use the G3B1 authority before DOS and again before commit.
I_AMOS   equ 0
I_OWNER  equ 4
I_DESC   equ 8
I_GEN    equ 12
I_BITMAP equ 16
I_W      equ 20
I_H      equ 24
I_DEPTH  equ 28
I_BASE   equ 32
I_VP     equ 36
I_MODE   equ 40
I_STR    equ 44
I_NAME   equ 48
I_DOS    equ 52
I_FH     equ 56
I_FORM   equ 60
I_SIZE   equ 64
I_BMHD   equ 68
I_CMAP   equ 72
I_NC     equ 76
I_BODY   equ 80
I_BS     equ 84
I_CAMG   equ 88
I_SEEN   equ 92
I_MASK   equ 96
I_COMP   equ 100
I_RB     equ 104
I_STAGE  equ 108
I_TABLE  equ 112
I_HEADER equ 116
I_FRAME  equ 128

m21_g3b_iff:
    movem.l d0-d2/d4-d7/a0-a6,-(sp)
    lea -I_FRAME(sp),sp
    movea.l sp,a0
    moveq #I_FRAME/4-1,d0
g3i_zero:
    clr.l (a0)+
    dbf d0,g3i_zero
    move.l a5,I_AMOS(sp)
    move.l d3,I_STR(sp)
    bsr.l g3b_resolve
    tst.l d0
    beq.w g3i_early_bad
    movea.l sp,a5
    move.l a4,I_OWNER(a5)
    move.l a2,I_DESC(a5)
    move.l 100(a4),I_GEN(a5)
    move.l (a2),I_BITMAP(a5)
    move.l 4(a2),I_W(a5)
    move.l 8(a2),I_H(a5)
    move.l d5,I_DEPTH(a5)
    move.l d2,I_BASE(a5)
    move.l a1,I_VP(a5)
    ; owner mode32 is the verified standard-mode partner of mode60.
    ; $0440 = V_DUALPF | V_PFBA (DPF-only priority).
    move.l 32(a4),d0
    move.l d0,I_MODE(a5)
    ori.l #$0440,d0
    cmp.l 60(a4),d0
    bne.w g3i_bad
    bsr.w g3i_read
    tst.l d0
    beq.w g3i_bad
    bsr.w g3i_inspect
    tst.l d0
    beq.w g3i_bad
    ; Stage: row bytes * H * D, checked exact logical depth 1..4,
    ; 1..32767 dimensions -> <=536854528 bytes, positive LONG.
    move.l I_RB(a5),d0
    mulu.l I_H(a5),d0
    mulu.l I_DEPTH(a5),d0
    moveq #5,d1                 ; MEMF_PUBLIC | MEMF_FAST
    movea.l 4.w,a6
    jsr -684(a6)
    tst.l d0
    beq.w g3i_bad
    move.l d0,I_STAGE(a5)
    bsr.w g3i_decode
    tst.l d0
    beq.w g3i_bad
    bsr.w g3i_palette
    tst.l d0
    beq.w g3i_bad
    ; No DOS or resource allocation after revalidation.
    movea.l I_AMOS(a5),a5
    bsr.l g3b_resolve
    movea.l sp,a5
    tst.l d0
    beq.w g3i_bad
    cmpa.l I_OWNER(a5),a4
    bne.w g3i_bad
    cmpa.l I_DESC(a5),a2
    bne.w g3i_bad
    move.l 100(a4),d0
    cmp.l I_GEN(a5),d0
    bne.w g3i_bad
    move.l (a2),d0
    cmp.l I_BITMAP(a5),d0
    bne.w g3i_bad
    move.l 4(a2),d0
    cmp.l I_W(a5),d0
    bne.w g3i_bad
    move.l 8(a2),d0
    cmp.l I_H(a5),d0
    bne.w g3i_bad
    cmp.l I_DEPTH(a5),d5
    bne.w g3i_bad
    cmp.l I_BASE(a5),d2
    bne.w g3i_bad
    cmpa.l I_VP(a5),a1
    bne.w g3i_bad
    move.l 32(a4),d0
    cmp.l I_MODE(a5),d0
    bne.w g3i_bad
    ori.l #$0440,d0
    cmp.l 60(a4),d0
    bne.w g3i_bad
    jsr -228(a6)                ; WaitBlit before CPU writes
    bsr.w g3i_commit
    movea.l I_VP(a5),a0
    movea.l I_TABLE(a5),a1
    jsr -882(a6)
    jsr -270(a6)                ; historical IFF WaitTOF
    moveq #1,d3
    bra.s g3i_out
g3i_bad:
    moveq #0,d3
g3i_out:
    bsr.w g3i_cleanup
    bra.s g3i_return
g3i_early_bad:
    moveq #0,d3
g3i_return:
    lea I_FRAME(sp),sp
    movem.l (sp)+,d0-d2/d4-d7/a0-a6
    moveq #0,d2
    rts

; Generic R2 read_file: exact header then declared FORM only.
g3i_read:
    movea.l I_STR(a5),a2
    moveq #0,d4
    move.w (a2)+,d4
    beq.w g3i_fail
    move.l d4,d0
    addq.l #1,d0
    move.l #$10001,d1
    movea.l 4.w,a6
    jsr -684(a6)
    tst.l d0
    beq.w g3i_fail
    move.l d0,I_NAME(a5)
    movea.l d0,a1
g3i_name:
    move.b (a2)+,(a1)+
    subq.l #1,d4
    bne.s g3i_name
    lea g3i_dosname(pc),a1
    moveq #0,d0
    jsr -552(a6)
    tst.l d0
    beq.w g3i_fail
    move.l d0,I_DOS(a5)
    movea.l d0,a6
    move.l I_NAME(a5),d1
    move.l #1005,d2
    jsr -30(a6)
    tst.l d0
    beq.w g3i_fail
    move.l d0,I_FH(a5)
    move.l d0,d1
    lea I_HEADER(a5),a0
    move.l a0,d2
    moveq #12,d3
    jsr -42(a6)
    cmpi.l #12,d0
    bne.w g3i_fail
    cmpi.l #'FORM',I_HEADER(a5)
    bne.w g3i_fail
    cmpi.l #'ILBM',I_HEADER+8(a5)
    bne.w g3i_fail
    move.l I_HEADER+4(a5),d4
    cmpi.l #4,d4
    blo.w g3i_fail
    cmpi.l #$7ffffff7,d4
    bhi.w g3i_fail
    addq.l #8,d4
    move.l d4,I_SIZE(a5)
    move.l d4,d0
    move.l #$10001,d1
    movea.l 4.w,a6
    jsr -684(a6)
    tst.l d0
    beq.w g3i_fail
    move.l d0,I_FORM(a5)
    movea.l d0,a2
    move.l I_HEADER(a5),(a2)+
    move.l I_HEADER+4(a5),(a2)+
    move.l I_HEADER+8(a5),(a2)+
    move.l I_FH(a5),d1
    move.l a2,d2
    subi.l #12,d4
    move.l d4,d3
    movea.l I_DOS(a5),a6
    jsr -42(a6)
    cmp.l d4,d0
    bne.w g3i_fail
    move.l I_FH(a5),d1
    clr.l I_FH(a5)
    jsr -36(a6)                 ; close before any drawing; check failure
    tst.l d0
    beq.w g3i_fail
    moveq #1,d0
    rts
g3i_dosname:
    dc.b "dos.library",0
    even

; Generic R2 inspect: bounded padded chunks, unique known chunks,
; exact BMHD size, CMAP triplets, mode normalization, mask/comp contract.
g3i_inspect:
    movea.l I_FORM(a5),a0
    lea 12(a0),a0
    move.l I_SIZE(a5),d7
    subi.l #12,d7
g3i_scan:
    tst.l d7
    beq.w g3i_scan_done
    cmpi.l #8,d7
    blo.w g3i_fail
    move.l (a0)+,d3
    move.l (a0)+,d2
    subq.l #8,d7
    cmp.l d7,d2
    bhi.w g3i_fail
    move.l d2,d1
    andi.l #1,d1
    add.l d2,d1
    cmp.l d7,d1
    bhi.w g3i_fail
    sub.l d1,d7
    cmpi.l #'BMHD',d3
    beq.s g3i_bmhd
    cmpi.l #'CMAP',d3
    beq.s g3i_cmap
    cmpi.l #'BODY',d3
    beq.s g3i_body
    cmpi.l #'CAMG',d3
    bne.s g3i_advance
    tst.l I_SEEN(a5)
    bne.w g3i_fail
    cmpi.l #4,d2
    bne.w g3i_fail
    move.l #1,I_SEEN(a5)
    move.l (a0),I_CAMG(a5)
    bra.s g3i_advance
g3i_bmhd:
    tst.l I_BMHD(a5)
    bne.w g3i_fail
    cmpi.l #20,d2
    bne.w g3i_fail
    move.l a0,I_BMHD(a5)
    bra.s g3i_advance
g3i_cmap:
    tst.l I_CMAP(a5)
    bne.w g3i_fail
    move.l a0,I_CMAP(a5)
    move.l d2,I_NC(a5)
    bra.s g3i_advance
g3i_body:
    tst.l I_BODY(a5)
    bne.w g3i_fail
    move.l a0,I_BODY(a5)
    move.l d2,I_BS(a5)
g3i_advance:
    adda.l d1,a0
    bra.w g3i_scan
g3i_scan_done:
    tst.l I_BMHD(a5)
    beq.w g3i_fail
    tst.l I_CMAP(a5)
    beq.w g3i_fail
    tst.l I_BODY(a5)
    beq.w g3i_fail
    tst.l I_BS(a5)
    beq.w g3i_fail
    movea.l I_BMHD(a5),a0
    moveq #0,d0
    move.w (a0),d0
    cmp.l I_W(a5),d0
    bne.w g3i_fail
    moveq #0,d0
    move.w 2(a0),d0
    cmp.l I_H(a5),d0
    bne.w g3i_fail
    moveq #0,d0
    move.b 8(a0),d0
    cmp.l I_DEPTH(a5),d0
    bne.w g3i_fail
    moveq #0,d0
    move.b 9(a0),d0
    cmpi.l #2,d0
    bhi.w g3i_fail
    move.l d0,I_MASK(a5)
    moveq #0,d0
    move.b 10(a0),d0
    cmpi.l #1,d0
    bhi.w g3i_fail
    move.l d0,I_COMP(a5)
    move.l I_NC(a5),d0
    beq.w g3i_fail
    moveq #1,d1
    move.l I_DEPTH(a5),d2
    lsl.l d2,d1
    mulu.w #3,d1
    cmp.l d1,d0
    bhi.w g3i_fail
    divu.w #3,d0
    move.l d0,d1
    swap d1
    tst.w d1
    bne.w g3i_fail
    andi.l #$ffff,d0
    move.l d0,I_NC(a5)
    move.l I_W(a5),d0
    addi.l #15,d0
    lsr.l #4,d0
    add.l d0,d0
    move.l d0,I_RB(a5)
    move.l I_CAMG(a5),d0
    move.l d0,d1
    andi.l #$ffff0000,d1
    bne.s g3i_extended
    andi.l #$8efd,d0
    bra.s g3i_mode
g3i_extended:
    btst #12,d0
    beq.w g3i_fail
g3i_mode:
    move.l d0,d2
    andi.l #$0c80,d2           ; no DPF, HAM, EHB
    bne.w g3i_fail
    move.l I_MODE(a5),d2
    tst.l d1
    bne.s g3i_compare
    andi.l #$8efd,d2
g3i_compare:
    cmp.l d2,d0
    bne.w g3i_fail
    moveq #1,d0
    rts

; Generic R2 ByteRun1 rules: packets cannot cross row, NOP allowed,
; optional mask row consumed but not copied. Stage is row/plane interleaved.
g3i_decode:
    movea.l I_BODY(a5),a0
    movea.l a0,a2
    adda.l I_BS(a5),a2
    movea.l I_STAGE(a5),a1
    move.l I_H(a5),d4
g3i_row:
    moveq #0,d5
g3i_plane:
    move.l I_RB(a5),d6
    cmp.l I_DEPTH(a5),d5
    scs d7                       ; low byte true iff logical plane
g3i_packet:
    tst.l I_COMP(a5)
    beq.s g3i_raw
    cmpa.l a2,a0
    bhs.w g3i_fail
    moveq #0,d1
    move.b (a0)+,d1
    cmpi.l #128,d1
    beq.s g3i_packet
    bhi.s g3i_repeat
    addq.l #1,d1
    bra.s g3i_literal
g3i_raw:
    move.l d6,d1
g3i_literal:
    cmp.l d6,d1
    bhi.w g3i_fail
    move.l a2,d0
    sub.l a0,d0
    cmp.l d1,d0
    blo.w g3i_fail
    sub.l d1,d6
    tst.b d7
    beq.s g3i_skip_literal
g3i_literal_loop:
    move.b (a0)+,(a1)+
    subq.l #1,d1
    bne.s g3i_literal_loop
    bra.s g3i_progress
g3i_skip_literal:
    adda.l d1,a0
    bra.s g3i_progress
g3i_repeat:
    move.l #257,d2
    sub.l d1,d2
    cmp.l d6,d2
    bhi.w g3i_fail
    sub.l d2,d6
    cmpa.l a2,a0
    bhs.w g3i_fail
    move.b (a0)+,d0
    tst.b d7
    beq.s g3i_progress
g3i_repeat_loop:
    move.b d0,(a1)+
    subq.l #1,d2
    bne.s g3i_repeat_loop
g3i_progress:
    tst.l d6
    bne.s g3i_packet
    addq.l #1,d5
    move.l I_DEPTH(a5),d0
    cmpi.l #1,I_MASK(a5)
    bne.s g3i_nomask
    addq.l #1,d0
g3i_nomask:
    cmp.l d0,d5
    blo.w g3i_plane
    subq.l #1,d4
    bne.w g3i_row
g3i_tail:
    cmpa.l a2,a0
    beq.s g3i_decode_ok
    tst.l I_COMP(a5)
    beq.w g3i_fail
    cmpi.b #128,(a0)+
    bne.w g3i_fail
    bra.s g3i_tail
g3i_decode_ok:
    moveq #1,d0
    rts

g3i_palette:
    move.l I_NC(a5),d0
    mulu.w #12,d0
    addq.l #8,d0
    moveq #1,d1
    movea.l 4.w,a6
    jsr -684(a6)
    tst.l d0
    beq.s g3i_fail
    move.l d0,I_TABLE(a5)
    movea.l d0,a1
    move.l I_NC(a5),d4
    move.l d4,d0
    swap d0
    or.l I_BASE(a5),d0
    move.l d0,(a1)+
    movea.l I_CMAP(a5),a0
    mulu.w #3,d4
g3i_rgb:
    moveq #0,d0
    move.b (a0)+,d0
    mulu.l #$01010101,d0
    move.l d0,(a1)+
    subq.l #1,d4
    bne.s g3i_rgb
    clr.l (a1)
    moveq #1,d0
    rts
g3i_fail:
    moveq #0,d0
    rts

; Commit has no fallible operation. CPU words and one exact bitfield
; tail, preserving padding and physical planes above logical depth.
g3i_commit:
    movea.l I_STAGE(a5),a1
    movea.l I_BITMAP(a5),a3
    move.l 16(a2),d7            ; actual physical stride from revalidated descriptor
    moveq #0,d6
    move.l I_H(a5),d4
g3i_write_row:
    moveq #0,d5
g3i_write_plane:
    movea.l 8(a3,d5.l*4),a0
    adda.l d6,a0
    move.l I_W(a5),d0
    lsr.l #4,d0
    beq.s g3i_write_tail
g3i_write_word:
    move.w (a1)+,(a0)+
    subq.l #1,d0
    bne.s g3i_write_word
g3i_write_tail:
    move.l I_W(a5),d1
    andi.l #15,d1
    beq.s g3i_write_next
    moveq #0,d2
    move.w (a1)+,d2
    moveq #16,d0
    sub.l d1,d0
    lsr.l d0,d2
    moveq #0,d0
    bfins d2,(a0){d0:d1}
g3i_write_next:
    addq.l #1,d5
    cmp.l I_DEPTH(a5),d5
    blo.s g3i_write_plane
    add.l d7,d6
    subq.l #1,d4
    bne.s g3i_write_row
    cmpi.l #2,M21A36D_SELECT(a4)
    bne.s g3i_dirty1
    move.l #1,188(a4)
    rts
g3i_dirty1:
    moveq #0,d0
    moveq #0,d1
    move.l I_W(a5),d2
    move.l I_H(a5),d3
    bsr.l m21f_mark_size
    rts

g3i_cleanup:
    ; Preserve result D3 even if a DOS implementation clobbers it.
    move.l d3,-(sp)
    tst.l I_FH(a5)
    beq.s g3i_free
    movea.l I_DOS(a5),a6
    move.l I_FH(a5),d1
    jsr -36(a6)
g3i_free:
    movea.l 4.w,a6
    tst.l I_TABLE(a5)
    beq.s g3i_free_stage
    movea.l I_TABLE(a5),a1
    jsr -690(a6)
g3i_free_stage:
    tst.l I_STAGE(a5)
    beq.s g3i_free_form
    movea.l I_STAGE(a5),a1
    jsr -690(a6)
g3i_free_form:
    tst.l I_FORM(a5)
    beq.s g3i_free_name
    movea.l I_FORM(a5),a1
    jsr -690(a6)
g3i_free_name:
    tst.l I_NAME(a5)
    beq.s g3i_close_dos
    movea.l I_NAME(a5),a1
    jsr -690(a6)
g3i_close_dos:
    tst.l I_DOS(a5)
    beq.s g3i_clean_done
    movea.l I_DOS(a5),a1
    jsr -414(a6)
g3i_clean_done:
    move.l (sp)+,d3
    rts
