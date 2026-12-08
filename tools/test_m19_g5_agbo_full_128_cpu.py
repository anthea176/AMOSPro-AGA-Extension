#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5h full AGBO v1 directory and padding, real MC68020 in Unicorn.

Exec/AMOS and Bnk.GetAdr are modeled; native P5d/P5e/P5f/P5g code and
this new full-bank validator actually run. NO public B7/B8, DMA/Chip,
AP20, AMOS Runtime B, actual Compiler C or physical hardware D claim.
"""
from __future__ import annotations

from struct import pack, unpack_from
from capstone import Cs, CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_020
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC, UC_M68K_REG_SR

from amos_link_test_support import relocate
from build_m19_p0c_screen_close_in_memory import build as build_p0c
from m19_g5_agbo_full_128_emit import emit
from m19_g5_frame_geometry_128_emit import emit as emit_p5g
from m19_p0a_multi_bob_abk import (
    ENTRY, HEADER, empty_bank, put_image, parse_payload,
)
from test_m5_generic import DR, AR, AMOS, STACK, STOP
from test_m19_g5_frame_geometry_128_cpu import (
    GeometryMachine, make_payload, oversized_word_width_payload,
    ENTRY1, ENTRY7,
)
from test_m19_g5_frame_preflight_128_cpu import (
    OUTPUT, CANARY, ISLAND, ISLAND_BYTES, GUARD,
)

ENTRY9 = 32 + 80


class FullMachine(GeometryMachine):
    def __init__(self, base_lib: bytes, layout: str, depth: int):
        super().__init__(base_lib, layout, depth)
        native, labels, report = emit()
        self.frame_source = native
        self.frame_labels = labels
        self.full_report = report
        self.bank_scans = 0
        self.last_bank_failure = None
        self.recent_native = []
        self._native_starts = sorted(
            (self.frame_base+off, key) for key, off in labels.items()
            if key.startswith("p5h_"))
        self.uc.mem_write(self.frame_base,
                          relocate(native, self.frame_base, {}, self.uc))
        self.uc.hook_add(
            UC_HOOK_CODE, self._scan_hook,
            begin=self.frame_base+labels["p5h_bank_full"],
            end=self.frame_base+labels["p5h_bank_full"])
        self.uc.hook_add(
            UC_HOOK_CODE, self._bank_fail_hook,
            begin=self.frame_base+labels["p5h_bank_fail"],
            end=self.frame_base+labels["p5h_bank_fail"])

    def _scan_hook(self, uc, address, size, data):
        self.bank_scans += 1

    def _bank_fail_hook(self, uc, address, size, data):
        base=self.a(2)
        from m19_g5_agbo_full_128_emit import F
        self.last_bank_failure=dict(
            stage="bank_fail", bank_scans=self.bank_scans,
            D0=self.d(0),D1=self.d(1),D4=self.d(4),D5=self.d(5),
            D6=self.d(6),D7=self.d(7),A0=self.a(0),A3=self.a(3),
            fields={key:self.get(base+off) for key,off in F.items()},
            recent=self.recent_native[-40:])

    def _debug_instr(self, uc, address, size, data):
        if address < self.frame_base+self.frame_labels["p5h_bank_full"]:
            return
        from m19_g5_agbo_full_128_emit import F
        stage=next((key for pc,key in reversed(self._native_starts)
                    if pc<=address), "unknown")
        self.recent_native.append((hex(address),stage,self.d(0),self.d(1),
                                   self.d(4),self.d(5)))
        if len(self.recent_native)>40:
            self.recent_native.pop(0)

    def full(self, *, owner: int = AMOS, count: int = 22_000_000):
        self.uc.mem_write(OUTPUT, CANARY)
        for i, reg in enumerate(DR):
            self.uc.reg_write(reg, 0x126700 + i)
        for i, reg in enumerate(AR[:7]):
            self.uc.reg_write(reg, 0x43000 + 0x100*i)
        self.uc.reg_write(AR[5], owner)
        before = {reg: self.uc.reg_read(reg) for reg in DR+AR[:7]}
        self.uc.reg_write(UC_M68K_REG_SR, 0x2000)
        self.uc.reg_write(AR[7], STACK)
        self.put(STACK, STOP)
        self.bank_scans = 0
        try:
            self.uc.emu_start(
                self.frame_base+self.frame_labels["frame_agbo_full_128_entry"],
                STOP, count=count)
        except Exception as exc:
            raise AssertionError(("G5-P5h MC68020 CPU fault",
                                  hex(self.uc.reg_read(UC_M68K_REG_PC)),
                                  "bank_scans", self.bank_scans,
                                  str(exc), self.calls[-8:])) from exc
        assert self.uc.reg_read(UC_M68K_REG_PC) == STOP
        assert self.a(7) == STACK+4
        for reg, prev in before.items():
            if reg not in (DR[2], DR[3]):
                assert self.uc.reg_read(reg) == prev, ("AMOS ABI", reg)
        assert self.d(2) == 0 and self.d(3) in (0, 1)
        assert bytes(self.uc.mem_read(OUTPUT, 24)) == CANARY
        return self.d(3)


def extra_image(payload, depth, ident=9, *, masked=True):
    width, height = 31, 4
    pixels = bytes((x*3+y*5) & ((1<<depth)-1)
                   for y in range(height) for x in range(width))
    visible = (bytes(1 if i%2 else 0 for i in range(len(pixels)))
               if masked else None)
    return put_image(payload, ident, width, height, depth, pixels,
                     visibility=visible)


def check():
    lib, _ = build_p0c()
    native, labels, report = emit()
    assert native == emit()[0]
    assert len(native) > 6752
    assert native[:6752] == emit_p5g()[0]
    suffix = native[labels["frame_agbo_full_128_entry"]:]
    cs = Cs(CS_ARCH_M68K, CS_MODE_BIG_ENDIAN | CS_MODE_M68K_020)
    insn = list(cs.disasm(suffix, 0x20000))
    assert sum(i.size for i in insn) == len(suffix)
    assert all(not x.mnemonic.startswith("dc.") for x in insn)

    checks = 0
    def expect(m, expected, reason, *, banks=None):
        nonlocal checks
        actual = m.full()
        if actual != expected:
            hook=m.uc.hook_add(
                UC_HOOK_CODE, m._debug_instr,
                begin=m.frame_base+m.frame_labels["p5h_bank_full"],
                end=m.frame_base+len(m.frame_source)-1)
            retry=m.full()
            m.uc.hook_del(hook)
            raise AssertionError((reason,actual,expected,retry,
                                  "bank scans",m.bank_scans,
                                  "failure",m.last_bank_failure,
                                  m.calls[-8:]))
        if banks is not None:
            assert m.bank_scans == banks, (reason, m.bank_scans, banks)
        checks += 1

    def patch(m, address, replacement, name, *, original=None, unused=True):
        nonlocal checks
        replacement = bytes(replacement)
        if original is None:
            original = bytes(m.uc.mem_read(address, len(replacement)))
        assert len(original) == len(replacement)
        assert original != replacement, name
        m.uc.mem_write(address, replacement)
        if unused:
            assert m.geometry() == 1, (name, "P5g must ignore unrelated image")
            checks += 1
        expect(m, 0, name)
        m.uc.mem_write(address, original)
        expect(m, 1, name+" restored")
        return original

    for layout in ("interpreted", "compiled"):
        for depth in (1, 4, 8):
            m = FullMachine(lib, layout, depth)
            expect(m, 0, "table unopened", banks=0)
            assert m.call("object_open_entry")[0] == 1
            expect(m, 1, "opened empty", banks=0)
            p10 = extra_image(make_payload(depth), depth)
            p11 = put_image(empty_bank(), 3, 65, 2, depth,
                            bytes((i*3)&((1<<depth)-1) for i in range(130)))
            assert tuple(img.image_id for img in parse_payload(p10).images) == (1,7,9)
            assert parse_payload(p10).image(9).mask is not None
            m.install_payload(10,p10)
            m.install_payload(11,p11)
            assert m.run_select(10) == 1
            assert m.run_select(11) == 1
            for ident,bank,image in ((1,10,1),(64,11,3),(65,10,7),
                                      (127,10,1),(128,10,7)):
                assert m.call("identity_bind_entry",ident=ident,
                              bank=bank,image=image)[0] == 1
            expect(m, 1, "valid two-bank 128-slot frame", banks=2)
            assert m.geometry() == 1
            checks += 1
            assert m.run_select(10) == 1
            expect(m, 1, "selected bank does not affect validation", banks=2)
            original_table = m.records(), m.stamps()
            n10 = m.find(10)
            e9 = n10+24+ENTRY9
            e1 = n10+24+ENTRY1
            e7 = n10+24+ENTRY7

            # Corrupt only the *unused* ninth image. P5g still passes,
            # full P5h must reject every directory/path inconsistency.
            changes = (
                ("unused duplicate image ID", 0, "w", 7),
                ("unused non-increasing image ID", 0, "w", 6),
                ("unused image ID beyond AGBO", 0, "w", 4097),
                ("unused zero width", 2, "w", 0),
                ("unused zero height", 4, "w", 0),
                ("unused illegal depth", 6, "w", 9),
                ("unused noncanonical stride", 8, "w", 6),
                ("unused illegal mask flags", 10, "w", 2),
                ("unused data starts before cursor", 12, "l",
                 m.get(e9+12)-2),
                ("unused data gap", 12, "l", m.get(e9+12)+2),
                ("unused data outside bank", 12, "l", 0xfffffff0),
                ("unused pixel length wrong", 16, "l", m.get(e9+16)-2),
                ("unused mask overlap", 20, "l", m.get(e9+12)),
                ("unused mask length wrong", 24, "l", m.get(e9+24)+2),
                ("unused reserved1 dirty", 32, "l", 1),
                ("unused reserved2 dirty", 36, "l", 1),
            )
            for name,offset,fmt,val in changes:
                raw = pack(">H" if fmt=="w" else ">I", val)
                patch(m,e9+offset,raw,name)

            # A USED image can keep coherent metadata but carry
            # invalid pad bits; older P5g ignores pixel content.
            def word_padding(entry, mask=False, row=0, plane=0):
                w = int.from_bytes(m.uc.mem_read(entry+2,2),"big")
                pitch = int.from_bytes(m.uc.mem_read(entry+8,2),"big")
                height = int.from_bytes(m.uc.mem_read(entry+4,2),"big")
                assert w%16 != 0
                offset = m.get(entry+(20 if mask else 12))
                ptr = n10+24+offset + plane*height*pitch+row*pitch+pitch-2
                old = bytes(m.uc.mem_read(ptr,2))
                low = int.from_bytes(old,"big")
                assert (low & 1)==0
                return ptr, pack(">H",low|1)

            for name,entry,mask,row,plane in (
                ("used image 1 first plane padding",e1,False,0,0),
                ("used image 7 last plane padding",e7,False,2,depth-1),
                ("used image 7 independent mask padding",e7,True,1,0),
                ("UNUSED image 9 pixel padding",e9,False,3,depth-1),
                ("UNUSED image 9 mask padding",e9,True,2,0),
            ):
                ptr,bad=word_padding(entry,mask,row,plane)
                patch(m,ptr,bad,name)

            # The image 9 buffer is source-owned, even if no Bob selects it.
            # Refuse memory validity precisely on its first and last byte.
            p9_off = m.get(e9+12)
            p9_len = m.get(e9+16)
            m9_off = m.get(e9+20)
            m9_len = m.get(e9+24)
            for name,offset in (
                ("unused pixels first",p9_off),
                ("unused pixels last",p9_off+p9_len-1),
                ("unused mask first",m9_off),
                ("unused mask last",m9_off+m9_len-1),
            ):
                m.refuse_type_at = n10+24+offset
                expect(m, 0, "TypeOfMem "+name)
                m.refuse_type_at = None
                expect(m, 1, "TypeOfMem "+name+" restored",banks=2)

            # No bit-level or metadata mutations on successful preflight.
            assert (m.records(),m.stamps()) == original_table
            assert m.bank_payload(10) == p10 and m.bank_payload(11) == p11
            assert bytes(m.uc.mem_read(ISLAND-24,24)) == GUARD
            assert bytes(m.uc.mem_read(ISLAND+ISLAND_BYTES,24)) == GUARD
            assert m.plane_writes == 0
            assert m.call("object_reset_entry")[0] == 1
            assert m.call("identity_clear_entry")[0] == 1
            expect(m, 1, "reset empty",banks=0)
            assert m.call("object_close_entry")[0] == 1
            expect(m, 0, "closed",banks=0)

        # AGBO UWORD image width 4097 and stride 514 are format-valid
        # even though the historical Python packer capped side at 4096.
        m = FullMachine(lib, layout, 1)
        assert m.call("object_open_entry")[0] == 1
        wide = oversized_word_width_payload()
        m.install_payload(12,wide)
        assert m.run_select(12) == 1
        assert m.call("identity_bind_entry",ident=128,bank=12,image=99)[0]==1
        expect(m,1,"4097 width / stride514 without arbitrary cap",banks=1)
        wide_base=m.find(12)+24
        wide_off=unpack_from(">I",wide,32+12)[0]
        wide_last=wide_base+wide_off+514-2
        patch(m,wide_last,b"\x00\x01","wide image padding bit",unused=True)
        assert m.call("object_close_entry")[0] == 1
        expect(m,0,"wide close")

        # More than 64 DIRECTORY images, independent of Bob count.
        m = FullMachine(lib, layout, 1)
        assert m.call("object_open_entry")[0] == 1
        big=empty_bank()
        for ident in range(1,130):
            big=put_image(big,ident,1,1,1,bytes([ident & 1]))
        assert len(parse_payload(big).images)==129
        node=m.install_bank(13)
        m.put(node+4,16+len(big))
        m.uc.mem_write(node+24,big)
        assert m.run_select(13)==1
        assert m.call("identity_bind_entry",ident=128,bank=13,image=129)[0]==1
        expect(m,1,"129 AGBO images, one Bob128",banks=1)
        assert m.call("object_close_entry")[0]==1
        expect(m,0,"129 directory close")

    assert checks >= 180, checks
    print("G5_P5H_FULL_AGBO_128_MC68020_CPU_PASS",checks,dict(
        native_bytes=len(native),sha256=report["native_sha256"],
        suffix_instructions=len(insn),two_layouts=True,depths=(1,4,8),
        padding="ALL PLANES AND MASKS INCLUDING UNUSED ENTRIES",
        bank_scans="ONCE PER DISTINCT ACTIVE SOURCE BANK",
        wide_4097=True,directory_129=True,
        public="NOT LINKED; B/C/D NOT EXECUTED"),flush=True)


if __name__=="__main__":
    check()
