#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact alpha.26 G2/G3 CPU regression; AMOS/Exec/Gfx/DOS/SDK MOCKED.

Authenticate the active routes against the original source emitters.
Test native G2 bank creation/stage and the native AGBO notification in one
MC68020 VM, plus independent multiplane G2/G3 CPU oracles. No Lib writes,
no production source changes, no actual WinUAE Runtime B/Compiler C/D.
"""
from __future__ import annotations

import argparse
import json
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from
from types import ModuleType
from unittest.mock import patch

from audit_ap20 import walk_tokens
from compiler_relocation import RBSR, unpack_ap20
from compiler_bridge_v2_probe import DISPATCH_V2
from verify_g5_g6_alpha26_delivery import ROOT, ALPHA26_SHA, LAST_GOOD_SHA
from m19_g5_ficon_min_source import ROUTES, emit_pair
from build_m19_g23_multiplane_batch_candidate import COMMANDS
from m19_g3_iff_to_chunky_dynamic_emit import emit_g3_iff_to_chunky
from c2p_r77_close_emit import emit_close

RECEIPT = "G23_ALPHA26_EXACT_SOURCE_ROUTES.json"
INTEGRATED = ("aga f icon bank create", "aga f chip bank create",
              "aga f chip stage")


def verified_routes():
    raw = (ROOT / "dist/AMOSPro_AGA.Lib").read_bytes()
    protected = (ROOT / "dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    assert len(raw) == 201184 and sha256(raw).hexdigest() == ALPHA26_SHA
    assert sha256(protected).hexdigest() == LAST_GOOD_SHA
    tokens, parts, _ = unpack_ap20(raw)
    assert len(parts) == 260
    rows = {r["name"]: r for r in walk_tokens(tokens) if r["signature"]}
    source = {name: emit_pair(name)[1] for name in ROUTES}
    source.update({name: emitter()[0] for name, emitter, _, _ in COMMANDS})
    source["aga iff to chunky"] = emit_g3_iff_to_chunky()[0]
    source["aga c2p close"] = emit_close()[0]
    proof = {}
    for name, body in sorted(source.items()):
        row = rows[name]
        entry = row["function"]
        stub = parts[entry]
        if stub.startswith(RBSR):
            assert stub[6:8] == b"\x4e\x75", name
            group, offset = unpack_from(">HH", stub, 2)
            assert parts[group].startswith(DISPATCH_V2), name
            start = len(DISPATCH_V2) + offset
        else:
            group, offset, start = entry, 0, 0
        actual = parts[group][start:start+len(body)]
        assert actual == body, (name, group, start, len(body),
                                sha256(actual).hexdigest(),
                                sha256(body).hexdigest())
        proof[name] = dict(entry=entry, group=group, offset=offset,
                           body_bytes=len(body), sha256=sha256(body).hexdigest())
    assert len(proof) == 13  # 7 FICON/FICHIP, 5 dynamic G3, explicit C2P Close.
    assert all(proof[n]["group"] == 145 for n in INTEGRATED)
    print("G23_ALPHA26_SOURCE_ROUTE_IDENTITY_PASS", json.dumps(proof, sort_keys=True),
          flush=True)
    return raw, proof


def prepare(out):
    _, routes = verified_routes()
    out.mkdir(parents=True, exist_ok=True)
    (out / RECEIPT).write_text(json.dumps(dict(alpha26=ALPHA26_SHA,
                                               routes=routes), sort_keys=True),
                               encoding="ascii")


def integrated(out):
    from amos_main_abi import main_index
    from amos_link_test_support import relocate, MAIN_TOKENS, LB_SIZE
    from test_m5_generic import AMOS, EXEC, AR, DR, STACK, STOP
    from test_m19_p0a_r88_bank_gate_a import SelectMachine, HEAD
    from test_m19_p0a_r88_get_gate_a import CaptureMachine
    from test_m19_g5_aba_p2f_64_bobs_exact_cpu import (
        fixture, images, picture, paint_events, TOTAL,
    )
    from test_m19_g5_aba_alpha26_amos_events_cpu import ready_frame, finished
    from test_m19_g5_aba_p2e_ap20_candidate_cpu import (
        RECEIPT_FILE, G6_CORE_FILE, EXPECTED_IMAGE_SHA,
    )
    from test_m19_p0j_swap_barrier_gate_a import READY, DB
    import m18_ficon16_model as model
    import m18_ficon_chip_cache as cache
    from m18_ficon16_model import build_bank
    from m18_ficon_chip_cache import empty_payload, stage
    from unicorn import UC_HOOK_CODE
    from unicorn.m68k_const import UC_M68K_REG_PC, UC_M68K_REG_SR

    receipt = json.loads((out / RECEIPT).read_text("ascii"))
    assert receipt["alpha26"] == ALPHA26_SHA
    source_receipt = json.loads((out / RECEIPT_FILE).read_text("ascii"))
    assert source_receipt["candidate_sha256"] == EXPECTED_IMAGE_SHA
    core = (out / G6_CORE_FILE).read_bytes()
    assert sha256(core).hexdigest() == source_receipt["g6_core_sha256"]
    assert source_receipt["g6_copper_group"] == 145
    bodies = {}
    for name in INTEGRATED:
        r = receipt["routes"][name]
        assert r["group"] == 145
        start = len(DISPATCH_V2) + r["offset"]
        body = core[start:start+r["body_bytes"]]
        assert sha256(body).hexdigest() == r["sha256"]
        assert body == emit_pair(name)[1], name
        bodies[name] = (r["offset"], body)

    native, labels = fixture(out)
    old_service = SelectMachine.service
    old_os = CaptureMachine.os_call
    base = 0xb40000
    trampoline = base - 0x200
    args_addr = 0x58000
    canary = b"G23_BANK_GUARD"

    def service(m, uc, address, size, user):
        name = m.targets.get(address)
        if not getattr(m, "g23_active", False) or name not in (
                "Bnk.Reserve", "Bnk.Change", "Bnk.Eff"):
            return old_service(m, uc, address, size, user)
        assert m.a(5) == AMOS
        m.calls.append(name)
        if name == "Bnk.Reserve":
            number, flags, total = m.d(0), m.d(1), m.d(2)
            bank_name = bytes(uc.mem_read(m.a(0), 8))
            assert number in (12, 13) and not m.find(number)
            assert (flags, total, bank_name) == (
                (1, 300, b"FICON8  ") if number == 12 else
                (3, 301, b"FICHIP8 "))
            node = m.heap_next
            m.heap_next = (node + 24 + total + len(canary) + 15) & ~15
            assert m.heap_next < trampoline
            m.put(node, m.get(HEAD))
            m.put(node+4, total+16)
            m.put(node+8, number)
            uc.mem_write(node+12, pack(">HH8s", flags, 0, bank_name))
            uc.mem_write(node+24, bytes(total)+canary)
            m.put(HEAD, node)
            m.alive.add(node)
            m.g23_banks[number] = (node, total, flags)
            m.allocations += 1
            uc.reg_write(DR[0], node+24)
            uc.reg_write(DR[1], 0xdeadbeef)
            uc.reg_write(AR[0], 0xbad000)
            uc.reg_write(AR[1], 0xbad100)
            return m._rts()
        if name == "Bnk.Eff":
            raise AssertionError("Unexpected cleanup of valid new G2 bank")
        # AMOS dispatcher model: save A0, pass list head, execute the REAL
        # active BankChange callback on the same CPU/stack, restore A0.
        assert m.event() == m.entry + m.labels["notify_entry"]
        m.notifications += 1
        sp = m.a(7)
        m.put(sp-8, trampoline)
        m.put(sp-4, m.a(0))
        uc.reg_write(AR[7], sp-8)
        uc.reg_write(AR[0], m.get(HEAD))
        uc.reg_write(UC_M68K_REG_PC, m.event())

    def os_call(m, uc, address, size, user):
        if address == EXEC-534 and getattr(m, "g23_active", False):
            for node, total, flags in m.g23_banks.values():
                if node <= m.a(1) < node+24+total:
                    return m._os_return(flags)
        return old_os(m, uc, address, size, user)

    def invoke(m, pc, arguments, expected):
        for i, reg in enumerate(DR):
            m.uc.reg_write(reg, 0x61230000+i)
        for i, reg in enumerate(AR[:7]):
            m.uc.reg_write(reg, 0x40000+256*i)
        m.uc.reg_write(AR[5], AMOS)
        m.uc.reg_write(AR[3], args_addr)
        for i, arg in enumerate(reversed(arguments[:-1])):
            m.put(args_addr+4*i, arg)
        m.uc.reg_write(DR[3], arguments[-1])
        saved = {r: m.uc.reg_read(r) for r in DR+AR[:7]}
        m.uc.reg_write(UC_M68K_REG_SR, 0x2000)
        m.uc.reg_write(AR[7], STACK)
        m.put(STACK, STOP)
        m.g23_active = True
        try:
            m.uc.emu_start(pc, STOP, count=2000000)
        finally:
            m.g23_active = False
        assert m.uc.reg_read(UC_M68K_REG_PC) == STOP
        assert m.a(7) == STACK+4
        assert m.a(3) == args_addr+4*(len(arguments)-1)
        assert m.d(2) == 0 and m.d(3) == expected
        for r, value in saved.items():
            if r not in (DR[2], DR[3], AR[3]):
                assert m.uc.reg_read(r) == value, ("ABI", r)

    with patch.object(SelectMachine, "service", service), \
         patch.object(CaptureMachine, "os_call", os_call), \
         patch.object(model, "MIN_COUNT", 1), patch.object(cache, "MIN_COUNT", 1):
        for layout in ("interpreted", "compiled"):
            m, selected = ready_frame(native, labels, layout)
            m.g23_active = False
            m.g23_banks = {}
            assert m.heap_next < trampoline
            for name in ("Bnk.Reserve", "Bnk.Eff"):
                idx = main_index(name)
                addr = m.get(MAIN_TOKENS-LB_SIZE-4-4*idx)
                assert addr not in m.targets
                m.targets[addr] = name
                m.uc.mem_write(addr, b"\x4e\x75")
            m.uc.mem_write(trampoline, bytes.fromhex("205f4e75"))
            m.uc.mem_write(base, DISPATCH_V2)
            entries = {}
            for i, (name, (off, body)) in enumerate(bodies.items()):
                start = base+len(DISPATCH_V2)+off
                m.uc.mem_write(start, relocate(body, start, {}, m.uc))
                pc = base-0x100+i*0x20
                stub = (pack(">HhHH", 0x6100, base-pc-2, off, 0x4e75)
                        if layout == "interpreted" else
                        pack(">HIHH", 0x4eb9, base, off, 0x4e75))
                m.uc.mem_write(pc, stub)
                entries[name] = pc

            hits = []
            callback = m.event()
            m.uc.hook_add(UC_HOOK_CODE,
                          lambda uc, addr, size, _: hits.append(addr),
                          begin=callback, end=callback)
            # Preexisting AGBO numbers must be refused without notification.
            before = m.read_back()
            allocs = m.chip_allocs
            paints = len(paint_events(m))
            notifications = m.notifications
            source_banks = {n: m.bank_payload(n) for n in (10, 11)}
            for name, bank in zip(INTEGRATED[:2], (10, 11)):
                invoke(m, entries[name], (bank, 1), 0)
            assert not hits and m.notifications == notifications
            invoke(m, entries[INTEGRATED[0]], (12, 1), 1)
            assert m.bank_payload(12) == build_bank((bytes(256),))
            invoke(m, entries[INTEGRATED[1]], (13, 1), 1)
            assert m.bank_payload(13) == empty_payload(1)
            invoke(m, entries[INTEGRATED[2]], (12, 13, 1), 1)
            assert m.bank_payload(13) == stage(empty_payload(1), m.bank_payload(12), 1)
            assert hits == [callback, callback]
            assert m.notifications == notifications+2
            assert m.read_back() == before and m.chip_allocs == allocs
            assert len(paint_events(m)) == paints and m.selected_triple() == selected
            assert source_banks == {n: m.bank_payload(n) for n in (10, 11)}
            expected = picture(before, images(m))
            assert m.frame() == 1 and m.status() == READY
            assert m.read_back() == expected
            assert m.chip_allocs == allocs+2
            assert len(paint_events(m)) == paints+TOTAL
            assert m.selected_triple() == selected
            assert m.invoke_guard("swap") == 1
            m.put(DB+20, 0)
            keep = {n: m.bank_payload(n) for n in (12, 13)}
            finished(m)
            assert keep == {n: m.bank_payload(n) for n in (12, 13)}
            for node, total, _ in m.g23_banks.values():
                assert bytes(m.uc.mem_read(node+24+total, len(canary))) == canary
            print("G23_ALPHA26_64BOBS_FAST_ICON_BANK_EVENTS_PASS", layout,
                  "2 native Create callbacks, Stage, 2 occupied refusals,"
                  "64 pixel-exact Bobs, 2 lazy Chip restages, Close;"
                  " AMOS/OS MOCK", flush=True)


def source_cpu():
    raw, routes = verified_routes()
    import test_m5_generic as generic
    from unicorn.m68k_const import UC_CPU_M68K_M68020
    import m18_ficon16_model as model
    import m18_ficon_chip_cache as cache
    import test_m19_g5_ficon_min_cpu as minimum
    import test_m19_g2_ficon_multiplane_ap20 as draw
    import test_m19_g2_ficon_capture as capture
    import test_m19_g2_ficon_chip_ap20 as blit

    # These pre-existing G2 harnesses execute the same source body proved
    # above; their isolated AP20/OS fixtures are not real AMOS.
    with patch.object(generic, "UC_CPU_M68K_M68000", UC_CPU_M68K_M68020), \
         patch.object(model, "MIN_COUNT", 1), patch.object(cache, "MIN_COUNT", 1):
        minimum.formats()
        minimum.native()
        paint = emit_pair("aga f icon")[1]
        grab = emit_pair("aga f icon capture")[1]
        binary = minimum.wrapped(blit.build()[0], {61: "aga f blit"})
        n = 0
        for depth in range(1, 9):
            icons, cached = blit.make_fixtures(depth, 0x26)
            for x, y in ((1, 3), (-7, 21), (64, 42)):
                for mode in (0, 1):
                    n += draw.call(paint, depth=depth, icons=icons, icon=4,
                                   x=x, y=y, mode=mode)
                    for layout in ("interpreted", "compiled"):
                        n += blit.case(binary, layout=layout, depth=depth,
                                       cache=cached, source_pixels=icons,
                                       index=4, x=x, y=y, mode=mode)
            capture.case(grab, depth=depth, icon=4)
            n += 1
        print("G23_ALPHA26_FICON_FICHIP_MULTIPLANE_PASS", n,
              "additional cases; 1..8 planes, MOCK OS", flush=True)

        import test_m19_g3_c2p_dynamic_open as copen
        import test_m19_g3_c2p_dynamic_convert as convert
        import test_m19_g3_c2p_dynamic_blit as cblit
        import test_m19_g3_c2p_dynamic_zoom as zoom
        import test_m19_g3_iff_to_chunky_dynamic as chunky
        for suite in (copen, convert, cblit, zoom, chunky):
            suite.main()

        # Exact explicit C2P Close body with the dynamic Open model.
        from machine68k import Register
        close_body = emit_close()[0]
        close_address = copen.CODE + 0x5000
        for depth in range(1, 9):
            h = copen.Harness(depth=depth, width=320, height=200)
            try:
                h.mem.w_block(close_address, close_body)

                def close():
                    h.calls = []
                    h.cpu.w_sp(copen.STACK)
                    h.mem.w32(copen.STACK, copen.STOP)
                    for reg, value in copen.SAVED.items():
                        h.cpu.w_reg(reg, value)
                    h.cpu.w_reg(Register.A3, copen.ARGS)
                    h.cpu.w_reg(Register.D3, 0x87654321)
                    h.cpu.w_pc(close_address)
                    result = h.m.execute(2000000)
                    assert result.result is h.end
                    assert h.cpu.r_sp() == copen.STACK+4
                    assert h.cpu.r_reg(Register.A3) == copen.ARGS
                    assert h.cpu.r_reg(Register.D2) == 0
                    for reg, value in copen.SAVED.items():
                        assert h.cpu.r_reg(reg) == value
                    assert h.mem.r_block(copen.DB+48, 9) == b"DB_CANARY"
                    return h.cpu.r_reg(Register.D3)

                assert close() == 0 and not h.calls
                assert h.run() == 1
                state = h.mem.r_block(copen.STATE, 40)
                db = h.mem.r_block(copen.DB, 24)
                assert close() == 1
                assert h.calls == ["waitblit", "destroy", "closelib"]
                assert h.mem.r_block(copen.DB+24, 20) == bytes(20)
                assert h.mem.r_block(copen.STATE, 40) == state
                assert h.mem.r_block(copen.DB, 24) == db
                assert close() == 0 and not h.calls
                assert h.run() == 1
                assert close() == 1
                assert h.calls == ["waitblit", "destroy", "closelib"]
            finally:
                h.cleanup()
        print("G23_ALPHA26_C2P_OPEN_CLOSE_1_TO_8_PLANES_PASS", 8,
              "explicit Close, double Close, reopen; SDK MOCK", flush=True)

    # Reuse the L1 IFF CPU oracle, adapting only its historic hardcoded
    # CORE group number to the actual alpha.26 group. Execute exact AP20
    # stubs + full CORE, including the out-of-window L1_IffGuard.
    import test_m19_p2d_l1_safeport_gate_a as l1
    source = Path(l1.__file__).read_text()
    for before, after in (("self.u.mem_write(GROUP,parts[142])",
                           "self.u.mem_write(GROUP,parts[145])"),
                          ("assert group==142", "assert group==145")):
        assert source.count(before) == 1
        source = source.replace(before, after)
    fixture_module = ModuleType("_g23_iff_alpha26")
    fixture_module.__file__ = l1.__file__
    exec(compile(source, l1.__file__, "exec"), vars(fixture_module))
    n = 0
    for layout in ("runtime", "compiled"):
        for front in (0, 1):
            for depth in range(1, 9):
                for flags, ready, port, ok, calls in (
                        (0, None, True, True, 0),
                        (3, 0, True, True, 1),
                        (3, None, True, False, 1),
                        (3, 0, False, False, 0)):
                    m = fixture_module.Machine(raw, layout, front, depth,
                                               flags, ready, port,
                                               compressed=bool(front))
                    n += fixture_module.check(m, "iff", flags, ok, calls, 0)
                bad = fixture_module.Machine(raw, layout, front, depth, 3, 0,
                                             malformed=True, compressed=True)
                n += fixture_module.check(bad, "iff", 3, False, 0, 0)
    assert n == 160
    print("G23_ALPHA26_IFF_LOAD_SAFEPORT_EXACT_AP20_PASS", n,
          "1..8 planes, raw/ByteRun1, 2 AP20 placements, MOCK DOS/Gfx/Exec",
          flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare", action="store_true")
    mode.add_argument("--integrated", action="store_true")
    mode.add_argument("--source-cpu", action="store_true")
    p.add_argument("--fixture-dir", type=Path)
    a = p.parse_args()
    if a.prepare or a.integrated:
        if a.fixture_dir is None:
            p.error("--fixture-dir required")
        (prepare if a.prepare else integrated)(a.fixture_dir)
    else:
        source_cpu()
