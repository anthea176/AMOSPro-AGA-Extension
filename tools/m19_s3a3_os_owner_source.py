#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-linked, OPT-IN 84-byte UCL A+B/P2 owner storage for M19.

This is an actual OWNER/RETIRE source variant, NOT a stand-alone color probe.
The original qualified OWNER/RETIRE blobs and default production path remain
unaltered. Both transforms are unique anchored and require exact Git blobs.

84 bytes = existing UCL-A header12 + detached UCL-B header12 + P2 ctx60.
The root already owns the allocation through its S3X_PAIR+32 pointer.
Retirement REFUSES freeing if ANY B/P2 byte remains nonzero, including
an in-flight OS handoff. This does not yet create a B list, publish any
frame or prove DMA retirement; no public AMOS command is opted in here.
"""
from pathlib import Path
from hashlib import sha1
from m19_s2f_clip_source import once

OWNER="M19_S3A3_EXCLUSIVE_OWNER_MC68020.s"
RETIRE="M19_S3A3_EXCLUSIVE_RETIRE_MC68020.s"
GUARD="M19_S3A3_OS_SIDECAR_RETIRE_MC68020.s"
OWNER_BLOB="4afb73ae321fa5e45a7ec53ff6a2bc0fae1b59e3"
RETIRE_BLOB="0071a3c65f1cd80f05a064a56e4351794cb3498c"
GUARD_BLOB="c7aa247d234d726dded0f9a4a52c2f6548a111cd"
ALLOCATION=84
A_UCL=0
B_UCL=12
P2_CTX=24


def git_blob(data):
    return sha1(b"blob "+str(len(data)).encode()+b"\x00"+data).hexdigest()


def read_verified(root, name, blob):
    raw=(Path(root)/"src/native/m19_s3"/name).read_bytes()
    assert git_blob(raw)==blob, ("native source has changed",name)
    assert b"AGA_NATIVE_MIN_CPU: MC68020" in raw
    return raw.decode("ascii")


def owner_overlay(source):
    """Emit owner allocation matching retirement, no root-offset change."""
    assert "S3X_PAIR+32(a4)" in source
    source=once(source,
        "    movea.l 4.w,a6\n    moveq #12,d0\n"
        "    move.l #$10001,d1            ; MEMF_PUBLIC | MEMF_CLEAR\n",
        "    movea.l 4.w,a6\n    moveq #84,d0\n"
        "    move.l #$10001,d1            ; MEMF_PUBLIC | MEMF_CLEAR\n")
    source=once(source,
        "    move.l d0,S3X_PAIR+32(a4)\n    beq.w s3x_ow_clean\n"
        "    moveq #12,d1\n    bsr.w s3x_ow_new_span\n",
        "    move.l d0,S3X_PAIR+32(a4)\n    beq.w s3x_ow_clean\n"
        "    moveq #84,d1\n    bsr.w s3x_ow_new_span\n")
    source=once(source,
        "s3x_ow_clean_ucl:\n    move.l S3X_PAIR+32(a4),d0\n"
        "    beq.s s3x_ow_clean_receipt\n    movea.l d0,a1\n"
        "    moveq #12,d0\n",
        "s3x_ow_clean_ucl:\n    move.l S3X_PAIR+32(a4),d0\n"
        "    beq.s s3x_ow_clean_receipt\n    movea.l d0,a1\n"
        "    moveq #84,d0\n")
    assert source.count("moveq #84,")==3
    return source


def retire_overlay(flat, root):
    """Refuse to FreeCopList/FreeMem while B UCL or P2 ctx is live."""
    assert "s3r_ucl_guard:" in flat
    flat=once(flat,
        "s3r_free_header:\n    movea.l 32(a5),a1\n"
        "    moveq #12,d0\n    movea.l 4.w,a6\n    jsr -210(a6)\n",
        "s3r_free_header:\n    movea.l 32(a5),a1\n"
        "    moveq #84,d0\n    movea.l 4.w,a6\n    jsr -210(a6)\n")
    flat=once(flat,
        "s3r_ucl_guard:\n    move.l 32(a5),d0\n"
        "    beq.s s3r_ucl_yes\n    moveq #12,d1\n"
        "    bsr.w s3r_type\n    tst.l d0\n    beq.s s3r_ucl_no\n"
        "    movea.l 32(a5),a0\n    tst.l (a0)\n",
        "s3r_ucl_guard:\n    move.l 32(a5),d0\n"
        "    beq.s s3r_ucl_yes\n    moveq #84,d1\n"
        "    bsr.w s3r_type\n    tst.l d0\n    beq.s s3r_ucl_no\n"
        "    movea.l 32(a5),a0\n"
        "    bsr.w s3r_os_sidecar_empty\n"
        "    tst.l d0\n    beq.w s3r_ucl_no\n"
        "    movea.l 32(a5),a0\n    tst.l (a0)\n")
    guard=read_verified(root,GUARD,GUARD_BLOB)
    assert "s3r_os_sidecar_empty:" not in flat
    assert flat.count("s3r_ucl_guard:")==1
    assert flat.count("s3r_free_header:")==1
    return flat+"\n"+guard


def sources(source_root):
    root=Path(source_root)
    owner=read_verified(root,OWNER,OWNER_BLOB)
    retire=read_verified(root,RETIRE,RETIRE_BLOB)
    # Verify both authority anchors even when a caller provides flat source.
    assert "s3r_ucl_guard:" in retire and "s3r_free_header:" in retire
    new_owner=owner_overlay(owner)
    assert new_owner!=owner
    assert len(new_owner)==len(owner)
    return new_owner


def opt_in_backend_flat(source_root):
    """Return all three backend variants' common native body, changed only
    for explicit owner sidecar mode. No authorizing Gate A/public activation."""
    import m19_s3a3_backend_source as base
    root=Path(source_root)
    flat=base.flatten(root/"src/native/m19_s3")
    result=retire_overlay(flat,root)
    assert result!=flat
    return result
