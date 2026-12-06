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

STAGE="M19_S3A3_OS_DETACHED_UCL_MC68020.s"
STAGE_BLOB="ed07090ba1fc409afb75ffc858b6a206840e98ba"
REQUEST="M19_S3A3_OS_FIRST_REQUEST_MC68020.s"
REQUEST_BLOB="2cfb8107f37eee14978dfa4fd61e168ff5a1acf5"
CONFIRM="M19_S3A3_OS_LOF_CONFIRM_MC68020.s"
CONFIRM_BLOB="08c0d3e9a899e555968cbbfec748850ac3f587ab"
BRIDGE="M19_S3A3_FIRST_LOW_OS_BRIDGE_MC68020.s"
BRIDGE_BLOB="4a7c8d9264ab1951828ac7dde8ed5882324bcc71"
P2_BLOB="9f832fdec3d25b79dd1e5baf8c0f9981cdd88ed6"


def owner_os_build_overlay(original):
    """Private action3 creates B list; no public call and no selected LOF edit."""
    s=owner_overlay(original)
    s=once(s,
        "    move.l d0,d4\n    cmpi.l #2,d4\n    bhi.w s3x_ow_no\n",
        "    move.l d0,d4\n    cmpi.l #3,d4\n"
        "    beq.w s3x_ow_os_build\n    cmpi.l #2,d4\n    bhi.w s3x_ow_no\n")
    s=once(s,
        "s3x_ow_yes:\n    moveq #1,d0\n    bra.s s3x_ow_out\n",
        "s3x_ow_os_build:\n"
        "    bsr.l AGSP_S3A3_OS_BUILD_DETACHED_UCL\n"
        "    bra.w s3x_ow_out\n"
        "s3x_ow_yes:\n    moveq #1,d0\n    bra.s s3x_ow_out\n")
    s=once(s,
        "    tst.l S3X_ALLOC_JOURNAL(a4)\n"
        "    bmi.w s3x_ow_pending\n"
        "    tst.l d4\n"
        "    bne.w s3x_ow_retirement\n",
        "    tst.l S3X_ALLOC_JOURNAL(a4)\n"
        "    bmi.w s3x_ow_pending\n"
        "    tst.l d4\n"
        "    beq.w s3x_ow_new_first\n"
        "    ; Do not detach current A or free while B/P2 is retained.\n"
        "    move.l S3X_PAIR+32(a4),d0\n"
        "    beq.w s3x_ow_retirement\n"
        "    moveq #84,d1\n"
        "    bsr.w s3x_ow_new_span\n"
        "    tst.l d0\n"
        "    beq.w s3x_ow_pending\n"
        "    movea.l S3X_PAIR+32(a4),a0\n"
        "    bsr.l i3c16_s3r_os_sidecar_empty\n"
        "    tst.l d0\n"
        "    beq.w s3x_ow_pending\n"
        "    bra.w s3x_ow_retirement\n"
        "s3x_ow_new_first:\n")
    s=once(s,
        "    cmpi.l #3,d4\n    beq.w s3x_ow_os_build\n    cmpi.l #2,d4\n",
        "    cmpi.l #3,d4\n    beq.w s3x_ow_os_build\n"
        "    cmpi.l #4,d4\n    beq.w s3x_ow_os_request\n"
        "    cmpi.l #2,d4\n")
    s=once(s,
        "s3x_ow_os_build:\n    bsr.l AGSP_S3A3_OS_BUILD_DETACHED_UCL\n"
        "    bra.w s3x_ow_out\n",
        "s3x_ow_os_build:\n    bsr.l AGSP_S3A3_OS_BUILD_DETACHED_UCL\n"
        "    bra.w s3x_ow_out\n"
        "s3x_ow_os_request:\n    bsr.l AGSP_S3A3_OS_FIRST_REQUEST\n"
        "    bra.w s3x_ow_out\n")
    # Action5 is read-only CPU Copper confirmation after the OS handoff.
    # It MUST be reachable despite the intentional sticky post-request journal;
    # neither successful LOF observation nor request ACK clears that journal.
    s=once(s,
        "    cmpi.l #4,d4\n    beq.w s3x_ow_os_request\n"
        "    cmpi.l #2,d4\n",
        "    cmpi.l #4,d4\n    beq.w s3x_ow_os_request\n"
        "    cmpi.l #5,d4\n    beq.w s3x_ow_os_confirm\n"
        "    cmpi.l #2,d4\n")
    s=once(s,
        "    tst.l S3X_ALLOC_JOURNAL(a4)\n"
        "    bmi.w s3x_ow_pending\n"
        "    tst.l d4\n"
        "    beq.w s3x_ow_new_first\n",
        "    cmpi.l #5,d4\n    beq.w s3x_ow_os_confirm\n"
        "    tst.l S3X_ALLOC_JOURNAL(a4)\n"
        "    bmi.w s3x_ow_pending\n"
        "    tst.l d4\n"
        "    beq.w s3x_ow_new_first\n")
    s=once(s,
        "s3x_ow_os_request:\n    bsr.l AGSP_S3A3_OS_FIRST_REQUEST\n"
        "    bra.w s3x_ow_out\n",
        "s3x_ow_os_request:\n    bsr.l AGSP_S3A3_OS_FIRST_REQUEST\n"
        "    bra.w s3x_ow_out\n"
        "s3x_ow_os_confirm:\n"
        "    cmpi.l #1,d2\n"
        "    bne.w s3x_ow_no\n"
        "    movea.l a0,a4\n"
        "    move.l d1,d7\n"
        "    move.l d3,d5\n"
        "    moveq #5,d4\n"
        "    bsr.w s3x_ow_owner\n"
        "    tst.l d0\n"
        "    beq.w s3x_ow_no\n"
        "    move.l S3X_PAIR+32(a4),d0\n"
        "    beq.w s3x_ow_pending\n"
        "    moveq #84,d1\n"
        "    bsr.w s3x_ow_new_span\n"
        "    tst.l d0\n"
        "    beq.w s3x_ow_pending\n"
        "    movea.l S3X_PAIR+32(a4),a0\n"
        "    lea 24(a0),a0\n"
        "    movea.l S3X_RESERVED(a4),a1\n"
        "    bsr.l AGSP_S3A3_OS_LOF_CONFIRM\n"
        "    cmpi.l #-211,d0\n"
        "    beq.w s3x_ow_pending\n"
        "    bra.w s3x_ow_out\n")
    assert s.count("s3x_ow_os_build:")==1
    assert s.count("AGSP_S3A3_OS_BUILD_DETACHED_UCL")==1
    return s


