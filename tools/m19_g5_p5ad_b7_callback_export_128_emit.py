#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5ad: append-only, relocation-independent private B7 P5I export.

The source-authenticated P5i callback already exists in the BOBS unit.
This tiny getter RETURNS its real relocated address in A0. It neither
starts a frame nor draws/opens/closes any screen. No new public token.
A future Open-chain caller must separately prove AP20 call sequencing;
the getter alone DOES NOT bridge public Open to P5aa.
"""
from __future__ import annotations

from hashlib import sha256
from struct import unpack_from

from m68k_emit import Code
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from m19_g5_b7_128_painter_bridge_emit import emit as emit_b7
from m19_g5_p5k_public_compat_128_emit import MARKER, PROLOGUE

ENTRY = "p5ad_export_original_p5i_b7_callback_entry"
CALLBACK = "p5i_b7_callback_entry"
# Source P5j/B7 group includes the V2 dispatcher already.
B7_GROUP_PREFIX_BYTES = 63342
GETTER_BYTES = 10
BODY = bytes.fromhex("760174004e75")   # D3=1,D2=0,RTS
assert len(DISPATCH_V2) == 34


def emit(base: tuple[bytes, dict]) -> tuple[bytes, dict[str, int], dict]:
    """Accept ONLY the source-built P4b native group and source symbols."""
    original, labels, receipt = emit_b7(base=base)
    if (len(base[0]) != B7_GROUP_PREFIX_BYTES or
            not base[0].startswith(DISPATCH_V2) or
            not original.startswith(base[0]) or
            len(original) >= MAX_UNIT_BYTES):
        raise ValueError("G5-P5ad unexpected P4b/B7 production source")
    cb = labels[CALLBACK]
    if (cb != B7_GROUP_PREFIX_BYTES + 4 or
            original[cb-4:cb] != MARKER.to_bytes(4, "big") or
            original[cb:cb+4] != PROLOGUE.to_bytes(4, "big")):
        raise ValueError("G5-P5ad original P5I! B7 signature not source-exact")
    c = Code()
    c.raw(original.hex())
    c.labels.update(labels)
    c.label(ENTRY)
    c.lea(0, CALLBACK)  # LEA (d16,PC),A0: relocation-independent source label
    c.raw(BODY.hex())
    native = c.out()
    getter_at = c.labels[ENTRY]
    if (native[:getter_at] != original or
            len(native) - getter_at != GETTER_BYTES or
            len(native) > MAX_UNIT_BYTES or getter_at % 2):
        raise ValueError("G5-P5ad appended callback exporter mutated old B7 bytes")
    displacement = unpack_from(">h", native, getter_at+2)[0]
    if (native[getter_at:getter_at+2] != bytes.fromhex("41fa") or
            native[getter_at+4:getter_at+10] != BODY or
            getter_at+4+displacement != cb or
            not -32768 <= displacement <= 32767):
        raise ValueError("G5-P5ad callback PC-relative LEA was not exact")
    # RBSR offsets reference native code AFTER the V2 dispatcher. Source
    # symbols from P4b/P5j are already group-relative, so subtract 34.
    stub_offset = getter_at - len(DISPATCH_V2)
    if not (0 <= stub_offset < 65536 and stub_offset % 2 == 0):
        raise ValueError("G5-P5ad RBSR offset outside unsigned 16-bit")
    return native, c.labels, dict(
        sha256=sha256(native).hexdigest(),
        source_b7_sha256=receipt["native_sha256"],
        prefix_sha256=sha256(original).hexdigest(),
        native_bytes=len(native), source_bytes=len(original),
        appended_bytes=GETTER_BYTES,
        callback_group_offset=cb, getter_group_offset=getter_at,
        getter_rbsr_unsigned_offset=stub_offset,
        pc_relative_displacement=displacement,
        api="PRIVATE A0=actual relocated B7/P5I callback, D3=1 D2=0",
        ownership="no Screen/DMA/End state changed",
        public_open="NOT REBOUND", installable=False,
    )
