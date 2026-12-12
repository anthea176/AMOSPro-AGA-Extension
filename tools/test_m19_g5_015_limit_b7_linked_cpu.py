#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 Limit render on the ACTUAL single-candidate AP20 B7+P5d groups.

No independently built candidate and no host injection of Limit
rectangles into the painter: use the native 0..128 setter, native
screen/epoch reader, native ordered Update and source-patched B7.
Both physical pages are compared pixel-for-pixel, including padding.
OS/AMOS/graphics and physical DMA are modeled, not Gates B/C/D.
"""
from __future__ import annotations
from hashlib import sha256
from m19_g5_015_p5x_priority_swap_link import undo as undo_p5x_priority_swap
from m19_g5_015_p5x_b7_delta_link import undo as undo_p5x_b7_deltas
from m19_g5_015_p5tb_chip_scope_end_guard_link import (
    undo as undo_p5tb_scope_guard,
)
from unicorn import UC_HOOK_CODE
from amos_link_test_support import relocate
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_p5aa_colocated_open_128_emit import source_parts
from m19_g5_p5ah_rjsr_witness_b7_getter_emit import RJSR
from m19_g5_015_limit_bob_128_emit import ENTRY as LIMIT_SET,ROOT as LIMIT_ROOT,R
from m19_g5_015_priority_paint_128_emit import ENTRY as PAINT
from m19_g5_015_priority_update_back_128_emit import ENTRY as UPDATE
from m19_p0a_multi_bob_abk import parse_payload,set_hotspot
from test_m19_g5_p5li_p1e_retire_then_edit_128_cpu import loaded
from test_m19_g5_p5k_ap20_private_cpu import linked_bank_select
from test_m19_g5_015_limit_bob_128_cpu import invoke as set_limit
from test_m19_g5_015_priority_paint_128_cpu import invoke as draw
from test_m19_g5_015_priority_update_back_128_cpu import invoke as update
from test_m19_p0a_r88_get_gate_a import SCREEN_W,SCREEN_H,STRIDE
from test_m19_p0j_swap_barrier_gate_a import DB,READY,DIRTY

OBJECTS={1:(10,-1,4),65:(11,8,5),128:(10,12,8)}
HOT={10:(-2,1),11:(3,-1)}

def attach(layout,parts,meta,b7_source):
    m,_=loaded(layout)
    prefix,labels,*_=source_parts(meta["source_p5s_args"])
    bob=parts[249][len(DISPATCH_V2):]
    root_group=meta["open_new_group"]
    assert root_group==len(parts)-1
    native=parts[root_group][len(DISPATCH_V2):]
    assert native.startswith(prefix)
    # The source-owned native root includes the P5ah non-executable extension-13 Rjsr
    # witness. The existing main-library-only CPU relocator must not
    # interpret it as a main-library call. This test begins AFTER the
    # modeled Open; preserve the exact marker bytes, do not claim its
    # AMOS/Compiler relocation. Relocate BOTH surrounding regions at
    # their original addresses, including calls appended after P5ah.
    at=meta["open_witness_offset"]-len(DISPATCH_V2)
    end=at+len(RJSR)
    assert 0<at<end<len(native) and at%2==0
    assert native[at:end]==RJSR and native[at-2:at]==bytes.fromhex("4e75")
    assert native.count(RJSR)==1
    # Source P5x includes a reversible 12B immediate-target patch.
    # Recover and hash the EXACT original P5ah source prefix, including
    # its non-executed Rjsr marker, without weakening the provenance gate.
    original=undo_p5x_priority_swap(
        undo_p5x_b7_deltas(
            undo_p5tb_scope_guard(parts[root_group],
                    meta["p5tb_chip_scope_end_guard_source"]),
            meta["p5x_b7_delta_source_patch"]),
        meta["p5x_priority_swap_source_patch"])
    assert sha256(original[:end+len(DISPATCH_V2)]).hexdigest()==meta["original_native_sha256"]
    relocated=(relocate(native[:at],m.frame_base,{},m.uc)+RJSR+
               relocate(native[end:],m.frame_base+end,{},m.uc))
    assert len(relocated)==len(native) and relocated[at:end]==RJSR
    for base,data in ((m.entry,relocate(bob,m.entry,{},m.uc)),
                      (m.frame_base,relocated)):
        m.uc.mem_write(base,data)
        m.uc.ctl_remove_cache(base,base+len(data))
    def forbidden_witness(uc,address,size,user):
        raise AssertionError(("P5ah Open-only witness executed in Limit test",hex(address)))
    m.uc.hook_add(UC_HOOK_CODE,forbidden_witness,
                  begin=m.frame_base+at,end=m.frame_base+end-1)
    m.labels.update({k:v-len(DISPATCH_V2) for k,v in b7_source.items()})
    m.frame_labels=dict(labels)
    m.frame_labels.update({
        LIMIT_SET:meta["limit_bob_private_source"]["entry"],
        LIMIT_ROOT:meta["limit_bob_private_source"]["root"],
        PAINT:meta["priority_private_paint"]["entry"],
        UPDATE:meta["priority_private_update"]["entry"],
    })
    m.bridge_ptr=m.entry+m.labels["p5i_b7_callback_entry"]
    m.uc.hook_del(m.callback_hook)
    m.callback_hook=m.uc.hook_add(UC_HOOK_CODE,m._bridge_hook,
                                 begin=m.bridge_ptr,end=m.bridge_ptr)
    m.run_select=lambda bank:linked_bank_select(m,bank)
    scope=m.entry+meta["limit_b7_scope_source"]["scope_offset"]-len(DISPATCH_V2)
    assert m.get(scope)==0x47354c21 and not any(m.uc.mem_read(scope+4,16))
    for bank,(hx,hy) in HOT.items():
        new=set_hotspot(m.bank_payload(bank),1,hx,hy)
        assert len(new)==len(m.bank_payload(bank))
        m.uc.mem_write(m.find(bank)+24,new)
    assert m.public_compat("p5k_boot_entry")==1
    assert m.page("bind")==1
    for ident,(bank,x,y) in OBJECTS.items():
        assert m.run_select(bank)==1
        assert m.public_compat("p5k_bob_set_entry",
              ident=ident,image=1,x=x,y=y)==1
    return m,scope

def pixels(m,original,mode,rects,planes=None):
    out=[bytearray(p) for p in original]
    ids=(sorted(OBJECTS,reverse=(mode==2)) if mode in (0,2) else
         sorted(OBJECTS,key=lambda i:(OBJECTS[i][2],i),reverse=(mode==3)))
    for ident in ids:
        bank,x,y=OBJECTS[ident];hx,hy=HOT[bank]
        img=parse_payload(m.bank_payload(bank)).image(1)
        for sy in range(img.height):
            for sx in range(img.width):
                px,py=x-hx+sx,y-hy+sy
                if not 0<=px<SCREEN_W or not 0<=py<SCREEN_H:continue
                if any(not (r[0]<=px<r[2] and r[1]<=py<r[3])
                       for r in (rects.get(0),rects.get(ident)) if r is not None):
                    continue
                if not img.visible(sx,sy):continue
                col=img.colour(sx,sy)
                off=py*STRIDE+px//8;bit=0x80>>(px&7)
                for p in range(img.depth):
                    if not ((planes or {}).get(ident,255)&(1<<p)):continue
                    out[p][off]=(out[p][off]|bit if col&(1<<p)
                                 else out[p][off]&(255^bit))
    return out

def exercise(parts,meta,b7_source):
    checks=0
    for layout in ("interpreted","compiled"):
        m,scope=attach(layout,parts,meta,b7_source)
        originals={}
        # Four real ordered Update frames: global, per-ID and wholly
        # clipped Bob128, then stale epoch and explicit clears.
        for mode in (0,1,2,3):
            front=m.get(DB+8);back=1-front
            originals.setdefault(back,[p[:] for p in m.read_back()])
            front_before=m.bitmap_bytes(front)
            if mode in (0,1):
                rects={0:(3,5,25,14),65:(9,7,19,14),128:(50,40,55,44)}
                for n,(l,t,r,b) in rects.items():
                    assert set_limit(m,n,l,t,r-l,b-t)==1
            elif mode==2:
                # The actual P5lb/B8 epoch is still live; only old
                # Limit settings belong to a prior epoch.
                root=m.frame_base+m.frame_labels[LIMIT_ROOT]
                m.put(root+R["epoch"],m.get(root+R["epoch"])+1)
                rects={}
            else:
                for n in (0,65,128):assert set_limit(m,n,0,0,0,0)==1
                rects={}
            expected=pixels(m,originals[back],mode,rects)
            assert update(m,mode)==1,(layout,mode,m.calls[-12:],m.status())
            assert m.read_back()==expected,(layout,mode,"clipped pixels")
            assert m.bitmap_bytes(front)==front_before and m.get(DB+8)==front
            assert m.status()==READY and not any(m.uc.mem_read(scope+4,16))
            assert m.invoke_guard("swap")==1
            checks+=7

        # No-scope legacy fallback still executes the same original
        # B7/P1d head; it must not inherit the previous frame scope.
        m2,scope2=attach(layout,parts,meta,b7_source)
        expected=pixels(m2,m2.read_back(),0,{})
        assert m2.public_compat("p5k_bob_draw_entry")==1
        assert m2.read_back()==expected and not any(m2.uc.mem_read(scope2+4,16))
        checks+=3

        # A failed Safe notification after BEGIN cannot leak a scoped
        # table/ID or publish a partially painted page.
        m3,scope3=attach(layout,parts,meta,b7_source)
        assert set_limit(m3,0,0,0,SCREEN_W,SCREEN_H)==1
        m3.safe=False;m3.put(DB+20,1)
        front=m3.get(DB+8);before=m3.bitmap_bytes(front)
        assert draw(m3,0)==0
        assert m3.status()==DIRTY and not any(m3.uc.mem_read(scope3+4,16))
        assert m3.invoke_guard("swap")==0
        assert m3.get(DB+8)==front and m3.bitmap_bytes(front)==before
        checks+=6
    print("G5_015_LIMIT_B7_SOURCE_LINKED_128_MC68020_CPU_PASS",checks,
          dict(layouts=2,physical_pages=2,source_groups=(249,meta["open_new_group"]),
               signed_hotspots=True,global_local=True,empty_noop=True,
               stale_epoch_ignored=True,priority_modes=4,
               original_P1d_and_Blitter=True,scope_cleared=True,
               P5ah_witness="preserved non-executed; NOT relocated by this test",
               no_implicit_swap=True,public="PENDING",installable=False,
               B_C_D_DMA="NOT EXECUTED"),flush=True)
    return checks
