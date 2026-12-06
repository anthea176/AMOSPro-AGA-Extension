; AGA_NATIVE_MIN_CPU: MC68020
; Source-linked P22 6-byte CORE accessor for the historical P2f root cell.
; Used only after a successful original Aga Screen Open. No mutation.
; Caller keeps D3 (Open result); only D0 and CCR are modified.
s3xp_p22_cell_read:
    move.l S3XP_OLD_CELL(pc),d0
    rts
