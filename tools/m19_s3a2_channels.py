#!/usr/bin/env python3
"""Independent policy oracle for S3a.2 P1; no OS proof is fabricated."""
from m19_s3a1_channels import Record, WIDTHS, layouts as old_layouts

CHANNELS = (2, 3, 4, 5, 6, 7, 1)
ROOT_BYTES, RECORD_BYTES, RECORD_BASE = 1648, 228, 52
POINTER_PROOF = 15


def members(channel, kind):
    return {channel} if kind == 2 else {channel, channel + 1}


def palette_base(channel, kind):
    if channel not in CHANNELS or kind not in (2, 4):
        return -1
    if kind == 4:
        return 17 if channel % 2 == 0 else -1
    return 17 + 2 * (channel & ~1)


def count(records):
    return sum(r is not None for r in records)


def owned(records):
    return sum(1 << ch for r in records if r is not None
               for ch in members(r.channel, r.kind))


def plan(records, n, kind, layer, reserved, pairs, width, ident, proof):
    if (len(records) != 7 or not 0 <= n <= 7 or kind not in (2, 4)
            or layer not in (0, 1, 2, 3) or not 0 <= reserved <= 255
            or not 0 <= pairs <= 15 or width not in WIDTHS
            or not 1 <= ident <= 64 or not 0 <= proof <= 15):
        return -2
    seen, used, widths = set(), set(), set()
    for ch, r in zip(CHANNELS, records):
        if r is None:
            continue
        if (r.channel != ch or not 1 <= r.ident <= 64 or r.ident in seen
                or r.width not in WIDTHS or r.state != 31
                or palette_base(ch, r.kind) < 0):
            return -2
        own = members(ch, r.kind)
        if used.intersection(own):
            return -2
        used.update(own)
        seen.add(r.ident)
        widths.add(r.width)
    os_used = {ch for ch in range(8) if reserved & (1 << ch)}
    if len(seen) != n or len(widths) > 1 or not used.issubset(os_used):
        return -2
    if 1 in used and (proof != POINTER_PROOF or 0 not in os_used):
        return -2
    if ident in seen or (widths and width not in widths):
        return -1
    for ch in CHANNELS[:-1]:
        if layer and ch // 2 != layer:
            continue
        if not pairs & (1 << (ch // 2 - 1)):
            continue
        if palette_base(ch, kind) < 0:
            continue
        if not members(ch, kind) & os_used:
            return ch
    if (kind == 2 and layer == 0 and proof == POINTER_PROOF
            and pairs & 8 and 0 in os_used and 1 not in os_used):
        return 1
    return -1


def layouts(width=16):
    for old in old_layouts(width):
        yield old + (None,)
        yield old + (Record(1, 1, 2, width),)
