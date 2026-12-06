#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P13: test exact v14 -> v15 staging without building an AP20 library."""
from copy import deepcopy
from hashlib import sha256
import m19_s3a3_v15_stage_source as stage

CHECKS={
    "ROOT":"move.l #$000f0858,52(a3)",
    "REG":"addi.l #2080,d0",
    "CHECK":"cmpi.l #$000f0858,52(a0)",
    "LIFE":"moveq #(S3X_SLOT0_BYTES/4)+1,d1",
}
def run():
    old,new=stage.generate()
    out=stage.validate(old,new)
    assert out["in_memory"] is True
    assert out["ap20_link_executed"] is False
    assert out["abi_link_verified"] is False
    assert out["safe_to_free_any_stream"] is False
    assert out["safe_to_link_public_ap20"] is False
    assert out["source_fragments"]==["ROOT","REG","CHECK","LIFE"]
    n=1
    # Deliberately break each critical operation and prove failure.
    for key,needle in CHECKS.items():
        altered=deepcopy(new)
        assert altered[key].count(needle)==1
        altered[key]=altered[key].replace(needle,needle.replace("#","#x",1))
        try:
            stage.validate(old,altered)
        except AssertionError:
            pass
        else:
            raise AssertionError(("source mutation accepted",key))
        n+=1
    # Removing a whole fragment is also forbidden.
    for key in CHECKS:
        altered=deepcopy(new)
        altered[key]=old[key]
        try:
            stage.validate(old,altered)
        except AssertionError:
            pass
        else:
            raise AssertionError(("unchanged v14 fragment accepted",key))
        n+=1
    # Order-independent second source generation must return byte-exact
    # identical texts. No file write or Lib assembly occurs here.
    before={k:sha256(new[k].encode("ascii")).hexdigest() for k in new}
    old2,new2=stage.generate()
    assert old2==old and new2==new
    assert before==out["source_sha256"]
    n+=1
    print("M19_P13_V15_IN_MEMORY_STAGE_TEST_PASS",n,flush=True)
    return n

if __name__=="__main__":
    run()
