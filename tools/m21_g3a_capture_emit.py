#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""DPF selected-descriptor adapter of the authenticated R84 capture transaction.
A0 owner, A1 selected descriptor, A2 ColorMap, A6 graphics, D4 first pen,
D5 logical depth, D3 version. A3 uses the R84 reverse argument stack.
"""
from mixed_depth_in_memory import source, load_emitter
from m19_g5_agapic_geometry_source import once, variant


def emit():
    core_name = 'm16_capture_r47_core_emit'
    core = load_emitter(core_name, variant(core_name, source(core_name)))['emit_scanline_rle']
    name = 'm16_agapic_capture_v2_emit'
    s = variant(name, source(name))
    s = once(s, 'c.raw("4fefff20")', 'c.move(A(2),D(6))\n    c.raw("4fefff20")')
    s = once(s, '    S(D(3),"version")', '''    c.move(A(6),M(2,120))  # pinned graphics.library
    c.move(D(4),M(2,124))  # local first pen
    c.move(D(6),M(2,128))  # verified ColorMap
    c.move(M(0,60),D(0)); c.move(D(0),M(2,132)) # real DPF mode
    for off,field in ((0,"bitmap"),(4,"screenw"),(8,"screenh"),(16,"stride")):
        c.move(M(1,off),D(0)); S(D(0),field)
    S(D(5),"depth")
    S(D(3),"version")''')
    start=s.index('    # AMOS private AGA Intuition screen')
    end=s.index('    # Entire source rectangle',start)
    s=s[:start]+'''    # The assembly owner gate validates physical descriptors and logical depth.
    # Retain geometry limits of the authenticated G5 capture variant.
    for field in ("screenw","screenh"):
        G(field,D(0)); c.tst(D(0)); B(15,"fail")
        c.imm("cmp",32767,D(0)); B(2,"fail")

'''+s[end:]
    start=s.index('    # Resolve currently inactive ScreenBuffer')
    end=s.index('    # Refuse any occupied AMOS bank',start)
    s=s[:start]+'''    # Capture selected PF palette only, before reserving any bank.
    G("version",D(0)); c.imm("cmp",2,D(0)); B(6,"v2_preflight_done")
    c.move(M(2,132),D(0)); c.tst(D(0)); B(7,"fail")
    c.imm("cmp",-1,D(0)); B(7,"fail"); S(D(0),"modeid")
    G("depth",D(0)); c.move(I(1),D(7))
    L("v2_color_count")
    c.shift(7,1,left=True); c.quick(1,D(0),sub=True); B(6,"v2_color_count")
    S(D(7),"palette_count")
    c.move(M(2,128),A(0))
    c.move(I(0),D(0)); c.move(M(0,2),D(0),"w")
    c.move(D(7),D(1)); c.alu("add",M(2,124),1)
    c.alu("cmp",D(1),0); B(5,"fail")
    c.move(D(7),D(0)); c.raw("c0fc000c")
    c.move(I(1),D(1)); osbase(); c.call_os(LVO_ALLOCVEC)
    c.tst(D(0)); B(7,"fail"); S(D(0),"palette_rgb32")
    c.move(M(2,128),A(0)); G("palette_rgb32",A(1))
    c.move(M(2,124),D(0)); G("palette_count",D(1))
    c.move(M(2,120),A(6)); c.call_os(LVO_GETRGB32)
    L("v2_preflight_done")

'''+s[end:]
    start=s.index('    # Non-blocking Safe before')
    end=s.index('    # Max possible size',start)
    s=s[:start]+'''    # Owner already granted the exclusively owned selected Safe descriptor.
    # No legacy DB message consumption, no flip, no writes to the PF.
    c.move(M(2,120),A(6)); c.call_os(-228)

'''+s[end:]
    return load_emitter(name,s,emit_scanline_rle=core)['emit_capture_versioned']()
