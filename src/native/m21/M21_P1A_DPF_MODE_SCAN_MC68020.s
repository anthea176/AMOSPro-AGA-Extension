; AGA_NATIVE_MIN_CPU: MC68020
; M21-P1a: read-only discovery of DPF ModeIDs (source-only, NOT wired AP20).
; Graphics.library V39+; no screen, Copper, DMA, window, bank or Lib mutations.
; CALLER CONTRACT (private, not a public AMOS function):
;   A6 = pinned graphics.library base, V39+.
;   A0 = word-aligned, writable result table (caller owns >= D0*12 bytes).
;   D0 = table capacity 1..64 records; no output memory touched if invalid.
; RETURNS: D0 records written, D1 modes inspected, D2 status:
;   0 = full database examined; 1 = table full; 2 = scan budget reached;
;  -1 = invalid destination/capacity; -2 = graphics.library unavailable.
; PRESERVES D3-D7/A0-A6; D0-D2 volatile. No AMOS A3 stack consumption.
; Record at A0 + index*12: ULONG ModeID, ULONG PropertyFlags,
;                            UWORD DimensionInfo.MaxDepth, UWORD reserved=0.
; Source: NDK graphics/displayinfo.h 39.13; Autodocs NextDisplayInfo,
; GetDisplayInfoData V36; NDK exec/libraries.h for version/NegSize.
; This enumerates CANDIDATES only; does not prove DPF 4+4 or visibility.

M21_P1A_MAX_RECORDS  equ 64
M21_P1A_SCAN_LIMIT   equ 1024
M21_P1A_FRAME        equ 168
M21_P1A_INFO         equ 0
M21_P1A_DIMS         equ 64
M21_P1A_CAPACITY     equ 152
M21_P1A_DTAG_DISP    equ $80000000
M21_P1A_DTAG_DIMS    equ $80001000
M21_P1A_LVO_NEXT     equ -732
M21_P1A_LVO_GETDATA  equ -756
M21_P1A_DIPF_DUALPF  equ $00000002
M21_P1A_DIPF_HAM     equ $00000008
M21_P1A_DIPF_EHB     equ $00001000
M21_P1A_DIPF_FOREIGN equ $80000000
M21_P1A_FORBID_FLAGS equ $80001008

M21_P1A_SCAN_MODES:
    movem.l d3-d7/a0-a5,-(sp)
    cmpi.l #1,d0
    bcs.w m21_p1a_bad_args
    cmpi.l #M21_P1A_MAX_RECORDS,d0
    bhi.w m21_p1a_bad_args
    move.l a0,d1
    cmpi.l #4096,d1
    bcs.w m21_p1a_bad_args
    btst #0,d1
    bne.w m21_p1a_bad_args
    move.l a6,d1
    cmpi.l #4096,d1
    bcs.w m21_p1a_bad_lib
    btst #0,d1
    bne.w m21_p1a_bad_lib
    cmpi.w #39,20(a6)               ; Library.lib_Version
    bcs.w m21_p1a_bad_lib
    cmpi.w #756,16(a6)              ; Library.lib_NegSize
    bcs.w m21_p1a_bad_lib

    suba.w #M21_P1A_FRAME,sp
    movea.l sp,a2
    move.l d0,M21_P1A_CAPACITY(a2)
    movea.l a0,a3
    moveq #0,d6                    ; records written
    moveq #0,d3                    ; inspected IDs
    moveq #-1,d5                   ; INVALID_ID: begin enumeration

m21_p1a_next:
    cmpi.l #M21_P1A_SCAN_LIMIT,d3
    bhs.w m21_p1a_budget
    move.l d5,d0
    jsr M21_P1A_LVO_NEXT(a6)       ; D0 next ModeID or INVALID_ID
    cmpi.l #-1,d0
    beq.w m21_p1a_finished
    cmp.l d5,d0                     ; fail-closed if OS cycles an ID
    beq.w m21_p1a_budget
    move.l d0,d5
    addq.l #1,d3

    suba.l a0,a0                    ; null handle; resolve by full ID
    lea M21_P1A_INFO(a2),a1
    moveq #64,d0
    move.l #M21_P1A_DTAG_DISP,d1
    move.l d5,d2
    jsr M21_P1A_LVO_GETDATA(a6)
    cmpi.l #22,d0                  ; includes 16-byte header + availability + flags
    bcs.w m21_p1a_next
    cmpi.l #64,d0
    bhi.w m21_p1a_next
    cmpi.l #M21_P1A_DTAG_DISP,M21_P1A_INFO(a2)
    bne.w m21_p1a_next
    tst.w M21_P1A_INFO+16(a2)     ; NotAvailable != 0
    bne.w m21_p1a_next
    move.l M21_P1A_INFO+18(a2),d7 ; PropertyFlags
    btst #1,d7                     ; DIPF_IS_DUALPF
    beq.w m21_p1a_next
    move.l d7,d0
    andi.l #M21_P1A_FORBID_FLAGS,d0
    bne.w m21_p1a_next            ; HAM/EHB/foreign not native indexed DPF

    suba.l a0,a0
    lea M21_P1A_DIMS(a2),a1
    moveq #88,d0
    move.l #M21_P1A_DTAG_DIMS,d1
    move.l d5,d2
    jsr M21_P1A_LVO_GETDATA(a6)
    cmpi.l #18,d0                  ; 16-byte header plus UWORD MaxDepth
    bcs.w m21_p1a_next
    cmpi.l #88,d0
    bhi.w m21_p1a_next
    cmpi.l #M21_P1A_DTAG_DIMS,M21_P1A_DIMS(a2)
    bne.w m21_p1a_next
    moveq #0,d4
    move.w M21_P1A_DIMS+16(a2),d4
    tst.w d4
    beq.w m21_p1a_next
    cmpi.w #8,d4                   ; hardware AGA maximum; not a 4+4 proof
    bhi.w m21_p1a_next

    move.l d5,(a3)+                 ; ModeID (32 bits, never edited)
    move.l d7,(a3)+                 ; complete PropertyFlags for caller
    move.w d4,(a3)+                 ; MaxDepth from OS
    clr.w (a3)+
    addq.l #1,d6
    cmp.l M21_P1A_CAPACITY(a2),d6
    bhs.w m21_p1a_table_full
    bra.w m21_p1a_next

m21_p1a_finished:
    moveq #0,d2
    bra.s m21_p1a_return
m21_p1a_table_full:
    moveq #1,d2
    bra.s m21_p1a_return
m21_p1a_budget:
    moveq #2,d2
m21_p1a_return:
    move.l d6,d0
    move.l d3,d1
    adda.w #M21_P1A_FRAME,sp
    movem.l (sp)+,d3-d7/a0-a5
    rts
m21_p1a_bad_args:
    moveq #0,d0
    moveq #0,d1
    moveq #-1,d2
    bra.s m21_p1a_reject
m21_p1a_bad_lib:
    moveq #0,d0
    moveq #0,d1
    moveq #-2,d2
m21_p1a_reject:
    movem.l (sp)+,d3-d7/a0-a5
    rts
