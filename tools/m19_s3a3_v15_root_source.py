#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P6 source-only root v15: extend authenticated AMOS root by ONE long.
Derived exclusively from v14 source transforms, never from a binary Lib.
Not wired to the active build. All clients must migrate together.
"""
from m19_s2f_clip_source import once
import m19_s3a3_slot0_source as v14
import m19_s3a3_registry_source as v13

VERSION,NAMED_BYTES=15,2136
ROOT_BYTES=NAMED_BYTES-56
TAG=(VERSION<<16)|NAMED_BYTES
SLOT0,REC_BYTES=1848,228
OWNER_PTR=SLOT0+REC_BYTES
TAIL_BYTES=424
assert ROOT_BYTES==2080 and TAG==0x000f0858 and OWNER_PTR==2076
assert 1712+TAIL_BYTES==NAMED_BYTES

def transform(name,raw):
    """Authoritative ROOT and REG textual emitters, v14 -> v15."""
    s=v14.transform(name,raw)
    if name==v13.ROOT:
        changes=(
            ('v14 private named transaction; v13 and older must be refused',
             'v15 private named transaction; v14 and older must be refused'),
            ('2132-byte allocation','2136-byte allocation'),
            ('move.l #2132,d0','move.l #2136,d0'),
            ('move.l #$000e0854,52(a3)','move.l #$000f0858,52(a3)'),
            ('cmpi.l #$000e0854,52(a4)','cmpi.l #$000f0858,52(a4)'),
            ('addi.l #2131,d0','addi.l #2135,d0'),
            ('move.w #505,d0 ; 506 longs: seven records, globals, receipts, slot0',
             'move.w #506,d0 ; 507 longs: seven records, globals, receipts, slot0, P5 owner'),
        )
    else:
        assert name==v13.REG,name
        changes=(
            ('named v14 registry, seven legacy inline; slot0 behind zero tail guard',
             'named v15 registry, seven legacy inline; slot0 and P5 owner behind zero tail guard'),
            ('    addi.l #2076,d0','    addi.l #2080,d0'),
        )
    for old,new in changes:s=once(s,old,new)
    return s

def _tail_v15(s):
    for old,new in (
        ('S3X_ANCHOR_BYTES equ 2132','S3X_ANCHOR_BYTES equ 2136'),
        ('S3X_TAIL_BYTES equ 420','S3X_TAIL_BYTES equ 424'),
        ('S3X_ROOT_BYTES equ 2076\n',
         'S3X_ROOT_BYTES equ 2080\nS3X_OWNER_PTR equ 2076\n'),
    ):s=once(s,old,new)
    assert 'S3X_SLOT0_BYTES equ 228' in s
    return s

def tail_source(native):
    """Full zero-tail scanner through anchor+2135 / root+2079."""
    return _tail_v15(v14.tail_source(native))

def check_source(raw,tail):
    """Old-client root authentication and full allocation end guards."""
    s=v14.check_source(raw,tail)
    for old,new in (
        ('cmpi.l #$000e0854,52(a0)','cmpi.l #$000f0858,52(a0)'),
        ('move.l #2131,d0','move.l #2135,d0'),
        ('move.l #2132,d1','move.l #2136,d1'),
    ):s=once(s,old,new)
    return _tail_v15(s)

def guard_source(raw):
    """DBRA inclusive: scan reserved long + slot0 + owner pointer."""
    s=once(raw,'moveq #S3X_SLOT0_BYTES/4,d1',
           'moveq #(S3X_SLOT0_BYTES/4)+1,d1')
    return once(s,'I3c.2a v14 named-root slot0 guard.',
                'P6 v15 named-root slot0 and owner-pointer guard.')

def plan_source(raw):
    """Keep 8 records at original offsets; require v15 exact tag."""
    s=v14.plan_source(raw)
    s=once(s,'A0 exact borrowed v14 named root',
           'A0 exact borrowed v15 named root')
    s=once(s,'cmpi.l #$000e0854,-4(a0)',
           'cmpi.l #$000f0858,-4(a0)')
    assert 'S3A_REC_END equ S3X_ROOT_BYTES' in s
    assert 'S3X_SLOT0(a0)' in s
    return s
