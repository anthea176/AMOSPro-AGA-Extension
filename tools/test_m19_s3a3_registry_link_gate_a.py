#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I3a: exercise real source-assembled v13 root/scan/drain on MC68020.

The existing v12 retirement/Exec test model is used unchanged except for
the allocation and schema assertions. Also run the same source observers
in the real alpha.14 AP20 link; this is not an AMOS runtime qualification.
"""
from pathlib import Path
import argparse
import json
import shutil
import tempfile
from dataclasses import replace
from hashlib import sha256
import test_m19_s3a2_registry_gate_a as prior
from m19_s3a3_registry_source import (
    transform, check_source, link_candidate, NAMED_BYTES, TAG, TAIL_ANCHOR,
    TAIL_BYTES, TAIL, CHECK, REG, ROOT as ROOT_FILE)
from emit_m19_s2d_ext_close_slice import emit, section
from build_m19_s2r_in_memory import assemble_bin
from m19_s3a2_channels import CHANNELS, layouts, owned, count
from m19_s2k_gate_identity import protected_identity

REPO = Path(__file__).resolve().parents[1]
A, D = prior.A, prior.D
ANCHOR, ROOT, EXEC, TASK = prior.ANCHOR, prior.ROOT, prior.EXEC, prior.TASK


def bundle(vasm):
    with tempfile.TemporaryDirectory(prefix='s3a3_i3a_cpu_') as tmp:
        work = Path(tmp)
        for name in (REG, ROOT_FILE):
            s = transform(name, (prior.S2 / name).read_text(encoding='ascii'))
            if name == ROOT_FILE:
                prefix = '    bra.w s2b_p2h_enter\n    bra.w s2b_p2h_leave\n'
                assert s.count(prefix) == 1
                s = s.replace(prefix, '', 1)
            (work / name).write_text(s, encoding='ascii')
        shutil.copyfile(prior.S2 / 'M19_S2F_RECEIPT_MC68020.s',
                        work / 'M19_S2F_RECEIPT_MC68020.s')
        check = (prior.S3 / CHECK).read_text(encoding='ascii')
        tail = (prior.S3 / TAIL).read_text(encoding='ascii')
        (work / CHECK).write_text(check_source(check, tail), encoding='ascii')
        master = work / 'registry_link.s'
        master.write_text(
            '; AGA_NATIVE_MIN_CPU: MC68020\n'
            '    bra.w s2b_p2h_enter\n    bra.w s2b_p2h_leave\n'
            '    bra.w AGSP_S2B_SCAN\n    bra.w AGSP_S2B_DRAIN\n'
            '    bra.w AGSP_S2D_EXT_RETIRE\n    bra.w AGSP_S2D_EXT_RECLAIM\n'
            '    include "' + ROOT_FILE + '"\n'
            '    include "' + REG + '"\n'
            + section(emit(compact=True), 's2d_c_span:\n')
            + '\nAGSP_S2D_EXT_RETIRE:\n    rts\n'
            'AGSP_S2D_EXT_RECLAIM:\n    rts\n', encoding='ascii')
        raw = assemble_bin(vasm, work, master, 'v13.bin')
        assert raw == assemble_bin(vasm, work, master, 'v13-second.bin')
        return raw


class V13(prior.Machine):
    def os(self, u, address, size, user):
        # The predecessor harness uses its SIZE global for AllocVec,
        # canaries and FreeVec. Only version/emptiness assertions differ.
        if address == EXEC - 600:
            a1 = u.reg_read(A[1])
            assert self.depth == 1 and a1 == ANCHOR and not self.named
            assert self.get(a1 + 52) == TAG
            assert self.read(self.get(a1 + 10), len(prior.NAME)) == prior.NAME
            self.named = a1
            self.u.mem_write(a1 + 8, b'\x0f')
            self.w16(a1 + 14, 0)
            self.w16(a1 + 44, 65535)
            self.volatile(0)
            return
        if address == EXEC - 606:
            a1 = u.reg_read(A[1])
            assert self.depth == 1 and a1 == self.named and self.get(a1 + 40) == TASK
            assert self.read(ROOT, 16) == bytes(16) and self.get(ROOT + 48) == 0
            assert self.read(ROOT + 52, NAMED_BYTES - 108) == bytes(NAMED_BYTES - 108)
            self.named = 0
            self.volatile(0)
            return
        return super().os(u, address, size, user)


def qualify(raw, base):
    def fresh():
        m = V13(raw, base)
        assert m.enter() == (ROOT, 0) and m.get(ANCHOR + 52) == TAG
        assert m.scan() == (0, 127)
        assert m.read(ANCHOR + TAIL_ANCHOR, TAIL_BYTES) == bytes(TAIL_BYTES)
        return m

    m = V13(raw, base)
    assert m.enter(0) == (0, 1)
    m.fail_alloc = True
    assert m.enter() == (0, 4)
    m.fail_alloc = False
    assert m.enter() == (ROOT, 0)
    assert m.enter(0) == (0, 6)
    assert m.leave() == (1, 0) and not m.root_size
    for version, size in ((0x000a0320, 800), (0x000b05cc, 1484), (0x000c06b0, 1712)):
        m = V13(raw, base)
        m.legacy(version, size)
        before = m.snapshot()
        assert m.enter(0) == (0, 3) and m.enter(1) == (0, 3)
        assert m.scan() == (0, -1) and m.snapshot() == before
        assert all(p < ANCHOR + size for p in m.probes)
    m = V13(raw, base)
    m.legacy(TAG, 1712)
    before = m.snapshot()
    assert m.enter(0) == (0, 3) and m.scan() == (0, -1) and m.snapshot() == before

    # Every old v12 layout, all three widths and boundary heights.
    n = drained = 0
    for i, layout in enumerate(layouts()):
        width = (16, 32, 64)[i % 3]
        records = tuple(replace(r, width=width) if r else None for r in layout)
        m = fresh()
        m.fill(records, stage=bool(i % 2), height=(1, 16, 256)[i % 3])
        mask = sum(1 << j for j, ch in enumerate(CHANNELS) if not owned(records) & (1 << ch))
        assert m.scan() == (0, mask)
        for r in records:
            if r:
                assert m.scan(r.ident) == (prior.slot(r.channel), mask)
        assert m.scan(64) == (0, mask)
        for r in records:
            if not r:
                continue
            peers = {ch: m.read(prior.slot(ch), 228) for ch in CHANNELS if ch != r.channel}
            assert m.drain(2, r.ident) == (1, 0)
            assert m.read(prior.slot(r.channel), 228) == bytes(228)
            assert all(m.read(prior.slot(ch), 228) == v for ch, v in peers.items())
            drained += 1
        if count(records) == 0:
            assert m.drain(2, 64) == (1, 0)
        else:
            before = m.snapshot()
            assert m.drain(2, 64) == (0, 0) and m.snapshot() == before
        assert not m.get(ROOT) and not m.allocs
        assert m.leave() == (1, 0) and not m.root_size
        n += 1
    assert (n, drained) == (250, 875)

    # Every LONG of the future receipt tail, including its last reserved
    # bytes, blocks all legacy drains and root destruction. No freeing
    # of unknown pointers, clearing, or mutation on these refusals.
    full = next(x for x in layouts() if count(x) == 7)
    for offset in range(0, TAIL_BYTES, 4):
        m = fresh()
        addr = ANCHOR + TAIL_ANCHOR + offset
        m.w32(addr, 0x80000001)
        before = m.snapshot()
        assert m.scan() == (0, -1)
        for mode in range(5):
            assert m.drain(mode, 1) == (0, 0)
        assert m.snapshot() == before
        assert m.leave() == (1, 0) and m.root_size == NAMED_BYTES
        assert m.enter(0) == (ROOT, 0) and m.get(addr) == 0x80000001
        assert m.scan() == (0, -1)
        # Test fixture only: emulate the future proved tail disposal.
        m.w32(addr, 0)
        assert m.scan() == (0, 127)
        assert m.leave() == (1, 0) and not m.root_size
    m = fresh()
    m.fill(full, stage=True)
    m.w32(ANCHOR + TAIL_ANCHOR, 1)
    before = m.snapshot()
    assert m.scan() == (0, -1) and m.drain(0) == (0, 0)
    assert m.snapshot() == before and not m.events
    m.w32(ANCHOR + TAIL_ANCHOR, 0)
    assert m.drain(0) == (1, 0)
    m.w32(ROOT + 12, 0)
    m.w32(ROOT + 48, 0)
    assert m.drain(1) == (1, 0) and m.leave() == (1, 0)

    # Root-range expansion: a descriptor alias in the new tail must
    # never pass the old range proof. A normal zero tail is still required.
    m = fresh()
    m.fill(full, stage=True)
    m.w32(prior.slot(1) + 4, ANCHOR + TAIL_ANCHOR)
    before = m.snapshot()
    assert m.scan() == (0, -1) and m.drain(0) == (0, 0)
    assert m.snapshot() == before
    print('I3A_ROOT_CPU_PASS', hex(base), 'layouts', n, 'drains', drained,
          'tail_words', TAIL_BYTES // 4, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm', required=True, type=Path)
    p.add_argument('--historical-alpha10', type=Path)
    p.add_argument('--exact-alpha14', type=Path)
    p.add_argument('--source-root', type=Path)
    args = p.parse_args()
    if args.historical_alpha10:
        image, info = link_candidate(args.vasm, args.historical_alpha10,
                                     args.exact_alpha14, args.source_root)
        print('I3A_AP20_LINK_PASS', json.dumps(info, sort_keys=True), flush=True)
        return
    witnesses = protected_identity()
    raw = bundle(args.vasm)
    oldsize = prior.SIZE
    prior.SIZE = NAMED_BYTES
    try:
        for base in prior.BASES:
            qualify(raw, base)
    finally:
        prior.SIZE = oldsize
    assert protected_identity() == witnesses
    print('I3A_ROOT_TARGETED_PASS', len(raw), sha256(raw).hexdigest(), flush=True)


if __name__ == '__main__':
    main()
