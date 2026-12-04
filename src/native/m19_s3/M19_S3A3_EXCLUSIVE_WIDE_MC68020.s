; AGA_NATIVE_MIN_CPU: MC68020
; I2c/d: private compile-time wide variants, source only, no AP20.
; Default width32/simple. -DS3A3_PAIR_WIDE64=1 selects width64.
; -DS3A3_PAIR16_ATTACH=1 selects attached instead of two simple streams.
; Same 28o build request, 56o fusion/retire receipt, 64o context witness.
; Entry +0 build, +4 fuse, +8 context, +12 raster, +16 retire.
; Packed source header + body; hardware duplicate CTL written by builder.
; Static height16 and initial conservative raster window only.
; Source refs P2a afb5a1f8baf5d4213081d1bfc1c88a5e4e0cdff8,
; P2b d803b61668365a6096db0cdfedfafb97cb957324,
; P3b 2337b52415ca933d492d471e12a5741d42cd06d1,
; P3c 91e6f243f66244ce688748b81b6f1f5fe6ff41a2,
; P5c f32441a81c3ecf7c9854cce4e41881c771870db4.
; Caller pins extents, chooses one width/mode for the entire lifecycle,
; proves neutral ExtSprite ownership and all other hard sprite widths.
; Allocation shape D2 on closed retire: 1 two S3W_ALLOC allocations,
; 2 one contiguous 2*S3W_ALLOC. No premature frees or direct FMODE.
S3A3_PAIR_WIDE equ 1
    ifnd S3A3_PAIR16_ATTACH
S3A3_WIDE_SIMPLE equ 1
    endc
    ifd S3A3_PAIR_WIDE64
S3W_WORDS equ 4
S3W_ALLOC equ 8192
    else
S3W_WORDS equ 2
S3W_ALLOC equ 4096
    endc
S3W_CTL equ S3W_WORDS*2
S3W_ALIGN_MASK equ S3W_CTL-1
S3W_HEAD equ S3W_WORDS*4
S3W_BODY equ 16*S3W_HEAD
S3W_TAIL equ S3W_HEAD+S3W_BODY
S3W_BYTES equ S3W_TAIL+S3W_HEAD

    bra.w AGSP_S3A3_PREPARE_PAIR16
    bra.w i2b_fusion
    bra.w i2b_context
    bra.w i2b_raster
    bra.w AGSP_S3A3_PAIR_RETIRE

    include "M19_S3A3_EXCLUSIVE_PAIR16_MC68020.s"
    include "M19_S3A3_EXCLUSIVE_ATTACH16_WITNESS_MC68020.s"
    include "M19_S3A3_EXCLUSIVE_RETIRE_MC68020.s"
