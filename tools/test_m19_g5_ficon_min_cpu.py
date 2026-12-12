#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exercise the source bodies verified by the P4b linker. No install or promotion."""
import argparse
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

import m18_ficon16_model as model
import m18_ficon16_abk as abk
import m18_ficon_chip_cache as cache
from compiler_bridge_v2_probe import unwrap_native_parts_v2, wrap_native_ap20_v2
from compiler_relocation import repack_ap20, unpack_ap20
from m19_g5_ficon_min_source import build, emit_pair


def reject(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError((fn.__name__, 'expected refusal'))


def formats():
    icon = bytes(range(256))
    for n in (0, 4097):
        reject(model.build_bank, (icon,) * n)
        reject(cache.empty_payload, n)
    for n in (1, 2, 3, 4, 4096):
        raw = model.build_bank((icon,) * n)
        assert len(raw) == 12 + n * 288
        assert abk.parse_abk(abk.make_abk(10, raw))[2].raw == raw
        blank = cache.parse_abk(cache.make_abk(n))[1].data
        assert len(blank) == 12 + n * 289
        staged = cache.stage(blank, raw, n)
        assert staged[-n:] == bytes(n-1) + b'\1'
        assert len(cache.parse_cache(staged).slot(n)) == 288
        for bad in (0, n+1):
            reject(cache.stage, blank, raw, bad)
        reject(cache.parse_cache, staged[:-1])
        reject(model.parse_bank, raw[:-1])
    print("FICON/FICHIP formats PASS", flush=True)


def fixture(name, old, new):
    # Isolated adaptations of historical mocks. Never edit their source files.
    path = Path(__file__).with_name(name + '.py')
    source = path.read_text()
    assert source.count(old) == 1
    module = ModuleType('_small_' + name)
    module.__file__ = str(path)
    exec(compile(source.replace(old, new), str(path), 'exec'), vars(module))
    return module


def wrapped(binary, entries):
    # The existing CPU harnesses require their original AP20 entry numbers.
    tokens, bodies = unwrap_native_parts_v2(binary)
    for index, name in entries.items():
        old, new = emit_pair(name)
        assert bodies[index].startswith(old)
        bodies[index] = new + bodies[index][len(old):]
    title = unpack_ap20(binary)[2]
    result = wrap_native_ap20_v2(repack_ap20(binary, tokens, bodies, title), title)
    assert unwrap_native_parts_v2(result) == (tokens, bodies)
    return result


def native():
    import test_m18_r65_ficon_bank_put_gate_a as put
    import test_m19_g2_ficon_multiplane_ap20 as draw
    import test_m19_g2_ficon_capture as capture
    import test_m19_g2_ficon_chip_ap20 as blit
    create = fixture('test_m18_r64_ficon_bank_create_gate_a',
                     '1164<=total', '300<=total')
    chip = fixture('test_m18_r66_fichip_dynamic_gate_a',
                   '12+4*289<=total', '12+289<=total')
    a = wrapped(create.build()[0], {62: 'aga f icon bank create'})
    b = wrapped(put.build()[0], {63: 'aga f icon bank put'})
    c = wrapped(chip.build()[0], {64: 'aga f chip bank create', 65: 'aga f chip stage'})
    d = wrapped(blit.build()[0], {61: 'aga f blit'})
    paint = emit_pair('aga f icon')[1]
    grab = emit_pair('aga f icon capture')[1]
    for layout in ('interpreted', 'compiled'):
        for n in (0, 1, 2, 3, 4, 4096, 4097):
            valid = 1 <= n <= 4096
            m = create.BankMachine(a, layout=layout)
            assert m.run_create(count=n) == int(valid)
            if valid:
                assert m.total == 12 + 288*n
                assert bytes(m.uc.mem_read(create.NEW_BANK, m.total)) == model.build_bank((bytes(256),)*n)
                assert bytes(m.uc.mem_read(create.NEW_BANK+m.total, len(create.CANARY))) == create.CANARY
            else:
                assert not m.reserve_count
            chip.CreateMachine(c, layout).run(count=n, expected=int(valid))
            if not valid:
                continue
            put.PutMachine(b, layout=layout, count=n).run_put(icon=n)
            chip.StageMachine(c, layout, src_count=n, cache_count=n).run(n)
            if n > 4:
                continue
            put.PutMachine(b, layout=layout, count=n).run_put(icon=n+1, expected=False)
            chip.StageMachine(c, layout, src_count=n, cache_count=n).run(n+1, expected=0)
            icons = blit.ICONS[-n:]
            staged = cache.stage(cache.empty_payload(n), model.build_bank(icons), n)
            blit.case(d, layout=layout, index=n, cache=staged, source_pixels=icons)
            blit.case(d, layout=layout, index=n+1, cache=staged, expect_ok=False)
        print('Bank create/put/stage/blit PASS', layout, flush=True)

    for n in (1, 2, 3, 4):
        # Size the simulated bank and its guard before the harness installs it.
        class SmallBank(draw.Harness):
            def __init__(self, *args, **kwargs):
                with patch('test_opt020_p3_native_gate_a.build_bank',
                           lambda icons: model.build_bank(icons[:n])):
                    super().__init__(*args, **kwargs)

        with patch.object(draw, 'Harness', SmallBank), patch.object(capture, 'Harness', SmallBank):
            for depth in (1, 8):
                icons = draw.icons_for(depth)[-n:]
                for index in (n, n+1):
                    draw.call(paint, depth=depth, icons=icons, icon=index, x=1, y=1,
                              mode=1, expect=int(index == n))
                    capture.case(grab, depth=depth, icon=index, expect=index == n)
    print('MC68020 draw and capture PASS', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--vasm', type=Path, required=True)
    parser.add_argument('--reference-alpha14', type=Path, required=True)
    args = parser.parse_args()
    build(args.vasm, args.reference_alpha14)
    with patch.object(model, 'MIN_COUNT', 1), patch.object(cache, 'MIN_COUNT', 1):
        formats()
        native()
