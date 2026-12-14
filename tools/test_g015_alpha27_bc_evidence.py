#!/usr/bin/env python3
"""Verify author-supplied alpha27 B/C journals; no emulator or Compiler run.

The journal terminates before real End. Runtime End failed on observation;
Compiler End and rendering were confirmed by the author. Do not equate
READY_FOR_END with a logged post-End PASS.
"""
from pathlib import Path
from hashlib import sha256
from verify_g015_alpha27_delivery import ALPHA27_SHA, ROOT

EXPECTED = {
    "RUNTIME": (1, 3992, "ef4c15a681e9870473e9c7bf32083c065cfc92c7638349ea3b69c4a97c881d01", -17024),
    "COMPILED": (-1, 3989, "9d0c64a78c4002400f107b499fcadc2ab6d07df366e40eac23fabf7a8a181796", 0),
}

def verify_one(raw, mode):
    state, size, digest, delta = EXPECTED[mode]
    assert len(raw) == size and sha256(raw).hexdigest() == digest
    assert raw.count(b"\r\n") == raw.count(b"\n") == 127
    lines = [" ".join(line.split()) for line in raw.decode("ascii").splitlines()]
    assert lines[:4] == [
        "SOURCE_TAG G015_ALPHA27_TRANSVERSAL_V1",
        f"PRG_STATE {state} RUN_MODE {mode}",
        "EXPECTED LIBRARY 0.15.0-alpha.27",
        f"EXPECTED LIB SHA256 {ALPHA27_SHA}",
    ]
    assert lines.count("BOB PIXELS PASS") == 3
    assert [x for x in lines if x.startswith("BOB GET LEN ")] == [
        "BOB GET LEN 200 EXPECTED 200", "BOB GET LEN 104 EXPECTED 104",
        "BOB GET LEN 328 EXPECTED 328",
    ]
    for n in (1, 2, 3):
        assert lines.count(f"FRAME {n} UPDATE 1") == 1
        assert lines.count(f"FRAME {n} SWAP 1") == 1
    assert [x for x in lines if x.startswith("REBIND PASS ")] == [
        "REBIND PASS 2", "REBIND PASS 3",
    ]
    assert "COPPER OFF WITH SPRITES RC 0" in lines
    assert "STALE DRAW RC 0" in lines
    assert lines[-12:-7] == [
        "MODES 3 IFF_OK 1 ICON_OK 3 CBLOCK_OK 3",
        "PIC_OK 3 C2P_OK 3 BATCH_OK 3 BOB_OK 3",
        "SPR_OK 1 COP_OK 1 MIX_OK 1 FONT_CLOSE_OK 1",
        "REBIND 2 MIX_SWAPS 3 ABA_OK 1",
        "EXPLICIT_PASS 1 OPENED 5 CLOSED 5",
    ]
    assert lines[-6] == f"MEM EXPLICIT_DELTA CHIP 0 FAST {delta}"
    assert lines[-5:] == [
        "STAGE 600 ARM END WITH LIVE BANKFONT AND CURSOR",
        "STAGE 610 BANKFONT PRIVATE COPY",
        "END_READY 1 OPENED 6 CLOSED 5",
        "RESULT 0 ERR 0 CLEAN_ERR 0",
        "VERDICT READY_FOR_END",
    ]
    print("G015_ALPHA27_ORIGINAL_PRE_END_EVIDENCE_PASS", mode, size,
          digest, "FAST_DELTA", delta, flush=True)

if __name__ == "__main__":
    for mode in EXPECTED:
        verify_one((ROOT/"docs/evidence"/f"G015_A27_{mode}_2026-12-14.TXT").read_bytes(), mode)
    print("Runtime explicit functional PASS; post-End FAIL (author);"
          " Compiler functional and observed End PASS (author); D untested;"
          " no new emulator execution")
