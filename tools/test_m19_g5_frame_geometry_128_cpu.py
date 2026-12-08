#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5g private 128-Bob geometry/masks: real MC68020, mocked AmigaOS.

Uses source-verified P5d/P5e/P5f via FrameMachine, plus exact AGBO v1
host fixtures. Includes geometry, offset, overflow, mask and depth
corruption AFTER registration (same bank generation) and natural UWORD
image width above the historical 4096 cap.

NO public B7/B8 Draw, pixel padding-bit certification, AP20, B/C/D.
"""
from __future__ import annotations

from struct import pack, pack_into
from capstone import Cs, CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_020
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC, UC_M68K_REG_SR

from amos_link_test_support import relocate
from build_m19_p0c_screen_close_in_memory import build as build_p0c
from m19_g5_frame_geometry_128_emit import emit, FRAME, F
from m19_p0a_multi_bob_abk import (
    HEADER, ENTRY, empty_bank, put_image, parse_payload,
)
from test_m5_generic import DR, AR, AMOS, EXEC, STACK, STOP
from test_m19_g5_frame_preflight_128_cpu import (
    FrameMachine, OUTPUT, CANARY, ISLAND, ISLAND_BYTES, GUARD,
)
from test_m19_p0a_r88_get_gate_a import STATE

ENTRY7 = 32 + 40
ENTRY1 = 32


class GeometryMachine(FrameMachine):
    def __init__(self, base_lib: bytes, layout: str, depth: int):
        super().__init__(base_lib, layout, depth)
        native, labels, report = emit()
        self.frame_source = native
        self.frame_labels = labels
        self.geom_report = report
        self.last_geom_refuse = None
        self.uc.mem_write(self.frame_base,
                          relocate(native, self.frame_base, {}, self.uc))
        self.uc.hook_add(
            UC_HOOK_CODE, self._geom_refuse,
            begin=self.frame_base+labels["geometry_128_refuse"],
            end=self.frame_base+labels["geometry_128_refuse"],
        )

    def _geom_refuse(self, uc, address, size, user):
        addr = self.a(2)
        self.last_geom_refuse = dict(
            id=self.d(6), left=self.d(7), current=self.a(4),
            pc=hex(address),
            field=(self.get(addr + F["entry"])
                   if 0x10000 < addr < 0xff0000 else None),
            status=self.d(3))

    def geometry(self, *, owner: int = AMOS, count: int = 18_000_000) -> int:
        self.uc.mem_write(OUTPUT, CANARY)
        for i, reg in enumerate(DR):
            self.uc.reg_write(reg, 0x123400 + i)
        for i, reg in enumerate(AR[:7]):
            self.uc.reg_write(reg, 0x40100 + 0x100*i)
        self.uc.reg_write(AR[5], owner)
        original = {reg: self.uc.reg_read(reg) for reg in DR+AR[:7]}
        self.uc.reg_write(UC_M68K_REG_SR, 0x2000)
        self.uc.reg_write(AR[7], STACK)
        self.put(STACK, STOP)
        self.last_geom_refuse = None
        try:
            self.uc.emu_start(
                self.frame_base + self.frame_labels["frame_geometry_128_entry"],
                STOP, count=count)
        except Exception as error:
            raise AssertionError(("G5-P5g MC68020 native fault",
                                  hex(self.uc.reg_read(UC_M68K_REG_PC)),
                                  self.last_geom_refuse, str(error),
                                  self.calls[-10:])) from error
        assert self.uc.reg_read(UC_M68K_REG_PC) == STOP
        assert self.a(7) == STACK+4
        for reg, before in original.items():
            if reg not in (DR[2], DR[3]):
                assert self.uc.reg_read(reg) == before, ("register ABI", reg)
        assert self.d(2) == 0 and self.d(3) in (0, 1)
        assert bytes(self.uc.mem_read(OUTPUT, 24)) == CANARY
        return self.d(3)


def uword(m, address, value):
    m.uc.mem_write(address, pack(">H", value & 0xffff))


def make_payload(depth):
    width, height = 17, 5
    pixels1 = bytes((x*11+y*7) & ((1 << depth)-1)
                    for y in range(height) for x in range(width))
    pixels7 = bytes((x+y*5) & ((1 << depth)-1)
                    for y in range(3) for x in range(33))
    visibility = bytes(1 if i % 3 else 0 for i in range(len(pixels7)))
    payload = put_image(empty_bank(), 1, width, height, depth, pixels1)
    payload = put_image(payload, 7, 33, 3, depth, pixels7,
                        visibility=visibility)
    return payload


def oversized_word_width_payload(width=4097, depth=1):
    """AGBO UWORD natural width > old host/original P0j cap; no fake padding."""
    height = 1
    stride = 2*((width+15)//16)
    planar_bytes = stride * height * depth
    cursor = HEADER.size+ENTRY.size
    result = bytearray(cursor + planar_bytes)
    ENTRY.pack_into(result, HEADER.size, 99, width, height, depth, stride,
                    0, cursor, planar_bytes, 0, 0, 0, 0, 0, 0)
    HEADER.pack_into(result, 0, b"AGBO", 1, 0, 1, ENTRY.size,
                     HEADER.size, cursor, len(result), 3, 0)
    assert len(result) < 4096
    return bytes(result)


def check():
    lib, _ = build_p0c()
    native, labels, report = emit()
    assert native == emit()[0]
    assert len(native) > 5692
    assert native[:5692] == __import__(
        "m19_g5_frame_preflight_128_emit").emit()[0]
    suffix = native[labels["frame_geometry_128_entry"]:]
    cs = Cs(CS_ARCH_M68K, CS_MODE_BIG_ENDIAN | CS_MODE_M68K_020)
    dis = list(cs.disasm(suffix, 0x20000))
    assert sum(i.size for i in dis) == len(suffix)
    assert all(not x.mnemonic.startswith("dc.") for x in dis)

    checks = 0

    def expect(m, value, why):
        nonlocal checks
        status = m.geometry()
        if status != value:
            trace = []
            end = m.frame_base + len(m.frame_source)
            starts = sorted((m.frame_base+off, key) for key, off
                            in m.frame_labels.items()
                            if key.startswith("geometry_")
                            or key == "frame_geometry_128_entry")
            def on_pc(uc, address, size, data):
                if m.d(6) not in (64, 128): return
                label = next((name for pc, name in reversed(starts)
                              if pc <= address), "external")
                trace.append((hex(address), label, m.d(0), m.d(1),
                              m.d(4), m.d(6), m.d(7), m.a(0), m.a(1)))
                if len(trace) > 28: trace.pop(0)
            hook = m.uc.hook_add(UC_HOOK_CODE, on_pc,
                begin=m.frame_base+m.frame_labels["frame_geometry_128_entry"],
                end=end-1)
            retry = m.geometry()
            m.uc.hook_del(hook)
            raise AssertionError((why, status, value,
                m.last_geom_refuse, "repeat", retry, trace,
                m.calls[-12:]))
        checks += 1

    def corrupt_and_restore(m, node, offset, fmt, modified, reason):
        size = 2 if fmt == "w" else 4
        address = node+24+offset
        before = bytes(m.uc.mem_read(address, size))
        m.uc.mem_write(address, pack(">H" if fmt == "w" else ">I",
                                     modified & (0xffff if fmt == "w" else 0xffffffff)))
        expect(m, 0, reason)
        m.uc.mem_write(address, before)
        expect(m, 1, "restore after " + reason)

    for layout in ("interpreted", "compiled"):
        for depth in (1, 4, 8):
            m = GeometryMachine(lib, layout, depth)
            expect(m, 0, "private object table unopened")
            assert m.call("object_open_entry")[0] == 1
            expect(m, 1, "no active image")
            payload10 = make_payload(depth)
            payload11 = put_image(
                empty_bank(), 3, 65, 2, depth,
                bytes((i*3) & ((1 << depth)-1) for i in range(130)))
            assert parse_payload(payload10).image(7).mask is not None
            m.install_payload(10, payload10)
            m.install_payload(11, payload11)
            assert m.run_select(10) == 1
            assert m.run_select(11) == 1
            for ident, bank, image in ((1, 10, 1), (64, 11, 3),
                                       (65, 10, 7), (127, 10, 1),
                                       (128, 10, 7)):
                assert m.call("identity_bind_entry", ident=ident,
                              bank=bank, image=image)[0] == 1
            expect(m, 1, "multi-bank 1,64,65,127,128 with independent mask")
            assert m.run_select(10) == 1
            expect(m, 1, "selected bank must not affect old bank stamps")

            node10 = m.find(10)
            assert node10
            geom_before = m.records(), m.stamps()
            # ENTRY7 must have actual mask; width/height/stride are UWORD.
            off7 = ENTRY7
            entry = node10+24+off7
            pix_off = m.get(entry+12)
            pix_len = m.get(entry+16)
            mask_off = m.get(entry+20)
            mask_len = m.get(entry+24)
            stride = int.from_bytes(m.uc.mem_read(entry+8, 2), "big")
            assert mask_off == pix_off+pix_len and mask_len > 0
            invalid = (
                ("width zero", off7+2, "w", 0),
                ("height zero", off7+4, "w", 0),
                ("depth zero", off7+6, "w", 0),
                ("depth above AGA planar", off7+6, "w", 9),
                ("wrong screen depth", off7+6, "w", 1 if depth != 1 else 2),
                ("zero pitch", off7+8, "w", 0),
                ("non canonical pitch", off7+8, "w", stride+2),
                ("invalid flags", off7+10, "w", 2),
                ("pixel before directory", off7+12, "l", 1),
                ("pixel offset wrap", off7+12, "l", 0xfffffff0),
                ("pixel bytes one less", off7+16, "l", pix_len-1),
                ("pixel bytes too many", off7+16, "l", pix_len+1),
                ("mask overlapping pixels", off7+20, "l", pix_off),
                ("mask ending outside payload", off7+20, "l", 0xffffffff),
                ("mask wrong byte length", off7+24, "l", mask_len+2),
                ("reserved1 nonzero", off7+32, "l", 1),
                ("reserved2 nonzero", off7+36, "l", 1),
            )
            for name, pos, fmt, value in invalid:
                corrupt_and_restore(m, node10, pos, fmt, value, name)

            # Exec TypeOfMem failures at both endpoints of the planar
            # payload and independent mask must reject BEFORE any draw.
            for name, relative in (
                ("pix first", pix_off),
                ("pix last", pix_off + pix_len - 1),
                ("mask first", mask_off),
                ("mask last", mask_off + mask_len - 1),
            ):
                m.refuse_type_at = node10 + 24 + relative
                expect(m, 0, "TypeOfMem refused " + name)
                m.refuse_type_at = None
                expect(m, 1, "TypeOfMem restored " + name)

            # No-mask image 1: nonzero mask address/len or flag must refuse.
            for name, pos, fmt, val in (
                ("unmasked image forged mask offset", ENTRY1+20, "l", 72),
                ("unmasked image forged mask length", ENTRY1+24, "l", 4),
                ("unmasked image forged mask flag", ENTRY1+10, "w", 1),
            ):
                corrupt_and_restore(m, node10, pos, fmt, val, name)

            # Reject forged screen state, but accept restored actual state.
            for off, bad in ((12, 0), (16, 0), (28, 9),
                             (28, 1 if depth != 1 else 4)):
                old = m.get(STATE+off)
                m.put(STATE+off, bad)
                expect(m, 0, "invalid state at +"+str(off))
                m.put(STATE+off, old)
                expect(m, 1, "state restored +"+str(off))
            old_state = m.get(AMOS + 0x1c8)
            m.put(AMOS+0x1c8, 0)
            expect(m, 0, "null screen state")
            m.put(AMOS+0x1c8, old_state)
            expect(m, 1, "screen state restore")

            # Bank generation and owner changes must invalidate ALL Bobs.
            old_generation = m.get(node10+24+24)
            m.put(node10+24+24, old_generation+1)
            expect(m, 0, "stale bank generation")
            m.put(node10+24+24, old_generation)
            expect(m, 1, "generation restored")
            assert m.geometry(owner=AMOS+0x1000) == 0
            checks += 1

            assert (m.records(),m.stamps()) == geom_before
            assert m.bank_payload(10) == payload10
            assert bytes(m.uc.mem_read(ISLAND-24,24)) == GUARD
            assert bytes(m.uc.mem_read(ISLAND+ISLAND_BYTES,24)) == GUARD
            assert m.plane_writes == 0
            assert m.call("object_reset_entry")[0] == 1
            assert m.call("identity_clear_entry")[0] == 1
            expect(m, 1, "post reset empty")
            assert m.call("object_close_entry")[0] == 1
            expect(m, 0, "post close")

        # Natural AGBO UWORD 4097 side accepted by native preflight, even
        # while the old host geometry maker remains capped at 4096.
        m = GeometryMachine(lib, layout, 1)
        assert m.call("object_open_entry")[0] == 1
        oversized = oversized_word_width_payload()
        m.install_payload(12, oversized)
        assert m.run_select(12) == 1
        assert m.call("identity_bind_entry", ident=128,
                      bank=12, image=99)[0] == 1
        expect(m, 1, "UWORD width 4097 with exact 514-byte stride")
        assert m.call("object_close_entry")[0] == 1
        expect(m, 0, "oversized slot close")

    assert checks >= 300, checks
    print("G5_P5G_128_AGBO_GEOMETRY_MC68020_CPU_PASS", checks, dict(
        native_bytes=len(native), sha256=report["native_sha256"],
        suffix_instructions=len(dis), layouts=2, depths=(1,4,8),
        oversize_natural_width=4097, mask_validation="FLAGS AND BOUNDS ONLY",
        pixel_contents="NOT INSPECTED", public="B7/B8/AP20 NOT LINKED",
        system="MODELED Exec/AMOS, no B/C/D"), flush=True)


if __name__ == "__main__":
    check()