def engine_life_source(source_root):
    """Real alternative private engine code, linked as ONE MC68020 module.

    Authoritative original owner/backend/retirement stay byte-identical.
    This source is not an installable AP20 unit, and action3 has no
    public caller until explicit owner/borrow + handoff qualification.
    """
    import m19_s3a3_backend_source as base
    root=Path(source_root)
    prefix=root/"src/native/m19_s3"
    owner=read_verified(root,OWNER,OWNER_BLOB)
    stage=read_verified(root,STAGE,STAGE_BLOB)
    request=read_verified(root,REQUEST,REQUEST_BLOB)
    confirm=read_verified(root,CONFIRM,CONFIRM_BLOB)
    bridge=read_verified(root,BRIDGE,BRIDGE_BLOB)
    read_verified(root,"M19_S3A3_HANDOFF_P2_MC68020.s",P2_BLOB)
    assert "AGSP_S3A3_OS_BUILD_DETACHED_UCL:" in stage
    assert "AGSP_S3A3_OS_FIRST_REQUEST:" in request
    assert "P4_BIND:" in bridge and "P4_REQUEST:" in bridge
    body=opt_in_backend_flat(root)
    return (
        read_verified(root,"M19_S3A3_EXCLUSIVE_ROOT_MC68020.s",
                      "c8c6b6ce12a876c71da27bcc63f6e2373090726f")+
        "\nS3X_SLOT0 equ 1848\nS3X_SLOT0_BYTES equ 228\nS3X_ROOT_BYTES equ 2076\n"+
        "\n"+(prefix/"M19_S3A3_EXCLUSIVE_BACKEND_DISPATCH_MC68020.s").read_text(encoding="ascii")+
        "".join(base.variant(body,w) for w in (16,32,64))+
        "\n"+(prefix/"M19_S3A3_DETACHED_BANKS_MC68020.s").read_text(encoding="ascii")+
        "\n"+owner_os_build_overlay(owner)+
        "\n"+stage+
        "\n"+request+
        "\n"+confirm+
        "\n"+bridge+
        "\neven\n"
    )
