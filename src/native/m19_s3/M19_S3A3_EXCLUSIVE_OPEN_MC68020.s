; AGA_NATIVE_MIN_CPU: MC68020
; S3a.3 I1b - private screen creation helper, NOT integrated/exported.
; Source provenance: alpha.14 builder 4c7d6ef1c9553e2dd5c47a30ccc7a28d7d357aca,
; legacy Open head 8ad7223e1a99fdabc53faad372d3b3d0deb39451,
; helpers 2e33983bfab09db24f52b4ce5cbfdaa56e948891, P3a.1 autonomous
; source 2047c4e4f28c3c955392aee4f4d7661f62f25d5d.
; Intuition V39+ screens.h (V40 blob 2309809ebbe0c656bd66b743f4a71ccaa569bf45).
; Caller owns an opened, readable IntuitionBase with valid -612 LVO,
; has proved AGA/PAL capability, no live AGA Screen/Window and exclusive
; request for this one creation. No caller/AMOS state or ownership writes.
; D0 width, D1 height, D2 depth, D3 ModeID, D4 opt-in (exactly 1).
; A6 IntuitionBase. D0 result Screen* or NULL (refusal/OS failure);
; D1-D7/A0-A6 preserved, A7 balanced. Screen* belongs to caller on success.
; No classic fallback, Close, UCL, sprite, mouse, DMA or Window operation.
; Classic Open is NOT redirected here. Tags are a request, not proof
; of actual context; validate returned Screen/Window/VP before overlay.
; The public pre-Open selection contract remains a separate decision.

    bra.w AGSP_S3A3_EXCLUSIVE_OPEN

AGSP_S3A3_EXCLUSIVE_OPEN:
    movem.l d1-d7/a0-a6,-(sp)
    cmpi.l #1,d4
    bne.w s3x_open_no
    cmpi.l #320,d0
    bne.w s3x_open_no
    cmpi.l #256,d1
    bne.w s3x_open_no
    cmpi.l #8,d2
    bne.w s3x_open_no
    cmpi.l #$00021000,d3
    bne.w s3x_open_no
    move.l a6,d5
    beq.w s3x_open_no
    btst #0,d5
    bne.w s3x_open_no
    cmpi.l #612,d5
    bcs.w s3x_open_no
    addi.l #33,d5
    bcs.w s3x_open_no
    ; Necessary library header guards; caller establishes actual extent.
    cmpi.w #612,16(a6)
    bcs.w s3x_open_no
    cmpi.w #34,18(a6)
    bcs.w s3x_open_no
    cmpi.w #39,20(a6)
    bcs.w s3x_open_no
    ; Copy immutable template to private stack; no persistent tag storage.
    lea s3x_open_tags(pc),a0
    lea -96(sp),sp
    movea.l sp,a1
    moveq #23,d5
s3x_open_copy:
    move.l (a0)+,(a1)+
    dbra d5,s3x_open_copy
    movea.l sp,a1
    suba.l a0,a0
    jsr -612(a6)              ; OpenScreenTagList(NULL, tags)
    lea 96(sp),sp
    bra.w s3x_open_done
s3x_open_no:
    moveq #0,d0
s3x_open_done:
    movem.l (sp)+,d1-d7/a0-a6
    rts

    even
s3x_open_tags:
    dc.l $80000023,320        ; SA_Width
    dc.l $80000024,256        ; SA_Height
    dc.l $80000025,8          ; SA_Depth
    dc.l $8000002d,15         ; SA_Type CUSTOMSCREEN
    dc.l $80000032,$21000     ; SA_DisplayID
    dc.l $8000003b,1          ; SA_FullPalette from classic Open
    dc.l $80000036,0          ; SA_ShowTitle
    dc.l $80000038,1          ; SA_Quiet
    dc.l $80000039,0          ; SA_AutoScroll
    dc.l $8000003e,0          ; SA_Draggable
    dc.l $8000003f,1          ; SA_Exclusive
    dc.l 0,0                  ; TAG_DONE
