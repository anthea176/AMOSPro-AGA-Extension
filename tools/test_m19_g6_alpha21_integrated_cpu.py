#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""One complete G6 alpha.22 source-linked MC68020/AP20 integration test.

Uses real native On/Off/Close/End, Sprite, Bob and Swap in one CPU.
Only OS calls and merge are modeled, never hardware or AMOS B/C/D.
Tests run in memory only, including a SHA-pinned Runtime V2 replay.
"""
import argparse
from struct import pack
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from unicorn.m68k_const import UC_M68K_REG_A1, UC_M68K_REG_D0, UC_M68K_REG_D1
from audit_ap20 import parse, inspect, token_role_issues
from compiler_relocation import unpack_ap20
from ap20_v2_island_dispatch import pc16_displacements
from m19_g6_alpha21_integrated_source import build
from m19_g6_rgb4_relative_source import CORE, SPRITE, PIN_AT, SHA20
from test_m19_g6_rgb4_relative_cpu import PIN
from test_m19_g6_alpha21_merge_topology_cpu import AlternativeOSMerge
from test_m19_g4_sprite_bob_active_cpu import STATE
from test_m19_s1p1c_amos_bank_commit import EXEC
import test_m19_g6_rgb4_shared_cpu as shared


class Integrated(AlternativeOSMerge):
    """Model the TWO real Exec services used by the new native snapshot.

    The test never writes PIN or mirror metadata. Native MC68020 executes
    the copy, comparison, pointer lifetime and FreeMem idempotence.
    """
    def __init__(self, image, info, kind, placement):
        self.mirror_allocs = {}
        self.mirror_created = 0
        self.mirror_freed = 0
        self.mirror_fail = False
        super().__init__(image, info, kind, placement)

    def on_code(self, uc, address, size, user):
        if getattr(self, "shared_ready", False):
            if address == EXEC-198 and self.in_copper:
                amount = uc.reg_read(UC_M68K_REG_D0)
                flags = uc.reg_read(UC_M68K_REG_D1)
                if flags == 0 and 12 <= amount <= 6138:
                    ptr = 0
                    if not self.mirror_fail:
                        ptr = self.allocate_copper(amount, "G6Mirror")
                        self.mirror_allocs[ptr] = amount
                        self.mirror_created += 1
                    self.volatile(uc, ptr)
                    return
            if address == EXEC-210:
                addr = uc.reg_read(UC_M68K_REG_A1)
                if addr in self.mirror_allocs:
                    amount = uc.reg_read(UC_M68K_REG_D0)
                    assert amount == self.mirror_allocs.pop(addr), (
                        "native FreeMem size mismatch", amount)
                    self.release_copper(addr, "G6Mirror")
                    self.mirror_freed += 1
                    self.volatile(uc, 0)
                    return
        return super().on_code(uc, address, size, user)

    def mirror_verified(self):
        self.receipt()  # exact original 32-byte PIN contract unchanged
        ptr = self.get(PIN+32)
        count = self.word(self.coplist+28)
        assert count >= 2 and count <= 1023
        assert ptr and self.mirror_allocs[ptr] == count*6
        assert self.get(PIN+36) == count*6
        assert self.read(ptr, count*6) == self.read(self.data, count*6)
        assert self.mirror_created == self.mirror_freed+1
        return ptr

    def cleared(self):
        assert self.get(PIN) == self.get(PIN+32) == self.get(PIN+36) == 0
        assert not self.mirror_allocs and self.get(PIN+40) == 0
        assert self.mirror_created == self.mirror_freed


def full_lifecycle(image, info, kind, placement):
    with patch.object(shared, "PIN", PIN):
        m = Integrated(image, info, kind, placement)
        base = dict(m.allocations)
        pointer = m.os_pointer()
        m.prepare_list()
        m.copper_call("on")
        m.mirror_verified()
        before = m.read(PIN, 32)
        assert m.sprite(n=17, image=1, x=30, y=60) == 1
        m.published(2, 1, 30, 60)
        # Multiple calls on same resource, not a single-byte entrance probe.
        for x in (31, 32, 33):
            assert m.sprite(n=17, image=1, x=x, y=60+x-30) == 1
            m.published(2, 1, x, 60+x-30)
        assert m.read(PIN, 32) == before
        # The Bobs/Swap path remains executable on the same AP20 image.
        if kind == "baseline":
            assert m.bob_token("aga swap") == 1
            assert m.sprite(n=17, image=1, x=34, y=65) == 1
            m.published(2, 1, 34, 65)
        assert m.off(17) == 1
        # The original OS Off and native snapshot release operate together.
        m.copper_call("off")
        m.detached()
        m.cleared()
        assert m.sprite(n=17, image=1, x=30, y=60) == 1
        m.published(2, 1, 30, 60)
        assert m.off(17) == 1
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.ext and not m.copper_blocks
        m.empty_wide()
        assert m.allocations == base and m.os_pointer() == pointer
        print("G6_ALPHA22_INTEGRATED_LIFECYCLE_PASS", placement, kind,
              "native On/Sprite/Swap/Off/Close + owned heap cleaned", flush=True)


def valid_drift(image, info, placement):
    with patch.object(shared, "PIN", PIN):
        m = Integrated(image, info, "baseline", placement)
        base = dict(m.allocations)
        m.prepare_list()
        m.copper_call("on")
        ptr = m.mirror_verified()
        loc = m.data+10
        original = m.word(loc)
        assert original == 0xF00
        m.put16(loc, 0xF01)
        before = len(m.ext_events)
        assert m.sprite(n=17, image=1, x=30, y=60) != 1
        assert not m.get(PIN) and len(m.ext_events) == before
        # Snapshot is not prematurely released on a Sprite rejection.
        assert m.get(PIN+32) == ptr and ptr in m.mirror_allocs
        m.put16(loc, original)
        assert m.sprite(n=17, image=1, x=30, y=60) != 1
        assert not m.get(PIN) and len(m.ext_events) == before
        m.copper_call("off")
        m.detached()
        m.cleared()
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.copper_blocks and not m.ext
        m.empty_wide()
        assert m.allocations == base
        print("G6_ALPHA22_INTEGRATED_VALID_RGB4_DRIFT_REFUSED_PASS",
              placement, "F00->F01 sticky, zero OS Sprite writes", flush=True)


def allocation_failure(image, info, placement):
    with patch.object(shared, "PIN", PIN):
        m = Integrated(image, info, "baseline", placement)
        base = dict(m.allocations)
        m.prepare_list()
        m.mirror_fail = True
        m.copper_call("on")
        assert not m.get(PIN) and not m.mirror_allocs
        before = len(m.ext_events)
        assert m.sprite(n=17, image=1, x=30, y=60) != 1
        assert len(m.ext_events) == before
        m.mirror_fail = False
        m.copper_call("off")
        m.detached()
        m.cleared()
        # Successful retry with real On, after cleanup.
        m.prepare_list()
        m.copper_call("on")
        m.mirror_verified()
        assert m.sprite(n=17, image=1, x=30, y=60) == 1
        m.published(2, 1, 30, 60)
        assert m.off(17) == 1
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.copper_blocks and not m.ext
        m.cleared()
        m.empty_wide()
        assert m.allocations == base
        print("G6_ALPHA22_INTEGRATED_ALLOC_FAIL_RECOVERY_PASS", placement,
              "no published PIN, Close frees private snapshot", flush=True)


def close_abort(image, info, placement):
    with patch.object(shared, "PIN", PIN):
        m = Integrated(image, info, "baseline", placement)
        base = dict(m.allocations)
        m.prepare_list()
        m.copper_call("on")
        m.mirror_verified()
        m.close_ok = False
        m.bob_token("aga screen close")
        assert m.get(STATE) and not m.get(PIN)
        assert not m.mirror_allocs and m.mirror_freed == 1
        assert m.sprite(n=17, image=1, x=30, y=60) != 1
        m.close_ok = True
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.copper_blocks
        m.cleared()
        m.empty_wide()
        assert m.allocations == base
        print("G6_ALPHA22_INTEGRATED_CLOSE_ABORT_RECOVERY_PASS", placement,
              "failed Close cannot reuse old publication", flush=True)


def check_binary(image, info, alpha20):
    assert sha256(alpha20).hexdigest() == SHA20
    toks, parts, _ = unpack_ap20(image)
    original, old_parts, _ = unpack_ap20(alpha20)
    assert toks == original and len(parts) == len(old_parts) == 257
    changed = {i for i, (new, old) in enumerate(zip(parts, old_parts))
               if new != old}
    assert changed == {36, 38, 40, CORE, SPRITE}, changed
    growth = len(parts[CORE]) - PIN_AT + info["g6_delta"]
    assert growth == info["g6_total_growth"] and growth <= 2048
    assert pc16_displacements(parts) == pc16_displacements(old_parts)
    assert len(parts[CORE]) <= 65534
    audit = inspect(parse(image))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    print("G6_ALPHA22_INTEGRATED_AP20_PASS", len(image),
          sha256(image).hexdigest(), "growth", growth, "reserve", 2048-growth,
          "groups", sorted(changed), "PC16/ABI PASS", flush=True)


TRACE_SHA = "26fdc0aed88aa9bef1879c3c984283d75a43ae948e5d9fe1d92966ca57584089"
SHA21 = "9d38f38e60e19148b0ceccf2f3675463fc864ddf473e7317e317614a9319859b"


def read_trace(raw):
    """Read the author's original CRLF log. Remap pointers, retain raw words."""
    assert sha256(raw).hexdigest() == TRACE_SHA
    lines = [" ".join(line.split()) for line in raw.decode("ascii").splitlines()]
    for witness in ("SOURCE_TAG G6_ALPHA21_CONCURRENT_V2", "PRG_STATE 1 RUN_MODE RUNTIME",
                    "EXPECTED LIB SHA256 " + SHA21, "D21 STOP 20",
                    "EXIT MODE 1 STAGE 311 RC -115 ERR 52", "D21 COUNT MAX 9 1024",
                    "D21 PIN 36 54", "D21 MODE MASKS 20480 0",
                    "D21 STATE WH 320 256 VP WH 320 256"):
        assert witness in lines, witness

    def values(label):
        prefix = "D21 " + label + " "
        row, = [line[len(prefix):] for line in lines if line.startswith(prefix)]
        return tuple(map(int, row.split()))

    def words(label):
        return b"".join(pack(">3H", *values(f"{label} {i}")) for i in range(9))

    nxt, start, cursor = values("CL NEXT INS PTR")
    assert nxt == 0 and cursor-start == 48
    data = words("ITEM")
    assert data == words("COPY") and data[-6:] == shared.END
    assert all(data[i:i+2] == b"\xf1\x80" for i in range(8, 48, 12))
    assert values("GFX VER REV VIEW LOF MODES")[:2] == (40, 24)
    assert values("CPR START COUNT")[1] == 580
    return data, cursor-start


