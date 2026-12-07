#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G4 public source-only ancestry and bounds regression; no AP20 link."""
from pathlib import Path
from m19_g4_sprite_public_source import public,geometry_public,sprite_desc,first_show,frame as g4_frame,pointer_guard
from m19_s3a2_lifecycle_source import frame as alpha14_frame,show as alpha14_show
ROOT=Path(__file__).resolve().parents[1]
S2=ROOT/'src/native/m19_s2'
def run():
    raw=(S2/'M19_S2D_PUBLIC_MC68020.s').read_text(encoding='ascii')
    assert raw.count('I_FRAME equ 448')==1
    # Fixture reproduces the v10 stack header; only G4 delta is tested.
    parent=raw.replace('I_FRAME equ 448',
        'K_G_IN equ 504\nK_G_OUT equ 548\nI_FRAME equ 580')
    revised=public(parent)
    for x in ('K_G_OUT equ 556','I_FRAME equ 588',
              'g4_mode_fail:', 'g4_now_bad:', 'andi.w #$5000,d0',
              'andi.w #$0cc0,d0','cmpi.l #32,d0'):
        assert x in revised,x
    for old in ('cmpi.l #320,12(a0)','cmpi.l #256,16(a0)',
                'cmpi.l #256,20(a0)','cmpi.w #256,2(a0)'):
        assert old not in revised,old
    assert public(parent)==revised
    g=(S2/'M19_S2J_PUBLIC_MC68020.s').read_text(encoding='ascii')
    changed=geometry_public(g)
    for x in ('G_SW(a0)','G_SH(a0)','cmp.l 12(a0),d2',
              'cmp.l 16(a0),d3','move.l 12(a0),d4',
              'move.l 16(a0),d5'):
        assert x in changed,x
    limit=changed[changed.index('s2j_limit:\n'):
                  changed.index('s2j_limit_linked:\n')]
    assert limit.index('bsr.w p2i_context')<limit.index('bsr.w p2i_display_mode')
    assert limit.index('bsr.w p2i_display_mode')<limit.index('bsr.w s2j_normalize')
    assert 'move.l #320,G_R(a0)' not in changed
    assert 'move.l #256,G_B(a0)' not in changed
    assert changed==geometry_public(g)
    d=(S2/'M19_S2K_SPRITE_DESC_MC68020.s').read_text(encoding='ascii')
    desc=sprite_desc(d)
    assert 'move.l #320,d1' not in desc and 'move.l #256,d6' not in desc
    assert 'move.l 12(a0),d1' in desc and 'move.l 16(a0),d6' in desc
    assert desc==sprite_desc(d)
    old_show=(S2/'M19_S2D_EXT_HIDDEN_SHOW_MC68020.s').read_text(encoding='ascii')
    parent_show=alpha14_show(old_show)
    revised_show=first_show(parent_show)
    assert 'move.l #320,d0' not in revised_show
    assert '    move.l #256,d0\n    sub.l d7,d0' not in revised_show
    assert 'cmpi.w #320,24(a0)' not in revised_show
    assert 'cmpi.w #256,26(a0)' not in revised_show
    for guard in ('movea.l 36(a3),a0','moveq #40,d0',
                  'bsr.w s2d_c_span','cmp.l d4,d0','cmp.l d7,d0',
                  'move.w 24(a0),d0','move.w 26(a0),d0',
                  'andi.w #$5000,d0','andi.w #$0cc0,d0'):
        assert guard in revised_show,guard
    # The dimensions of the actual native Sprite remain the same.
    assert 'cmpi.l #256,d7' in revised_show
    assert '#257' not in revised_show
    assert revised_show.count('    bsr.w g4_hidden_y\n')==3
    assert first_show(parent_show)==revised_show
    original_frame=(S2/'M19_S2D_EXT_FRAME_MC68020.s').read_text(encoding='ascii')
    revised_frame=g4_frame(alpha14_frame(original_frame))
    assert 'addi.l #320,d0' not in revised_frame
    assert 'move.l #256,d0' not in revised_frame
    assert 'cmpi.l #256,d7' in revised_frame  # hardware sprite height
    for guard in ('g4_xgeo_bad:','g4_xgeo_return:',
                  'movem.l d1/a0,-(sp)','movem.l (sp)+,d1/a0',
                  'move.w 24(a0),d1','move.w 26(a0),d0',
                  'bsr.w s2d_c_span'):
        assert guard in revised_frame,guard
    assert revised_frame==g4_frame(alpha14_frame(original_frame))
    pointer=(ROOT/'src/native/m19_s3/M19_S3A2_POINTER_GUARD_MC68020.s').read_text(encoding='ascii')
    revised_pointer=pointer_guard(pointer)
    assert 'cmpi.w #320,24(a4)' not in revised_pointer
    assert 'cmpi.w #256,26(a4)' not in revised_pointer
    assert revised_pointer==pointer_guard(pointer)
    start=pointer.index('    cmpi.w #320,24(a4)\n')
    end=pointer.index('    cmpi.w #$5000,32(a4)\n',start)
    changed_end=revised_pointer.index('    cmpi.w #$5000,32(a4)\n',start)
    assert revised_pointer[:start]==pointer[:start]
    assert revised_pointer[changed_end:]==pointer[end:]
    assert 'cmpi.l #256,d7' in revised_pointer  # physical Sprite height
    kernel=(ROOT/'src/native/m19_g4/M19_G4_SPRITE_GEOMETRY_DYNAMIC_MC68020.s').read_text(encoding='ascii')
    assert 'G_SW    equ 44' in kernel and 'G_SH    equ 48' in kernel
    assert 'addi.l #52,d6' in kernel
    model=0
    for sw,sh in ((64,64),(320,256),(352,288),(640,480),
                  (1280,720),(32767,32767)):
        for l,t,r,b in ((0,0,sw,sh),(-10,-20,32,55),
                        (sw-9,sh-7,sw+8,sh+3),
                        (sw+1,sh+1,sw+12,sh+12)):
            x1=max(0,l);y1=max(0,t);x2=min(sw,r);y2=min(sh,b)
            if x1<x2 and y1<y2:
                assert 0<=x1<x2<=32767 and 0<=y1<y2<=32767
                packed=(0x80000000|((x1&0x7fff)<<16)|x2,
                        (y1<<16)|y2)
                assert ((packed[0]>>16)&0x7fff)==x1
                assert (packed[0]&0xffff)==x2
            model+=1
    print('G4_PUBLIC_OVERLAY_SOURCE_STATIC_PASS',model,'rect-model scenarios')
    print('G4 source-only, no native public AP20/WinUAE/Compiler claim')
if __name__=='__main__':
    run()
