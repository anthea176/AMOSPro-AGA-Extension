#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Optional I3b.2 source extension of the qualified I3b.1 observer.

No new linker, public token, overlay, or installation. Exact I3b.1 bytes
are authenticated before accepting the cursor-stage delta.
"""
from struct import pack, unpack_from
from pathlib import Path
from m19_s2f_clip_source import once
from compiler_relocation import RBSR

PARENT_SHA = '39eb5ce06db43f877882d676a99390c0a83c4ebe4c3ddf4983acdb5f8451157e'
STAGE = 'I3b.2'
TITLE = b'I3b2test'
CORE_GLUE = 'M19_S3A3_EXCLUSIVE_CURSOR_LINK_MC68020.s'
CHILD = 'M19_S3A3_EXCLUSIVE_CURSOR_DISPATCH_MC68020.s'
CURSOR = 'M19_S3A3_EXCLUSIVE_CURSOR_MC68020.s'
ROOT = 'M19_S3A3_EXCLUSIVE_ROOT_MC68020.s'
LEGACY = 'M19_UNIT142_BLOCK_0652C_MC68020.s'
CORE_LABELS = ('ENTRY_UNIT142_0652C', 'L_UNIT142_0666C', 's3x_cursor_mode',
               's3x_cursor_public', 's3x_cursor_legacy', 's3x_cursor_i1d',
               's3x_cursor_child')
LIFE_LABELS = ('AGSP_S3A3_CURSOR', 's3x_cursor_dispatch_body')
MARKERS = (bytes.fromhex('a55a53b300024e75'), bytes.fromhex('a55a53b300034e75'))


def prepare(work, source, glue):
    p = work / LEGACY
    s = p.read_text(encoding='ascii')
    a = 'ENTRY_UNIT142_0652C:\n'
    s = once(s, a+'    movem.l d0-d2/d4-d7/a0-a6,-(a7)\n    move.l d3,d7\n',
             a+'    bra.l s3x_cursor_public\ns3x_cursor_legacy_args:\n')
    p.write_text(s, encoding='ascii')
    p = work / glue
    s = p.read_text(encoding='ascii')
    s = once(s, 's3x_pre_live:\n    bsr.w s3x_live\n    tst.l d0\n    bne.s s3x_pre_out\n',
             's3x_pre_live:\n    bsr.w s3x_live\n    tst.l d0\n    beq.s s3x_pre_no\n'
             '    tst.l S3X_CURSOR(a4)\n    beq.s s3x_pre_out\n'
             '    moveq #0,d0\n    bsr.w s3x_cursor_apply\n'
             '    cmpi.l #1,d0\n    beq.s s3x_pre_out\n')
    s = once(s, '    tst.l 36(a2)\n    bne.s s3x_post_no\n',
             '    tst.l 36(a2)\n    bne.s s3x_post_no\n'
             '    tst.l S3X_CURSOR(a4)\n    bne.s s3x_post_no\n')
    s = once(s, '    lea S3X_SESSION+16(a4),a0\n'
                '    moveq #((S3X_GFX-S3X_SESSION-16)/4)-1,d1\n',
             '    move.l S3X_CURSOR(a4),d0\n    beq.s s3x_empty_cursor_ok\n'
             '    cmpi.l #4,d0\n    bhi.w s3x_no\n'
             '    cmpi.l #2,S3X_SESSION(a4)\n    bne.w s3x_no\n'
             's3x_empty_cursor_ok:\n    lea S3X_PAIR(a4),a0\n'
             '    moveq #((S3X_GFX-S3X_PAIR)/4)-1,d1\n')
    s += '\n' + (source / CORE_GLUE).read_text(encoding='ascii')
    p.write_text(s, encoding='ascii')


def normalize(parent, norm, old_core, core, labels):
    at = labels['ENTRY_UNIT142_0652C']
    assert at == 0x652c and labels['L_UNIT142_0666C'] == 0x666c
    assert old_core[at:at+6] == bytes.fromhex('48e7effe2e03')
    assert parent.branch_target(core, at) == labels['s3x_cursor_public']
    norm[at:at+6] = old_core[at:at+6]


def life_source(source):
    root = (source / ROOT).read_text(encoding='ascii')
    assert root.count('s3x_tail_zero:\n') == 1
    return '\n'+root.split('s3x_tail_zero:\n')[0]+'\n'+(
        source / CURSOR).read_text(encoding='ascii')+'\n'+(
        source / CHILD).read_text(encoding='ascii')


def relocate(core, child, labels, life_index, dispatcher_size):
    sites = [labels[k] for k in ('s3x_cursor_i1d','s3x_cursor_child')]
    offsets = [labels[k] for k in LIFE_LABELS]
    assert all(0 <= o < len(child)-dispatcher_size and not o&1 for o in offsets)
    for marker, site, offset in zip(MARKERS, sites, offsets):
        assert core.count(marker) == 1 and core[site:site+8] == marker
        core = core.replace(marker, RBSR+pack('>HH',life_index,offset)+b'\x4e\x75')
    disp = [len(core)-s-2 for s in sites]
    assert all(d % 2 == 0 and -32766 < d < 32766 for d in disp)
    return core, dict(cursor_sites=sites,cursor_offsets=offsets,cursor_pc16=disp)


def compare(old_core, old_child, core, child, old_labels, labels):
    # All pre-I3b glue bytes except the sole new hook and the two
    # explicit BSR.W operands targeting the relocated postclose/failure
    # entries must remain exact. No generic island exclusion here.
    at = labels['ENTRY_UNIT142_0652C']
    tail = labels['s3x_select']
    assert tail == old_labels['s3x_select'] == 64072
    norm = bytearray(core[:tail])
    norm[at:at+6] = old_core[at:at+6]
    for name in ('s3x_postclose','s3x_close_failed'):
        site = labels[name+'_call']
        assert old_labels[name+'_call'] == site and 0 <= site < tail-4
        for blob, syms in ((old_core,old_labels),(core,labels)):
            assert blob[site:site+2] == b'\x61\x00'
            assert site+2+unpack_from('>h',blob,site+2)[0] == syms[name]
        norm[site+2:site+4] = old_core[site+2:site+4]
    assert bytes(norm) == old_core[:tail]
    assert child[:len(old_child)] == old_child
    assert len(core)>len(old_core) and len(child)>len(old_child)
