; AGA_NATIVE_MIN_CPU: MC68020
; P2b isolated HUNK; diagnostic 320x200 only, no AP20 or Lib.
; P1g lifecycle + private P2a drawing to detached PF2 only.
; PF1 is Intuition front; never writes via P2a. Neither writes after attach.
M21_VISUAL equ 1
M21E44 equ 1
M21_P1E_AGA44 equ 1
M21_P1F_SCROLL equ 1
M21_P1G_QUALIFY equ 1
M21_P2B_QUALIFY equ 1
M21_E_DEPTH equ 4
M21_E_COLORS equ 16
M21_E_PF2BASE equ 16
M21_E_NEED equ 256
PRIM_P2 equ 1
    include "src/native/m21/M21_P1D_OS_CLI_MC68020.s"
