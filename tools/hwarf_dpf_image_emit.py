#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""DPF image adapters generated from pinned mixed-depth AGAPIC source.

Only destination acquisition changes; the full-image variant uses the
same validated region decoder with source dimensions as crop.
A0 = R3 owner, A1 = already checked selected descriptor.
"""
from mixed_depth_in_memory import source, load_emitter, painter
from m19_g5_agapic_geometry_source import once, variant


def emit(full=False):
    name = 'm18_image_region_v2_emit'
    s = variant(name, source(name))
    s = once(s, '4fefff40', '4fefff24')  # 220 bytes: +192 dest depth, +196 words, +212 ctx, +216 desc
    s = once(s, '4fef00c0', '4fef00dc')
    s = once(s, '    st(D(3),"mode")',
             '    c.move(A(0),M(2,212))\n    c.move(A(1),M(2,216))\n    st(D(3),"mode")')
    if full:
        s = once(s, '    for name in ("regionh", "regionw", "srcy", "srcx", "bank"):',
                 '    for key in ("srcy","srcx"):\n        st(I(0),key)\n    for name in ("bank",):')
        s = once(s, '    for coord in ("srcx","srcy"):',
                 '    ld("width",D(0)); st(D(0),"regionw")\n    ld("height",D(0)); st(D(0),"regionh")\n    for coord in ("srcx","srcy"):')
    start = s.index('    # Screen, DB, bitmap, physical dimensions')
    end = s.index('    # PASS 0', start)
    # Owner preflight proves metadata, Safe and disjointness. Never use
    # legacy screen state or consume any Safe message in the image routine.
    s = s[:start] + '''    c.move(M(2,216),A(4))
    for offset,target in ((4,"scrw"),(8,"scrh"),(16,"stride")):
        c.move(M(4,offset),D(0)); st(D(0),target)
    c.move(M(4,12),D(0)); c.move(D(0),M(2,192))
    c.move(M(4,0),A(0)); st(A(0),"bitmap")
    # Source must fit logical palette, not merely padded physical depth.
    c.move(M(2,212),A(4))
    c.move(M(4,104),D(0)); c.imm("cmp",1,D(0)); B(7,"logical_pf1")
    c.move(M(4,576),D(0)); B(0,"logical_depth")
    L("logical_pf1")
    c.move(M(4,572),D(0))
    L("logical_depth")
    c.alu("cmp",M(2,F["depth"]),0); B(5,"reject")
    # V2 metadata: accept exact requested standard or verified DPF ModeID.
    c.move(M(2,V2_TABLE_LOCAL),D(0)); c.imm("cmp",32,D(0)); B(7,"v2_mode_ok")
    ld("base",A(0)); c.move(M(0,32),D(0))
    c.alu("cmp",M(4,32),0); B(7,"v2_mode_ok")
    c.alu("cmp",M(4,60),0); B(6,"reject")
    L("v2_mode_ok")

''' + s[end:]
    start = s.index('    # R27 nonblocking Safe')
    end = s.index('    c.move(I(1),M(2,F["passno"]))', start)
    s = s[:start] + s[end:]
    s = once(s, 'from opt020_p1e_painter_emit import emit_paint_group_020',
             '# use authenticated mixed-depth painter')
    return load_emitter(name, s, emit_paint_group_020=painter())['emit_image_region_v2']()[0]
