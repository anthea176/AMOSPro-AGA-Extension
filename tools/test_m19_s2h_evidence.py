#!/usr/bin/env python3
"""S2h original Runtime/Compiler log identity and functional witness checks."""
from hashlib import sha256, sha1
from pathlib import Path
from verify_m19_s2h_delivery import verify_library, verify_asc

ROOT = Path(__file__).resolve().parents[1]
LOGS = (
    ("RUNTIME", " 1", 7782, "60f16d323ce014c58946c37ea7333bce2d7e61d8e841fc171703daf682b7fc4e",
     "6a708cf5afe2cd42b191b03ce329a4590f382812", 1792376, 138055480, 138048200),
    ("COMPILED", "-1", 7789, "66d252b40aa40587f2a47b7252c5c5528b70a000c5298ee9014904841bdcdaa9",
     "96ba145085b346d9855c93cb03f8bdb9477fc5a8", 1758936, 137756296, 137749016),
)

def main():
    from verify_m19_s2i_delivery import pre_s2i_pair
    candidate,good,asc,_=pre_s2i_pair(((ROOT/"dist/AMOSPro_AGA.Lib").read_bytes(),
                   (ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes(),
                   (ROOT/"tests/current/SPRITE_PUBLIC.asc").read_bytes(),b''))
    verify_library(candidate,good)
    verify_asc(asc)
    for mode,state,size,digest,blob,chip,fb,fa in LOGS:
        raw=(ROOT/"docs/evidence"/f"M19_S2H_{mode}.TXT").read_bytes()
        assert len(raw)==size and sha256(raw).hexdigest()==digest
        assert sha1(f"blob {len(raw)}".encode()+b"\0"+raw).hexdigest()==blob
        lines=raw.decode("ascii").splitlines()
        assert len(lines)==219
        assert lines[:2]==["SOURCE_TAG M19_S2H_ERGONOMICS_V1",
                          f"PRG_STATE {state} RUN_MODE {mode}"]
        assert lines.count("GFX_VERSION  40 REV  24 MODEID $00021000 DISPLAY_BYTES  48")==4
        assert lines.count("COP_WHY  0 FOUND  1 END_SEEN  1")==16
        assert sum(x.endswith(" COP_OK  1") for x in lines)==16
        for m,pri in enumerate(("0C","14","1C","24")):
            assert lines.count(f"MODE  {m} EXPECTED_FRONT  {m}")==1
            assert lines.count(f"PLAYFIELD MODE  {m} RC  1")==1
            assert lines.count(f"HOTSPOT X  {8*(m+1)} RC  1")==1
            for phase in ("AFTER_NATIVE","AFTER_DB_SWAP","AFTER_SHOW"):
                assert lines.count(f"{phase} PF1  4 PF2  {m+1} VP_PRI ${pri} BPLCON2 $02{pri} COP_OK  1")==1
        assert lines[-7:]==[
            "TRIALS  4 APPLIED  4 COP_TRIALS  4 POST_GET  4",
            "OPENED  4 CLOSED  4 SHOWN  12 MOVED  624 OFF  12",
            "DISPLAYS  4 SWAPS  4 BANK_OWN  0 CLOSE_RETURNED  1",
            "GET_OK  48 HOT_OK  8 HOT_BAD  12 EXTRA_OK  8 OFF_GET  12",
            f"CHIP_BEFORE  {chip} CHIP_AFTER  {chip}",
            f"FAST_BEFORE  {fb} FAST_AFTER  {fa}",
            "RESULT  1 ERR  0 CLEAN_ERR  0 VERDICT VISUAL_CONFIRMATION_REQUIRED",
        ]
        print("S2H ORIGINAL EVIDENCE PASS",mode,digest)
    print("S2h author visual confirmation recorded separately; no Gate D.")

if __name__=="__main__":
    main()
