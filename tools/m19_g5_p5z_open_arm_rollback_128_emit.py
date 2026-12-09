#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5z post-P5s Open ARM and guarded rollback, RAM-only, NOT public.

Exact source parent G5-P5y 128-Bob Close (native group294). Call this
private adapter ONLY after source ORIGINAL AGA Screen Open + P5s
completed Open (P5r owns End). P5tb ARM is in the SAME AP20 group.
If ARM fails, invoke the byte-exact P5t-a guarded Close in the SAME group;
P5t-a itself authenticates P5r owner/epoch/End/B5, and refuses BUSY,
forged/stale callbacks or OS Safe/Disp timeout without freeing resources.
P5s has independent rollback for its own earlier allocation failure.

This does not call original public Open or bridge the source P5s group292:
that cross-unit link is still UNRESOLVED; never publish/activate the HUNK.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import Code,D
from m19_g5_p5y_public_close_128_emit import emit as emit_p5y
from m19_g5_p5tb_dirty_ready_end_128_emit import ARM
from m19_g5_p5t_private_close_split_128_emit import ENTRY as FALLBACK_CLOSE

P5Y_SOURCE_BLOB="189914b56e97df21ba4acb0236348184f7761382"
P5Y_NATIVE_SHA256="423bd589f7ab4667355f68aa3cf3925a63eea188058acbe4f6dd91df325deb49"
P5Y_NATIVE_BYTES=5352
ENTRY="p5z_after_source_p5s_open_arm_or_rollback_128_entry"


def emit()->tuple[bytes,dict[str,int],dict]:
    path=Path(__file__).with_name("m19_g5_p5y_public_close_128_emit.py")
    raw=path.read_bytes()
    blob=sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if blob!=P5Y_SOURCE_BLOB:
        raise ValueError(f"G5-P5z P5y exact Git source drift: {blob}")
    prefix,labels,_=emit_p5y()
    if (len(prefix)!=P5Y_NATIVE_BYTES or
            sha256(prefix).hexdigest()!=P5Y_NATIVE_SHA256 or
            ARM not in labels or FALLBACK_CLOSE not in labels or
            labels[FALLBACK_CLOSE]!=0):
        raise ValueError("G5-P5z P5y/P5tb native prefix or Close source drift")

    c=Code();c.raw(prefix.hex());c.labels.update(labels)
    B,L=c.branch,c.label
    L(ENTRY)
    c.raw("48e7fffe") # Preserve caller D0-D7/A0-A6, numeric D2/D3 only.
    # After P5s has completed source P5k/B8/P5r: the exact P5tb ARM
    # verifies original callback pair, source B7, B5 IDLE and epoch.
    B(1,ARM)
    c.tst(D(3));B(6,"p5z_arm_success")
    # ARM refused. The existing byte-exact P5t-a Close may safely
    # retire the P5r-owned screen. It authenticates ownership and will
    # refuse BUSY, unknown/stale End or Safe/Disp timeout. No forced
    # original AGA End or OS Close is used here.
    B(1,FALLBACK_CLOSE)
    # Even successful rollback is an OPEN FAILURE, not numeric success.
    L("p5z_arm_refuse")
    c.raw("4cdf7fff760074004e75")
    L("p5z_arm_success")
    c.raw("4cdf7fff760174004e75")

    native=c.out()
    assert native.startswith(prefix) and c.labels[ENTRY]==len(prefix)
    assert c.labels[FALLBACK_CLOSE]==0
    assert len(native)%2==0 and len(native)<32766
    return native,c.labels,dict(
        p5y_source_git_blob=blob,
        p5y_native_sha256=P5Y_NATIVE_SHA256,
        sha256=sha256(native).hexdigest(),
        native_bytes=len(native),added_bytes=len(native)-len(prefix),
        entry_offset=c.labels[ENTRY],
        objects=128,snapshots=2,
        success="SOURCE P5s ALREADY OPEN; P5tb ARM now owns End",
        arm_failure="CALL byte-exact P5t-a guarded Close; refuse if unsafe",
        return_value="D2=0 D3=1 only ARM success, 0 even after rollback",
        abi="all D/A preserved except D2/D3 numeric return; A3 unchanged",
        public="PRIVATE AFTER P5s; original public Open still UNBOUND",
        installable=False,
        gates="MC68020 CPU/AP20 targeted; Runtime B/Compiler C/DMA D not executed")


if __name__=="__main__":
    print("G5_P5Z_128_POST_OPEN_ARM_ROLLBACK_MC68020_SOURCE",emit()[2],flush=True)
