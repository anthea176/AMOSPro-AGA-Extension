; AGA_NATIVE_MIN_CPU: MC68020
; M21-P1g isolated HUNK qualification, no AP20 / AMOS install.
; Reuse P1f R2 CM256 and $0440 PF2 priority, two lifetime cycles.
; Fixed 320x200 diagnostic only, NOT API geometry limits.
M21_VISUAL equ 1
M21E44 equ 1
M21_P1E_AGA44 equ 1
M21_P1F_SCROLL equ 1
M21_P1G_QUALIFY equ 1
M21_E_DEPTH equ 4
M21_E_COLORS equ 16
M21_E_PF2BASE equ 16
M21_E_NEED equ 256
    include "src/native/m21/M21_P1D_OS_CLI_MC68020.s"
