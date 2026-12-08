#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5f 128 Bob bank/Image-ID preflight: REAL CPU MC68020, mocked OS.

Runs exact native P5d-a lifecycle + P5d-b P0f identity + P5f traversal,
with the existing verified AMOS Get AGBO fixtures and Bnk.GetAdr service.
Only read-only frame preflight is tested, NOT public B7/B8 Draw/Close/Swap,
full geometry, actual WinUAE Runtime or real AMOS Compiler.
"""
from __future__ import annotations

from struct import pack, unpack
from capstone import Cs, CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_020
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC, UC_M68K_REG_SR

from amos_link_test_support import relocate
from build_m19_p0c_screen_close_in_memory import build as build_p0c
from m19_g5_frame_preflight_128_emit import emit, COUNT, FRAME
from test_m5_generic import DR, AR, AMOS, EXEC, STACK, STOP
from test_m19_p0a_r88_bank_gate_a import HEAD
from test_m19_p0a_r88_get_gate_a import CaptureMachine

OUTPUT = 0x5c100
CANARY = bytes.fromhex("d0a5face") * 6
ISLAND = 0xd50000
ISLAND_BYTES = 3072
GUARD = bytes.fromhex("ac5a5a55") * 6
EXEC_RTS = bytes.fromhex("4e75")


class FrameMachine(CaptureMachine):
    def __init__(self, base_lib: bytes, layout: str, depth: int):
        super().__init__(base_lib, layout, depth=depth)
        native, labels, report = emit()
        self.frame_base = 0x340000 if layout == "interpreted" else 0x440000
        self.frame_labels = labels
        self.frame_source = native
        self.frame_report = report
        self.uc.mem_write(self.frame_base,
                          relocate(native, self.frame_base, {}, self.uc))
        self.uc.mem_write(EXEC - 198, EXEC_RTS)  # Exec AllocMem
        self.uc.mem_write(EXEC - 210, EXEC_RTS)  # Exec FreeMem
        self.uc.mem_write(ISLAND-24, GUARD)
        self.uc.mem_write(ISLAND+ISLAND_BYTES, GUARD)
        self.island_live = False
        self.island_allocs = 0
        self.island_frees = 0
        self.refuse_type_at = None
        self.extra_type_calls = 0
        self.last_frame_refuse = None
        self.uc.hook_add(
            UC_HOOK_CODE, self._frame_refuse_hook,
            begin=self.frame_base+labels["frame_128_refuse"],
            end=self.frame_base+labels["frame_128_refuse"])

    def _frame_refuse_hook(self, uc, address, size, user):
        self.last_frame_refuse = dict(
            id=self.d(6), remaining=self.d(7), mode=self.d(5),
            object_cursor=self.a(4), stamp_cursor=self.a(6),
            last_status=self.d(3))

    def os_call(self, uc, address, size, user):
        if address == EXEC-198:
            assert self.d(0) == ISLAND_BYTES
            assert self.d(1) == 0x10001
            assert not self.island_live
            self.island_live = True
            self.island_allocs += 1
            self.uc.mem_write(ISLAND, bytes(ISLAND_BYTES))
            return self._os_return(ISLAND)
        if address == EXEC-210:
            assert self.island_live
            assert self.a(1) == ISLAND and self.d(0) == ISLAND_BYTES
            self.island_live = False
            self.island_frees += 1
            return self._os_return(0)
        if address == EXEC-534:
            pointer = self.a(1)
            self.extra_type_calls += 1
            if pointer == self.refuse_type_at:
                return self._os_return(0)
            if ISLAND <= pointer < ISLAND+ISLAND_BYTES:
                return self._os_return(1 if self.island_live else 0)
        return super().os_call(uc, address, size, user)

    def call(self, kind: str, *, ident: int = 1, bank: int = 10,
             image: int = 1, x: int = 7, y: int = 8, owner: int = AMOS,
             count: int = 8_000_000):
        assert kind in (
            "object_open_entry", "object_close_entry", "object_reset_entry",
            "object_put_entry", "object_off_entry", "identity_bind_entry",
            "identity_check_entry", "identity_clear_entry",
            "frame_bank_128_entry", "frame_image_128_entry",
        )
        self.uc.mem_write(OUTPUT, CANARY)
        for i, reg in enumerate(DR):
            self.uc.reg_write(reg, 0x123400 + i)
        for i, reg in enumerate(AR[:7]):
            self.uc.reg_write(reg, 0x40100 + 0x100*i)
        for reg, value in ((AR[5], owner), (AR[1], OUTPUT),
                           (DR[0], ident & 0xffffffff), (DR[1], bank),
                           (DR[4], image & 0xffffffff),
                           (DR[5], x & 0xffffffff), (DR[6], y & 0xffffffff)):
            self.uc.reg_write(reg, value)
        prior = {reg: self.uc.reg_read(reg) for reg in DR+AR[:7]}
        self.uc.reg_write(UC_M68K_REG_SR, 0x2000)
        self.uc.reg_write(AR[7], STACK)
        self.put(STACK, STOP)
        try:
            self.uc.emu_start(
                self.frame_base + self.frame_labels[kind], STOP, count=count)
        except Exception as error:
            raise AssertionError(("G5-P5f native CPU fault", kind,
                hex(self.uc.reg_read(UC_M68K_REG_PC)),
                ident, bank, image, str(error), self.calls[-10:])) from error
        assert self.uc.reg_read(UC_M68K_REG_PC) == STOP, kind
        assert self.a(7) == STACK+4, (kind, "stack")
        for reg, value in prior.items():
            if reg not in (DR[2], DR[3]):
                assert self.uc.reg_read(reg) == value, (kind, "register", reg)
        assert self.d(2) == 0, (kind, "numeric ABI")
        assert self.d(3) in (0, 1), (kind, "invalid status", self.d(3))
        return self.d(3), bytes(self.uc.mem_read(OUTPUT, 24))

    def records(self):
        return bytes(self.uc.mem_read(ISLAND, ISLAND_BYTES))

    def stamps(self):
        return bytes(self.uc.mem_read(
            self.frame_base+self.frame_labels["identity_stamp_table"],
            COUNT*16))


def test():
    lib, _ = build_p0c()
    native, labels, meta = emit()
    assert native == emit()[0]
    assert labels["frame_bank_128_entry"] < labels["frame_image_128_entry"]
    suffix = native[labels["frame_bank_128_entry"]:]
    cs = Cs(CS_ARCH_M68K, CS_MODE_BIG_ENDIAN | CS_MODE_M68K_020)
    insns = list(cs.disasm(suffix, 0x10000))
    assert sum(i.size for i in insns) == len(suffix)
    assert all(not x.mnemonic.startswith("dc.") for x in insns)

    cases = 0
    for layout in ("interpreted", "compiled"):
        for depth in (1, 8):
            m = FrameMachine(lib, layout, depth)
            bank_check = lambda: m.call("frame_bank_128_entry")[0]
            img_check = lambda: m.call("frame_image_128_entry")[0]
            assert bank_check() == img_check() == 0      # not opened
            assert m.call("object_open_entry")[0] == 1
            assert bank_check() == img_check() == 1      # empty
            cases += 4

            assert m.run_select(10) == 1
            assert m.run_get(1, 3, 5, 20, 8) == 1
            assert m.run_get(7, 7, 9, 15, 14) == 1
            assert m.run_select(11) == 1
            assert m.run_get(3, 4, 3, 12, 9) == 1
            cases += 5

            for ident, bank, image in ((1, 10, 1), (64, 11, 3),
                                       (65, 10, 7), (127, 10, 1),
                                       (128, 10, 7)):
                assert m.call("identity_bind_entry", ident=ident,
                              bank=bank, image=image)[0] == 1
                cases += 1
            status = bank_check()
            assert status == 1, (layout, depth, "frame bank",
                m.last_frame_refuse, m.calls[-16:],
                [(i, m.call("identity_check_entry", ident=i)[0])
                 for i in (1, 64, 65, 127, 128)])
            assert img_check() == 1, (layout, depth, "frame image",
                                      m.last_frame_refuse)
            assert m.run_select(10) == 1
            assert bank_check() == img_check() == 1
            cases += 4

            # End-slot image 128 must never be overlooked. Raw P0e SET
            # permits an absent image; bank check passes, image check fails.
            assert m.call("object_put_entry", ident=128, bank=10, image=4096)[0] == 1
            assert bank_check() == 1
            assert img_check() == 0
            assert m.call("object_put_entry", ident=128, bank=10, image=7)[0] == 1
            assert img_check() == 1
            cases += 5

            # Stale generation / AMOS bank list invalidates entire frame.
            node = m.find(10)
            assert node != 0
            generation = m.get(node+24+24)
            m.put(node+24+24, generation+1)
            assert bank_check() == 0 and img_check() == 0
            m.put(node+24+24, generation)
            assert img_check() == 1
            cases += 3

            before_head = m.get(HEAD)
            m.put(HEAD, 0)
            assert bank_check() == 0 and img_check() == 0
            m.put(HEAD, before_head)
            assert img_check() == 1
            cases += 3

            # Corrupt the image ID at 127; bank identity still valid.
            record127 = ISLAND + 126*24
            previous_img = m.get(record127+4)
            m.put(record127+4, 5000)
            assert bank_check() == 1 and img_check() == 0
            m.put(record127+4, previous_img)
            cases += 2

            assert m.call("frame_bank_128_entry", owner=AMOS+0x1000)[0] == 0
            assert m.call("frame_image_128_entry", owner=AMOS+0x1000)[0] == 0
            cases += 2

            old_records, old_stamps = m.records(), m.stamps()
            # Mid-table malformed active flag, including the final ID.
            for flag in (2, 0xffffffff):
                m.put(ISLAND + 127*24 + 16, flag)
                assert bank_check() == img_check() == 0
                cases += 2
            m.uc.mem_write(ISLAND, old_records)
            assert img_check() == 1
            cases += 1

            m.refuse_type_at = ISLAND + ISLAND_BYTES - 1
            assert bank_check() == img_check() == 0
            m.refuse_type_at = None
            assert img_check() == 1
            cases += 3

            assert m.records() == old_records and m.stamps() == old_stamps
            assert bytes(m.uc.mem_read(ISLAND-24, 24)) == GUARD
            assert bytes(m.uc.mem_read(ISLAND+ISLAND_BYTES, 24)) == GUARD
            assert m.plane_writes == 0  # no Blitter or frame output
            cases += 4

            assert m.call("object_reset_entry")[0] == 1
            assert bank_check() == img_check() == 1
            assert m.call("identity_clear_entry")[0] == 1
            assert m.stamps() == bytes(COUNT*16)
            assert m.call("object_close_entry")[0] == 1
            assert not m.island_live and m.island_frees == 1
            assert bank_check() == img_check() == 0
            cases += 7

    assert cases == 4*(4+5+5+4+5+3+3+2+2+5+3+4+7) == 208, cases
    print("G5_P5F_FRAME_BANK_IMAGE_128_MC68020_CPU_PASS", cases, dict(
        native_bytes=len(native), source_sha256=meta["native_sha256"],
        decoded_suffix_instructions=len(insns), validated_depths=(1,8),
        live_amos_bnk_getadr="MOCK SERVICE, REAL P0f INSTRUCTIONS",
        image_validation="DIRECTORY ID PRESENCE ONLY",
        public_B7_B8="NOT LINKED; B/C/D NOT EXECUTED"), flush=True)


if __name__ == "__main__":
    test()
