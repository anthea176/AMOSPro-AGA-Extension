#!/usr/bin/env python3
"""S2i host contract: AGSP v1 bank editing, not native AP20 or DMA code."""
from m19_s1_agsp_bank import (
    SpriteImage, MAX_IMAGES, _number, _geometry, _build, parse_payload,
)

def _idle(registry_present):
    # Conservative v9 contract: even a foreign/pending registry forbids edits.
    if type(registry_present) is not bool or registry_present:
        raise ValueError("Sprite registry must be absent")

def _next_generation(bank):
    if bank.generation == 0xffffffff:
        raise ValueError("AGSP bank generation exhausted")
    return bank.generation + 1

def delete_range(payload, first, last, *, registry_present):
    """Delete existing IDs in inclusive range; never renumber survivors."""
    _idle(registry_present)
    _number(first, 1, MAX_IMAGES, "first image id")
    _number(last, first, MAX_IMAGES, "last image id")
    bank = parse_payload(payload)
    survivors = tuple(i for i in bank.images if not first <= i.image_id <= last)
    if len(survivors) == len(bank.images):
        raise ValueError("no matching image")
    return _build(survivors, _next_generation(bank))

def insert_blank(payload, image_id, width, height, depth, *, registry_present):
    """Insert an empty canonical image at an unused ID, no renumbering."""
    _idle(registry_present)
    _number(image_id, 1, MAX_IMAGES, "image id")
    stride, plane_size = _geometry(width, height, depth)
    bank = parse_payload(payload)
    if any(i.image_id == image_id for i in bank.images):
        raise ValueError("image ID already occupied")
    blank = SpriteImage(image_id, width, height, depth, stride,
                        bytes(plane_size * depth), bytes(48), 0, 0, 0, 0)
    images = tuple(sorted((*bank.images, blank), key=lambda i: i.image_id))
    return _build(images, _next_generation(bank))

def palette_rgb(payload, image_id, pen):
    """Return exact local RGB24 including zero padding, or raise on refusal."""
    _number(image_id, 1, MAX_IMAGES, "image id")
    _number(pen, 0, 15, "local pen")
    image = parse_payload(payload).image(image_id)
    return int.from_bytes(image.palette[3 * pen:3 * pen + 3], "big")
