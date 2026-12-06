#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-linked P19 OS FRAME; never substitute a binary-inferred body.

Preserve the authenticated original FRAME pack/lease and 68k ABI.
Replace ONLY the old time-critical active I2h Copper swap with the real
dual-UCL Intuition actions 3->4->5. This is a private one-way frame stage:
even a CPU-visible LOF returns D0=2, NEVER the public RC1.
"""
from pathlib import Path
from hashlib import sha1
from m19_s2f_clip_source import once

FRAME = "M19_S3A3_EXCLUSIVE_FRAME_MC68020.s"
FRAME_BLOB = "8517a9b94c536e112a86a78574f09cf60928c0ec"
LEASE = "M19_S3A3_EXCLUSIVE_LEASE_MC68020.s"
LEASE_BLOB = "bc732863228e5db6edc8dd3eb7df5b4f62f1c0c1"
SEQ = "M19_S3A3_OS_PUBLICATION_SEQ_MC68020.s"
SEQ_BLOB = "d8cfc9d6737fc708b0d13afa1a7a15541f95e019"
PUBLIC_LABEL = "AGSP_S3A3_FRAME"
PRIVATE_LABEL = "AGSP_S3A3_OS_FRAME"


def git_blob(data):
    return sha1(b"blob " + str(len(data)).encode() + b"\x00" + data).hexdigest()


def verified(root, name, expected):
    raw = (Path(root) / "src/native/m19_s3" / name).read_bytes()
    assert git_blob(raw) == expected, ("unverified native source", name)
    assert b"AGA_NATIVE_MIN_CPU: MC68020" in raw
    return raw.decode("ascii")


def frame_source(root):
    """Emit the SAME verified FRAME stack, packing, and guard, new OS exit."""
    s = verified(root, FRAME, FRAME_BLOB)
    s = once(s, PUBLIC_LABEL + ":\n", PRIVATE_LABEL + ":\n")
    s = once(
        s,
        "    cmpi.l #1,d0\n    bhi.w s3x_fr_no\n",
        "    ; A second call after the one-way OS handoff is unsafe.\n"
        "    tst.l d0\n    bne.w s3x_fr_no\n",
    )
    lo = s.index("s3x_fr_try:\n")
    hi = s.index("s3x_fr_unlock_quarantine:\n", lo)
    original = s[lo:hi]
    assert original.count("s3x_ow_swap_call") == 1
    assert original.count("S3X_READY(a4)") >= 3
    assert "i3c16_s3f_unlock" in original
    new = (
        "s3x_fr_try:\n"
        "    cmpi.l #3,S3X_READY(a4)\n"
        "    bne.w s3x_fr_unlock_no\n"
        "    ; Revalidate the exact producer before leaving Forbid.\n"
        "    bsr.l s3x_le_guard\n"
        "    cmpi.l #1,d0\n"
        "    bne.w s3x_fr_unlock\n"
        "    bsr.l i3c16_s3f_unlock\n"
        "    ; The OS 3/4/5 handoff never changes the front or gives RC1.\n"
        "    bsr.l AGSP_S3A3_OS_PUBLICATION_SEQ\n"
        "    bra.w s3x_fr_out\n"
    )
    s = s[:lo] + new + s[hi:]
    assert s.count(PRIVATE_LABEL + ":") == 1
    assert "s3x_ow_swap_call" not in s
    assert "AGSP_S3A3_OS_PUBLICATION_SEQ" in s
    assert "move.l #3,S3X_READY(a4)" in s
    assert "move.l #2,S3X_READY(a4)" in original
    assert "move.l #2,S3X_READY(a4)" in s  # consume before detached pack
    assert "move.l #1,S3X_READY(a4)" not in s
    assert "jsr -198(a6)" not in s and "jsr -210(a6)" not in s
    assert "moveq #0,d0\n    bra.s s3x_fr_out" not in s
    return s


def full_tail(root):
    """Return original lease, patched native FRAME and authored OS sequence."""
    lease = verified(root, LEASE, LEASE_BLOB)
    seq = verified(root, SEQ, SEQ_BLOB)
    frame = frame_source(root)
    assert "AGSP_S3A3_LEASE:" in lease
    assert "AGSP_S3A3_OS_PUBLICATION_SEQ:" in seq
    assert "AGSP_S3A3_OS_FRAME:" in frame
    # The P18 prefix already terminates with the legacy unindented
    # "even" symbol. An additional one would redefine that symbol in
    # VASM; the source SEQ itself contains an indented alignment directive.
    return "\n" + lease + "\n" + frame + "\n" + seq + "\n"
