#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Fast source closure preflight BEFORE the historical AP20 builder.

This is static SOURCE ONLY, not a substitute for VASM/AP20/MC68020 tests.
It exercises every P20 source anchor and rejects any live I2h FRAME call.
"""
from pathlib import Path
from hashlib import sha256
import build_m19_s3a3_p20_os_logical_ap20_in_memory as p20


def main():
    root=Path(__file__).resolve().parents[1]
    src=root/"src/native/m19_s3"
    assembled=p20.OsLogicalLinked().life_source(src)
    labels=(
        "AGSP_S3A3_OWNER:",
        "AGSP_S3A3_OS_BUILD_DETACHED_UCL:",
        "AGSP_S3A3_OS_FIRST_REQUEST:",
        "AGSP_S3A3_OS_LOF_CONFIRM:",
        "AGSP_S3A3_OS_PUBLICATION_SEQ:",
        "AGSP_S3A3_OS_FRAME:",
        "AGSP_S3A3_CHECKED:",
        "AGSP_S3A3_LOGICAL:",
        "s3xp_low:",
        "s3x_lr_live_guard:",
    )
    for k in labels:
        assert assembled.count(k)==1,(k,assembled.count(k))
    assert "AGSP_S3A3_FRAME:" not in assembled
    assert "bsr.l AGSP_S3A3_FRAME" not in assembled
    assert assembled.count("bsr.l AGSP_S3A3_OS_FRAME")==3
    assert "    cmpi.l #2,d0\n    beq.w s3x_lr_pending\n" in assembled
    assert "S3XP_CHECKED equ AGSP_S3A3_CHECKED" in assembled
    assert "S3XP_OWNER equ AGSP_S3A3_OWNER" in assembled
    assert "S3X_OWNER_PTR equ 2076" in assembled
    assert "cmpi.l #$000f0858,-4(a4)" in assembled
    assert "s3x_ow_swap_call" in assembled  # legacy helper remains but uncalled by FRAME
    print("M19_P20_OS_PUBLIC_SOURCE_CLOSURE_PASS",len(assembled),
          sha256(assembled.encode("ascii")).hexdigest(),flush=True)
    print("M19_P20_SOURCE_ONLY_NO_PUBLIC_AMOS_TOKEN_NO_DMA_RC1",flush=True)


if __name__=="__main__":
    main()
