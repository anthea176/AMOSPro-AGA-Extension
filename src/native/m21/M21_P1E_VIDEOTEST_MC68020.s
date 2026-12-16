; AGA_NATIVE_MIN_CPU: MC68020
; M21-P1e isolated AmigaOS CLI HUNK depth variants. The implementation
; is shared with the observed P1d M21VIEW and add-on P1e helper. AP20
; builder, installed Lib, AMOS ASC and LAST_GOOD are NOT modified.
; Select exactly one -DM21E22=1 / -DM21E33=1 / -DM21E44=1.
; Assemble -Fhunkexe -m68020 -no-opt -nosym with pinned VASM.
; Only legacy ModeID $00000400, actually returned by P1a, is attempted.
; No 32-bit extended AGA ModeID gets forced or stripped.

M21_VISUAL equ 1
    ifd M21E22
M21_E_DEPTH equ 2
M21_E_COLORS equ 4
M21_E_PF2BASE equ 8
M21_E_NEED equ 12
    endc
    ifd M21E33
M21_E_DEPTH equ 3
M21_E_COLORS equ 8
M21_E_PF2BASE equ 8
M21_E_NEED equ 16
    endc
    ifd M21E44
; Dedicated AGA chipset guard applies ONLY to this experimental HUNK.
M21_P1E_AGA44 equ 1
M21_E_DEPTH equ 4
M21_E_COLORS equ 16
M21_E_PF2BASE equ 16
M21_E_NEED equ 32
    endc

    include "src/native/m21/M21_P1D_OS_CLI_MC68020.s"
