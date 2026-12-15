#!/usr/bin/env python3
"""Verify the exact original V2 logs, not a new emulator execution."""
from hashlib import sha256
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
LIB="393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9"
PINS={
    "RUNTIME":(1,19555,"960a8a810a510493e98d9ab6c616b1affa987ddf9620205736abe588bc37e712"),
    "COMPILED":(-1,19556,"0f373f343d698c19f1ae5cb4ae39f4839ff14fe8796519b16a94c3aec8539466"),
}
def verify(mode):
    state,size,digest=PINS[mode]
    raw=(ROOT/"docs/evidence"/f"G015_A28_{mode}_2026-12-15.TXT").read_bytes()
    assert len(raw)==size and sha256(raw).hexdigest()==digest
    assert raw.count(b"\r\n")==raw.count(b"\n")==498
    ls=[" ".join(x.split()) for x in raw.decode("ascii").splitlines()]
    assert ls[:4]==["SOURCE_TAG G015_ALPHA28_RESIDUAL_V2",f"PRG_STATE {state} RUN_MODE {mode}",
                   "EXPECTED LIBRARY 0.15.0-alpha.28",f"EXPECTED LIB SHA256 {LIB}"]
    for bank in (10,11,13):
        assert ls.count(f"CHIP BANK {bank} FLAGS 3 RESERVED CHIP 384")==1
    assert ls.count("LOAD FLAGS 0 CHIP DELTA 0 FAST DELTA -384")==3
    assert ls.count("CHIP_BANKS_STAGED 3")==1
    for line in ls:
        if " EXPECT " in line and " RC " in line:
            m=re.search(r" RC (-?\d+) EXPECT (-?\d+)$",line)
            assert m and m[1]==m[2],line
    assert sum(x.startswith("PF MODE ") and x.endswith(" RC 1") for x in ls)==55
    assert sum(x.startswith("CALL Aga Cache Blit(") and x.endswith("RC 1 EXPECT 1") for x in ls)==78
    assert sum(x.startswith("CALL Aga Cache Blit(") and x.endswith("RC 0 EXPECT 0") for x in ls)==16
    assert sum(x.startswith("CALL Aga F Icon Capture(") and x.endswith("RC 1 EXPECT 1") for x in ls)==76
    assert ls.count("SWAP RC 1 EXPECT 1")==20
    assert ls.count("OPEN RC 1 EXPECT 1")==11
    assert sum(x.endswith(" EXPLICIT CLOSE") for x in ls)==11
    assert sum(" VISUAL SPRITE WALL PF " in x for x in ls)==2
    assert not any("PIXEL_BAD" in x or "FAIL" in x for x in ls)
    assert ls[-5:]==["PF_OK 55 PIXEL_OK 76 SWAPS 20","VIS_SEQUENCE 2 OPENED 11 CLOSED 11",
                    "MEM EXPLICIT_DELTA CHIP 0 FAST 0","RESULT 1 ERR 0 CLEAN_ERR 0 STAGE 1109","VERDICT PASS"]
    print("G015_ALPHA28_ORIGINAL_EVIDENCE_PASS",mode,size,digest,flush=True)
    return ls
def main():
    a,b=verify("RUNTIME"),verify("COMPILED")
    assert a[:1]==b[:1] and a[2:4]==b[2:4] and a[5:]==b[5:]
    print("Functional traces identical. Visual sequence executed; logs do not prove on-screen appearance or post-End state.")
if __name__=="__main__":
    main()
