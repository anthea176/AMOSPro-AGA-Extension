#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P12 source provenance and migration blocker tests.

This static audit must REFUSE AP20 integration while historical v14
checkpoint/dispatch remains in the source path. No new Lib generated.
"""
from pathlib import Path
import m19_s3a3_v15_consumer_gate as gate

REPO=Path(__file__).resolve().parents[1]

def expects_refusal(sources):
    try:
        gate.inspect(sources)
    except (AssertionError,ValueError,UnicodeDecodeError):
        return True
    return False

def run():
    originals={p:(REPO/p).read_bytes() for p in gate.SHA}
    good=gate.inspect(originals)
    assert good["source_emitted_v15_fragments_checked"]==6
    assert good["source_provenance_matches"]==len(gate.SHA)
    assert good["new_owner_root_offset"]==2076
    assert good["named_bytes"]==2136
    assert good["private_owner_fragment_consistent"]
    assert good["v14_checkpoint_still_linked_in_historical_dispatch"]
    for forbidden in ("active_ap20_migration_completed",
                      "p2_dma_retirement_authorized",
                      "v15_safe_to_link_ap20",
                      "v15_safe_to_release_dma_resources"):
        assert good[forbidden] is False,forbidden
    n=1
    # Every EXACT parent source remains provenance-protected.
    for p,raw in originals.items():
        broken=dict(originals)
        broken[p]=raw+b"\n; injected mismatch\n"
        assert expects_refusal(broken),("unprotected source",p)
        n+=1
    # Even if the source manifest is intentionally updated to a changed
    # blob, the semantic gate rejects incompatible layouts/handoffs.
    mutations=(
      ("src/native/m19_s3/M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s",
       b"P5_SLOT     equ 2076",b"P5_SLOT     equ 2072"),
      ("src/native/m19_s3/M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s",
       b"P5_TAG      equ $000f0858",b"P5_TAG      equ $000e0854"),
      ("src/native/m19_s3/M19_S3A3_FIRST_LOW_UCL_CANCEL_MC68020.s",
       b'    include "M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s"',
       b'    include "M19_S3A3_FIRST_LOW_OS_BRIDGE_MC68020.s"'),
      ("src/native/m19_s3/M19_S3A3_FIRST_LOW_LOF_WITNESS_MC68020.s",
       b'    include "M19_S3A3_FIRST_LOW_UCL_CANCEL_MC68020.s"',
       b'    include "M19_S3A3_HANDOFF_P2_MC68020.s"'),
      ("src/native/m19_s3/M19_S3A3_FIRST_LOW_OS_BRIDGE_MC68020.s",
       b'    include "M19_S3A3_HANDOFF_P2_MC68020.s"',
       b'    include "M19_S3A3_EXCLUSIVE_ROOT_MC68020.s"'),
      ("tools/m19_s3a3_v14_checkpoint.py",
       b"import m19_s3a3_slot0_source as v14",
       b"import m19_s3a3_v15_root_source as v14"),
      ("tools/m19_s3a3_dispatch_source.py",
       b"from m19_s3a3_v14_checkpoint import with_schema",
       b"from m19_s3a3_v15_root_source import with_schema"),
      ("src/native/m19_s3/M19_S3A3_HANDOFF_P2_MC68020.s",
       b"P2_RETIRE:",b"P2_NOT_RETIRE:"),
    )
    for p,old,new in mutations:
        raw=originals[p]
        assert raw.count(old)==1,(p,old)
        changed=dict(originals)
        changed[p]=raw.replace(old,new)
        before=gate.SHA[p]
        gate.SHA[p]=gate.git_blob(changed[p])
        try:
            assert expects_refusal(changed),("semantic migration not rejected",p)
        finally:
            gate.SHA[p]=before
        n+=1
    assert gate.audit()==good,"nondeterministic source gate"
    print("M19_P12_V15_CONSUMER_PREFLIGHT_TEST_PASS",n,flush=True)
    print("M19_P12_AP20_GATE_BLOCKED_NO_DMA_RELEASE")

if __name__=="__main__":
    run()
