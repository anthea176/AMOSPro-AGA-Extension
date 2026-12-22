#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Integrated AGBO source-route tests, using the existing 64-slot OS fixture.

Historical fixture construction reads its exact frozen P2d-L2b parent from
Git in memory. The actual candidate native bytes are used for every Bob call.
No file writes, historical guard weakening or actual AMOS/Compiler claim.
"""
from build_primitives_in_memory import alpha30_reference
from pathlib import Path
from subprocess import check_output
from unittest.mock import patch
from struct import unpack_from
from hashlib import sha256
from mixed_depth_bob_in_memory import ROOT, build, GROUP, P2D_BASE, ARENA, source_native_probe
from compiler_relocation import unpack_ap20
from audit_ap20 import walk_tokens
from m19_p0a_multi_bob_abk import parse_payload,put_image
from test_m19_g5_aba_p2f_64_bobs_exact_cpu import machine
from test_m19_p2b_bob_flip_gate_a import FlipMachine
from test_m19_p0d_safe_bank_blit_native import SCREEN_W,SCREEN_H,STRIDE,SIZE,BM1
from test_m19_p0j_pending_close_end_gate_a import DB
from m19_g5_agbo_registry_full_source import P2D_CONTEXT_DELTA
from test_m5_generic import AMOS

HISTORIC='76d552335686785aa5f8e210e2901f5a862c833e'


def fixture(unit,labels,native_len,tail_len,layout):
    old=check_output(['git','show',HISTORIC+':dist/AMOSPro_AGA_LAST_GOOD.Lib'],cwd=ROOT)
    assert sha256(old).hexdigest()=='a7ed96e92b460e842772aed77ac35a303d8f663aaa456821c323109446dd19dc'
    read=Path.read_bytes
    def frozen(p):
        if p in (ROOT/'dist/AMOSPro_AGA.Lib',ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib'):
            return old
        return read(p)
    # This fixture's historical builder guards are unchanged; feed its
    # already-authorized historical source witness without disk substitution.
    with patch.object(Path,'read_bytes',frozen):
        m=machine(unit[P2D_BASE:P2D_BASE+native_len],labels,layout,variant_support=True)
    at=m.entry-P2D_BASE+ARENA
    m.uc.mem_write(at,unit[ARENA:ARENA+tail_len])
    m.uc.ctl_remove_cache(at,m.entry+native_len)
    return m


def lower(m):
    # External AGBO Load fixture before any private Chip cache is populated.
    assert not m.chip_live
    for bank,depth in ((10,4),(11,2)):
        old=m.bank_payload(bank); b=parse_payload(old).image(1)
        new=put_image(old,1,b.width,b.height,depth,
             bytes(b.colour(x,y)&((1<<depth)-1) for y in range(b.height) for x in range(b.width)),
             visibility=(bytes(b.visible(x,y) for y in range(b.height)
                               for x in range(b.width)) if b.mask else None))
        node=m.find(bank); m.put(node+4,len(new)+16); m.uc.mem_write(node+24,new)
    # Genuine object setup after the bank reload.
    for ident in range(1,65):
        if ident in (1,33): assert m.run_select(10 if ident==1 else 11)==1
        assert m.public('bob',ident=ident,image=1,x=(ident*7)%65,y=(ident*11)%45)==1


def paint(before,img,x,y,selection=255):
    out=[bytearray(p) for p in before]
    for sy in range(img.height):
        for sx in range(img.width):
            px,py=x+sx,y+sy
            if not (0<=px<SCREEN_W and 0<=py<SCREEN_H and img.visible(sx,sy)):continue
            val=img.colour(sx,sy); off=py*STRIDE+px//8; bit=128>>(px&7)
            for p in range(len(out)):
                if selection&(1<<p):
                    out[p][off]=(out[p][off]|bit) if val&(1<<p) else (out[p][off]&~bit)
    return out


def main():
    parent=alpha30_reference()
    image,receipt=build(parent)
    t,parts,_=unpack_ap20(image)
    native,labels,*_=source_native_probe()
    routes={'aga bob blit':'public_bob_blit_entry','aga bob draw':'b8_b7_draw_trampoline_entry',
            'aga bob update':'p2d_service_update','aga bob planes':'p2c_public_planes'}
    for name,label in routes.items():
        row,=[r for r in walk_tokens(t) if r['name']==name]
        g,off=unpack_from('>HH',parts[row['function']],2)
        assert g==GROUP and off+34==P2D_BASE+labels[label]
    for layout in ('interpreted','compiled'):
        m=fixture(parts[GROUP],labels,len(native),receipt['mixed_tail_bytes'],layout)
        lower(m); imgs={b:parse_payload(m.bank_payload(b)).image(1) for b in (10,11)}
        front=tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)
        # Exact publicly routed Blit entry, both source banks.
        for b in (10,11):
            assert m.run_select(b)==1
            want=paint(m.read_back(),imgs[b],-3,6)
            assert m.blit(1,-3,6)==1
            assert m.read_back()==want
        # Exact public Draw route, 64 objects, both masks and a selected-plane Bob.
        m.put(m.real_state+P2D_CONTEXT_DELTA,AMOS)
        m.put(m.real_state+P2D_CONTEXT_DELTA+4,0)
        assert FlipMachine.token(m,routes['aga bob planes'],0x55,(64,))==1
        want=m.read_back()
        for i in range(1,65):
            want=paint(want,imgs[10 if i<=32 else 11],(i*7)%65,(i*11)%45,0x55 if i==64 else 255)
        assert FlipMachine.token(m,routes['aga bob draw'],0,())==1
        assert m.read_back()==want
        assert tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)==front
        assert not any(e[0] in ('BltOpaque','BltMask') for e in m.paint_blits)
        # Update should restore and repaint the same frame.
        assert FlipMachine.token(m,routes['aga bob update'],0,())==1
        assert m.read_back()==want
        assert tuple(bytes(m.uc.mem_read(p,SIZE)) for p in m.screen_planes)==front
        # Inconsistent state/physical bitmap depth with lower source must
        # refuse before taking Safe or touching any page.
        mismatch=fixture(parts[GROUP],labels,len(native),receipt['mixed_tail_bytes'],layout)
        lower(mismatch)
        mismatch.uc.mem_write(BM1+5,b'\x04')
        before=mismatch.read_back()
        assert mismatch.blit(1,3,3)==0 and mismatch.read_back()==before
        # Independent negative fixture: source 8, consistent mocked destination 4.
        bad=fixture(parts[GROUP],labels,len(native),receipt['mixed_tail_bytes'],layout)
        bad.put(bad.real_state+28,4)
        bad.uc.mem_write(BM1+5,b'\x04')
        before=bad.read_back()
        assert bad.blit(1,3,3)==0 and bad.read_back()==before
        assert bad.frame()==0 and bad.read_back()==before
        assert not any(e[0] in ('BltOpaque','BltMask') for e in bad.paint_blits)
        print('MIXED_AGBO_FRAME_CPU_PASS',layout,'Blit, Draw 64, Update 64, deeper refusal',flush=True)

if __name__=='__main__': main()