def phase_replay(alpha21, image, trace):
    """Execute the actual AP20 Sprite mode phase, stopping before ColorMap.
    Synthetic RAM and positive TypeOfMem only. The full calls below use
    real native On and never seed the PIN or mirror from the host.
    """
    from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn import m68k_const as reg
    from struct import unpack_from
    assert sha256(alpha21).hexdigest() == SHA21
    data, delta = trace
    code, state, frame, screen = 0x10000, 0x30000, 0x50000, 0x60000
    vp, pin = screen+44, state+PIN_AT-0x1c2
    user, cl, items, copy = 0x70000, 0x71000, 0x72000, 0x74000
    gfx, view, cpr, lof, execbase = 0x80000, 0x81000, 0x82000, 0x83000, 0x90000
    total = 0

    def execute(binary, cursor, stream, expected, *, saved=None, mirror=None):
        nonlocal total
        part = unpack_ap20(binary)[1][SPRITE]
        assert part[0x3014:0x301c] == bytes.fromhex("257cffffff8d0084")
        assert part[0x305c:0x3064] == bytes.fromhex("257cffffff8c0084")
        assert part[0x309c:0x30a2] == bytes.fromhex("70004cdf000e")
        cpu = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
        cpu.ctl_set_cpu_model(reg.UC_CPU_M68K_M68020)
        cpu.mem_map(0, 0x100000)

        def put(addr, fmt, *values):
            cpu.mem_write(addr, pack(">"+fmt, *values))

        cpu.mem_write(code, part)
        put(4, "I", execbase)
        cpu.mem_write(execbase-534, bytes.fromhex("70014e75"))
        for r, value in (("SR", 0x2000), ("A7", 0xf0000), ("A2", frame),
                         ("D1", 320), ("D2", 256)):
            cpu.reg_write(getattr(reg, "UC_M68K_REG_"+r), value)
        put(frame+24, "I", state)
        put(frame+36, "I", vp)
        put(state, "I", screen)
        put(vp+20, "IHH", user, 320, 256)
        put(vp+32, "H", 0x5000)
        put(screen+342, "I", user | 3)
        put(pin, "10I", vp, user, cl, items, gfx, view, cpr, lof, copy, len(stream))
        if binary is not alpha21:
            put(pin+40, "I", items+(cursor if saved is None else saved))
        put(user+4, "II", cl, cl)
        put(cl+12, "II", items, items+cursor)
        put(cl+28, "HH", len(stream)//6, 1024)
        put(gfx+34, "I", view)
        put(gfx+50, "I", lof)
        put(gfx+158, "H", 0x5000)
        put(view, "II", vp, cpr)
        put(view+16, "H", 0x5000)
        put(cpr+4, "IH", lof, 580)
        assert items+len(stream) <= copy and copy+len(stream) <= gfx
        cpu.mem_write(items, stream)
        cpu.mem_write(copy, stream if mirror is None else mirror)
        stops = []

        def stop(uc, pc, size, user_data):
            stops.append(pc-code)
            uc.emu_stop()

        for offset in (0x305c, 0x309c):
            cpu.hook_add(UC_HOOK_CODE, stop, begin=code+offset, end=code+offset)
        cpu.emu_start(code+0x3014, 0, count=200000)
        assert stops == [0x305c if expected else 0x309c], (cursor, stops, stream[:12])
        assert unpack_from(">I", cpu.mem_read(pin, 4))[0] == (vp if expected else 0)
        assert cpu.mem_read(items, len(stream)) == stream
        total += 1

    short = data.replace(b"\xf1\x80", b"\x01\x80")
    for pos in (delta, len(data)):
        for stream in (data, short):
            execute(alpha21, pos, stream, pos == len(data) and stream == short)
            execute(image, pos, stream, True)
    for pos in (0, delta-6, delta-1, delta+1, delta+2, delta+4, delta+7, delta+12):
        execute(image, pos, data, False)
    execute(image, 54, data, False, saved=48)
    execute(image, 48, data, False, saved=54)
    execute(image, delta, data, False, mirror=short)
    execute(image, delta, data[:-1]+b"\xfe", False)
    for base in (0, 0xf000):
        for dest in (0x17e, 0x180, 0x181, 0x19e, 0x1be, 0x1bf, 0x1c0):
            changed = data[:8]+pack(">H", base+dest)+data[10:]
            execute(image, delta, changed, dest in (0x180, 0x19e, 0x1be))
    for dest in (0x1180, 0x8180, 0xe180, 0xf380, 0xffff):
        execute(image, delta, data[:8]+pack(">H", dest)+data[10:], False)
    for count in (2, 1023):
        stream = data[6:12]*(count-1)+shared.END
        for pos in (len(stream)-6, len(stream)):
            execute(image, pos, stream, True)
    print("G6_ALPHA22_PHASE_PASS", total, "old V2 refused, new V2 accepted",
          "cursor, address, drift, CEND and count bounds", flush=True)


class RuntimeV2(Integrated):
    """Simulate the observed post-merge representation before On captures it."""
    def synthesize_merge(self):
        shared.Shared.synthesize_merge(self)
        data, cursor = self.trace
        assert self.read(self.data, 54) == data.replace(b"\xf1\x80", b"\x01\x80")
        self.uc.mem_write(self.data, data)
        self.put32(self.coplist+16, self.data+cursor)


def trace_lifecycle(image, info, trace, placement):
    with patch.object(shared, "PIN", PIN):
        m = RuntimeV2(image, info, "baseline", placement)
        m.trace = trace
        base = dict(m.allocations)
        pointer = m.os_pointer()
        m.prepare_list()
        m.copper_call("on")
        ptr = m.mirror_verified()
        assert m.read(ptr, 54) == trace[0] and m.get(PIN+40) == m.data+48
        assert m.sprite(n=17, x=96, y=80, image=1) == 1
        m.published(2, 1, 96, 80)
        m.copper_call("off", want=0)
        assert m.bob_token("aga swap") == 1
        assert m.sprite(n=17, x=104, y=84, image=1) == 1
        m.published(2, 1, 104, 84)
        assert m.off(17) == 1
        before = len(m.ext_events)
        m.put32(m.coplist+16, m.data+54)
        assert m.sprite(n=17, x=96, y=80, image=1) == -115
        m.put32(m.coplist+16, m.data+48)
        assert m.sprite(n=17, x=96, y=80, image=1) != 1
        assert not m.get(PIN) and len(m.ext_events) == before
        m.copper_call("off")
        m.detached()
        m.cleared()
        m.bob_token("aga screen close")
        m.empty_wide()
        assert not m.get(STATE) and not m.ext and not m.copper_blocks
        assert m.allocations == base and m.os_pointer() == pointer
        print("G6_ALPHA22_V2_PASS", placement, "Sprite 17, Swap, Off, drift refused, Close", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", type=Path, required=True)
    parser.add_argument("--reference-alpha14", type=Path, required=True)
    parser.add_argument("--candidate-alpha20", type=Path, required=True)
    parser.add_argument("--alpha21", type=Path, required=True)
    parser.add_argument("--trace", type=Path, required=True)
    args = parser.parse_args()
    trace = read_trace(args.trace.read_bytes())
    alpha20 = args.candidate_alpha20.read_bytes()
    with TemporaryDirectory(prefix="g6_alpha21_integrated_") as folder:
        image, info, _ = build(args.vasm.resolve(),
                               args.reference_alpha14.resolve(), alpha20,
                               Path(folder))
        check_binary(image, info, alpha20)
        assert b"0.15.0-alpha.22" in unpack_ap20(image)[2]
        phase_replay(args.alpha21.read_bytes(), image, trace)
        for placement in ("runtime", "direct"):
            trace_lifecycle(image, info, trace, placement)
            for kind in ("baseline", "repeat_bplcon3",
                         "repeat_user_wait", "interleave_user_move"):
                full_lifecycle(image, info, kind, placement)
            valid_drift(image, info, placement)
            allocation_failure(image, info, placement)
            close_abort(image, info, placement)
        print("G6_ALPHA22_INTEGRATED_CPU_DONE 16 complete scenarios,"
              " real MC68020 code, OS only modeled; Gates B/C/D NOT RUN",
              flush=True)


if __name__ == "__main__":
    main()
