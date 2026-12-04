; AGA_NATIVE_MIN_CPU: MC68020
; S3a.3 I2a: private detached ATTACH 16x16 pair 0/1, no AP20 export.
; Same 28-byte request, 2x68-byte inputs, 2x4096-byte CHIP outputs,
; complete UCL witness and return contract as I1e.1.
; Even input POS/CTL must be nonattached; odd input must be identical
; except ATTACH bit $80 in CTL. Pixels are two independent pairs of planes.
; Source reference: positive P3a.1 2047c4e4f28c3c955392aee4f4d7661f62f25d5d.
; Caller proves detached ownership, extents, CHIP, width and calibration.
; This variant never publishes, reserves, merges, changes palette or FMODE.
; No I1e.2/I1e.4 acceptance of attached headers is implied.
S3A3_PAIR16_ATTACH equ 1
    include "M19_S3A3_EXCLUSIVE_PAIR16_MC68020.s"
