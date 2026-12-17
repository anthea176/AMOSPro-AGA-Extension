; AGA_NATIVE_MIN_CPU: MC68020
; M21-P1f isolated AmigaOS CLI 4+4 scrolling probe.
; PF1 X scroll and PF2 Y bands with local pen zero transparent.
; Uses P1d/P1e cooperative open, Chip preflight, palette
; transaction and detach/close. NO AP20, AMOS Lib or double buffering.
; Requires AmigaOS V39+, an inventoried legacy DPF2 $00000440 mode,
; GfxBase Alice+Lisa and ColorMap.Count >=256.
; Direct writes to VISIBLE Chip bitplanes: tearing is NOT validated.

M21_VISUAL equ 1
M21E44 equ 1
M21_P1E_AGA44 equ 1
M21_P1F_SCROLL equ 1
M21_E_DEPTH equ 4
M21_E_COLORS equ 16
M21_E_PF2BASE equ 16
M21_E_NEED equ 256

    include "src/native/m21/M21_P1D_OS_CLI_MC68020.s"
