#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P20: assemble historical checked+logical+public-low transaction on P19 OS FRAME.

Source-only composition. Never substitute bytes from a disassembled Lib.
The verified P19 engine already owns backend/lease/FRAME and OS handoff.
We add the ACTUAL 68k checked request, palette/cache/geometry, LOGICAL
and public low-command adapter. Every link target is resolved in one LIFE.
A CPU LOF witness (D0=2) MUST NOT cause the historical logical RC1 commit:
quarantine instead, retaining both UCL and all four CHIP streams.
The public AMOS token table remains unchanged until command ABI mapping is
complete. Not installable and no stdout claim of Runtime success.
"""
from pathlib import Path
from hashlib import sha1
from m19_s2f_clip_source import once

import m19_s3a3_checked_source as checked
import m19_s3a3_logical_source as logical
import m19_s3a3_public_mode_source as public

CHECKED = "M19_S3A3_EXCLUSIVE_CHECKED_MC68020.s"
CHECKED_BLOB = "07a5898dfb62aa64fc73ad0615cd1dbaebfb35a3"
LOGICAL = "M19_S3A3_EXCLUSIVE_LOGICAL_MC68020.s"
LOGICAL_BLOB = "f738dc74615816bf644ea49f6cd4781ca06fad37"
PUBLIC_LOW = "M19_S3A3_PUBLIC_LOW_MC68020.s"
PUBLIC_LOW_BLOB = "c5cf8ac7c1eaeb35b1e5d98c9ae85aa7e00c5d2a"
OS_FRAME = "AGSP_S3A3_OS_FRAME"
OLD_FRAME = "AGSP_S3A3_FRAME"


def verified(path, expected):
    p=Path(path)
    raw=p.read_bytes()
    blob=sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest()
    assert blob==expected, ("source changed",str(p),blob)
    assert b"AGA_NATIVE_MIN_CPU: MC68020" in raw
    return raw.decode("ascii")


def full_life_with_logical(source, p19_life):
    """Run the original vetted logical source transformer against P19 LIFE.

    Never override the on-disk files or mutate the checked emitter itself.
    Re-use precisely its source transforms and source-proven native code;
    replace only its checked initial source prefix, with try/finally.
    """
    source=Path(source)
    assert source.name=="m19_s3" and source.parent.name=="native"
    root=source.parents[2]
    ck=verified(source/CHECKED,CHECKED_BLOB)
    verified(source/LOGICAL,LOGICAL_BLOB)
    prefix=p19_life+"\n"+ck+"\n"+checked.cache_source(source)
    original_checked=checked.life_source
    try:
        checked.life_source=lambda native: (
            prefix if Path(native).resolve()==source.resolve()
            else (_ for _ in ()).throw(AssertionError("foreign native root"))
        )
        logical_life=logical.life_source(source)
    finally:
        checked.life_source=original_checked

    assert logical_life.count("AGSP_S3A3_LOGICAL:")==1
    assert logical_life.count("AGSP_S3A3_CHECKED:")==1
    assert logical_life.count(OS_FRAME+":")==1
    assert OLD_FRAME+":" not in logical_life
    # The historical source still calls the detached I2h FRAME.
    # Route only that exact call to the native OS path built in P19.
    # Exactly three real FRAME users: checked action0, checked action1,
    # and logical packing. Every one must use OS FRAME; never silently
    # retain a hidden legacy I2h active-raster caller.
    old_call="    bsr.l AGSP_S3A3_FRAME\n"
    new_call="    bsr.l AGSP_S3A3_OS_FRAME\n"
    assert logical_life.count(old_call)==3
    logical_life=logical_life.replace(old_call,new_call)
    assert logical_life.count(new_call)==3
    assert old_call not in logical_life
    # D0=2 is a *CPU LOF observation*, NOT DMA adoption. It must not
    # enter the old "discard packed B" branch after the OS has selected
    # a new UCopList; doing so could permit reuse of a live DMA source.
    logical_life=once(logical_life,
                      "    cmpi.l #1,d0\n    bne.w s3x_lr_discard\n",
                      "    cmpi.l #2,d0\n    beq.w s3x_lr_pending\n"
                      "    cmpi.l #1,d0\n    bne.w s3x_lr_discard\n")
    assert logical_life.count("bsr.l "+OS_FRAME)==3
    assert logical_life.count("    cmpi.l #2,d0\n    beq.w s3x_lr_pending\n")==1
    assert "s3x_lr_commit:" in logical_life
    assert "s3x_lr_pending:" in logical_life
    assert "s3x_lr_live_guard:" in logical_life
    return logical_life


def public_low_source(source):
    source=Path(source)
    s=verified(source/PUBLIC_LOW,PUBLIC_LOW_BLOB)
    assert "s3xp_low:" in s and "S3XP_CHECKED" in s and "S3XP_OWNER" in s
    assert "AGSP_S3A3_FRAME" not in s
    assert "AGSP_S3A3_LOGICAL" not in s
    return s


def full_life_with_low(source,p19_life):
    """Append the real public low adapter after the checked/LOGICAL service.

    Its exact out-of-unit callable entry can be linked later by the
    public parser/selector. Currently S3XP_CHECKED and S3XP_OWNER are
    local branch aliases that must be resolved at assembly time; cannot
    simply append raw low source to the same unit without those aliases.
    """
    s=full_life_with_logical(source,p19_life)
    low=public_low_source(source)
    # AGA compiler public low adapter references these external links;
    # all targets here are now in this LIFE unit.
    aliases=(
        "\nS3XP_CHECKED equ AGSP_S3A3_CHECKED\n"
        "S3XP_OWNER equ AGSP_S3A3_OWNER\n"
    )
    assert "S3XP_CHECKED equ" not in s
    assert "S3XP_OWNER equ" not in s
    # Use original low entry as authored; it is deliberately not yet a
    # public ABI-facing command function (requires checked AMOS borrowing).
    s+="\n"+aliases+"\n"+low+"\n"
    assert s.count("s3xp_low:")==1
    return s
