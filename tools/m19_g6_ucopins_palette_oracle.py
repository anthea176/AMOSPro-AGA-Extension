#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Read-only design oracle for the extension-owned G6 intermediate CopIns.

This Python file is NOT native code and never authorizes Sprite activity.
The real extension uses MC68020+; the oracle checks an immutable copy of
the source-produced UCopIns/CopList metadata, not AmigaOS ownership or DMA.
A valid user program is not proof of a conflict-free OS Copper merge.
"""
from dataclasses import dataclass
from struct import unpack_from
from typing import Optional, Tuple


COPINS_BYTES = 6
COP_MAX = 1024
MOVE_MIN = 0x180
MOVE_MAX = 0x1BE
CEND = (1, 10000, 255)


class InvalidIntermediate(ValueError):
    """The snapshot violates the private G6 producer's documented format."""


@dataclass(frozen=True)
class IntermediateSnapshot:
    # Fields model the exact UCopList/CopList offsets used by R18 and G6.
    viewport_ucopins: int
    ucoplist: int
    ucl_first: int
    ucl_current: int
    coplist: int
    copins: int
    cursor: int
    count: int
    max_count: int
    payload: bytes
    sealed: bool


@dataclass(frozen=True)
class UserMove:
    raster_v: int
    raster_h: int
    color_register: int
    rgb4: int


@dataclass(frozen=True)
class ParsedIntermediate:
    moves: Tuple[UserMove, ...]
    waits: Tuple[Tuple[int, int], ...]
    count: int


@dataclass(frozen=True)
class PaletteAssessment:
    verdict: str
    affected_indices: Tuple[int, ...]
    sprite_indices: Tuple[int, ...]
    overlap: Tuple[int, ...]
    reason: str


def decode_intermediate(snapshot: IntermediateSnapshot) -> ParsedIntermediate:
    """Validate extension-produced 6-byte commands and reject torn snapshots.

    Caller must provide a stable byte snapshot taken through a separately
    proven acquisition/lifetime protocol. This function provides neither.
    """
    s = snapshot
    for ptr in (s.viewport_ucopins, s.ucoplist, s.ucl_first,
                s.ucl_current, s.coplist, s.copins, s.cursor):
        if not isinstance(ptr, int) or ptr <= 0 or ptr > 0xFFFFFFFE or ptr & 1:
            raise InvalidIntermediate("invalid or odd structure pointer")
    if s.viewport_ucopins != s.ucoplist:
        raise InvalidIntermediate("ViewPort.UCopIns changed")
    if (s.ucl_first, s.ucl_current) != (s.coplist, s.coplist):
        raise InvalidIntermediate("UCopList does not own current CopList")
    if s.max_count != COP_MAX or not (2 <= s.count <= 1023):
        raise InvalidIntermediate("unexpected Count/MaxCount")
    expected_cursor = s.copins + COPINS_BYTES * s.count
    if expected_cursor > 0xFFFFFFFF or s.cursor != expected_cursor:
        raise InvalidIntermediate("CopPtr not at Count * 6")
    if not s.sealed:
        raise InvalidIntermediate("unsealed Copper program")
    if len(s.payload) != COPINS_BYTES * s.count:
        raise InvalidIntermediate("torn or truncated CopIns snapshot")

    moves = []
    waits = []
    previous_wait = (-1, -1)
    current_wait = (0, 0)
    for i in range(s.count):
        opcode, operand, value = unpack_from(">HHH", s.payload, COPINS_BYTES * i)
        if i == s.count - 1:
            if (opcode, operand, value) != CEND:
                raise InvalidIntermediate("missing final CEND")
            continue
        if opcode == 1:
            if operand > 255 or value > 222 or (value & 1):
                raise InvalidIntermediate("WAIT outside extension raster contract")
            if (operand, value) <= previous_wait:
                raise InvalidIntermediate("WAITs not strictly ascending")
            previous_wait = current_wait = (operand, value)
            waits.append(current_wait)
        elif opcode == 0:
            if not (MOVE_MIN <= operand <= MOVE_MAX) or (operand & 1):
                raise InvalidIntermediate("MOVE must target COLOR00..COLOR31")
            if value > 0x0FFF:
                raise InvalidIntermediate("MOVE must use RGB4 12-bit data")
            moves.append(UserMove(*current_wait, operand, value))
        else:
            raise InvalidIntermediate("unrecognized intermediate CopIns opcode")
    return ParsedIntermediate(tuple(moves), tuple(waits), s.count)


def potential_sprite_pens(bplcon4: int, occupied_channels: Tuple[int, ...],
                          attached_even: Tuple[int, ...] = ()) -> Tuple[int, ...]:
    """Conservative pen set for an EXPLICIT hypothetical AGA BPLCON4 profile.

    Simple-pair pens are 1..3 within each four-pen subgroup. An attached
    pair uses an intentionally overapproximated 16-pen sprite bank.
    Do not infer this profile from UCopIns or a write-only register.
    """
    if not (0 <= bplcon4 <= 0xFFFF):
        raise ValueError("invalid BPLCON4")
    if any(not (0 <= ch <= 7) for ch in occupied_channels):
        raise ValueError("invalid sprite channel")
    if any(ch not in (0, 2, 4, 6) for ch in attached_even):
        raise ValueError("invalid attached pair")
    chans = set(occupied_channels)
    if any(ch not in chans or ch + 1 not in chans for ch in attached_even):
        raise ValueError("incomplete attached pair")
    even_bank = (bplcon4 >> 4) & 0xF
    odd_bank = bplcon4 & 0xF
    result = set()
    for even in attached_even:
        # All 16 pens, including transparent, are conservatively reserved;
        # over-reservation avoids misclassifying an attached Sprite.
        result.update(16 * odd_bank + index for index in range(16))
    for ch in chans:
        if ch in attached_even or ch - 1 in attached_even:
            continue
        bank = even_bank if ch % 2 == 0 else odd_bank
        result.update(16 * bank + 4 * (ch // 2) + sub for sub in (1, 2, 3))
    return tuple(sorted(result))


def assess_user_palette(parsed: ParsedIntermediate, *,
                        bplcon3_write_bank: Optional[int],
                        bplcon4: Optional[int],
                        occupied_channels: Optional[Tuple[int, ...]],
                        attached_even: Tuple[int, ...] = ()) -> PaletteAssessment:
    """Assess ONLY listed user writes under caller-supplied OS state.

    NEVER return a physical safety approval. The OS may emit further
    palette, BPLCON3, BPLCON4 or Sprite instructions before scanout.
    """
    if bplcon3_write_bank is None or bplcon4 is None or occupied_channels is None:
        return PaletteAssessment("UNRESOLVED_OS_STATE", (), (), (),
                                 "BPLCON3, BPLCON4 or channel ownership unknown")
    if not (0 <= bplcon3_write_bank <= 7):
        raise ValueError("invalid BPLCON3 32-pen write bank")
    occupied = potential_sprite_pens(bplcon4, occupied_channels, attached_even)
    writes = tuple(sorted({32 * bplcon3_write_bank +
                           (move.color_register - MOVE_MIN) // 2
                           for move in parsed.moves}))
    overlap = tuple(sorted(set(writes).intersection(occupied)))
    if overlap:
        return PaletteAssessment("POTENTIAL_COLOR_CONFLICT",
                                 writes, occupied, overlap,
                                 "user COLOR write shares a modeled Sprite pen")
    return PaletteAssessment("NO_OVERLAP_IN_SUPPLIED_MODEL",
                             writes, occupied, (),
                             "OS merge, DMA and physical palette state unproven")
