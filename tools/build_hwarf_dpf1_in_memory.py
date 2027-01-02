#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Rebuild exact R3 then replace only public DPF native group and title."""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from build_m21_alpha36_public_in_memory import (
    build as build_r3, asm, SRC, ROOT, make_routes, ALPHA36_R3_SHA, gate_group)
from build_quad_compiler_alpha35 import alpha35_reference, compiler_source_index
from audit_ap20 import inspect, parse, token_role_issues, walk_tokens
from compiler_relocation import unpack_ap20, repack_ap20
from ap20_v2_island_dispatch import DISPATCH_V2, MAX_UNIT_BYTES, pc16_displacements
from m18_image_region_v2_emit import GETADR_MARKER
from hwarf_dpf_image_emit import emit

def build(vasm, *, dpf2a=False, dpf2a_r2=False, dpf2a_r3=False, dpf2a_r4=False, dpf2b=False, dpf2d=False, dpf2e=False, dpf2f=False, dpf2g=False, scroll=False, palette_g2=False, palette_g2b=False, g3a2=False, g3b1=False, g3b2=False, g3c1=False, g3c2=False, g3d=False, g4a=False, g4b1=False, g4b2=False, g5a1=False, g5a2=False, g5b1=False, g5b2=False, g5b3a=False, g5b3b1=False, g5b3b2=False, g5b3c1=False, g5b3c2=False,g5b4=False,g5c1b=False,g5c2p=False):
    assert not g5c2p or g5c1b
    assert not g5c1b or g5b4
    assert not g5b4 or g5b3c2
    assert not g5b3c2 or g5b3c1
    assert not g5b3c1 or g5b3b2
    assert not g5b3b2 or g5b3b1
    assert not g5b3b1 or g5b3a
    assert not g5b3a or g5b2
    assert not g5b2 or g5b1
    assert not g5b1 or g5a2
    assert not g5a2 or g5a1
    assert not g5a1 or g4b2
    assert not g4b2 or g4b1
    assert not g4b1 or g4a
    assert not g4a or g3d
    assert not g3d or g3c2
    assert not g3c2 or g3c1
    assert not g3c1 or g3b2
    assert not g3b2 or g3b1
    assert not g3b1 or g3a2
    assert not g3a2 or palette_g2b
    assert not palette_g2b or palette_g2
    assert not palette_g2 or scroll
    assert not (dpf2a_r2 or dpf2a_r3) or dpf2a
    assert not (dpf2a_r2 and dpf2a_r3)
    assert not (dpf2d or dpf2e) or dpf2b
    assert not (dpf2d and dpf2e)
    assert not scroll or dpf2g
    assert not dpf2g or dpf2f
    assert not dpf2f or dpf2e
    assert not dpf2b or dpf2a_r4
    assert not dpf2a_r4 or dpf2a_r3
    parent=build_r3(vasm,padded=True)
    assert sha256(parent).hexdigest()==ALPHA36_R3_SHA
    from verify_hwarf_dpf2g_delivery import r3_reference
    assert r3_reference(ROOT)==parent
    t,p,n=unpack_ap20(parent)
    assert p[-2:]==[b'',b'']
    oldt,oldp,_=unpack_ap20(alpha35_reference())
    routes,mapping=make_routes(oldt,oldp)
    names={'aga bank image draw':'m21_image_bank','aga image region':'m21_image_region'}
    if dpf2b:
        names.update({'aga bob bank':'m21_bob_bank','get aga bob':'m21_bob_get',
                      'make aga bob mask':'m21_bob_mask','aga bob blit':'m21_bob_blit'})
    if palette_g2:
        names.update({
            "aga bank palette apply":"m21_g2_apply", "aga bank palette fade":"m21_g2_fade",
            "aga palette bank apply":"m21_g2_apply_ptr", "aga fade to bank":"m21_g2_fade_ptr",
            "aga fade to black":"m21_g2_black", "aga fade to white":"m21_g2_white",
        })
    if palette_g2b:
        names.update({
            "aga bank palette init":"m21_g2b_init", "aga palette bank init":"m21_g2b_init_ptr",
            "aga bank palette capture":"m21_g2b_capture", "aga palette bank capture":"m21_g2b_capture_ptr",
            "aga palette cycle":"m21_g2b_cycle", "aga palette load":"m21_g2b_load", "aga palette save":"m21_g2b_save",
        })
    if g3a2:
        names.update({"aga image draw":"m21_g3a_image_ptr", "aga image capture":"m21_g3a_capture_v1", "aga bank image capture":"m21_g3a_capture_versioned"})
    if g3b1:
        names.update({"aga blit copy":"m21_g3b_copy","aga back fill":"m21_g3b_fill","aga screen pattern":"m21_g3b_pattern"})
    if g3b2:
        names.update({"aga iff load":"m21_g3b_iff"})
    if g3c1:
        names.update({"aga c block capture":"m21_g3c_capture", "aga c block draw":"m21_g3c_draw", "aga c block restore":"m21_g3c_restore"})
    if g3c2:
        names.update({"aga f icon":"m21_g3c2_icon", "aga f blit":"m21_g3c2_blit", "aga f icon capture":"m21_g3c2_capture", "aga cache blit":"m21_g3c2_cache"})
    if g3d:
        names["aga bob batch"]="m21_g3d_batch"
    if g4a:
        names["aga text"]="m21_g4a_text"
    if g4b1:
        names["aga font select"]="m21_g4b1_font_select"
    if g4b2:
        names.update({"aga font bank select":"m21_g4b2_bank_ptr", "aga bank font select":"m21_g4b2_bank_num"})
    if g5a1:
        names["no aga bob mask"]="m21_g5a1_no_mask"
    if g5a2:
        names["aga bob bank free"]="m21_g5a2_bank_free"
    if g5b1:
        names.update({"aga bob":"m21_g5b1_set", "aga bob off":"m21_g5b1_off",
                      "aga x bob":"m21_g5b1_x", "aga y bob":"m21_g5b1_y",
                      "aga i bob":"m21_g5b1_i", "aga bob bank free":"m21_g5b1_free"})
    if g5b2:
        names.update({"aga bob draw":"m21_g5b2_draw", "aga bob clear":"m21_g5b2_clear",
                      "aga bob update":"m21_g5b2_update", "aga swap":"m21_g5b2_swap"})
    if g5b3a:
        names.update({"aga bob priority":"m21_g5b3a_priority", "aga limit bob":"m21_g5b3a_limit"})
    if g5b3b1:
        names["aga bob planes"]="m21_g5b3b1_planes"
    if g5b3c1:
        names.update({"aga bob col":"m21_g5b3c1_col"})
    if g5b3b2:
        names.update({"aga bob flip":"m21_g5b3b2_flip","aga bob bank free":"m21_g5b3b2_bank_free"})
    if g5b3c2:
        names.update({"aga bob auto update":"m21_g5b3c2_auto", "aga swap":"m21_g5b3c2_swap",
                      "aga bob draw":"m21_g5b3c2_draw", "aga bob clear":"m21_g5b3c2_clear",
                      "aga bob update":"m21_g5b3c2_update"})
    if g5b4:
        names.update({"aga del bob":"m21_g5b4_del", "aga ins bob":"m21_g5b4_ins"})
    seen=set()
    for row in walk_tokens(oldt):
        if row['name'] not in names: continue
        seen.add(row['name'])
        stub=oldp[row['instruction'] if row['signature'].startswith('I') else row['function']]
        key=int.from_bytes(stub[2:6],'big')
        original=f'dc.l ${key:08x},{mapping[key]}-m21_routes'
        replacement=f'dc.l ${key:08x},{names[row["name"]]}-m21_routes'
        assert routes.count(original)==1
        routes=routes.replace(original,replacement)
    assert seen==set(names)
    if dpf2b:
        # Keep hot one-shot Bob route adjacent to existing frequent draws.
        lines=routes.splitlines()
        selected=[line for line in lines if line.endswith(',m21_bob_blit-m21_routes')]
        assert len(selected)==1
        lines.remove(selected[0]); lines.insert(lines.index('m21_routes:')+1,selected[0])
        routes='\n'.join(lines)+'\n'
    guards=[]
    if g5b2:
        writes={"aga blit fill","aga blit clear","aga blit line","aga blit quad",
                "aga bob blit","aga bob batch","aga bank image draw","aga image region",
                "aga image draw","aga iff load","aga blit copy","aga back fill",
                "aga screen pattern","aga c block draw","aga c block restore",
                "aga f icon","aga f blit","aga cache blit","aga text"}
        for row in walk_tokens(oldt):
            if row["name"] not in writes or not row["signature"]: continue
            sig=row["signature"]
            stub=oldp[row["instruction"] if sig.startswith("I") else row["function"]]
            key=int.from_bytes(stub[2:6],"big")
            dest=names.get(row["name"],mapping[key])
            guard=f"g5b2_guard_{key:08x}"
            old=f"dc.l ${key:08x},{dest}-m21_routes"
            assert routes.count(old)==1, row
            routes=routes.replace(old,f"dc.l ${key:08x},{guard}-m21_routes")
            nargs=len(sig[1:].split(",")) if sig[1:] else 0
            refusal=f"m21_refuse_{'i' if sig[0]=='I' else 'f'}_{4*max(nargs-1,0)}"
            guards += [guard+":","    bsr.l g5b2_write_allowed",f"    beq.l {refusal}",f"    bra.l {dest}"]
        assert len(guards)==4*len(writes)
    with TemporaryDirectory() as work:
        tmp=Path(work)
        (tmp/'m21_public_routes.inc').write_text(routes)
        (tmp/'hwarf_dpf_full.bin').write_bytes(emit(True))
        (tmp/'hwarf_dpf_crop.bin').write_bytes(emit(False))
        s=(SRC/'M21_ALPHA36_PUBLIC_MC68020.s').read_text()
        (tmp/'hwarf.s').write_text(s+'\n    include "HWARF_DPF_IMAGE_MC68020.s"\n')
        if dpf2b:
            from hwarf_dpf_bob_emit import capture, symbols
            raw,lab=capture()
            (tmp/'hwarf_dpf_bob_capture.bin').write_bytes(raw)
            (tmp/'hwarf_dpf_bob_symbols.inc').write_text(symbols(p[250],g5a1=g5a1,g5a2=g5a2,g5b1=g5b1)+f"DPF_BOB_CAPTURE_ENTRY equ {lab['get_entry']}\n")
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "HWARF_DPF_BOB_MC68020.s"\n')
            bob=gate_group(vasm,tmp,250,oldp[250],dpf2b=True)
        if scroll:
            with (tmp/'hwarf.s').open('a') as f:
                f.write('\n    include "HWARF_DPF_SCROLL_OWNER_MC68020.s"\n    bra.w m21_scroll_start\n    bra.w m21_scroll_position\n    bra.w m21_scroll_stop\n')
        if palette_g2:
            with (tmp/'hwarf.s').open('a') as f:
                f.write('\n    include "M21_G2_PALETTE_MC68020.s"\n')
        if palette_g2b:
            with (tmp/'hwarf.s').open('a') as f:
                f.write('\n    include "M21_G2B_PALETTE_MC68020.s"\n')
        if g3a2:
            from m21_g3a_capture_emit import emit as emit_capture
            (tmp/'m21_g3a_capture.bin').write_bytes(emit_capture()[0])
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G3A2_AGAPIC_MC68020.s"\n')
        if g3b1:
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G3B1_RECT_MC68020.s"\n')
        if g3b2:
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G3B2_IFF_MC68020.s"\n')
        if g3c1:
            from m19_g5_cblock_geometry_source import pairs
            # Reuse the exact G5 source-emitted core (signed geometry <=32767).
            bodies=pairs()
            cores=[new[labels['copy_core']:] for _,_,new,labels in bodies]
            assert cores[0]==cores[1]==cores[2]
            (tmp/'m21_g3c1_copy.bin').write_bytes(cores[0])
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G3C1_CBLOCK_MC68020.s"\n')
        if g3c2:
            from m19_g2_ficon_multiplane_cpu_emit import emit_g2_ficon16_multiplane_cpu
            (tmp/'m21_g3c2_icon.bin').write_bytes(emit_g2_ficon16_multiplane_cpu(opt020=True)[0])
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G3C2_CACHE_MC68020.s"\n')
        if g3d:
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G3D_BATCH_MC68020.s"\n')
        if g4a:
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G4A_TEXT_MC68020.s"\n')
        if g4b1:
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G4B1_FONT_MC68020.s"\n')
        if g4b2:
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G4B2_BANKFONT_MC68020.s"\n')
        if g5a1:
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G5A1_MASK_MC68020.s"\n')
        if g5a2:
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G5A2_BANK_FREE_MC68020.s"\n')
        if g5b1:
            from m19_p0f_bank_stamp_emit import emit_bank_stamp
            stamp,sl=emit_bank_stamp()
            (tmp/'m21_g5b1_stamp.bin').write_bytes(stamp)
            (tmp/'m21_g5b1_stamp.inc').write_text('G5B1_STAMP_CAPTURE equ %d\nG5B1_STAMP_VERIFY equ %d\n'%(sl['stamp_capture_entry'],sl['stamp_verify_entry']))
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G5B1_OBJECTS_MC68020.s"\n')
        if g5b2:
            with (tmp/'hwarf.s').open('a') as f:
                f.write('\n    include "M21_G5B2_RENDER_MC68020.s"\n'+'\n'.join(guards)+'\n')
        if g5b3a:
            from m21_g5b3a_clipped_painter_emit import emit as clipped_painter
            (tmp/'m21_g5b3a_clipped_painter.bin').write_bytes(clipped_painter(planes=g5b3b1))
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G5B3A_ORDER_CLIP_MC68020.s"\n')
        if g5b3b1:
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G5B3B1_PLANES_MC68020.s"\n')
        if g5b3b2:
            from m19_g5_bob_geometry_source import PINS, variant
            from mixed_depth_in_memory import load_emitter
            name='m19_p2b_planar_orientation020_emit'
            source=(ROOT/"tools"/(name+".py")).read_text()
            assert sha256(source.encode()).hexdigest()==PINS[name]
            orient, labels=load_emitter(name,variant(name,source))['emit_planar_orientation020']()
            (tmp/'m21_g5b3b2_orientation.bin').write_bytes(orient)
            (tmp/'m21_g5b3b2_orientation.inc').write_text(f"G5B3B2_CHIP_ENTRY equ {labels['p2b_planar_chip_prepare_entry']}\n")
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G5B3B2_FLIP_MC68020.s"\n')
        if g5b3c1:
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G5B3C1_COLLISION_MC68020.s"\n')
        if g5b3c2:
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G5B3C2_AUTO_UPDATE_MC68020.s"\n')
        if g5b4:
            from m21_g5b4_symbols import symbols as edit_symbols
            (tmp/'m21_g5b4_symbols.inc').write_text(edit_symbols(p[250]))
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G5B4_BANK_EDIT_MC68020.s"\n')
        if g5c1b:
            with (tmp/'hwarf.s').open('a') as f: f.write('\n    include "M21_G5C1B_CAPTURE_FACADE_MC68020.s"\n')
        native=asm(vasm,tmp/'hwarf.s',tmp/'public.bin',(tmp,SRC),('M21_DB_DIAG=1','M21_DPF_PAD=1') + (('HWARF_DPF2A=1',) if dpf2a else ()) + (('HWARF_DPF2A_R2=1',) if dpf2a_r2 else ()) + (('HWARF_DPF2A_R3=1',) if dpf2a_r3 else ()) + (('HWARF_DPF2A_R4=1',) if dpf2a_r4 else ()) + (('HWARF_DPF2B=1',) if dpf2b else ()) + (('HWARF_DPF2D=1',) if dpf2d else ()) + (('HWARF_DPF2E=1',) if dpf2e else ()) + (('HWARF_DPF2F=1',) if dpf2f else ()) + (('HWARF_DPF2G=1',) if dpf2g else ()) + (('HWARF_DPF_SCROLL=1',) if scroll else ()) + (('M21_G4B1=1',) if g4b1 else ()) + (('M21_G4B2=1',) if g4b2 else ()) + (('M21_G5B1=1',) if g5b1 else ()) + (('M21_G5B2=1',) if g5b2 else ()) + (('M21_G5B3A=1',) if g5b3a else ()) + (('M21_G5B3B1=1',) if g5b3b1 else ()) + (('M21_G5B3B2=1',) if g5b3b2 else ()) + (('M21_G5B3C2=1',) if g5b3c2 else ()) + (('M21_G5C2P=1',) if g5c2p else ()))
    assert len(native)+len(DISPATCH_V2)<=MAX_UNIT_BYTES
    assert native.count(GETADR_MARKER)==2+(raw.count(GETADR_MARKER) if dpf2b else 0)+int(scroll)+int(palette_g2)+int(palette_g2b)+3*int(g3a2)+int(g3c1)+int(g4b2)+int(g5b1)+2*int(g5b4)
    parts=p.copy(); parts[-3]=DISPATCH_V2+native
    assert parts[:-3]==p[:-3] and len(parts)==277
    if dpf2b: parts[250]=bob
    # Gate-modified dispatch prefixes restored in audit view only (R3 rule).
    for view in (parts,p):
        shape=[DISPATCH_V2+part[len(DISPATCH_V2):] if part[:18]==DISPATCH_V2[:18] and part[18:20]==b'\x60\xff' else part for part in view]
        pc16_displacements(shape)
    for row in walk_tokens(t):
        for errors in (True,False):
            for field in ('instruction','function'):
                assert compiler_source_index(row[field],len(parts),errors)==row[field]
    title=n.replace(b'alpha.36R3',b'alpha.37DPF2G' if dpf2g else b'alpha.37DPF2F' if dpf2f else b'alpha.37DPF2E' if dpf2e else b'alpha.37DPF2D' if dpf2d else b'alpha.37DPF2B' if dpf2b else b'alpha.37DPF2AR4' if dpf2a_r4 else b'alpha.37DPF2AR3' if dpf2a_r3 else (b'alpha.37DPF2AR2' if dpf2a_r2 else (b'alpha.37DPF2A' if dpf2a else b'alpha.37DPF1')))
    assert title!=n and parts[-2:]==[b'',b'']
    image=repack_ap20(parent,t,parts,title)
    assert unpack_ap20(image)==(t,parts,title)
    a=inspect(parse(image)); assert not a['issues'] and not token_role_issues(a['tokens'])
    if not dpf2a: assert len(image)==236000 and sha256(image).hexdigest()=="526cac0293767453189efba8c869bc6583e298217df53d720352bddc2e743019"
    return image

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',required=True,type=Path)
    p.add_argument('--candidate',type=Path)
    args=p.parse_args()
    image=build(args.vasm.resolve())
    assert image==build(args.vasm.resolve())
    if args.candidate:
        assert args.candidate.name=='AMOSPro_AGA_alpha37DPF1.Lib'
        assert not args.candidate.exists()
        args.candidate.write_bytes(image)
    print('HWARF_DPF1_BUILD_PASS',len(image),sha256(image).hexdigest())
