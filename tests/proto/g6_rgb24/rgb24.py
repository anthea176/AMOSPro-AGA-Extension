"""Offline G6 RGB24 model. No MMIO, no OS list writes or AMOS tokens."""
from dataclasses import dataclass
from struct import iter_unpack, pack

from m19_g6_ucopins_palette_oracle import CEND, COP_MAX, potential_sprite_pens

END = 0xfffffffe
BPLCON3 = 0x106
BPLCON4 = 0x10c


@dataclass(frozen=True)
class Context:
    bpl3: int
    bpl4: int


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def field(data):
    """Read one bounded big-endian field through its first hardware CEND."""
    require(0 < len(data) <= 8192*4 and len(data) % 4 == 0, "bad field length")
    words = []
    for word, in iter_unpack(">I", data):
        words.append(word)
        if word == END:
            return tuple(words)
        reg, val = word >> 16, word & 65535
        if reg & 1:
            require(val == 0xfffe, "SKIP or unsupported WAIT mask")
        else:
            require(0x80 <= reg <= 0x1fe and reg not in (0x88, 0x8a),
                    "unsupported register or jump")
    raise ValueError("missing hardware CEND")


def context(words, position):
    """Last explicit register writes *before* one instruction in this field."""
    require(0 <= position < len(words), "outside field")
    regs = {}
    for w in words[:position]:
        if w >> 16 in (BPLCON3, BPLCON4):
            regs[w >> 16] = w & 65535
    require(len(regs) == 2, "unknown BPLCON3/4")
    return Context(regs[BPLCON3], regs[BPLCON4])


def moves(ctx, pen, rgb):
    require(isinstance(ctx, Context) and 0 <= ctx.bpl3 <= 65535
            and 0 <= ctx.bpl4 <= 65535, "unknown context")
    require(0 <= pen < 256 and 0 <= rgb <= 0xffffff, "invalid palette argument")
    # Conservative prototype: reserve every simple channel, including OS pointer.
    require(pen not in potential_sprite_pens(ctx.bpl4, tuple(range(8))),
            "possible simple Sprite collision")
    select = (ctx.bpl3 & 0x1dff) | ((pen >> 5) << 13)
    reg = 0x180 + 2*(pen & 31)
    r, g, b = rgb.to_bytes(3, 'big')
    high = ((r >> 4) << 8) | (g & 0xf0) | (b >> 4)
    low = ((r & 15) << 8) | ((g & 15) << 4) | (b & 15)
    return ((BPLCON3, select), (reg, high), (BPLCON3, select | 512),
            (reg, low), (BPLCON3, ctx.bpl3))


def append_after_wait(payload, ctx, pen, rgb, height):
    """Immutable private staging buffer. Caller owns the earlier, validated prefix."""
    require(type(payload) is bytes and len(payload) % 6 == 0, "torn input")
    count = len(payload)//6
    require(2 <= count <= COP_MAX-1-5, "no room for five MOVEs and reserve")
    wait, end = iter_unpack(">HHH", payload[-12:])
    op, y, x = wait
    require(end == CEND and op == 1 and y < height and x <= 222 and not x & 1,
            "expected WAIT and CEND")
    batch = b''.join(pack(">HHH", 0, reg, val) for reg, val in moves(ctx, pen, rgb))
    return payload[:-6] + batch + payload[-6:]


def verify_merge(data, wait_index, wait, expected, pen, rgb):
    """Validate a captured group at an explicit WAIT, with no search past a mismatch."""
    words = field(data)
    i = wait_index + 1
    require(0 <= wait_index and i+5 < len(words) and words[wait_index] == wait and wait & 0x10000,
            "missing WAIT or incomplete group")
    require(context(words, i) == expected, "register state changed after rebuild")
    group = tuple(reg << 16 | val for reg, val in moves(expected, pen, rgb))
    require(words[i:i+5] == group, "interrupted or changed RGB24 group")
    return words[wait_index] >> 16


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    p = argparse.ArgumentParser(description="Check one RGB24 group in a raw Copper field")
    p.add_argument("field", type=Path)
    for name in ("wait_index", "wait", "bpl3", "bpl4", "pen", "rgb"):
        p.add_argument(name, type=lambda s: int(s, 0))
    a = p.parse_args()
    try:
        w = verify_merge(a.field.read_bytes(), a.wait_index, a.wait, Context(a.bpl3, a.bpl4),
                         a.pen, a.rgb)
    except (ValueError, OSError) as exc:
        p.error(str(exc))
    print(f"Contiguous RGB24 group after WAIT ${w:04X}, BPLCON3 restored")
