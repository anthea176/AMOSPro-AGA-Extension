#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I3a: integrate an inert exclusive lifetime tail into BOTH alpha.14 clients.

Use the authoritative S3a.2 builder and its existing source observers in a
temporary historical reconstruction. No new independent linker; never
write a Lib into dist. Do not export the exclusive token yet. The old
seven-slot registry, State, tokens and all other units remain unchanged.
"""
from pathlib import Path
from hashlib import sha256
import shutil
import tempfile
from m19_s2f_clip_source import once
from m19_s3a2_registry_source import transform as v12, REG, ROOT
from compiler_relocation import unpack_ap20, repack_ap20
from compiler_bridge_v2_probe import MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import inspect, parse, token_role_issues
from m19_s2k_gate_identity import identity

VERSION, NAMED_BYTES, TAIL_BYTES = 13, 1904, 192
TAIL_ROOT, TAIL_ANCHOR = 1656, 1712
TAG = (VERSION << 16) | NAMED_BYTES
BASE_SHA = 'e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7'
CHECK = 'M19_S3A2_REGISTRY_CHECK_MC68020.s'
TAIL = 'M19_S3A3_EXCLUSIVE_ROOT_MC68020.s'


def transform(name, source):
    s = v12(name, source)
    if name == ROOT:
        for old, new in (
            ('v12 private named transaction; v11 and older must be refused',
             'v13 private named transaction; v12 and older must be refused'),
            ('1712-byte allocation', '1904-byte allocation'),
            ('move.l #1712,d0', 'move.l #1904,d0'),
            ('move.l #$000c06b0,52(a3)', 'move.l #$000d0770,52(a3)'),
            ('cmpi.l #$000c06b0,52(a4)', 'cmpi.l #$000d0770,52(a4)'),
            ('addi.l #1711,d0', 'addi.l #1903,d0'),
            ('move.w #400,d0 ; 401 longs: seven records plus two globals',
             'move.w #448,d0 ; 449 longs: seven records, globals and I3a tail'),
        ):
            s = once(s, old, new)
    else:
        assert name == REG
        s = once(s, 'named v12 registry, seven inline',
                 'named v13 registry, seven inline (I3a zero tail guard)')
        s = once(s, '    addi.l #1656,d0', '    addi.l #1848,d0')
    return s


def check_source(source, tail):
    for old, new in (
        ('cmpi.l #$000c06b0,52(a0)', 'cmpi.l #$000d0770,52(a0)'),
        ('move.l #1711,d0', 'move.l #1903,d0'),
        ('move.l #1712,d1', 'move.l #1904,d1'),
        ('    cmpi.w #1,14(a0)\n    bne.w s3a_reg_no\n    moveq #1,d0\n    rts',
         '    cmpi.w #1,14(a0)\n    bne.w s3a_reg_no\n    bra.w s3x_tail_zero'),
    ):
        source = once(source, old, new)
    return source + '\n' + tail


def link_candidate(vasm, alpha10, exact, source_root):
    """Call original source observers, first with exact parent, then I3a.

    Run ONLY in the documented temporary historical checkout which the
    alpha.14 builder requires. No changes to the authoritative builder or
    inputs. The candidate is in-memory only, with an explicit I3a title.
    """
    import build_m19_s3a2_in_memory as parent
    from build_m19_s3a1_close_split_in_memory import CORE, LIFE, RESERVE
    exact = Path(exact).read_bytes()
    assert sha256(exact).hexdigest() == BASE_SHA
    before, info0 = parent.build_s3a2(vasm, alpha10)
    assert before == exact
    original_registry, original_s3 = parent.registry, parent.S3
    source_root = Path(source_root)
    tail = (source_root / 'src/native/m19_s3' / TAIL).read_text(encoding='ascii')
    with tempfile.TemporaryDirectory(prefix='s3a3_i3a_observer_') as tmp:
        folder = Path(tmp)
        for name in (CHECK, parent.PLAN, parent.GUARD):
            shutil.copyfile(original_s3 / name, folder / name)
        p = folder / CHECK
        p.write_text(check_source(p.read_text(encoding='ascii'), tail), encoding='ascii')
        parent.S3 = folder
        parent.registry = lambda name: transform(name, parent.read(parent.S2 / name))
        try:
            image, info = parent.build_s3a2(vasm, alpha10)
            assert (image, info) == parent.build_s3a2(vasm, alpha10)
        finally:
            parent.registry, parent.S3 = original_registry, original_s3
    tok, parts, title = unpack_ap20(image)
    oldtok, old, oldtitle = unpack_ap20(before)
    assert tok == oldtok and title == oldtitle and len(parts) == len(old) == 249
    sg = info['sprite_group']
    changed = {i for i, (a, b) in enumerate(zip(old, parts)) if a != b}
    assert CORE in changed and sg in changed and LIFE not in changed
    assert all(i in (CORE, sg) or old[i].startswith(b'\xfe\x31') for i in changed)
    assert all(len(p) <= MAX_UNIT_BYTES for p in parts)
    # Reuse actual AP20 island displacement and compiler reservation rules.
    links = pc16_displacements(parts)
    trial = list(parts)
    for i in (LIFE, sg):
        trial[i] += bytes(RESERVE)
        assert len(trial[i]) <= MAX_UNIT_BYTES
    pc16_displacements(trial)
    title = title.replace(b'alpha.14', b'I3a-test')
    assert title != oldtitle
    image = repack_ap20(image, tok, parts, title)
    audit = inspect(parse(image))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    info.update(identity(image), registry_bytes=NAMED_BYTES,
                registry_version=VERSION, exclusive_tail_bytes=TAIL_BYTES,
                stage='I3a', installable=False, runtime_tested=False,
                compiler_tested=False, public_exclusive=False,
                changed_parts=sorted(changed), pc16_max=max(map(abs,links.values())))
    assert parent.build_s3a2(vasm, alpha10)[0] == exact
    return image, info
