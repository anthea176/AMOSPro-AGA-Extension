#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""I3b.1: source-link the exclusive session into actual AMOS Open/Close/End.

Run from the documented historical alpha.14 reconstruction. No direct
native instruction patching: the fixed-size Open dispatch and Close guard
are edited in the existing source observer and assembled by pinned VASM.
Only established AP20 marker relocations are resolved after assembly.
No public token, no new installable binary, no Copper activation.
"""
from pathlib import Path
from hashlib import sha256
from struct import pack, unpack_from
import shutil
import tempfile
from m19_s2f_clip_source import once
from m19_s3a3_registry_source import (
    transform, check_source, BASE_SHA, CHECK, TAIL, REG, ROOT)
from compiler_relocation import unpack_ap20, repack_ap20, RBSR
from compiler_bridge_v2_probe import DISPATCH_V2, MAX_UNIT_BYTES
from ap20_v2_island_dispatch import pc16_displacements
from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from m19_s2k_gate_identity import identity

I3A_SHA = '33c0daada75778da9251fb6a002a26ad35c6b701170b9bcf67f100d067110123'
GLUE = 'M19_S3A3_EXCLUSIVE_LIFETIME_MC68020.s'
SESSION = 'M19_S3A3_EXCLUSIVE_SESSION_MC68020.s'
OPEN = 'M19_S3A3_EXCLUSIVE_OPEN_MC68020.s'
MARKER = bytes.fromhex('a55a53b300014e75')
OPEN_HEAD = 'M19_UNIT142_LEGACY_OPEN_HEAD_MC68020.s'
CLOSE_GUARD = 'M19_S2B_CLOSE_GUARD_MC68020.s'
RECLAIM = 'M19_S2B_CLOSE_RECLAIM_MC68020.s'
LABELS = ('s3x_select', 's3x_open_hook', 's3x_preclose', 's3x_postclose',
          's3x_close_failed', 's3x_session_open', 'p2f_root',
          'ENTRY_LEGACY_SCREEN_OPEN_00000', 'ENTRY_LEGACY_CLOSE_TARGET_00004',
          'ENTRY_LEGACY_CLOSE_CORE_00000', 'L_UNIT142_001C2',
          's3x_postclose_call', 's3x_close_failed_call')


def patch_sources(work):
    p = work / OPEN_HEAD
    s = p.read_text(encoding='ascii')
    a = 'ENTRY_LEGACY_SCREEN_OPEN_00000:\n'
    start = s.index(a) + len(a)
    lines = s[start:].splitlines(keepends=True)
    assert lines[0].strip().startswith('movem.l d0-d1/d4-d7/a0-a2/a4-a6,-(a7)')
    assert lines[1].strip().startswith('move.l d3,d7')
    # Exactly six bytes. Preserve all legacy labels, offsets, branch targets.
    s = s[:start] + '    bra.l s3x_open_hook\ns3x_legacy_open_args:\n' + ''.join(lines[2:])
    p.write_text(s, encoding='ascii')
    p = work / CLOSE_GUARD
    s = p.read_text(encoding='ascii')
    # The historical S2b builder applies relax_local before this observer.
    # Match the prepared source, not the pre-normalized archival spelling.
    s = once(s, '    cmpa.l 8(a3),a2\n    bne p2k_unlock_deny\n',
             '    cmpa.l 8(a3),a2\n    bne p2k_unlock_deny\n'
             '    bsr.w s3x_preclose\n    tst.l d0\n'
             '    bmi.w p2k_unlock_deny\n    bne.w p2f_allow\n')
    p.write_text(s, encoding='ascii')
    p = work / RECLAIM
    s = p.read_text(encoding='ascii')
    s = once(s, '    clr.l 12(a3)         ; durable receipt of this successful close\n',
             's3x_postclose_call:\n    bsr.w s3x_postclose\n    tst.l d0\n    bmi.w p2k_close_unlink\n'
             '    clr.l 12(a3)         ; durable receipt of this successful close\n')
    s = once(s, '    bsr p2k_abort_close\n    moveq #0,d0\n',
             's3x_close_failed_call:\n    bsr.w s3x_close_failed\n    bsr p2k_abort_close\n    moveq #0,d0\n')
    p.write_text(s, encoding='ascii')


def revise_core(parent, vasm, folder, master, old_core, old_child, source_root, extension=None):
    with tempfile.TemporaryDirectory(prefix='s3a3_i3b_core_') as tmp:
        work = Path(tmp) / 'source'
        shutil.copytree(folder, work)
        write, read = parent.write, parent.read
        reg = once(parent.registry(REG), '    include "' + CHECK + '"\n', '')
        write(work / 'M19_S2B_REGISTRY_MC68020.s', parent.relax_local(reg))
        persist = parent.compact_root(once(parent.registry(ROOT),
                        '    bra.w s2b_p2h_enter\n    bra.w s2b_p2h_leave\n', ''))
        write(work / 'M19_S2B_PERSIST_ROOT_MC68020.s', parent.relax_local(persist))
        shutil.copyfile(parent.S3 / CHECK, work / CHECK)
        span = parent.section(parent.emit(compact=True), 's2d_c_span:\n')
        bridge = read(parent.BRIDGE) + '\n' + span + '\n    include "' + CHECK + '"\n'
        write(work / 's2d_close_slice.s', bridge)
        # The range validator in the fixed tail has one PC-relative LEA
        # back into the movable Close island: the shared 8-byte pointer
        # offset table. Witness both addresses from the assembled source.
        check = work / CHECK
        write(check, once(read(check), '    lea s2d_reg_ptrs(pc),a5\n',
                          's3x_reg_ptr_ref:\n    lea s2d_reg_ptrs(pc),a5\n'))
        m = work / master.name
        src = read(m)
        witnesses = ('s3x_reg_ptr_ref', 's2d_reg_ptrs')
        witness_trailer = '\n    dc.l ' + ','.join(label + '-UNIT_UNIT142' for label in witnesses) + '\n'
        write(m, src + witness_trailer)
        _, old_parts, _ = unpack_ap20(parent.assemble(vasm, work))
        old_raw = old_parts[parent.CORE]
        old_site, old_table = unpack_from('>2I', old_raw, len(old_raw)-8)
        assert old_raw[:-8] == old_core
        write(m, src)
        assert unpack_ap20(parent.assemble(vasm, work))[1][parent.CORE] == old_core
        source = source_root / 'src/native/m19_s3'
        for name in (GLUE, SESSION, OPEN):
            shutil.copyfile(source / name, work / name)
        patch_sources(work)
        if extension:
            extension.prepare(work, source, GLUE)
        names = LABELS + witnesses + (extension.CORE_LABELS if extension else ())
        write(work / 's2d_close_slice.s', bridge + '    include "' + GLUE + '"\n')
        m = work / master.name
        src = read(m)
        # CORE is bounded to unsigned 16-bit offsets. Keep the optional
        # witness trailer within the AP20 unit ceiling as well.
        trailer = '\n    dc.w ' + ','.join(label + '-UNIT_UNIT142' for label in names) + '\n'
        write(m, src + trailer)
        _, parts, _ = unpack_ap20(parent.assemble(vasm, work))
        raw = parts[parent.CORE]
        n = len(names) * 2
        labels = dict(zip(names, unpack_from('>' + str(len(names)) + 'H', raw, len(raw) - n)))
        core = raw[:-n]
        # Verify the witness trailer did not affect any actual output.
        write(m, src)
        assert unpack_ap20(parent.assemble(vasm, work))[1][parent.CORE] == core
        assert labels['ENTRY_LEGACY_SCREEN_OPEN_00000'] == 0x470
        assert labels['ENTRY_LEGACY_CLOSE_TARGET_00004'] == 0x7fa
        assert labels['ENTRY_LEGACY_CLOSE_CORE_00000'] == 0x5a
        assert labels['L_UNIT142_001C2'] == 0x1c2 and labels['p2f_root'] == parent.TAIL - 16
        assert labels['s3x_select'] == len(old_core)
        assert parent.branch_target(core, 0x470) == labels['s3x_open_hook']
        norm = bytearray(core[:len(old_core)])
        norm[0x470:0x476] = old_core[0x470:0x476]
        norm[parent.START:parent.END] = old_core[parent.START:parent.END]
        for off, span0 in parent.PATCHES + parent.RECLAIM_PATCHES:
            assert parent.START <= parent.branch_target(core, off) < parent.END
            norm[off:off+len(span0)] = old_core[off:off+len(span0)]
        new_site, new_table = (labels[k] for k in witnesses)
        assert new_site == old_site and parent.TAIL <= old_site < len(old_core)-4
        assert parent.START <= old_table < parent.END-8
        assert parent.START <= new_table < parent.END-8
        assert core[new_table:new_table+8] == old_core[old_table:old_table+8]
        # LEA d16(PC),A5 (4BFA); the displacement base is site+2.
        # Allow ONLY this proved relocated operand, never the opcode
        # or any other byte outside the existing explicit change spans.
        for blob, site, table in ((old_core, old_site, old_table),
                                  (core, new_site, new_table)):
            assert blob[site:site+2] == bytes.fromhex('4bfa')
            assert site+2+unpack_from('>h', blob, site+2)[0] == table
        print('I3B_RANGE_TABLE_RELOCATION', hex(old_site),
              hex(old_table), hex(new_table), flush=True)
        norm[new_site+2:new_site+4] = old_core[old_site+2:old_site+4]
        if extension:
            extension.normalize(parent, norm, old_core, core, labels)
        if bytes(norm) != old_core:
            differences = [(hex(i), hex(a), hex(b)) for i,(a,b) in
                           enumerate(zip(old_core,norm)) if a != b]
            print('I3B_UNEXPECTED_CORE_DELTA', len(differences), differences[:64], flush=True)
            raise AssertionError('unexpected change in established CORE layout')
        assert core.count(MARKER) == 1
        assert labels['s3x_session_open'] == core.index(MARKER)
        assert len(core) <= MAX_UNIT_BYTES

        # Exact child body first, then the existing I1c helper. Its local
        # entry table remains unchanged; a source-label witness gives +4.
        lm = work / 's3a1_life.s'
        child_src = ('; AGA_NATIVE_MIN_CPU: MC68020\ns3x_life_start:\n'
                     '    bra.w AGSP_S2D_EXT_RETIRE\n'
                     '    bra.w AGSP_S2D_EXT_RECLAIM\n'
                     + parent.section(parent.retire_source(), 'AGSP_S2D_EXT_RETIRE:\n')
                     + '\ns3x_i1c_entry:\n    include "' + SESSION + '"\n')
        life_names = ('s3x_i1c_entry+4',)
        if extension:
            child_src += extension.life_source(source)
            life_names += extension.LIFE_LABELS
        write(lm, child_src + '    dc.l ' + ','.join(k+'-s3x_life_start' for k in life_names)+'\n')
        raw = parent.assemble_bin(vasm, work, lm, 'i3b-life.bin')
        count = len(life_names)*4
        life_labels = dict(zip(life_names,unpack_from('>'+str(len(life_names))+'I',raw,len(raw)-count)))
        entry = life_labels.pop('s3x_i1c_entry+4')
        labels.update(life_labels)
        child = DISPATCH_V2 + raw[:-count]
        write(lm, child_src)
        assert child == DISPATCH_V2 + parent.assemble_bin(vasm, work, lm, 'i3b-life-second.bin')
        assert child[:len(old_child)] == old_child
        assert entry == len(old_child) - len(DISPATCH_V2) + 4
        assert child[len(DISPATCH_V2)+entry:len(DISPATCH_V2)+entry+2] == b'\x60\x00'
        assert len(child) <= MAX_UNIT_BYTES
        return core, child, labels, entry


def pack_linked_revision(parent, image, info, before, revision, variant=None):
    tok, parts, title = unpack_ap20(image)
    core, child, labels, entry = revision
    CORE, LIFE = parent.CORE, parent.LIFE
    for i, marker in enumerate(parent.MARKERS):
        assert core.count(marker) == 1 and core[parent.TAIL+8*i:parent.TAIL+8*i+8] == marker
        core = core.replace(marker, RBSR + pack('>HH', LIFE, 4*i) + b'\x4e\x75')
    core = core.replace(MARKER, RBSR + pack('>HH', LIFE, entry) + b'\x4e\x75')
    extinfo = {}
    if variant:
        core, extinfo = variant.relocate(core, child, labels, LIFE, len(DISPATCH_V2))
    new = list(parts)
    new[CORE], new[LIFE] = core, child
    assert all(len(p) <= MAX_UNIT_BYTES for p in new)
    assert [i for i,(a,b) in enumerate(zip(parts,new)) if a!=b] == [CORE,LIFE]
    assert core[parent.TAIL-16:parent.TAIL] == parts[CORE][parent.TAIL-16:parent.TAIL]
    links = pc16_displacements(new)
    sites = [parent.TAIL, parent.TAIL+8, labels['s3x_session_open']]
    disp = [len(core)-site-2 for site in sites]
    assert all(d % 2 == 0 and -32766 < d < 32766 for d in disp)
    trial = list(new)
    for i in (LIFE, info['sprite_group']):
        trial[i] += bytes(parent.RESERVE)
        assert len(trial[i]) <= MAX_UNIT_BYTES
    pc16_displacements(trial)
    newtitle = title.replace(b'alpha.14', variant.TITLE if variant else b'I3b-test')
    out = repack_ap20(image, tok, new, newtitle)
    audit = inspect(parse(out))
    assert not audit['issues'] and not token_role_issues(audit['tokens'])
    assert unpack_ap20(out)[0] == unpack_ap20(before)[0]
    meta = dict(info)
    meta.update(identity(out), stage=variant.STAGE if variant else 'I3b.1', parent_sha=variant.PARENT_SHA if variant else I3A_SHA,
        registry_version=13, registry_bytes=1904, public_exclusive=False,
        unit142=len(core), unit142_free=MAX_UNIT_BYTES-len(core),
        lifecycle_bytes=len(child), lifecycle_free=MAX_UNIT_BYTES-len(child),
        lifecycle_sites=sites[:2], lifecycle_pc16=disp[:2],
        session_site=sites[2], session_offset=entry, session_pc16=disp[2],
        session_labels=labels, pc16_max=max(map(abs,links.values())),
        installable=False, runtime_tested=False, compiler_tested=False)
    meta.update(extinfo)
    return out, meta


def link_candidate(vasm, alpha10, exact, source_root, extension=None, schema=None):
    import build_m19_s3a2_in_memory as parent
    exact_path = Path(exact)
    exact = exact_path.read_bytes()
    source_root = Path(source_root).resolve()
    assert sha256(exact).hexdigest() == BASE_SHA
    if schema:
        assert extension is schema
        # The existing observer reconstructs the exact qualified I3c.1.
        # Authenticate that prior before changing both root clients.
        old_image, old_info = link_candidate(vasm, alpha10, exact_path, source_root, schema.PRIOR)
        assert sha256(old_image).hexdigest() == schema.PARENT_SHA
        before = exact
    else:
        before, _ = parent.build_s3a2(vasm, alpha10)
        assert before == exact
    orig_reg, orig_s3, orig_close = parent.registry, parent.S3, parent.close_source
    seen = {}
    prior_variant = None if schema else getattr(extension, 'PRIOR', None)
    def observe(vasm, folder, master, original, root):
        old_core, old_child = orig_close(vasm, folder, master, original, root)
        assert not seen
        if not schema:
            seen['new'] = revise_core(parent, vasm, folder, master, old_core, old_child, source_root)
        if prior_variant:
            seen['prior'] = revise_core(parent, vasm, folder, master, old_core, old_child, source_root, prior_variant)
        if extension:
            seen['extended'] = revise_core(parent, vasm, folder, master, old_core, old_child, source_root, extension)
        return old_core, old_child
    with tempfile.TemporaryDirectory(prefix='s3a3_i3b_observer_') as tmp:
        folder = Path(tmp)
        for name in (CHECK, parent.PLAN, parent.GUARD):
            shutil.copyfile(orig_s3 / name, folder / name)
        p = folder / CHECK
        checker = schema.check_source if schema else check_source
        registry = schema.transform if schema else transform
        p.write_text(checker(p.read_text(encoding='ascii'),
            (source_root / 'src/native/m19_s3' / TAIL).read_text(encoding='ascii')), encoding='ascii')
        parent.S3 = folder
        parent.registry = lambda name: registry(name, parent.read(parent.S2 / name))
        parent.close_source = observe
        try:
            image, info = parent.build_s3a2(vasm, alpha10)
        finally:
            parent.registry, parent.S3, parent.close_source = orig_reg, orig_s3, orig_close
    tok, parts, title = unpack_ap20(image)
    i3a_title = title.replace(b'alpha.14', b'I3a-test')
    i3a = repack_ap20(image, tok, parts, i3a_title)
    if not schema:
        assert sha256(i3a).hexdigest() == I3A_SHA
    def pack_revision(revision, variant=None):
        return pack_linked_revision(parent, image, info, before, revision, variant)
    if schema:
        out, meta = pack_revision(seen['extended'], schema)
        schema.compare_schema(old_image, old_info, out, meta)
        return out, meta
    baseline, baseline_info = pack_revision(seen['new'])
    if not extension:
        return baseline, baseline_info
    if prior_variant:
        assert sha256(baseline).hexdigest() == prior_variant.PARENT_SHA
        earlier, earlier_info = pack_revision(seen['prior'], prior_variant)
        _, old_parts, _ = unpack_ap20(baseline)
        _, prior_parts, _ = unpack_ap20(earlier)
        assert [i for i,(a,b) in enumerate(zip(old_parts,prior_parts)) if a!=b] == [parent.CORE,parent.LIFE]
        prior_variant.compare(old_parts[parent.CORE], old_parts[parent.LIFE],
                              prior_parts[parent.CORE], prior_parts[parent.LIFE],
                              baseline_info['session_labels'], earlier_info['session_labels'])
        baseline, baseline_info = earlier, earlier_info
    assert sha256(baseline).hexdigest() == extension.PARENT_SHA
    out, meta = pack_revision(seen['extended'], extension)
    _, old, _ = unpack_ap20(baseline)
    _, new, _ = unpack_ap20(out)
    assert [i for i,(a,b) in enumerate(zip(old,new)) if a!=b] == [parent.CORE,parent.LIFE]
    extension.compare(old[parent.CORE], old[parent.LIFE], new[parent.CORE], new[parent.LIFE], baseline_info['session_labels'], meta['session_labels'])
    return out, meta
