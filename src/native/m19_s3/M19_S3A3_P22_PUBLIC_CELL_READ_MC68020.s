; AGA_NATIVE_MIN_CPU: MC68020
; One source-linked, read-only CORE accessor for the actual P2f root cell.
; S3XP_OLD_CELL is the authenticated historical CORE label, assembled
; relative to this exact CORE-end address by the native VASM source tool.
; No registry allocation and no OS/DMA side effect; preserve all but D0.
; Exactly MOVE.L d16(PC),D0 + RTS = 6 bytes, checked by the builder.
s3xp_cell_read:
    move.l S3XP_OLD_CELL(pc),d0
    rts
